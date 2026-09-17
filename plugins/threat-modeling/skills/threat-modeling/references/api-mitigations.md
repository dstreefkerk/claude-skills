# API Mitigations — Defence in Depth

> Sources: OWASP API Security Project mitigation sections (2023 edition; current as of retrieval 2026-05-20); OWASP REST Security Cheat Sheet; OWASP Authentication and Authorisation Cheat Sheets; OWASP SSRF Cheat Sheet; NIST SP 800-204 series — SP 800-204 (Microservices, August 2019), SP 800-204A *Building Secure Microservices-based Applications Using Service-Mesh Architecture* (2020), SP 800-204B *Attribute-Based Access Control for Microservices-based Applications* (2021), SP 800-204C *Implementation of DevSecOps for a Microservices-based Application with Service Mesh* (2022); RFC 9700 OAuth 2.0 Security BCP (BCP 240, January 2025); RFC 8725 JWT BCP (BCP 225, February 2020); Open Policy Agent (OPA) / Rego documentation; Spring Security and ASP.NET Core authorisation documentation; AWS WAF, Azure API Management, Google Cloud Apigee, Kong, Tyk product documentation; *Salt Security State of API Security* (most recent edition retitled *AI and API Security Trends 2026 (H1)*, `salt.security/api-security-trends`) and Wallarm *API ThreatStats Report* annual editions (most recent 2025-2026); OpenAPI 3.x specification; GraphQL Armor; Schemathesis / Dredd contract-testing tools.
<!-- Audited 2026-05-20: NIST SP 800-204 series confirmed unchanged (base 2019, A 2020, B 2021, C 2022); RFC 9700 / RFC 8725 verified; OWASP API Top 10 2023 still current; vendor annual reports refreshed to 2025-2026. -->
<!-- Audited 2026-09-16: Salt Security report refreshed to the 2026 (H1) edition, now titled *AI and API Security Trends 2026 (H1)* per salt.security/api-security-trends (headline: 99% of analysed attack attempts originate from authenticated sources; 78% use one or more OWASP API Top 10 methods), retrieved 2026-09-16. Wallarm ThreatStats edition could not be re-verified (wallarm.com returned HTTP 403) — citation left at 2025-2026. NIST SP 800-204/A/B/C, RFC 9700, RFC 8725, OWASP API Top 10 2023 unchanged. -->

This file consolidates mitigations across all API threat categories. The other API-extension files name the threat; this file is the design and operational defences. Treat the contents as a menu: pick the mitigations that fit the threat model, the budget, and the team's operational capability.

The structure follows the typical request lifecycle plus organisational controls: identification → authentication → authorisation → schema → rate / quota → input handling → output handling → upstream consumption → edge / gateway → inventory → requirements → testing → runtime protection.

## Table of contents

1. Authentication strategy
2. Authorisation patterns
3. Token security and rotation
4. Rate limiting, quotas, and business-flow controls
5. Schema validation and contract enforcement
6. Logging, audit, and observability
7. SSRF and outbound-call hardening
8. Multi-tenant and partner-credential design
9. Consuming upstream APIs safely
10. Gateway and edge controls
11. API inventory and discovery
12. Requirements pattern for API systems
13. Testing — contract, fuzz, security
14. Runtime API protection (RASP / API security platforms)
15. Cross-references and live sources

---

## 1. Authentication strategy

Pick the strongest authentication that fits the client capability:

| Client type | Recommended primary auth | Notes |
|---|---|---|
| Server-to-server, same trust domain | mTLS via service mesh (SPIFFE / Istio / Linkerd) | Identity at the network layer |
| Server-to-server, B2B partner | OAuth 2.0 client credentials with `private_key_jwt` or mTLS; mTLS-bound tokens (RFC 8705) for high-trust | Per-partner credentials |
| Server-to-server, low-trust simple | API key with strict scoping and rotation | Document the rotation procedure |
| Native mobile app | OAuth 2.0 authorisation code + PKCE; DPoP for the resulting tokens | RFC 9700 mandates PKCE |
| SPA in browser | OAuth 2.0 authorisation code + PKCE via the BFF pattern (server holds tokens; browser holds an HttpOnly session cookie) | Avoid storing tokens in browser storage |
| First-party server-side web | Session cookie (HttpOnly, Secure, SameSite=Lax/Strict) for the UI; OAuth/JWT for the API | Don't mix; pick per surface |

Anti-patterns to refuse:

- **HTTP Basic over plain HTTP.** Always TLS.
- **API key in URL query string.** Goes to logs, referrers, history.
- **`Authorization: Bearer <token>` with no validation.** Validate signature, `iss`, `aud`, `exp`, scope.
- **Resource Owner Password Credentials grant.** RFC 9700 §2.4 — MUST NOT be used.
- **Implicit grant.** RFC 9700 §2.1.2 — SHOULD NOT be used.
- **Long-lived bearer tokens.** Either short-lived plus refresh, or sender-constrained.

See `oauth2-and-oidc-threats.md` for the full OAuth treatment.

---

## 2. Authorisation patterns

### 2.1 Default-deny

Every endpoint annotated with the required role / scope. Endpoints without an annotation fail closed. Frameworks:

- Spring Security: `@PreAuthorize("hasAuthority('SCOPE_orders.read')")`.
- ASP.NET Core: `[Authorize(Policy = "OrdersRead")]`.
- FastAPI: `Depends(require_scope("orders.read"))`.
- Express + middleware: `requireScope("orders.read")` per route.

### 2.2 Object-level authorisation (defeating BOLA)

The dominant API failure mode. Per `rest-api-design-threats.md` §1:

- Every query restricted to the principal's tenant / owner scope.
- Database-layer enforcement (Postgres RLS) as backstop.
- Test coverage for "authenticated stranger can't access" per endpoint.
- Static analysis flagging queries without principal-scoped predicates.

### 2.3 Property-level authorisation (defeating BOPLA)

Explicit input and output DTOs per endpoint. Never reuse the ORM model as the API surface.

### 2.4 Function-level authorisation (defeating BFLA)

Role / scope checked at every endpoint. Admin functions on a separate API surface where blast radius warrants it.

### 2.5 ABAC vs RBAC vs scopes

| Model | Fits | Trade-off |
|---|---|---|
| **Scopes** (OAuth) | API surface authorisation; coarse | Easy to reason about; insufficient for resource-level decisions |
| **Roles** (RBAC) | Application-level authorisation; medium granularity | Role explosion in complex orgs |
| **Attributes** (ABAC) | Fine-grained (NIST SP 800-204B) | Complex; requires a policy engine (OPA / Cedar / AWS Verified Permissions) |
| **Capabilities** | Object-level; cryptographic | Strong isolation; harder to revoke without infrastructure |
| **Relationship-based** (Google Zanzibar / OpenFGA / SpiceDB) | Graph-shaped authorisation | Best for social / collaborative apps |

Scopes for the API edge; RBAC or ABAC inside the service; consistent enforcement at both layers.

### 2.6 Policy as code

Authorisation rules as code, version-controlled, tested:

- **OPA / Rego** — general purpose; mature; integrates via sidecar or library.
- **Cedar** — AWS-spec'd; strict typing; analyser available.
- **OpenFGA / SpiceDB** — relationship-based (Zanzibar-pattern).

Pick one engine per platform. Test the policy with adversarial inputs in CI. Audit changes to policy as code changes.

---

## 3. Token security and rotation

Per `oauth2-and-oidc-threats.md` §9 plus operational hygiene:

- **Short access-token lifetimes** (15-60 minutes typical). Revocation isn't perfect; lifetime is the backstop.
- **Refresh-token rotation** for public clients. Detection of replay on a rotated RT triggers chain revocation.
- **Sender-constrained tokens** (DPoP / mTLS) for high-value resources.
- **JWT validation** per RFC 8725 §3 — algorithm, signature, `iss`, `aud`, `exp`, `nbf` if present, `nonce` for OIDC.
- **API keys with rotation**. Generated with high entropy (256-bit minimum). Stored hashed at the platform. Rotation procedure documented and rehearsed.
- **Secrets in a secret manager**. Never in source control, never in environment variables that get logged.
- **Never log tokens**. Logging middleware redacts `Authorization` header, `cookie`, query parameters named `token` / `key` / `secret`.

---

## 4. Rate limiting, quotas, and business-flow controls

### 4.1 Layered limits

- **Per-credential** — the unit of identity in the API.
- **Per-tenant aggregate** — sum of credentials within an organisation.
- **Per-endpoint** — expensive endpoints have stricter limits.
- **Per-IP** — defence against credential-less abuse.
- **Global** — backstop against systemic issues.

### 4.2 Algorithms

- **Token bucket.** Burst tolerance plus sustained rate. Most common.
- **Sliding window log.** Accurate; memory-intensive.
- **Fixed window counter.** Cheap; boundary-condition burst possible.
- **Leaky bucket.** Smoothed output rate.

Pick token bucket as the default unless an attribute argues otherwise.

### 4.3 Business-flow controls (API6:2023)

Where each request is legitimate but volume is destructive (`multi-tenant-and-partner-api-threats.md` §6):

- **Per-flow quotas.** Account creation, ticket purchase, voucher redemption have their own limits independent of API rate limit.
- **Anti-automation.** Captcha at high-risk steps; behavioural fingerprinting; device-trust signals.
- **Anomaly detection per credential.** Sudden change in per-credential behaviour triggers step-up.
- **Cool-down between sensitive operations.** Forgot-password followed by login-attempt within 5 seconds is suspicious.

### 4.4 Quota response

Quota-exceeded responses (429, 503) include:

- `Retry-After` header indicating when to try again.
- `X-RateLimit-Remaining` / `X-RateLimit-Reset` headers.
- Clear documentation per quota tier.

Avoid silent throttling — clients can't fix what they can't see.

### 4.5 Denial of Wallet defences

For endpoints triggering paid downstream calls (SMS, e-mail, AI inference, third-party scoring):

- **Quota per credential per window** specifically for the paid resource.
- **Circuit breaker** on the downstream — fail fast when it's degraded.
- **Budget alarm.** Bill anomalies trigger paging.
- **Pre-purchase requirement** for paid features above a tier.

---

## 5. Schema validation and contract enforcement

### 5.1 Schema-first design

The API contract — OpenAPI 3 (REST) or GraphQL SDL — is the source of truth. Code generated from it; tests validated against it; documentation rendered from it.

- **Input validation on every endpoint.** Type, range, length, format. The schema declares the constraints; middleware enforces them. Reject before the handler runs.
- **Output validation on every endpoint.** The response conforms to the schema. New fields don't slip through; deprecated fields are removed.
- **Reject unknown fields** at input (`additionalProperties: false` in OpenAPI / JSON Schema). Mass assignment via undeclared fields is impossible.

### 5.2 Contract testing in CI

- **Schemathesis / Dredd / Postman / Stoplight Prism** — generate test cases from the OpenAPI schema.
- **GraphQL Inspector** — schema regression detection.
- **Pact** — consumer-driven contracts.

Schema breaking changes fail the build. The schema can't drift from reality.

### 5.3 Mass-assignment prevention

Explicit input DTOs / serializers per endpoint. Library examples:

- **Pydantic** (FastAPI): `class CreateUserInput(BaseModel): name: str; email: EmailStr` — fields not declared are rejected.
- **DRF Serializers** (Django): `fields = ('name', 'email')`.
- **Spring**: `@JsonView` or explicit DTOs.
- **ASP.NET Core**: explicit DTOs; never bind to ORM entity types.

### 5.4 Output filtering

Explicit response DTOs. Library examples:

- **FastAPI**: `response_model=UserPublicOutput` on the route decorator.
- **DRF**: `class UserSerializer(ModelSerializer): fields = (...)`.
- **GraphQL**: per-field authorisation; `null` for unauthorised fields (`graphql-threats.md` §5).

---

## 6. Logging, audit, and observability

### 6.1 Per-request audit

Every request logged with:

- Timestamp (UTC, RFC 3339).
- Principal (user ID, tenant ID, credential ID).
- Endpoint (method, path, route template).
- Status (HTTP status, error class).
- Duration.
- Caller IP (and X-Forwarded-For if behind a proxy).
- Trace ID for distributed tracing.

**Never** in the log: bearer tokens, API keys, passwords, PII payloads beyond identifiers (and even those — minimised; replace with hashed identifiers if needed for joining).

### 6.2 Mutation-side audit

State changes logged with:

- The object identifier before and after.
- The diff (added / removed / changed fields).
- The principal.
- The justification if one was supplied (admin actions).

Mutation audit retained separately from request audit, with longer retention for compliance.

### 6.3 Authorisation audit

Authorisation decisions logged at the policy-engine layer. The denial is as interesting as the permission.

### 6.4 Multi-tenant audit

Every log line includes `tenant_id`. Cross-tenant queries by internal users are themselves audit events.

### 6.5 Log integrity

- **Centralised log infrastructure** (CloudWatch, GCP Logging, Loki, Splunk).
- **Append-only** at the storage layer; write-once for compliance-sensitive deployments.
- **Time-synchronised** clocks across hosts (NTP).
- **Tamper-evident** patterns for high-assurance: hash-chained log files; signed log batches.

---

## 7. SSRF and outbound-call hardening

Per `rest-api-design-threats.md` §4.3 and `webhook-security.md` §7:

- **Allow-list permitted hosts** at the application; default-deny.
- **Resolve DNS once and use the IP** to defeat DNS rebinding.
- **Block private IP ranges at egress** — application-layer is a check; network-layer egress proxy is the backstop.
- **Refuse non-HTTP(S) schemes**.
- **Refuse redirects** to non-allow-listed destinations.
- **Run outbound-fetching code in an isolated network namespace** — Lambda, separate container, separate VPC. No reach into internal services.
- **IMDS hardening** — IMDSv2 with hop-limit 1 on AWS; equivalents on Azure / GCP. See `cloud-iam-and-identity.md` §4.
- **TLS verification** on every outbound call. Never disable certificate validation in production.
- **HTTP client timeouts** — connection and read timeouts on every outbound call; no unbounded waits.

---

## 8. Multi-tenant and partner-credential design

Per `multi-tenant-and-partner-api-threats.md` §§3-4:

- **Per-partner credentials** — never shared.
- **Tenant ID from authoritative source** — JWT claim, mTLS cert, API-key registry.
- **Tenant-filter on every query** — application layer plus database layer (RLS).
- **Per-tenant rate limits, quotas, anomaly baselines.**
- **Partner-credential rotation procedure** documented and tested.
- **Offboarding checklist** — credentials revoked, webhooks deactivated, data retention reviewed.

---

## 9. Consuming upstream APIs safely

OWASP API10:2023 *Unsafe Consumption of APIs*. When your API calls another API:

- **Validate the upstream response schema** — don't trust the shape.
- **Certificate pinning** for critical upstreams (financial, identity).
- **Circuit breakers** — fail fast when the upstream is degraded.
- **Timeouts** — explicit at every call.
- **Retry with backoff** — but distinguish retriable vs permanent errors.
- **Least-privilege credentials per upstream** — separate keys / OAuth clients per upstream.
- **Output of one upstream is input to your code** — schema-validate, sanity-check, never `eval`.
- **Don't propagate raw error messages from upstream** — they may contain attacker-controlled content.
- **Don't pass-through redirects without validation**.

For partner integrations where your consumption matters, see also `multi-tenant-and-partner-api-threats.md` §§4-7.

---

## 10. Gateway and edge controls

API gateways and WAFs handle the cross-cutting concerns at the edge:

### 10.1 Gateway functions

- **TLS termination** with current cipher suites; HSTS.
- **Authentication validation** — JWT signature, scope, expiry. Don't trust the back-end to do it alone.
- **Rate limiting** — global, per-credential, per-IP.
- **Schema validation** — declarative validation of request shape against OpenAPI / GraphQL schema.
- **Request normalisation** — single source of truth for HTTP parsing.
- **Routing** — to back-end services with mTLS to authenticated upstream.
- **Header sanitisation** — strip request headers the back-end shouldn't see (`X-Forwarded-User` from external callers); add internal headers (`X-Request-ID`, `X-Tenant-ID` derived from JWT).

Products: AWS API Gateway, Azure API Management, Google Cloud Apigee, Kong, Tyk, Ambassador, KrakenD, Istio + Envoy filters.

### 10.2 WAF rules

- **Generic injection rules** (OWASP ModSecurity CRS, Cloudflare-managed rules).
- **API-aware rules** — OpenAPI / GraphQL-schema-driven; reject malformed requests.
- **GraphQL inspection** — depth limit, complexity limit, alias limit at the WAF (some vendors only).
- **Bot management** — challenge / block automation.

WAF caveats:

- **WAF as the only defence is insufficient.** Defence in depth — app-level controls still required.
- **WAF can be bypassed via parameter pollution** if it parses differently from the application (`rest-api-design-threats.md` §5).
- **GraphQL inspection at the WAF lags behind the application stack** — apply GraphQL-specific defences at the application layer too.

### 10.3 Edge-layer threats

- **Request smuggling** between edge and origin (`rest-api-design-threats.md` §8).
- **Header injection** via misconfigured proxies adding trusted headers external callers can spoof.
- **Caching of authenticated responses** — `Cache-Control: private` on responses with user-specific content.

---

## 11. API inventory and discovery

OWASP API9:2023 *Improper Inventory Management*. You can't defend an endpoint you don't know exists.

- **OpenAPI / GraphQL schema as canonical inventory.** Every deployed endpoint is in the schema; endpoints not in the schema are not deployed.
- **API discovery tools** — passive (traffic mirroring) and active (scanning). Vendors: Salt, Noname (acquired Akamai), Wallarm, Traceable, Imperva, AppSentinels, 42Crunch.
- **Deprecation lifecycle** — sunset dates documented; deprecated endpoints removed on schedule.
- **Subdomain inventory** — DNS records, certificate transparency log monitoring.
- **Old version sunset** — `/api/v1/*` doesn't live forever beside `/api/v2/*`. Hard removal on a documented date.
- **Environment parity** — staging endpoints not Internet-reachable; if they must be, they get production controls.

---

## 12. Requirements pattern for API systems

The Shostack `requirements-cookbook.md` §8 STRIDE-by-AINCAA pattern with API-specific straw-man requirements. Examples to adapt:

### 12.1 Authentication

- The API requires authentication on every endpoint except those explicitly marked public (which is the empty set unless documented).
- Authentication is via OAuth 2.0 authorisation code + PKCE for public clients and OAuth 2.0 client credentials with mTLS-bound tokens for B2B partners.
- The API issues access tokens with lifetime ≤ 60 minutes.
- The API revokes credentials on partner offboarding within 24 hours.
- The API enforces MFA on credentials with admin scope.

### 12.2 Authorisation

- Every endpoint defaults to deny.
- Every object-fetch endpoint authorises the (caller, object) pair before access.
- Every property in every response is explicitly listed in a DTO (no ORM-passthrough).
- Every input field is explicitly listed in an input DTO (no mass assignment).
- Cross-tenant operations are reserved for explicitly-marked internal-only endpoints with elevated authentication.

### 12.3 Integrity

- Every webhook is signature-verified at receipt.
- Every state change is audit-logged with the principal and diff.
- Every secret has a documented rotation procedure exercised quarterly.

### 12.4 Confidentiality

- The API never returns excess fields beyond the endpoint's documented response schema.
- The API logs do not include bearer tokens, API keys, passwords, or full PII payloads.
- TLS 1.2 minimum on every endpoint, with HSTS.

### 12.5 Availability

- Every endpoint has a per-credential rate limit and a per-tenant aggregate limit.
- Every endpoint with paid downstream calls has a per-credential quota.
- Every async endpoint has bounded retry; permanent failures move to DLQ with alerting.

### 12.6 Authorisation (per AINCAA letter — verification side)

- Every authorisation decision is testable via a documented test case.
- Authorisation logic is in version control; changes are PR-reviewed; deployment is audited.

---

## 13. Testing — contract, fuzz, security

### 13.1 Contract testing

- **Schemathesis** — fuzzes the API based on the OpenAPI schema; finds schema-reality drift.
- **Dredd** — runs OpenAPI examples as test cases.
- **Pact** — consumer-driven contracts; ensures producer and consumer agree.
- **GraphQL Inspector** — schema regression.

In CI: failed contract tests block deployment.

### 13.2 Security-focused fuzzing

- **RESTler** (Microsoft) — stateful REST fuzzing.
- **42Crunch** / **APIClarity** — schema-driven security tests.
- **OWASP ZAP** — API import and active scan.

### 13.3 Adversarial test corpora

For each OWASP API Top 10 entry, maintain a corpus of test cases that exercises the failure mode. Run on every PR.

### 13.4 Penetration testing

External pen-test annually; scope including the API specifically. Don't accept a web-app pen test that only touches the UI. Pen-test must include partner-credential scope of access.

---

## 14. Runtime API protection (RASP / API security platforms)

A category of runtime tools that observe API traffic and detect / block attacks at the application layer:

- **Inline gateway-mode**: 42Crunch, Wallarm, Traceable, Salt, Noname / Akamai.
- **Out-of-band / passive**: same vendors with mirroring deployment.
- **Library-mode (RASP)**: Contrast, Imperva RASP, AWS Application Signals.

Capabilities to evaluate:

- **API discovery** — finding endpoints not in the documented inventory.
- **Schema generation** — building OpenAPI / GraphQL schema from observed traffic.
- **Anomaly detection** — per-credential / per-endpoint baseline.
- **Attack detection** — BOLA pattern, BFLA pattern, SSRF, injection.
- **Bot management** — distinguishing legitimate automation from abuse.
- **Blocking** — inline blocking vs alert-only.

Treat runtime protection as a backstop. The threat-modelling output is changes to design and tests; runtime protection catches what slipped through. Don't let runtime protection become an excuse to skip the design discipline.

---

## 15. Cross-references and live sources

### 15.1 Per-threat cross-walk

| Threat | Primary mitigation file / section |
|---|---|
| BOLA (API1) | §2.2 + `rest-api-design-threats.md` §1 |
| Broken Auth (API2) | §1 + `oauth2-and-oidc-threats.md` |
| BOPLA (API3) | §§2.3, 5 + `rest-api-design-threats.md` §2 |
| Resource consumption (API4) | §4 |
| BFLA (API5) | §2.4 + `rest-api-design-threats.md` §3 |
| Business-flow abuse (API6) | §4.3 + `multi-tenant-and-partner-api-threats.md` §6 |
| SSRF (API7) | §7 + `rest-api-design-threats.md` §4 + `webhook-security.md` §7 |
| Misconfiguration (API8) | §§10, 11 |
| Inventory (API9) | §11 |
| Unsafe consumption (API10) | §9 |

### 15.2 Live sources

- **OWASP API Security Project** — `owasp.org/API-Security/`.
- **OWASP Cheat Sheet Series** — REST, GraphQL, Authentication, Authorisation, SSRF, JWT, OAuth.
- **NIST SP 800-204 series** — microservices security.
- **RFC 9700** (OAuth 2.0 Security BCP).
- **CIS Benchmarks** — TLS, web servers, gateway configs.
- **42Crunch API Security Encyclopedia** — `apisecurity.io`.
- **Salt / Wallarm / Traceable / Imperva** annual *State of API Security* reports. Salt's 2026 (H1) edition finds 99% of analysed attack attempts originate from *authenticated* sources — reinforcing the §2 authorisation-first stance.

*Cross-references:*
- For the API extension orientation, see `api-security-overview.md`.
- For the OWASP API Top 10 2023 verbatim, see `owasp-api-top10.md`.
- For OAuth / OIDC / JWT depth, see `oauth2-and-oidc-threats.md`.
- For GraphQL specifics, see `graphql-threats.md`.
- For REST design specifics, see `rest-api-design-threats.md`.
- For webhook specifics, see `webhook-security.md`.
- For multi-tenant / partner specifics, see `multi-tenant-and-partner-api-threats.md`.
- For incidents and the mitigations that would have helped each, see `api-case-studies.md`.
- For STRIDE-letter mitigations, see `mitigations.md`.
- For requirements-side patterns and AINCAA-by-letter requirements, see `requirements-cookbook.md` §8.
- For cloud-IAM and workload identity (substrate for service-to-service auth), see `cloud-iam-and-identity.md`.
- For service mesh, gateway, WAF (substrate for edge controls), see `cloud-data-network-mesh.md`.
- For Shostack's 7-point API checklist, see `processing-and-validation.md` §7.3.
