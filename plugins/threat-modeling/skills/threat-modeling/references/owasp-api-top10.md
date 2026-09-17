# OWASP API Security Top 10 — 2023

> Source: OWASP API Security Project — *OWASP Top 10 API Security Risks 2023* (`owasp.org/API-Security/editions/2023/en/0x11-t10/`), retrieved 2026-05-20. Historical context: OWASP API Security Top 10 2019 (`owasp.org/API-Security/editions/2019/en/0x11-t10/`). The OWASP API Security Project is OWASP's API-specific list, separate from the OWASP Top Ten Web Application Security Risks (current edition OWASP Top Ten 2025; see `attack-libraries.md`).
<!-- Audited 2026-05-20: OWASP API Security Top 10 2023 confirmed as current; no 2024/2025 release. OWASP Top Ten (web) updated to 2025 edition per attack-libraries.md. -->
<!-- Audited 2026-09-16: OWASP API Security Top 10 2023 re-confirmed as the current edition — no 2026 edition exists (vendor blogs titled "2026" restate the 2023 list) per owasp.org/API-Security/, retrieved 2026-09-16. Verbatim list in §1 unchanged. OWASP Top Ten 2025 (web) remains current. -->

The OWASP API Security Top 10 is the canonical short-form attack library for design-time API threat modelling. Use it as an OWASP-style adjunct to STRIDE (per `attack-libraries.md` §"Library vs STRIDE vs attack tree"): walk a system against each of the ten categories; if any category yields no threats, document why.

The 2023 edition reorganises the 2019 edition. The changes worth knowing:

- API1 (BOLA) retained its top spot — the dominant API failure mode (`api-security-overview.md` §2).
- API3:2023 *Broken Object Property Level Authorization* fuses 2019's API3 (Excessive Data Exposure) and API6 (Mass Assignment) — same root cause, property-level authorisation failure.
- API4:2023 *Unrestricted Resource Consumption* expands 2019's API4 (Lack of Resources and Rate Limiting) to cover all consumable resources, not just rate.
- API6:2023 *Unrestricted Access to Sensitive Business Flows* is new — sits alongside API4 to address abuse of expensive *legitimate* flows (ticket buying, account creation, voucher redemption) where each request is permitted but the volume is destructive.
- API10:2023 *Unsafe Consumption of APIs* is new — your API treating *upstream* APIs as trusted, the inverse of the rest of the list.

## Table of contents

1. The list — verbatim with descriptions
2. STRIDE × API Top 10 mapping
3. AINCAA × API Top 10 mapping
4. Per-entry threats and example mitigation pointers
5. How to use this list in a threat-modelling workshop
6. Cross-references and live sources

---

## 1. The list — verbatim

The official IDs, short names, and one-line descriptions, exactly as published by OWASP at `owasp.org/API-Security/editions/2023/en/0x11-t10/`. Preserve verbatim when reproducing.

| ID | Short name | Official description |
|---|---|---|
| **API1:2023** | Broken Object Level Authorization | APIs tend to expose endpoints that handle object identifiers, creating a wide attack surface of Object Level Access Control issues. |
| **API2:2023** | Broken Authentication | Authentication mechanisms are often implemented incorrectly, allowing attackers to compromise authentication tokens or to exploit implementation flaws to assume other user's identities temporarily or permanently. |
| **API3:2023** | Broken Object Property Level Authorization | This category combines API3:2019 Excessive Data Exposure and API6:2019 - Mass Assignment, focusing on the root cause: the lack of or improper authorization validation at the object property level. |
| **API4:2023** | Unrestricted Resource Consumption | Satisfying API requests requires resources such as network bandwidth, CPU, memory, and storage. Other resources such as emails/SMS/phone calls or biometrics validation are made available by service providers via API integrations. |
| **API5:2023** | Broken Function Level Authorization | Complex access control policies with different hierarchies, groups, and roles, and an unclear separation between administrative and regular functions, tend to lead to authorization flaws. |
| **API6:2023** | Unrestricted Access to Sensitive Business Flows | APIs vulnerable to this risk expose a business flow - such as buying a ticket, or posting a comment - without compensating for how the functionality could harm the business if used excessively. |
| **API7:2023** | Server Side Request Forgery | Server-Side Request Forgery (SSRF) flaws can occur when an API is fetching a remote resource without validating the user-supplied URI. |
| **API8:2023** | Security Misconfiguration | APIs and the systems supporting them typically contain complex configurations, meant to make the APIs more customizable. Software and DevOps engineers can miss these configurations, or don't follow security best practices. |
| **API9:2023** | Improper Inventory Management | APIs tend to expose more endpoints than traditional web applications, making proper and updated documentation highly important. |
| **API10:2023** | Unsafe Consumption of APIs | Developers tend to trust data received from third-party APIs more than user input, and so tend to adopt weaker security standards. |

Source: `owasp.org/API-Security/editions/2023/en/0x11-t10/`, retrieved 2026-05-20.

The 2019 edition (for historical reference, *not* the current canonical list):

| ID (2019) | Short name (2019) |
|---|---|
| API1:2019 | Broken Object Level Authorization |
| API2:2019 | Broken User Authentication |
| API3:2019 | Excessive Data Exposure |
| API4:2019 | Lack of Resources & Rate Limiting |
| API5:2019 | Broken Function Level Authorization |
| API6:2019 | Mass Assignment |
| API7:2019 | Security Misconfiguration |
| API8:2019 | Injection |
| API9:2019 | Improper Assets Management |
| API10:2019 | Insufficient Logging & Monitoring |

Source: `owasp.org/API-Security/editions/2019/en/0x11-t10/`. Note that API8:2019 *Injection* dropped out as a standalone entry (still covered by the OWASP Top Ten 2025 A05 *Injection* — current as of retrieval; previously OWASP Top Ten 2021 A03 *Injection* — and by API3 / API7 where the injection is API-specific). API10:2019 *Insufficient Logging & Monitoring* dropped out as standalone (logging is now treated as a defensive control under API8:2023 Security Misconfiguration). Insufficient logging remains a real failure — see `api-mitigations.md` §6.
<!-- Audited 2026-05-20: OWASP Top Ten reference updated from 2021 (A03 Injection) to 2025 (A05 Injection) per owasp.org/www-project-top-ten/, retrieved 2026-05-20. -->

---

## 2. STRIDE × API Top 10 mapping

Each API Top 10 entry maps to one primary STRIDE letter (the dominant property violated) and often to others. Use the table for cross-walking when STRIDE is the elicitation lens but the team wants the OWASP framing as a sanity check.

| API Top 10 entry | Primary STRIDE | Also touches |
|---|---|---|
| API1:2023 Broken Object Level Authorization | **E**levation of Privilege | I (data of other users), T (where authz failure permits writes) |
| API2:2023 Broken Authentication | **S**poofing | E (assumption of identity → privilege of that identity) |
| API3:2023 Broken Object Property Level Authorization | **I**nformation Disclosure (read) / **T**ampering (write) | E (the root cause is missing authorisation) |
| API4:2023 Unrestricted Resource Consumption | **D**enial of Service | I (timing / state leakage during overload) |
| API5:2023 Broken Function Level Authorization | **E**levation of Privilege | T (admin functions modify state), I (admin reads sensitive data) |
| API6:2023 Unrestricted Access to Sensitive Business Flows | **D**enial of Service / business-layer | Repudiation (lost trail of who did what when), I (scraping) |
| API7:2023 Server Side Request Forgery | **E**levation of Privilege (the API acts as an authorised proxy into the internal network) | I (internal services, IMDS), T (writes via the SSRF target) |
| API8:2023 Security Misconfiguration | All letters depending on the misconfiguration | — |
| API9:2023 Improper Inventory Management | **I**nformation Disclosure / **E**levation of Privilege (an unmaintained old version has the vulnerability the new one patched) | All letters via the forgotten endpoint |
| API10:2023 Unsafe Consumption of APIs | **T**ampering / **E**levation of Privilege / **I**nformation Disclosure (depending on what the upstream API returns) | S (an upstream you trusted to be authentic was spoofed) |

The cross-walk also confirms the §2 *api-security-overview.md* heuristic: **authorisation** dominates (API1, API3, API5, API7 — four of ten; in 2019 it was three of ten). Authentication is one entry (API2). The remaining entries are either resource (API4, API6), operational (API8, API9), or supply-chain on the consuming side (API10).

---

## 3. AINCAA × API Top 10 mapping

For Shostack-style requirements-driven analysis (`requirements-cookbook.md` §8), the same list mapped to the property violated:

| AINCAA letter | Property | API Top 10 entries that violate it |
|---|---|---|
| **A**uthentication | Authentication | API2 (the only entry whose primary lens is authentication); also API8 (auth misconfiguration), API10 (trusting an upstream's authentication of itself) |
| **I**ntegrity | Integrity | API1 (write side), API3 (mass assignment), API5 (admin writes), API7 (writes via SSRF target), API10 (corrupted upstream data) |
| **N**on-repudiation | Non-repudiation | API8 (logging misconfiguration), API9 (forgotten endpoint with no log), API6 (insufficient business-flow audit) |
| **C**onfidentiality | Confidentiality | API1 (read), API3 (excessive exposure), API4 (overload-induced state leakage), API5 (admin reads), API9 (old endpoint leaks), API7 (read via SSRF target) |
| **A**vailability | Availability | API4 (resource consumption), API6 (business-flow abuse), API8 (DoS-amplifying misconfig) |
| **A**uthorisation | Authorisation | API1, API3, API5, API7 — and API10 where the upstream is trusted to perform authorisation |

The mapping confirms that authorisation is the single most-violated property in the API top 10. Auth is one entry. Authz is four (five if you count API10's transitive trust).

---

## 4. Per-entry threats and example mitigation pointers

For each entry below: the canonical description (above), the specific threat patterns to elicit during modelling, one or two concrete incidents, and pointers to the mitigation file.

### API1:2023 — Broken Object Level Authorization

**Patterns to elicit:**

- Numeric or sequential IDs in URLs (`GET /api/v1/orders/12345`) with no per-object ownership check.
- UUIDs in URLs with no per-object ownership check (UUIDs are not authorisation — they are identifiers).
- IDs in the request body where the body claims a different owner than the bearer-token principal (Insecure Direct Object Reference, IDOR, applied to the API).
- IDs in webhook payloads / queue messages used as authority (the IDs were passed by an untrusted client at some prior step).
- Nested resource paths (`GET /api/v1/orgs/{orgId}/users/{userId}`) where the `userId` is checked but the `orgId` is not, allowing horizontal movement across tenants.
- Multi-action endpoints (`POST /api/v1/objects/bulk-action`) where the per-object check is bypassed by the bulk wrapper.

**Incidents:** T-Mobile 2023, USPS 2018, Peloton 2021, Optus 2022 — all in `api-case-studies.md`.

**Mitigations:** `api-mitigations.md` §2 (authorisation patterns); `rest-api-design-threats.md` §3 (BOLA-specific design); deny-by-default authorisation at the resource layer; tenant-scoped data access (every query has a `WHERE tenant_id = $caller_tenant_id`).

### API2:2023 — Broken Authentication

**Patterns to elicit:**

- JWT validation that doesn't check `alg` (allows `alg: none`).
- JWT validation that doesn't validate the signing key (key-confusion: HMAC-using-public-RSA-key attack).
- Refresh tokens that never expire and aren't rotated.
- API keys without scoping, transmitted in URLs (logged in nginx access logs), or shared between staging and production.
- Account-recovery flows that the API exposes without the same controls as the UI (Coinbase 2021 — see `api-case-studies.md`).
- Authentication on the gateway but not on the service, with the gateway bypassable from inside the VPC.

**Incidents:** Coinbase 2021 (recovery / 2FA bypass), Facebook View As 2018 (access-token forgery), various API-key-leak incidents.

**Mitigations:** `oauth2-and-oidc-threats.md` (the whole file); `api-mitigations.md` §1; `domain-accounts-identity.md` for foundational identity controls.

### API3:2023 — Broken Object Property Level Authorization

**Patterns to elicit:**

- Returning the full ORM object in the response when the client needs three fields ("excessive data exposure"). The client filters in the UI but the API has already shipped the rest.
- Accepting the full ORM object on input (mass assignment / over-posting). `POST /api/v1/users` body includes `{ "name": "alice", "is_admin": true }` and the server binds `is_admin` because it's a model field.
- GraphQL fields that are not authorisation-checked at the field-resolver level — see `graphql-threats.md` §5.
- "Hidden" fields the UI doesn't render but the API returns (`internal_notes`, `audit_trail`, `created_by_admin_user`).

**Incidents:** Twitter 2022 (email/phone discovery via field-level exposure on a misconfigured endpoint), Optus 2022 (unauthenticated endpoint returned far more PII than necessary).

**Mitigations:** `rest-api-design-threats.md` §2 (mass assignment, excessive exposure); explicit allow-lists for serialised fields (DTOs / response schemas); explicit allow-lists for deserialised fields (per-endpoint input schemas); never let the ORM-model class be the API surface.

### API4:2023 — Unrestricted Resource Consumption

**Patterns to elicit:**

- No rate limit per IP, per credential, per tenant. A single misbehaving client takes down the API.
- No quota on expensive operations (file upload size, report generation, image transform, AI inference, embeddings).
- Unbounded pagination (`?limit=1000000` honoured).
- Unbounded GraphQL queries — see `graphql-threats.md` §2.
- Calls to expensive *third-party* services per request (SMS, e-mail, AI provider, OCR, anti-virus scan) without quota — Denial of Wallet.
- Synchronous endpoints that should be asynchronous (the API blocks on a 30-second downstream call; flooding it causes connection exhaustion).

**Mitigations:** `api-mitigations.md` §4 (rate limiting); per-tenant quota at the gateway; circuit breakers on third-party calls; bounded pagination; async patterns for expensive operations.

### API5:2023 — Broken Function Level Authorization

**Patterns to elicit:**

- Admin endpoints (`/admin/*`, `/internal/*`) protected only by absence from the UI.
- Verb-based authorisation (allow `GET`, deny `POST`) bypassed by HTTP method override headers (`X-HTTP-Method-Override: DELETE`).
- Role checks at controller decoration that are inconsistent across endpoints in the same controller.
- "We only call this from the back-office" — the back-office app talks to the same API the public uses; the endpoint is reachable from anywhere.
- Internal microservice calls that assume the caller is internal because of network position (broken when the gateway forwards external traffic).

**Mitigations:** `api-mitigations.md` §2; explicit role / scope check at every endpoint (default deny); function-level test coverage with role variation; separate admin API surface (different gateway, different rate limit, different audit) where the function set is small enough.

### API6:2023 — Unrestricted Access to Sensitive Business Flows

**Patterns to elicit:**

- Account creation without anti-automation (creating 100 accounts/min via the API for ad fraud or referral abuse).
- Ticket buying / inventory reservation without per-credential limits (scalping).
- Voucher / coupon redemption without per-user limits.
- Loyalty-points conversion without business-flow checks.
- "Forgot password" abuse to harvest valid e-mail addresses (account enumeration via timing).
- Adding items to wishlist as a covert read-confirmation (inventory enumeration).

This category is distinct from API4: each individual request is *legitimate*. The business flow is being abused by aggregation. Per-credential rate limit alone is insufficient — the attacker can register multiple credentials. Defences typically include device fingerprinting, anomaly detection, captcha at high-risk steps, account-velocity checks.

**Mitigations:** `api-mitigations.md` §5; `multi-tenant-and-partner-api-threats.md` §6 (per-partner anomaly detection).

### API7:2023 — Server Side Request Forgery

**Patterns to elicit:**

- Endpoint accepts a URL parameter and fetches it (`POST /api/v1/webhooks { "callback_url": "..." }`, `POST /api/v1/images/from-url { "url": "..." }`).
- Endpoint accepts a hostname that ends up DNS-resolved server-side without IP allow-listing.
- Endpoint follows redirects without re-validating the redirected URL.
- File-upload endpoints that fetch `file://` schemes.
- XML or PDF processors that resolve external entities (XXE — adjacent to SSRF).
- Webhook *delivery* — the outbound side, see `webhook-security.md` §3.

The canonical impact is reading internal-only services (Instance Metadata Service in cloud → STS credentials, the Capital One 2019 pattern; internal admin consoles bound to localhost; `redis://` and `gopher://` to internal services). Cloud-specific defence: enforce IMDSv2 with hop-limit 1 (see `cloud-iam-and-identity.md` §4) and block 169.254.169.254 at the egress layer.

**Mitigations:** `api-mitigations.md` §7; allow-list of permitted URL hosts (not deny-list); resolve DNS once and use the resolved IP for both validation and the actual call (defeats DNS rebinding); block private-address ranges at the egress proxy; use a separate network namespace for outbound-fetching code.

### API8:2023 — Security Misconfiguration

**Patterns to elicit:**

- Verbose error messages with stack traces, DB column names, internal hostnames.
- Debug endpoints reachable in production (`/actuator/*` in Spring; `/__debug/*`; GraphiQL UI; Swagger UI exposing internal schemas).
- CORS misconfiguration (`Access-Control-Allow-Origin: *` with `Allow-Credentials: true`).
- Missing security headers (`Strict-Transport-Security`, `Content-Security-Policy` where the API serves any HTML, `X-Content-Type-Options: nosniff`).
- TLS misconfiguration (weak ciphers, missing HSTS, mixed-content downgrade).
- API gateway that strips authentication headers on the way to the back-end and the back-end trusts the gateway-set header (`X-Authenticated-User: alice` injected by external attacker if the gateway doesn't filter).
- Default credentials on admin endpoints.

**Mitigations:** `api-mitigations.md` §10 (gateway and edge hardening); benchmarks (CIS, NIST SP 800-204A); contract tests for headers; production-vs-dev configuration parity.

### API9:2023 — Improper Inventory Management

**Patterns to elicit:**

- `/api/v1/*` deprecated but still live alongside `/api/v2/*`; v1 has the bug v2 patched.
- Staging environment exposed to the Internet with the same data as production.
- Beta endpoints (`/api/beta/*`) without the same security controls as GA endpoints.
- Forgotten subdomains running old versions (`api-old.example.com`).
- Documentation that lists fewer endpoints than the code exposes (the documented set is hardened, the undocumented set isn't).
- Partner-only endpoints reachable without partner credentials.

**Mitigations:** `api-mitigations.md` §11 (inventory and discovery); automated API discovery (scanning, traffic-mirroring tools); deprecation timeline with hard sunset; subdomain inventory in DNS / CI; OpenAPI / GraphQL schema as the single source of truth.

### API10:2023 — Unsafe Consumption of APIs

**Patterns to elicit:**

- Trusting a third-party API's response without validating the schema (the third-party API changes; your code crashes — or worse, processes attacker-controlled data unsafely).
- Trusting upstream HTTP redirects (the third-party redirects you to `http://attacker.example.com`).
- No TLS certificate verification on outbound calls (debugging shortcut left in production).
- Trusting an upstream's data sanitisation (e.g. processing HTML from an upstream and rendering it without re-escaping).
- Treating an upstream API's authentication of itself as authentication of the user it returned data about (transitive trust).
- Sharing too much state across upstream APIs (the same access token presented to all of them, so compromise of one leaks the token to all).

**Mitigations:** `api-mitigations.md` §9 (consuming upstream APIs); schema-validate every upstream response; certificate pinning where the upstream is critical; circuit breakers; least-privilege scoping per upstream; treat upstream data as untrusted input.

---

## 5. How to use this list in a threat-modelling workshop

Two patterns work well, parallel to CAPEC use (`attack-libraries.md` §"How to use CAPEC"):

### 5.1 Category walk

Walk the system against each of the ten entries. For each, ask: "where could this happen here?" Aim for at least one identified threat per category 1-5 (the authentication / authorisation cluster — the dominant failure modes). Categories 6-10 may yield zero on a small system; document why.

Time: 60-90 minutes for a small API; longer for complex systems.

### 5.2 Endpoint sweep

For each endpoint in the OpenAPI / GraphQL schema, run the ten entries as a checklist:

1. API1 — what objects does this endpoint reference and what's the per-object check?
2. API2 — what authentication does this endpoint require?
3. API3 — what fields does this endpoint return / accept; what's the per-field check?
4. API4 — what's the rate limit / quota; what resources does this endpoint consume?
5. API5 — what role / scope does this endpoint require?
6. API6 — what business flow does this endpoint participate in; can the flow be abused by volume?
7. API7 — does this endpoint fetch a URL or hostname?
8. API8 — what configuration is unique to this endpoint (gateway routing, custom CORS, custom headers)?
9. API9 — is this endpoint in the published schema; is it the only version; what's its deprecation status?
10. API10 — what upstream APIs does this endpoint call and what does it trust about them?

Time: 5-10 minutes per endpoint. Scales linearly. Combine with `requirements-cookbook.md` §8 (AINCAA-by-letter requirements).

### 5.3 When to reach for OWASP API Top 10 versus other lists

| Situation | Reach for |
|---|---|
| General API design review | OWASP API Top 10 2023 + STRIDE |
| Web app that ships an SPA + JSON API | OWASP Top Ten + OWASP API Top 10 (both apply; they overlap) |
| OAuth-heavy architecture | `oauth2-and-oidc-threats.md` first; OWASP API Top 10 as a sanity check |
| GraphQL endpoint | `graphql-threats.md` first; OWASP API Top 10 as a sanity check (API4, API6 are particularly relevant to GraphQL) |
| Webhook design | `webhook-security.md` first; OWASP API Top 10 only loosely applies |
| Multi-tenant B2B platform | `multi-tenant-and-partner-api-threats.md` + OWASP API Top 10 (API1, API4, API6 expand into per-tenant variants) |

---

## 6. Cross-references and live sources

- **Live OWASP source.** `owasp.org/API-Security/` is the canonical home; the 2023 edition lives at `editions/2023/`. Track the page for the next refresh.
- **2019 edition** — `editions/2019/`. Use for historical context and for explaining the API3 / API6 merge into API3:2023 BOPLA.
- **OWASP REST Security Cheat Sheet** — `cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html`. Cross-walks several of the API Top 10 to specific REST recommendations.
- **OWASP API Security Project repo** — `github.com/OWASP/API-Security` for source-of-truth content.

*Cross-references:*
- For the orientation and routing into the API-extension files, see `api-security-overview.md`.
- For OAuth / OIDC / JWT depth on API2, see `oauth2-and-oidc-threats.md`.
- For GraphQL-specific manifestations of API1, API3, API4, API5, API6, see `graphql-threats.md`.
- For REST-specific BOLA, BFLA, mass assignment, SSRF, parameter pollution, see `rest-api-design-threats.md`.
- For webhook-specific SSRF (API7 outbound) and consumption (API10), see `webhook-security.md`.
- For multi-tenant business-flow abuse (API6 amplified across tenants), see `multi-tenant-and-partner-api-threats.md`.
- For mitigations across the whole list, see `api-mitigations.md`.
- For worked incidents that illustrate each top-10 entry, see `api-case-studies.md`.
- For the Shostack 7-point API checklist (still applies under all API Top 10 entries), see `processing-and-validation.md` §7.3.
- For the STRIDE foundations on which the mapping in §2 rests, see `stride.md`.
- For the OWASP Top Ten (web) for context on API3 / Injection / etc., see `attack-libraries.md` §"OWASP Top Ten".
