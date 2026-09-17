# Webhook Security — Inbound and Outbound

> Sources: Standard Webhooks specification v1.0 (`standardwebhooks.com`; `github.com/standard-webhooks/standard-webhooks/blob/main/spec/standard-webhooks.md`), retrieved 2026-05-20; Stripe Webhooks documentation (`stripe.com/docs/webhooks`); GitHub Webhooks security (`docs.github.com/en/webhooks/using-webhooks/securing-your-webhooks`); Shopify Webhooks security; Slack Events API security; Twilio webhook signing; AWS SNS message signing; Google Cloud Pub/Sub push subscription authentication; OWASP SSRF Cheat Sheet; OWASP API7:2023; RFC 9110 §9 HTTP Semantics — method definitions (June 2022; obsoletes RFC 7231 §4.3); RFC 6920 named information for content integrity.
<!-- Audited 2026-05-20: Standard Webhooks v1.0 (2023) remains current; vendor documentation (Stripe, GitHub) continuously updated and verified retrievable. -->
<!-- Audited 2026-09-16: Standard Webhooks v1.0 re-confirmed current (no v1.1 / v2 release); HTTP method-semantics citation updated from RFC 7231 §4.3 to RFC 9110 §9 (June 2022, obsoletes RFC 7231) per datatracker.ietf.org/doc/rfc9110/; vendor docs (Stripe, GitHub, Slack, Twilio) are living documentation. Retrieved 2026-09-16. -->

Webhooks are how systems notify each other about events. *Inbound* webhooks arrive at your service from a partner system (Stripe posts a `payment_succeeded` event; GitHub posts a `push` event; a partner posts a `customer.updated` event). *Outbound* webhooks leave your service for a partner's URL.

Both directions have their own threat models, and they don't share defences. Inbound is about *authenticating the sender and protecting against replay, forgery, and queue poisoning*. Outbound is about *not becoming an SSRF vector for the receiver's URL and not leaking secrets in retry storms*.

The Standard Webhooks specification (driven by Zapier, Twilio, Lob, Mux, ngrok, Supabase, Svix, Kong, with compatible implementations at OpenAI, Anthropic, Google Gemini, Brex) consolidates the patterns. Production webhook designs converge on its conventions.

## Table of contents

1. The webhook trust model
2. Inbound webhooks — signature verification
3. Inbound webhooks — replay protection
4. Inbound webhooks — idempotency
5. Inbound webhooks — secret rotation and multi-version signing
6. Inbound webhooks — queue-poisoning and processing-stage threats
7. Outbound webhooks — SSRF in delivery
8. Outbound webhooks — retries, exponential backoff, dead-letter
9. Outbound webhooks — secret distribution to receivers
10. The Standard Webhooks specification — verbatim conventions
11. STRIDE on a webhook integration
12. Cross-references

---

## 1. The webhook trust model

A webhook is a server-to-server HTTP POST. The sender has a URL the receiver published. The receiver has a secret the sender registered. The request body carries the event.

The naive design is "POST to the URL"; the naive trust model is "anyone who knows the URL can send events." That trust model fails the moment:

- The URL leaks (server logs, support tickets, CDN access logs, shared between staging and prod).
- An attacker guesses the URL pattern (`/webhooks/stripe`, `/api/webhooks/github`).
- An attacker compromises any upstream that can reach the URL.
- The receiver's processor treats the payload as trusted input and writes it to the database.

Defences require:

- **Authenticating the sender** by cryptographic signature over the payload (not by source IP — IPs change, are spoofable behind load balancers, and don't survive partner-side outsourcing).
- **Protecting against replay** of a captured legitimate webhook by a different party.
- **Idempotent processing** because at-least-once delivery means the same event arrives multiple times.
- **Bounded blast radius** if a webhook is forged or replayed (input validation, schema enforcement, downstream authorisation).

Outbound webhooks invert most of this. Your service is the sender. Each partner's URL is an untrusted destination. The threats are: that URL is an attacker's, a different partner's, or your own internal infrastructure (SSRF).

---

## 2. Inbound webhooks — signature verification

### 2.1 What gets signed

The signing input must include everything that matters for replay-resistance and integrity. The Standard Webhooks specification signs:

```
msg_id . timestamp . payload
```

Concatenated by full-stops. Where:

- `msg_id` — a unique identifier for this delivery (also serves as the idempotency key — §4).
- `timestamp` — the time the sender created the event, as Unix seconds.
- `payload` — the request body as it was serialised.

Signing the timestamp prevents replay (§3). Signing the message ID prevents two events from sharing a signature. Signing the body prevents tampering.

### 2.2 Algorithm

HMAC-SHA256 is the dominant choice (Standard Webhooks, Stripe, GitHub, Slack, Twilio, Shopify). The shared secret is base64-encoded, prefixed `whsec_` in Standard Webhooks.

For higher-assurance integrations (B2B financial, healthcare), asymmetric signatures via Ed25519 (Standard Webhooks `v1a` prefix) or JWS (RFC 7515) avoid sharing the signing key between sender and receiver — the receiver verifies with a public key fetched from the sender's published JWKS. This eliminates the failure mode where the receiver's secret store leaks and the attacker can forge events to themselves and to other receivers using the same secret.

### 2.3 Signature transport

Standard Webhooks uses three headers:

- `webhook-id` — the unique identifier.
- `webhook-timestamp` — Unix seconds.
- `webhook-signature` — formatted as `v1,<base64-signature>` (HMAC) or `v1a,<base64-signature>` (Ed25519).

Multiple signatures appear space-delimited: `v1,sig1 v1,sig2 v1a,sig3` — for key rotation (§5) and multi-version signing.

Vendor-specific equivalents:

- **Stripe**: `Stripe-Signature: t=<timestamp>,v1=<sig>`.
- **GitHub**: `X-Hub-Signature-256: sha256=<sig>`.
- **Slack**: `X-Slack-Signature: v0=<sig>` with `X-Slack-Request-Timestamp`.

### 2.4 Verification steps (Standard Webhooks)

```
1. Read webhook-id, webhook-timestamp, webhook-signature.
2. Reject if any header is missing.
3. Reject if abs(now - timestamp) > tolerance (typical: 5 minutes).
4. Compute signed_content = msg_id + "." + timestamp + "." + raw_body
5. Compute expected = base64(HMAC-SHA256(secret, signed_content))
6. For each "v1,<sig>" in webhook-signature (space-delimited):
     if constant_time_equal(sig, expected): return VALID
7. Return INVALID.
```

**Constant-time comparison** is essential — `==` on strings short-circuits and leaks the prefix match length via timing.

**Raw body** must be used, not a re-serialised version. Frameworks that JSON-parse and re-serialise change whitespace and key order; the signature verifies against the raw bytes received.

### 2.5 Failure modes worth eliciting

- **Signature ignored.** The handler reads the body, ignores `webhook-signature`, and processes the event. This is the single most common failure — production handlers that forgot to add signature verification, or that disabled it during local development and never re-enabled.
- **Wrong algorithm.** Verifier uses SHA-1 where sender uses SHA-256.
- **String comparison instead of constant-time comparison.** Timing-leak the signature.
- **Re-serialised body.** Parser canonicalises JSON, signature fails on valid events; engineer disables verification rather than fix.
- **Secret in source control.** Secret was hard-coded; secret leaks; attacker can forge events indefinitely until rotated.
- **Same secret across environments.** Staging secret leaks; production accepts events signed with it.
- **No replay protection.** Signature valid forever; captured event is replayable.
- **Trust by source IP only.** The webhook arrives from a load-balancer IP; the IP is shared by other tenants; another tenant can forge events to your endpoint.

---

## 3. Inbound webhooks — replay protection

A captured webhook has a valid signature. Without replay protection it remains valid forever.

### 3.1 Timestamp tolerance

Reject webhooks whose timestamp is too far from `now`. The Standard Webhooks specification doesn't fix the window; Stripe recommends 5 minutes. Tolerance of 5 minutes is the common practical choice — short enough to limit replay window, long enough to survive clock skew and queue delays.

The tolerance is two-sided: future-dated timestamps (clock skew on the sender's side) and past-dated (replays). Reject both.

### 3.2 Nonce / idempotency-key based replay protection

A timestamp window alone doesn't prevent replay *within* the window. Pair the timestamp check with idempotency (§4): the same `msg_id` processed once is rejected on the second arrival. The idempotency store must persist for at least the tolerance window plus retry horizon (typical: 24 hours).

### 3.3 The "captured during MITM" threat

Webhooks over plain HTTP can be captured wholesale. Webhooks MUST be HTTPS; the URL allow-list should reject `http://` schemes. TLS verification on the sender side prevents capture; signature verification on the receiver side prevents forgery.

---

## 4. Inbound webhooks — idempotency

At-least-once delivery is the standard guarantee. A webhook will arrive multiple times under various scenarios:

- The sender's connection failed mid-response; the sender retries.
- The receiver responded with `5xx`; the sender retries.
- The receiver responded with `2xx` but a network hiccup hid it; the sender retries.
- The receiver's queue was processed twice (worker crash, deployment redo).

Idempotent processing means: handling the same event twice produces the same final state as handling it once. The Standard Webhooks recommendation:

> Use the `webhook-id` header as an idempotency key to prevent accidentally processing the same webhook more than once (e.g. save the IDs in redis for 5 minutes).

A 5-minute window in Redis catches near-duplicates. For business operations where double-processing is materially harmful (sending a duplicate e-mail, charging a card twice, fulfilling an order twice), the window must extend to the maximum retry horizon (24 hours, 72 hours — vendor-dependent) and the store must be durable.

### 4.1 Idempotency at different layers

- **At the handler.** Check the ID in the store before processing; reject as 2xx-with-noop if present.
- **At the queue.** Deduplicate at queue ingress (SQS FIFO with `MessageDeduplicationId`; Kafka with idempotent producer + consumer offset commits).
- **At the database.** `INSERT ... ON CONFLICT DO NOTHING` against a unique constraint on the event ID; the database refuses duplicates.

The database-layer defence is the strongest because it survives logic bugs in handlers and queue config.

### 4.2 Idempotency keys that aren't the webhook ID

Some senders include their own idempotency key (`Idempotency-Key` header, or an `id` field in the body). Use whichever is documented as stable per-event. The webhook ID is the canonical Standard Webhooks choice; vendor-specific headers may be required for other senders.

---

## 5. Inbound webhooks — secret rotation and multi-version signing

Secrets leak. Rotation must be possible without an integration outage.

### 5.1 Multi-version signing (Standard Webhooks)

The sender signs with both the current secret and the prior secret during a rotation window. Both signatures appear in the `webhook-signature` header, space-delimited:

```
webhook-signature: v1,<sig-with-new-secret> v1,<sig-with-old-secret>
```

The receiver tries each signature; any one matching accepts. After the rotation window, the sender drops the old secret. Zero downtime; bounded exposure if a secret is leaked (the leaked secret expires when the window closes).

### 5.2 Rotation procedure

1. Receiver registers a new secret; sender accepts and starts signing with both.
2. Receiver verifies that webhooks now arrive signed with both.
3. Receiver removes the old secret from its store.
4. Sender stops signing with the old secret.

Each step is reversible if something breaks. Each step bounds the leaked-secret window.

### 5.3 Secret distribution

- **Auto-generated by sender.** Receiver retrieves on dashboard / API call; sender never knows the receiver-side handling.
- **Auto-generated by receiver.** Receiver provides on registration; sender stores. Slightly weaker — the sender stores receiver-chosen secrets.
- **Per-receiver secrets.** Each receiver has a unique secret. Compromise of one doesn't expose others. *Strongly preferred* over per-sender shared secrets.

---

## 6. Inbound webhooks — queue-poisoning and processing-stage threats

A webhook handler that writes the event to a queue creates a new threat surface: the queue payload comes from an external source. Downstream consumers must treat queue items as untrusted input.

### 6.1 Threats

- **Queue payload schema validation.** The queue consumer trusts the schema; the webhook handler wrote unvalidated data. The consumer crashes (DoS) or misprocesses (corruption).
- **Authority laundering.** The webhook handler ran with elevated permissions to deliver to the queue. The consumer runs with broader downstream permissions. The webhook's input now affects systems the webhook receiver isn't authorised against.
- **Poison-pill messages.** Malformed events that crash the consumer prevent any subsequent events from processing. Dead-letter queue (DLQ) policy needed.
- **Replay via the queue.** The webhook handler validated signature and idempotency; the queue consumer re-runs the message after a worker crash. Idempotency must persist past the queue boundary.

### 6.2 Defences

- **Schema-validate on dequeue** as well as on ingress.
- **Authorise per consumer** — the queue consumer authorises its actions in its own context, not based on the fact that the webhook handler vouched.
- **Dead-letter queue with alerting** — poison pills go to DLQ; human inspection.
- **Idempotency at the database** (§4.1) survives queue redelivery.
- **Per-event isolation** — one slow or failing event doesn't block others; per-event timeouts.

---

## 7. Outbound webhooks — SSRF in delivery

Your service emits webhooks to URLs that customers / partners register. If the URL is not validated, your service becomes an SSRF vector.

### 7.1 The recurring failure

```
POST /api/v1/webhooks/register { "callback_url": "http://169.254.169.254/..." }
```

Now your service POSTs sensitive events to the AWS Instance Metadata Service. Or to internal admin consoles. Or to other customers' private networks. The Capital One 2019 pattern, applied to webhooks.

Variants:

- The URL is registered; you POST events to it (the canonical SSRF).
- The URL has a redirect that bounces to an internal address (§4.2 of `rest-api-design-threats.md`).
- The URL is dynamically constructed (`{customer.webhook_base}/{event_type}`) and a customer-controlled prefix points internal.
- The URL accepts a `POST` you didn't intend (a legitimate-looking partner URL that's actually the attacker's, harvested events).

### 7.2 Defences

- **Allow-list of permitted hosts** at registration. Strict: customer must verify ownership of the host before it accepts webhooks. Less strict: customer URL must resolve to a non-RFC-1918 IP and a non-cloud-metadata host.
- **Block private and link-local IP ranges** at the egress proxy (RFC 1918, 169.254/16, IPv6 equivalents).
- **Resolve DNS once and use the IP** for the actual fetch (defeats DNS rebinding — same as REST SSRF defence in `rest-api-design-threats.md` §4.3).
- **Strict scheme allow-list.** `https://` only. Reject `http://`, `file://`, `gopher://`, `ldap://`.
- **No redirect following.** A redirect on a webhook delivery is unusual; reject. If following is required, re-validate every hop.
- **Outbound proxy separation.** The webhook-delivery worker runs in a network namespace with no reach into your internal services. Even if URL validation fails, the egress path doesn't reach the internal targets.
- **Ownership verification on URL registration.** The receiver registers `https://partner.example.com/webhooks`; your service POSTs a verification challenge that must be echoed back. The receiver demonstrates ownership before the URL is accepted.

### 7.3 Egress allow-list at the network layer

Even with application-level URL validation, the egress allow-list at the network layer is the backstop. Configure the egress firewall / NAT / proxy with a deny-list of internal CIDR blocks and the cloud metadata service IPs. The webhook-delivery component fails closed if it tries to reach the wrong destination.

---

## 8. Outbound webhooks — retries, exponential backoff, dead-letter

Receivers fail. The retry strategy is part of the threat model.

### 8.1 The retry threat surface

- **Retry storm against the receiver.** The receiver had a 5-minute outage; your service queued 5000 retries; the receiver comes back up to a 5000-deep backlog. Exponential backoff with jitter prevents the storm.
- **Retry storm against you.** A retry loop with no backoff consumes your worker pool. Cap retry attempts; eventually move to DLQ.
- **Indefinite retry on a permanent error.** A `400 Bad Request` is permanent; retrying doesn't help. Distinguish retriable (`5xx`, network errors) from non-retriable (`4xx` excluding `429`).
- **Sensitive payload retained too long.** Retries hold the payload in the retry queue. If the payload contains sensitive data (PII, financial events), the retry queue is a data-retention concern. Cap retry horizon (24 / 72 hours typical) and document the retention.

### 8.2 Defences

- **Exponential backoff with jitter.** Standard pattern: retry at 1s, 2s, 4s, 8s, ..., up to a max with random jitter.
- **Retry cap.** Maximum attempts (10-15 typical) and maximum age (24-72 hours).
- **Dead-letter queue.** After cap, the event moves to a DLQ for human inspection. Don't silently drop.
- **Per-receiver circuit breaker.** A receiver that's been failing for an hour gets paused; per-receiver, not global. New events for that receiver enqueue without firing; circuit reopens periodically.
- **Audit log of every delivery attempt** for repudiation defence: the receiver claims they didn't get the event; the log shows the receiver returned `5xx` for every attempt.
- **Retry headers for receivers** (`Webhook-Retry-Number`, `Webhook-Retry-Attempt-Of-Max`) — let the receiver behave appropriately on retries (e.g. de-duplicate on idempotency key).

---

## 9. Outbound webhooks — secret distribution to receivers

The signing secret you share with the receiver is a credential. Treat it as one.

- **Per-receiver secrets.** Each receiver has a unique secret. Compromise of one receiver doesn't expose others. Strongly preferred over a global signing secret.
- **Rotation supported.** Multi-version signing (§5) for outbound: your service signs with both current and prior secrets during a rotation window.
- **Distribute over an authenticated channel.** The dashboard the receiver logs into; not e-mail; not an API call returning the secret on every read.
- **Display once, never again.** The dashboard shows the secret once at generation; subsequent access shows a fingerprint, not the secret. Forces the receiver to store it.
- **Audit log of secret access.** Every retrieval logged with the principal and time.

---

## 10. The Standard Webhooks specification — verbatim conventions

The Standard Webhooks specification at `standardwebhooks.com` / `github.com/standard-webhooks/standard-webhooks` is the canonical modern pattern. Key conventions, preserved verbatim where stated:

| Element | Standard Webhooks convention |
|---|---|
| **Algorithm (symmetric)** | HMAC-SHA256 |
| **Algorithm (asymmetric)** | Ed25519 |
| **Signed content** | `msg_id . timestamp . payload` (full-stop delimited) |
| **`webhook-id` header** | Unique per delivery; also serves as idempotency key |
| **`webhook-timestamp` header** | Unix seconds |
| **`webhook-signature` header** | `v1,<base64-sig>` for HMAC; `v1a,<base64-sig>` for Ed25519; multiple signatures space-delimited |
| **Replay tolerance** | Per spec: "verify the `webhook-timestamp` header has a timestamp that is within some allowable tolerance of the current timestamp to prevent replay attacks." No fixed window. |
| **Secret format (symmetric)** | Base64-encoded; prefixed `whsec_` for identification |
| **Verification** | Constant-time signature comparison; try each space-delimited signature until one validates |
| **Idempotency** | "Use the `webhook-id` header as an idempotency key" — save IDs (e.g. Redis 5 minutes) |
| **Rotation** | Multi-version signing during rotation window; secret rotation without downtime |

Compatible implementations span OpenAI, Anthropic, Google Gemini, Brex, Supabase, ngrok, Twilio, Lob, Mux, Kong, Svix, Zapier.

---

## 11. STRIDE on a webhook integration

Per-direction STRIDE for an inbound + outbound webhook integration:

### 11.1 Inbound

| STRIDE | Threat |
|---|---|
| **S**poofing | Forged event from someone other than the partner (no signature; weak signature; leaked secret) |
| **T**ampering | Body modified in transit (no signature; signature over re-serialised body) |
| **R**epudiation | Partner denies sending an event (no audit log; missing principal in log) |
| **I**nformation Disclosure | Payload logged including PII; secret in logs |
| **D**enial of Service | Flood of events; queue exhaustion; processor blocked on a poison pill |
| **E**levation of Privilege | Webhook handler runs with high privilege; payload binds to ORM fields that elevate role (mass assignment); downstream consumer trusts payload as authoritative |

### 11.2 Outbound

| STRIDE | Threat |
|---|---|
| **S**poofing | Receiver URL is attacker-controlled; receiver registration not ownership-verified |
| **T**ampering | Payload modified in retry queue; signing secret compromised |
| **R**epudiation | Receiver claims event not received; no delivery audit log |
| **I**nformation Disclosure | SSRF to IMDS; PII delivered to wrong URL; payload in CDN cache; secret exposed in dashboard fetch |
| **D**enial of Service | Retry storm against receiver (or against your own workers); circuit-breaker missing |
| **E**levation of Privilege | SSRF reaches internal admin console; webhook-delivery component runs with reach into VPC |

---

## 12. Cross-references

*Cross-references:*
- For the API extension orientation, see `api-security-overview.md`.
- For OWASP API7:2023 (SSRF) — the upstream of the outbound-webhook SSRF threat — see `owasp-api-top10.md` §4.
- For SSRF defences in REST parameters generally, see `rest-api-design-threats.md` §4.
- For multi-tenant webhook patterns and partner-compromise blast radius, see `multi-tenant-and-partner-api-threats.md` §4.
- For consolidated mitigations (rate limit, gateway, schema validation), see `api-mitigations.md`.
- For STRIDE foundations and per-element walk, see `stride.md`.
- For HMAC / Ed25519 cryptographic primitives, see `domain-cryptosystems.md`.
- For incidents where webhook patterns featured, see `api-case-studies.md` (e.g. the Twitter API and Coinbase patterns where webhook-style notification flows interacted with account recovery).
- For requirements pattern for integrity-on-the-channel, see `requirements-cookbook.md` §8.2.
- For Shostack §7.3 API checklist applied to webhook design, see `processing-and-validation.md` §7.3.
