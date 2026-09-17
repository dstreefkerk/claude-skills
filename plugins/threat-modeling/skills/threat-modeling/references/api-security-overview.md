# API Security — Overview and Routing

> Sources: OWASP API Security Project (`owasp.org/API-Security/`) — Top 10 2019 and Top 10 2023 (2023 remains the current edition as of retrieval 2026-05-20, re-confirmed 2026-09-16; no 2024/2025/2026 release); OWASP REST Security Cheat Sheet; OWASP GraphQL Cheat Sheet; OWASP Authentication and Authorisation Cheat Sheets; Neil Madden, *API Security in Action* (Manning, 2020); IETF RFC 6749, RFC 6819, RFC 9700 (BCP 240, January 2025), RFC 8725 (BCP 225, February 2020), RFC 7636 (September 2015), RFC 9449 (September 2023), RFC 8705 (February 2020); NIST SP 800-204 series; Salt Security *State of API Security* annual reports; Wallarm *API ThreatStats* annual reports; *Verizon DBIR 2026* (19 May 2026).
<!-- Audited 2026-05-20: OWASP API Top 10 2023 confirmed as the current edition (owasp.org/API-Security/, retrieved 2026-05-20); RFC dates added explicitly; Verizon DBIR refreshed to the 2026 edition (verizon.com/business/resources/reports/dbir/, retrieved 2026-05-20). -->

APIs are the dominant production interface for modern systems and the dominant attack surface. A B2B SaaS platform with a thin React front-end and a public partner API ships more endpoints to the Internet through the API than through the UI, and the UI's endpoints are a strict subset of the API's. The threat model that focuses on the UI misses where the breaches happen.

The Shostack 2014 baseline `processing-and-validation.md` §7.3 (*Threat modelling an API*) gives the seven things the high-trust side of an API must do. That seven-point checklist remains correct. This file and the rest of the API-security extension treat API security as a first-class threat-modelling domain and supply the contemporary lists, taxonomies, and incident analyses the 2014 treatment predates.

## Table of contents

1. Why APIs need their own threat-modelling lens
2. The dominant API failure mode — authorisation
3. STRIDE on APIs
4. Universal API heuristics
5. Decision tree — routing into the API extension
6. Cross-references back to the rest of the skill
7. Coverage notes and live sources

---

## 1. Why APIs need their own threat-modelling lens

The 2014 web-app baseline (OWASP Top Ten, the classical SQLi / XSS / CSRF triad) assumed a particular architecture: a server-rendered HTML application that authenticates with a session cookie scoped to a browser, with the same trust domain owning the front-end, the back-end, and the database. The threat model centred on the browser-server channel and the same-origin policy.

That architecture is no longer the dominant one. Today's typical platform has:

- A single-page application or mobile app calling a JSON or GraphQL API over HTTPS, authenticated by a bearer token (often a JWT) carried in `Authorization: Bearer …`.
- An OAuth 2.0 / OIDC authorisation server issuing those tokens, often run by an identity provider distinct from both the front-end and the back-end (Auth0, Okta, Entra ID, Cognito, custom IdentityServer / Duende, Keycloak).
- A partner ecosystem of B2B consumers (other companies, customer-side automation, integrators) calling the same API surface with their own credentials.
- A webhook pipeline that pushes events outwards to partner systems, and that accepts events inwards from partner systems.
- An API gateway or service mesh between the public Internet and the services, performing some authentication, some authorisation, and some traffic shaping — but rarely the full set required for production safety.

Each of those shifts moves threat away from where the OWASP Top Ten focuses and into territory the API Top 10 was created to address:

- **CSRF is largely irrelevant** when the credential is a bearer token in a header, not a cookie sent ambiently by the browser. (CORS still matters for the browser-side, but it is a smaller part of the threat picture than it was in 2014.)
- **Session fixation is largely irrelevant** when tokens are short-lived and not tied to a session identifier.
- **SQL injection is rarer** because most production codebases use parameterised query libraries — and where it persists, it persists at the API layer.
- **BOLA (Broken Object Level Authorisation)** — barely visible in the 2013 OWASP Top Ten — is the single highest-impact category in the 2019 and 2023 OWASP API Top 10. T-Mobile 2023 (37M customer records), USPS 2018 (60M users), Peloton 2021, Optus 2022 (9.5M Australians) were all dominated by it. See `api-case-studies.md`.
- **Excessive data exposure / property-level authorisation** — invisible in 2013, the dominant cause of the Twitter 2022 incident — has its own Top 10 entry (API3:2023).

The headline implication for threat modelling: the UI is no longer the system to model. The API is the system. The UI is one of several clients of the API, on equal footing with the mobile app, the partner integrations, the internal back-office tools, and the attackers using a `curl` command. Threat-model the API as the primary entry point, not the UI.

This is the API-security restatement of Shostack's `attackers-and-assets.md` Internet Threat Model (RFC 3552): treat the API consumer as untrusted, model the attacker as anyone who can reach the endpoint, and remember that the friendliest authenticated partner is the most expensive avenue for compromise (see `multi-tenant-and-partner-api-threats.md`).

---

## 2. The dominant API failure mode — authorisation

Across the 2019 and 2023 OWASP API Top 10 and across every annual *State of API Security* report from Salt, Wallarm, Akamai, and the Verizon DBIR API breakouts, the same pattern repeats:

The dominant API failure is not authentication. It is **authorisation**. Specifically:

- **BOLA (Broken Object Level Authorisation)** — API1:2023. The endpoint authenticates the caller (a valid JWT, a valid API key) but does not check that the authenticated caller is allowed to access the *specific object* referenced by `{id}` in the URL or in the request body.
- **BFLA (Broken Function Level Authorisation)** — API5:2023. The endpoint authenticates the caller but does not check that the caller's role permits this *function* — typical pattern: an `/admin/*` endpoint reachable by any authenticated user because the only check is on the UI.
- **BOPLA (Broken Object Property Level Authorisation)** — API3:2023. The endpoint returns more fields than the caller is entitled to (excessive data exposure) or accepts more fields than the caller is entitled to write (mass assignment) — see `rest-api-design-threats.md` §2.

Authentication is mostly a solved problem in API ecosystems — most platforms now use a vetted OAuth 2.0 / OIDC stack, JWTs validated against a published JWKS, or mutually-authenticated TLS for service-to-service. Authentication breaches still happen (RFC 9700 catalogues a dozen), but the dominant breach class is *the caller is who they say they are, and they are not allowed to do what they just did*.

The threat-modelling implication: for every endpoint, ask not only *who can call this?* but *what objects, properties, and functions does this caller have a right to access?* and *is the check performed on each object reference, on each property in the response, and on each function entry point?* See `owasp-api-top10.md` for the full enumeration.

Heuristic: **Authorisation is the dominant API failure mode. BOLA and BFLA before everything else.**

---

## 3. STRIDE on APIs

The Shostack `stride.md` six categories all apply to APIs unchanged. What changes is the typical manifestation per category:

| STRIDE letter | Typical API manifestation | Primary reference |
|---|---|---|
| **Spoofing** | Token theft, JWT forgery (`alg: none`, key confusion), API-key leakage in client code or logs, mTLS client certificate theft, replay of leaked refresh tokens, OAuth mix-up attack, audience confusion. | `oauth2-and-oidc-threats.md` |
| **Tampering** | Mass assignment / over-posting (write to fields not in the contract), parameter pollution, request smuggling at the gateway, HTTP method override, body content-type confusion, signed-token tampering (JWT manipulation). | `rest-api-design-threats.md` §§2, 6-8; `oauth2-and-oidc-threats.md` §4 |
| **Repudiation** | Missing request audit on data-modifying endpoints; missing principal in the log line (token used but principal not recorded); logs writable by the same role as the API; partner-side denial in a multi-tenant context ("we didn't make that call"). | `api-mitigations.md` §6; `multi-tenant-and-partner-api-threats.md` §8 |
| **Information Disclosure** | Excessive data exposure (return more fields than caller needs), verbose error messages (DB schema, internal hostnames, stack traces), GraphQL introspection enabled in production, debug endpoints reachable in production, inventory leakage (old API versions still live). | `owasp-api-top10.md` API3, API8, API9; `graphql-threats.md` §3 |
| **Denial of Service** | Unrestricted resource consumption (API4:2023), GraphQL depth/complexity attacks, batch-query amplification, alias overloading, unrestricted access to expensive business flows (API6:2023), Denial of Wallet on serverless / metered third-party calls. | `owasp-api-top10.md` API4, API6; `graphql-threats.md` §§2, 4 |
| **Elevation of Privilege** | BOLA, BFLA, BOPLA, SSRF (API7:2023) into internal services, scope-creep (token requested for `read:profile` used at endpoint requiring `admin`), confused-deputy in a multi-tenant context, JWT key substitution, OAuth redirect-URI manipulation. | `owasp-api-top10.md` API1, API3, API5, API7; `oauth2-and-oidc-threats.md` §4 |

The Shostack §7.3 *Threat modelling an API* checklist still applies — copy data in before validating; validate for purpose; constant-time crypto; document caller obligations. The API-extension files extend that base with the contemporary attack catalogue and the contemporary mitigation patterns.

---

## 4. Universal API heuristics

Two universal heuristics specific to the API domain — to live alongside the nineteen in `SKILL.md`:

20. **Threat-model the API as the primary entry point, not the UI.** The UI is one client of the API. So is the mobile app, the partner integration, the back-office tool, and the attacker with a `curl` command. The API surface is the system; the UI is a presentation of part of it. *(See §1; OWASP API Security Project; Salt *State of API Security* annual reports — most recent edition referenced where currency matters.)*

21. **Authorisation is the dominant API failure mode. BOLA and BFLA before everything else.** Across OWASP API Top 10 (2019 and 2023) and every annual breach report, broken object-level and function-level authorisation dominate. Authentication is mostly handled; authorisation is where the breach happens. For every endpoint, model the object check, the function check, and the property check separately. *(See §2; OWASP API1:2023, API3:2023, API5:2023; T-Mobile 2023; Optus 2022; USPS 2018; Peloton 2021 — all in `api-case-studies.md`.)*

These two read alongside the four Shostack questions and the universal heuristics in `SKILL.md`. They are not a replacement for software-centric DFD-with-trust-boundaries thinking; they are the starting orientation when the system is API-shaped.

---

## 5. Decision tree — routing into the API extension

| Situation | Start here |
|---|---|
| First time threat-modelling an API; want the orientation | `api-security-overview.md` (this file) |
| Need the OWASP API Top 10 2023 verbatim with STRIDE and mitigation pointers | `owasp-api-top10.md` |
| OAuth 2.0 / OIDC flow review; JWT, PKCE, DPoP, mTLS-bound tokens, refresh tokens | `oauth2-and-oidc-threats.md` |
| GraphQL endpoint; query depth, complexity, batching, introspection, federation | `graphql-threats.md` |
| REST endpoint design; BOLA / BFLA / mass assignment / SSRF / parameter pollution | `rest-api-design-threats.md` |
| Webhooks inbound (signature verification, replay, idempotency) or outbound (SSRF, allow-listing, retries) | `webhook-security.md` |
| Multi-tenant SaaS; partner API ecosystem; per-partner credential design; tenant isolation | `multi-tenant-and-partner-api-threats.md` |
| Choosing controls — auth strategy, rate limiting, gateway WAF, schema validation, contract testing | `api-mitigations.md` |
| Worked incident analyses — T-Mobile, Twitter, Optus, Latitude, Coinbase, USPS, Peloton, Facebook | `api-case-studies.md` |

---

## 6. Cross-references back to the rest of the skill

Use these where the relevant API file repeats topics already covered upstream:

- **DFDs and trust boundaries** — `stride.md` §3. Every external client, every partner, every internal back-office system is its own external entity. The API process is one DFD process. Each backing data store is its own. The trust boundaries are: Internet → gateway → API → backing stores; partner → API; service → service if mesh / mTLS is in play. Draw all of them.
- **STRIDE foundations** — `stride.md` §1 plus the §3 applicability table. The API-extension files assume STRIDE literacy.
- **Identity foundations** — `domain-accounts-identity.md`. Account lifecycle, authentication factor analysis, account-recovery threats sit upstream. `oauth2-and-oidc-threats.md` covers the OAuth / OIDC / JWT layer specifically; do not duplicate the foundational account-lifecycle treatment.
- **Web baseline** — `domain-web-cloud.md` §1. SQL injection, XSS in HTML rendering, CSRF in browser-cookie sessions remain web-app threats. The API extension does not restate them; where an API serves an SPA, both surfaces apply.
- **Cloud-native IAM** — `cloud-iam-and-identity.md`. Workload identity, IRSA, Workload Identity Federation are the substrate underneath API service-to-service authentication. `oauth2-and-oidc-threats.md` overlaps where external OIDC federates into cloud IAM (GitHub Actions → AWS via OIDC trust policy is in `build-environment-threats.md` §3 and `cloud-iam-and-identity.md` §3).
- **Cloud data, network, mesh** — `cloud-data-network-mesh.md` covers API gateways and WAF evasion at the cloud-infrastructure layer; the API extension assumes that file's gateway treatment and focuses on the application-layer API decisions.
- **Mitigations baseline** — `mitigations.md` per STRIDE letter. `api-mitigations.md` is API-specific and consolidates patterns spanning multiple letters.
- **Requirements** — `requirements-cookbook.md` §8.1 (authentication) and §8.6 (authorisation). API-side requirements specifics live in `api-mitigations.md` §12.

---

## 7. Coverage notes and live sources

This extension synthesises sources retrieved May 2026. The taxonomies treated verbatim:

- **OWASP API Security Top 10 2023** (`owasp.org/API-Security/editions/2023/en/0x11-t10/`).
- **OWASP API Security Top 10 2019** (`owasp.org/API-Security/editions/2019/en/0x11-t10/`) — historical context.
- **RFC 6749** OAuth 2.0 Authorization Framework.
- **RFC 6819** OAuth 2.0 Threat Model and Security Considerations.
- **RFC 9700** OAuth 2.0 Security Best Current Practice (BCP 240, January 2025; supersedes draft-ietf-oauth-security-topics).
- **RFC 8725** JSON Web Token Best Current Practices (BCP 225, February 2020).
- **RFC 7636** PKCE (September 2015).
- **RFC 9449** OAuth 2.0 DPoP (September 2023).
- **RFC 8705** OAuth 2.0 mTLS Client Authentication and Certificate-Bound Access Tokens (February 2020).
- **OAuth 2.1** Internet-Draft (`datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/`) — draft-ietf-oauth-v2-1-16 (3 September 2026) at retrieval; WG milestone for IESG submission is December 2026; moving target, check the live source. <!-- Audited 2026-05-20: current OAuth 2.1 draft is draft-ietf-oauth-v2-1-15 per datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/, retrieved 2026-05-20. --> <!-- Audited 2026-09-16: OAuth 2.1 draft advanced from draft-15 to draft-ietf-oauth-v2-1-16 (3 September 2026, expires 7 March 2027) per datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/, retrieved 2026-09-16. -->
- **RFC 10017** OAuth 2.0 for Browser-Based Applications (BCP 212, August 2026) — the browser-based-app companion to RFC 8252 (native apps); see `oauth2-and-oidc-threats.md` §3. <!-- Audited 2026-09-16: RFC 10017 added per datatracker.ietf.org/doc/rfc10017/, retrieved 2026-09-16. -->
- **OIDC Core 1.0** incorporating errata set 2 (`openid.net/specs/openid-connect-core-1_0.html`, 15 December 2023).
- **Standard Webhooks** specification (`standardwebhooks.com`; `github.com/standard-webhooks/standard-webhooks`).

For taxonomies that evolve (the OWASP Top Ten lists, the OAuth 2.1 draft, the API Top 10 cycle), the relevant API-extension file marks the gap and points to the live source. The OWASP API Top 10 typically refreshes every 3-4 years; expect a 2027 or 2028 edition.

Where this extension does not cover something:

- **Mobile reverse engineering and tampering** — refer to OWASP MASVS / MASTG. The API-side consequence (a mobile client cannot keep a secret) is covered in `oauth2-and-oidc-threats.md` §3 (public clients, PKCE) and `api-mitigations.md` §1.
- **API testing tooling and runtime API protection vendor selection** — not covered. Tooling moves too fast. `api-mitigations.md` §13 sketches the categories.
- **API-side cryptography** — refer to `domain-cryptosystems.md` for crypto fundamentals. `oauth2-and-oidc-threats.md` covers JWT-specific JOSE issues.
- **AI agents as API clients** — agents calling your API through tool interfaces (MCP servers, function-calling, connected apps) are now a distinct consumer class, and the 2026 Salt report attributes almost all analysed attack attempts to *authenticated* callers, increasingly agents holding legitimate but over-scoped credentials. The API-side controls are the same (BOLA / BFLA, scope minimisation, per-credential quotas); the agent-side threats — tool misuse, identity and privilege abuse, runtime-discovered MCP servers — live in `agentic-ai-threats.md` §§5-7. <!-- Audited 2026-09-16: cross-reference added; agent-as-API-consumer identified as a coverage gap in the API extension and routed to agentic-ai-threats.md rather than duplicated. -->

---

*Cross-references:*
- For the OWASP API Top 10 2023 verbatim and STRIDE mappings, see `owasp-api-top10.md`.
- For OAuth / OIDC / JWT threats, see `oauth2-and-oidc-threats.md`.
- For GraphQL-specific threats, see `graphql-threats.md`.
- For REST design threats, see `rest-api-design-threats.md`.
- For webhook design, see `webhook-security.md`.
- For multi-tenant and partner API ecosystems, see `multi-tenant-and-partner-api-threats.md`.
- For consolidated mitigations, see `api-mitigations.md`.
- For worked incidents, see `api-case-studies.md`.
- For the Shostack §7.3 API checklist, see `processing-and-validation.md` §7.3.
- For account lifecycle and identity fundamentals, see `domain-accounts-identity.md`.
- For cloud IAM and workload identity, see `cloud-iam-and-identity.md`.
