# Multi-Tenant and Partner API Threats

> Sources: AWS *SaaS Lens* of the Well-Architected Framework (`docs.aws.amazon.com/wellarchitected/latest/saas-lens/`); Microsoft *Multitenancy in Azure* (`learn.microsoft.com/en-us/azure/architecture/guide/multitenant/`); Google Cloud *Multitenancy* architecture guidance; Snowflake customer-breach analyses by Mandiant UNC5537 (June 2024, `cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion`); Salesforce *Partner API* security model; OWASP API Security Top 10 2023 (`api-security`); OWASP REST Security Cheat Sheet; Latitude Financial 2023 breach reporting (OAIC/OPC joint investigation ongoing as of retrieval); Optus 2022 breach reporting (OAIC civil penalty proceedings filed 2025; still before the Federal Court as of September 2026); T-Mobile 2023 SEC filings; *Verizon DBIR 2026* (19 May 2026) third-party-incident analysis.
<!-- Audited 2026-05-20: Mandiant UNC5537 reference URL verified; OAIC proceedings for Optus / Latitude noted as ongoing; Verizon DBIR refreshed to 2026 edition. -->
<!-- Audited 2026-09-16: OAIC v Optus civil penalty proceedings re-confirmed ongoing (no judgment or settlement) per oaic.gov.au/news; no 2026 Latitude update located — left as ongoing; Verizon DBIR 2026 remains the current edition; Snowflake / UNC5537 analysis historical and immutable. Retrieved 2026-09-16. No content changes. -->

Modern SaaS platforms expose APIs to many tenants — sometimes hundreds of B2B partner organisations, sometimes millions of consumer-tenant accounts, often both. The threat model is qualitatively different from a single-tenant system. Three forces drive the difference:

- **Per-tenant blast radius matters.** A bug that exposes one tenant's data to another is a multi-tenant isolation failure. The same bug in a single-tenant system is a same-tenant data leak.
- **Partner compromise is the dominant breach path.** The Latitude 2023 breach (14M Australians + NZ) was via a compromised third-party service provider. Snowflake 2024 customers compromised through stolen credentials at the customer end, not the provider. The trust radius is everyone the API trusts, plus everyone they trust.
- **Aggregation amplifies low-rate abuse.** Per-tenant rate limits across 200 tenants permit 200× the aggregate of a single-tenant rate limit. Anomaly detection must be per-credential, not aggregate.

This file covers the threats specific to multi-tenant and partner-API ecosystems. It assumes the foundational REST / OAuth / webhook material is covered (in the sibling files) and focuses on the cross-tenant and cross-partner concerns.

## Table of contents

1. The multi-tenant threat model
2. Tenant-isolation failure modes
3. Per-partner credential design
4. Partner compromise — propagation and blast radius
5. Tenant-scoped data access patterns
6. Per-tenant rate limiting, quotas, anomaly detection
7. Onboarding and offboarding partners
8. Multi-tenant logging, audit, and forensics
9. STRIDE on a multi-tenant API
10. Cross-references

---

## 1. The multi-tenant threat model

In a single-tenant system the trust boundary surrounds the system. Inside, the data is yours; outside, it's not. In a multi-tenant system each tenant has its own trust boundary nested inside the system boundary. The platform is shared infrastructure; the data is partitioned.

Threats in a multi-tenant context include the single-tenant set plus:

- **Cross-tenant data access** — a caller from tenant A reads tenant B's data.
- **Cross-tenant resource exhaustion** — tenant A's traffic noise prevents tenant B's traffic from being served.
- **Cross-tenant authorisation confusion** — tenant A's identity is accepted at tenant B's resources (a per-tenant audience-validation failure on tokens).
- **Cross-tenant configuration impact** — tenant A's setting (custom domain, custom auth provider, custom data-residency requirement) impacts tenant B because configuration is shared.
- **Cross-tenant inference** — tenant A's query results reveal information about tenant B (timing, response size, count of returned records when the join touches tenant B's data).

The architecture choices that determine multi-tenant risk include data-residency model (per-tenant database / schema / row-level filter), authentication model (per-tenant identity providers / shared), API endpoint model (per-tenant subdomain / shared), and infrastructure isolation model (per-tenant cluster / shared cluster with namespaces / fully shared). Each choice shifts the threat surface but doesn't eliminate it.

---

## 2. Tenant-isolation failure modes

### 2.1 The recurring patterns

| Pattern | Why it fails | Example |
|---|---|---|
| **Tenant ID from the request body** | Caller-controlled; can be tampered to point at another tenant | `POST /api/v1/orders { "tenant_id": "B", ... }` accepts the value |
| **Tenant ID inferred from a header set by an upstream proxy** | Proxy can be bypassed (direct internal call); attacker injects header | `X-Tenant-ID: B` accepted by service |
| **Tenant ID inferred from session but not enforced in queries** | Session tells you tenant A; query has no `WHERE tenant_id = A` | Classic BOLA at tenant scope |
| **Per-tenant config keyed by tenant ID without authorisation** | Config endpoint accepts any tenant ID; returns config for any tenant | Configuration leakage |
| **Per-tenant subdomain without server-side validation** | `tenanta.app.example.com` reaches the service; service reads tenant from `Host` header; another tenant's request to `tenanta` succeeds | Subdomain spoofing |
| **Shared cache without tenant-keyed entries** | Cache key based on `user_id` not `tenant_id + user_id`; tenant A's response served to tenant B's user | Cache poisoning across tenants |
| **Shared message queue without tenant-scoped processing** | Worker reads queue, processes events from any tenant against the caller-context of the worker's role | Cross-tenant processor confusion |
| **Aggregation endpoints (`GET /admin/stats`)** | Returns stats across all tenants; reachable by any caller because admin-role gate missing | Tenant-list disclosure |

### 2.2 The authoritative tenant ID

The first design discipline: there is exactly one place the tenant ID comes from, and it is authoritative. Typical choices:

- **JWT claim.** The authorisation server issues tokens with `tenant_id` as a custom claim. The token is signed; the claim is non-forgeable. Every endpoint reads tenant from `jwt.tenant_id`.
- **mTLS subject.** The client certificate's subject CN includes the tenant. Resource server reads from the verified certificate.
- **API-key registry mapping.** API keys map to tenants in a registry. The mapping is authoritative.

The tenant ID never comes from a URL path, query parameter, request body, or unverified header. (Path-based tenant routing — `/tenants/{tenantId}/orders` — is acceptable *if* the path's `tenantId` is validated against the JWT claim. If the JWT says tenant A and the path says tenant B, the request is rejected.)

### 2.3 Authorisation at the resource layer

Every query and every cache lookup includes the tenant filter as a precondition. Defence in depth:

- **Application-layer filter.** Every query builder includes `WHERE tenant_id = $jwt.tenant_id`.
- **Database-layer filter.** Postgres Row-Level Security (RLS) with `current_setting('app.current_tenant')` set per request, refusing rows that don't match. The application can't forget; the database enforces.
- **Schema-per-tenant.** Each tenant in its own Postgres schema. The application connects with a per-tenant role. Strong isolation; harder to operate at scale.
- **Database-per-tenant.** Each tenant in its own database (instance or logical). Strongest isolation; most expensive.

Pick a primary defence and add at least one backstop. RLS as the backstop catches application bugs.

---

## 3. Per-partner credential design

Partner APIs (B2B integrations) ship credentials to many partner organisations. The credential design determines the blast radius of partner compromise.

### 3.1 The credential per partner

Every partner has their own credential. Not a shared credential, not a single credential per integration tier. Compromise of one partner's credential exposes only their data.

- **API keys.** Simple, low-friction. Issued per partner; rotatable; revocable. Limitations: long-lived; in-transit hygiene depends on partner; no built-in scope. *Default* for low-stakes integrations.
- **OAuth client credentials.** Per partner OAuth client ID + secret (or `private_key_jwt`); per partner tokens; short-lived; scoped. Standard for medium-stakes integrations.
- **mTLS certificates.** Per partner client certificate. High-trust; harder to phish; harder to operate. Standard for financial-grade APIs (FAPI, Open Banking).
- **Combined patterns.** OAuth client credentials with mTLS-bound tokens (RFC 8705) — the partner authenticates with mTLS and the token is bound to the certificate. Stronger than either alone.

See `oauth2-and-oidc-threats.md` §6 for sender-constrained tokens.

### 3.2 Scoping the credential

Each partner credential is scoped:

- **To the partner's resources only.** Token's `tenant_id` claim points at the partner's tenant. Resource server filters by it.
- **To the partner's intended scope of operations.** Read-only credentials for partners that only consume; read-write only where required.
- **To the partner's expected source.** IP allow-list per partner (with caveats — partners change IPs, use proxies, share with other tenants).
- **To the partner's expected rate.** Per-partner rate limit (§6).
- **To the partner's expected hours.** Some partner integrations operate only during business hours; calls outside the window are anomalous.

### 3.3 Credential rotation

Every credential has a rotation procedure. Standard pattern:

- Partner generates / receives a new credential alongside the old one.
- Both work for a rotation window.
- Partner switches to the new credential.
- Partner confirms.
- Old credential revoked.

Procedure documented; rehearsed before incident; tested annually.

### 3.4 Credential revocation

Revocation must be possible per-partner, instantly:

- OAuth: revoke the client; AS refuses new tokens; tokens-in-flight expire by lifetime (so keep lifetimes short).
- API keys: mark the key revoked; gateway rejects.
- mTLS: revoke the certificate via CRL / OCSP; gateway checks.

Test revocation on a quarterly basis with a sandboxed partner.

---

## 4. Partner compromise — propagation and blast radius

The single most important question in multi-tenant API design: *if one partner is fully compromised, what is the blast radius?*

### 4.1 The Latitude / DXC 2023 pattern

Latitude Financial's breach was via a compromised employee credential at DXC Technology (a service provider). The attacker used the credential to access Latitude data. 14 million records exfiltrated. The trust radius was Latitude → DXC; the compromise was at DXC; the impact was at Latitude.

Lessons:

- Your partners' credentials are yours to lose. The threat model includes the partners.
- "Trusted partner" is not a security property. Trust must be reified as scoped credentials with bounded blast radius.
- A compromised partner with broad scope is indistinguishable from a malicious insider with broad scope.

### 4.2 The "one partner compromise = full exfiltration" anti-pattern

A platform with N partners using a shared "platform" credential, or with per-partner credentials that all have access to the entire customer database:

- One partner compromised → all partners' data exfiltrated.
- Detection at the credential level catches the volume, not the identity (one credential pulling all data is more suspicious than 200 credentials each pulling their data).
- Containment requires revoking the broad credential and reissuing scoped ones — expensive and disruptive.

The anti-pattern persists because per-partner scoping is harder to operate. The threat model should treat broad-scope partner credentials as a Critical-severity finding.

### 4.3 Blast-radius limiting designs

- **Per-partner data scope.** Partner A's credential reaches only data partnered with partner A. The relationship is in the data model (`customer_partner_link` table); the query filter respects it.
- **Per-partner credential isolation.** No shared credentials. Compromise of partner A doesn't impact partner B.
- **Per-partner rate / quota.** A compromised partner can extract their own data; rate limit bounds the speed.
- **Per-partner egress monitoring.** Mass extraction patterns trigger alerts (§6).
- **Audit of partner-side controls.** Especially for partners with elevated scope — contractual right to audit, evidence of MFA enforcement, evidence of credential rotation discipline.
- **Just-in-time access tokens** for high-sensitivity operations. The partner can't keep a long-lived token; each operation requires a fresh user-consent flow.

### 4.4 The customer-end compromise (Snowflake 2024 pattern)

In 2024, Mandiant UNC5537 compromised many Snowflake customer accounts. The credentials were stolen from customer-side infostealers (no MFA enforced on the Snowflake side at customer choice). The Snowflake platform was not breached; many of its customers were, in similar ways, at similar times.

The lesson for multi-tenant API design: customer-side credential hygiene matters because compromise there reaches you. Defences:

- **MFA enforcement option at the platform.** Customers can mandate MFA on all logins; the platform enforces it.
- **Compromised-credential detection.** Sign-ins from new IPs / countries / unusual patterns trigger step-up authentication.
- **Anomaly detection at the per-customer credential level.** Patterns of access that don't match prior behaviour.
- **Conditional access policies.** IP allow-list per customer; device-trust per customer; time-window per customer.

---

## 5. Tenant-scoped data access patterns

### 5.1 The fundamental rule

Every data access expression is parameterised by the authenticated tenant. The application *never* constructs a query that reads or writes across tenants except in explicitly-marked administrative contexts.

```python
# BAD — caller-controlled tenant
def get_order(order_id, tenant_id):
    return db.query("SELECT * FROM orders WHERE id = %s AND tenant_id = %s", order_id, tenant_id)

# OK — server-controlled tenant
def get_order(order_id, principal):
    return db.query("SELECT * FROM orders WHERE id = %s AND tenant_id = %s", order_id, principal.tenant_id)

# Better — RLS-enforced
def get_order(order_id, principal):
    with db.connection(role=principal.tenant_role) as conn:
        return conn.query("SELECT * FROM orders WHERE id = %s", order_id)
        # RLS in Postgres adds the tenant filter
```

### 5.2 Aggregation and analytics across tenants

Sometimes aggregation is legitimate — internal analytics, billing, fraud detection across tenants. Design:

- **Separate read paths.** The analytics service has its own database role / replica with cross-tenant read permission. It's not reachable from the partner-facing API.
- **No partner-facing aggregation endpoints.** A partner who asks for cross-tenant data should be denied by design. Internal users with aggregation needs use a separate interface, with elevated authentication.
- **Aggregation outputs are inputs to internal flows.** If aggregation feeds back into per-tenant endpoints, the join boundary is a trust-boundary crossing — model it.

### 5.3 Caching tenant-scoped data

Every cache key includes the tenant identifier. Cache poisoning across tenants is a frequent bug. Cache invalidation on tenant deletion is a frequent oversight.

### 5.4 Search across tenants

Full-text search indices typically span all tenants for storage efficiency. Per-query filtering by tenant is mandatory. ElasticSearch / OpenSearch / Solr support per-query filters; the application must always set them. Test that a query without the tenant filter returns nothing (or fails closed).

---

## 6. Per-tenant rate limiting, quotas, anomaly detection

### 6.1 Per-tenant rate limits

A global rate limit is a noisy-neighbour disaster: one heavy tenant consumes the global budget, others get rate-limited. The default in multi-tenant SaaS is per-credential / per-tenant rate limit.

Tiered patterns:

- **Per-credential limit.** Tenant A's credential allows X requests per minute.
- **Per-tenant aggregate limit.** Sum across all credentials issued to tenant A's organisation. Prevents tenant A from getting around per-credential limits by issuing many.
- **Per-endpoint limit.** Expensive endpoints have lower limits per credential.
- **Burst tolerance.** Token-bucket scheme allows short bursts; sustained rate enforced.
- **Soft vs hard limits.** Soft limit warns; hard limit rejects. Both visible to the tenant (response headers: `X-RateLimit-Remaining`, `X-RateLimit-Reset`).

### 6.2 Per-tenant quotas

Quotas constrain consumption over longer windows (daily / monthly):

- API calls per month per tier.
- Data egress GB per month.
- AI inference tokens per month.
- Third-party-paid resources (SMS, e-mail, biometric checks) per month.

Quotas are the financial control for Denial of Wallet — see `owasp-api-top10.md` §4 (API4).

### 6.3 Per-tenant anomaly detection

The anomaly baseline is per-credential, not global. A credential that suddenly retrieves 10x its baseline at 3am from a new IP is anomalous; the same volume from a high-tier credential during business hours is not.

Signals:

- **Volume per window.** Sudden spike vs trailing 30-day baseline.
- **Source IP / ASN.** Sudden change in source IP or ASN ranges.
- **Time-of-day pattern.** Calls outside the credential's historical hours.
- **Endpoint mix.** A credential that historically called `GET /v1/orders` now calling `GET /v1/users/all`.
- **Failure rate.** Sudden rise in 4xx — could indicate enumeration / probing.
- **Geographic patterns.** Calls from new countries.

Each signal is per-credential. Aggregating into a "platform health" view is for operations; the per-credential view is for security.

### 6.4 Per-tenant business-flow abuse

OWASP API6:2023 *Unrestricted Access to Sensitive Business Flows* manifests in multi-tenant context as: a single partner running a business flow at a volume the platform didn't budget for. Examples:

- A partner running 10,000 customer-lookup queries per day where the average partner runs 100.
- A partner exercising the "create new tenant" flow 200 times in an hour.
- A partner exercising the "issue API key" flow at unusual rates.

Defences: per-partner business-flow limits separate from per-partner rate limits; alerting on business-flow exhaustion; rate-limited approval queues for high-impact business flows.

---

## 7. Onboarding and offboarding partners

### 7.1 Onboarding

The onboarding flow is the inception of trust. Threats:

- **Insufficient identity verification.** A "partner" registers; you issue credentials; they're a fraud actor.
- **Excessive default scope.** New partner gets read-write on everything because configuring scope is hard.
- **Default-shared credential.** New partner is issued the same credential as everyone (the "platform" credential anti-pattern from §4).
- **Missing contractual basis.** No DPA, no SLA, no security-control declaration.

Defences:

- Identity-verify the partner organisation (registered business, beneficial-owner check, sanctions screening).
- Issue minimum-scope credentials by default; expand on documented need.
- Per-partner credentials from day one.
- Contractual security clauses (audit rights, breach notification timelines, MFA enforcement).
- Onboarding test mode where the partner integrates against test data before reaching production.

### 7.2 Offboarding

The end of a partner relationship is a critical event. Threats:

- **Credential not revoked.** The partner's credentials remain valid post-termination.
- **Data not deleted.** Per-tenant data accumulates indefinitely; partners get a right-to-be-forgotten.
- **Webhook endpoints still configured.** Outbound webhooks continue firing to a partner's URLs.
- **Cross-references dangle.** Records reference the partner ID; the partner is no longer in the directory.

Defences:

- **Documented offboarding procedure.** Credential revocation → webhook deactivation → data retention reviewed → notification to internal stakeholders.
- **Quarterly review.** Every active partner credential reviewed for "still in use" status.
- **Automatic deactivation.** Credentials unused for 90 days are auto-suspended; partner notified.
- **Data retention policy.** Per-tenant data deleted on offboarding except where regulatory retention requires.

---

## 8. Multi-tenant logging, audit, and forensics

### 8.1 Per-tenant log scoping

Logs include the tenant identifier on every entry. This enables per-tenant forensics, per-tenant compliance reporting, per-tenant data export, and per-tenant deletion (right-to-be-forgotten obligations).

### 8.2 Per-tenant log access

Tenants may have a right to access their own logs. The log access path:

- Filters by tenant strictly (the dominant authorisation concern).
- Doesn't leak field-level information from other tenants in error messages or pagination metadata.
- Audit-trails the log access itself.

### 8.3 Cross-tenant audit retention

For incidents, the full log set must be queryable across tenants (you need to know *did this credential touch other tenants' data?*). The cross-tenant queries are an internal-only path, with elevated authentication, audit-trailed in turn.

### 8.4 Repudiation in partner integrations

A partner claims they didn't make a call. You have logs. The partner says the logs are spoofed (or that their credential was stolen). Defences:

- mTLS or asymmetric signing on partner calls — the call carries cryptographic proof of partner identity, not just a bearer token.
- Audit trail of credential issuance, rotation, and access — establishes the chain of custody for the credential.
- Audit access to logs themselves (the partner can't credibly claim you fabricated post-hoc).

---

## 9. STRIDE on a multi-tenant API

| STRIDE | Multi-tenant manifestation |
|---|---|
| **S**poofing | Partner credential theft (`oauth2-and-oidc-threats.md` §4.5); tenant-ID header injection bypassing JWT claim; subdomain spoofing; partner certificate theft |
| **T**ampering | Caller-controlled tenant ID in request body; mass assignment of tenant ID field (`rest-api-design-threats.md` §2); cross-tenant cache poisoning |
| **R**epudiation | Partner denies a call (no per-call cryptographic binding); missing tenant ID in log lines; shared credentials make accountability impossible |
| **I**nformation Disclosure | Cross-tenant data leak via BOLA at tenant scope (§2.1, `rest-api-design-threats.md` §1); aggregation endpoint reachable by partners; configuration leakage across tenants; cross-tenant inference via timing or response-size |
| **D**enial of Service | Noisy-neighbour without per-tenant rate limit; one partner exhausts shared queues; partner-triggered downstream costs (Denial of Wallet) |
| **E**levation of Privilege | Per-tenant role with cross-tenant reach (§4); BFLA at tenant scope (admin endpoints reachable by any tenant); SSRF from one tenant's request reaching another tenant's internal endpoint |

---

## 10. Cross-references

*Cross-references:*
- For the API extension orientation, see `api-security-overview.md`.
- For BOLA / BFLA / mass assignment / SSRF — each amplified at tenant scope — see `rest-api-design-threats.md`.
- For partner credential threat model (OAuth, mTLS, sender-constrained tokens), see `oauth2-and-oidc-threats.md` §6.
- For OWASP API Top 10 entries (API1, API4, API5, API6) interpreted at multi-tenant scope, see `owasp-api-top10.md` §4.
- For webhook design under multi-tenant constraints, see `webhook-security.md` §§7, 9.
- For consolidated mitigations (rate limit, quotas, gateway policy), see `api-mitigations.md` §§4, 8.
- For the partner-credential side at the cloud-IAM layer (federated identity, IRSA / Workload Identity in partner contexts), see `cloud-iam-and-identity.md` §3, §5.
- For incidents — Latitude 2023 (partner compromise); Optus 2022 (per-tenant data exposure); T-Mobile 2023 (BOLA at scale across tenants) — see `api-case-studies.md`.
- For STRIDE foundations, see `stride.md`.
- For account-lifecycle / partner-identity-verification fundamentals, see `domain-accounts-identity.md`.
- For the requirements frame (per-tenant requirements, partner-onboarding, regulatory overlay), see `requirements-cookbook.md` §§3, 6.
