# REST API Design — Threats

> Sources: OWASP REST Security Cheat Sheet (`cheatsheetseries.owasp.org/cheatsheets/REST_Security_Cheat_Sheet.html`, continuously updated; retrieved 2026-05-20); OWASP API Security Top 10 2023 (current edition; no 2024/2025/2026 release at retrieval, re-confirmed 2026-09-16); OWASP SSRF Cheat Sheet; Neil Madden, *API Security in Action* (Manning, 2020); James Kettle (PortSwigger) research on HTTP request smuggling, parameter pollution, and HTTP method override; Sam Sanoop, Inon Shkedy *API Penetration Testing*; Capital One 2019 SSRF post-incident analyses; Twitter 2022 disclosures.
<!-- Audited 2026-05-20: OWASP REST Security Cheat Sheet and OWASP API Top 10 2023 verified current per cheatsheetseries.owasp.org and owasp.org/API-Security/, retrieved 2026-05-20. -->
<!-- Audited 2026-09-16: OWASP API Top 10 2023 re-confirmed current (no 2026 edition) per owasp.org/API-Security/; REST Security Cheat Sheet unchanged; Capital One 2019 / Twitter 2022 / T-Mobile 2023 incident references are historical and immutable. Retrieved 2026-09-16. No content changes. -->

REST endpoints have a fixed shape: a verb, a path, a query string, headers, a body. The constraints make REST APIs easier to reason about than GraphQL's per-request schema. They also mean every REST endpoint's threat model can be enumerated systematically — and every recurring failure pattern has a known design fix.

This file is the REST-specific elicitation aid. It covers the failures that survive once authentication is correct (covered in `oauth2-and-oidc-threats.md`) and once the OWASP API Top 10 categorisation is mapped (covered in `owasp-api-top10.md`). Treat it as the design-review file for REST endpoints.

## Table of contents

1. BOLA — Broken Object Level Authorisation
2. Mass assignment and excessive data exposure (BOPLA)
3. BFLA — Broken Function Level Authorisation
4. SSRF in API parameters
5. HTTP parameter pollution
6. Content-type confusion
7. HTTP method override and verb tampering
8. HTTP request smuggling at the edge
9. Path traversal and response splitting in path / header parameters
10. STRIDE on a REST endpoint
11. Cross-references

---

## 1. BOLA — Broken Object Level Authorisation

The dominant REST API failure. The endpoint authenticates the caller and accesses an object by ID, but never checks the authenticated caller is permitted access to that specific object.

### 1.1 The recurring failure shape

```
GET /api/v1/orders/{orderId}

Handler:
  user_id = jwt.user_id
  order = db.query("SELECT * FROM orders WHERE order_id = ?", orderId)
  return order
```

The query filters by `order_id` only — no `WHERE user_id = ?`. Any authenticated caller can read any order by ID.

The failure persists in many variants:

- **UUIDs are not authorisation.** A common defence: "we use UUIDs so attackers can't guess IDs." Attackers don't have to guess. UUIDs appear in URL paths, screenshots, support tickets, log files, third-party integrations, and leaks. Once one ID is known, the endpoint is BOLA-vulnerable.
- **Sequential IDs make exploitation trivial.** When IDs are auto-incrementing integers, BOLA enables full-database enumeration (T-Mobile 2023, USPS 2018 patterns — see `api-case-studies.md`).
- **Encoded IDs are not authorisation.** Base64-encoded numeric IDs, hashids, signed-but-not-validated tokens — all break the same way.
- **Nested resources.** `GET /api/v1/orgs/{orgId}/users/{userId}` — checking `userId` is owned by the caller, without checking `orgId`, lets a caller in org A read a user in org B if they share a global user ID.
- **Bulk endpoints.** `POST /api/v1/orders/bulk-fetch { "ids": [1, 2, 3, ...] }` where the per-ID check is missing and the bulk wrapper is the only check.
- **Search endpoints.** `GET /api/v1/orders?customer_id=X` where the customer_id filter is parameter-controlled — an attacker can search across any customer.
- **Indirect references.** `POST /api/v1/orders { "shipping_address_id": 1234 }` — the caller specifies an address ID that should belong to them; if the server doesn't check, it leaks (or worse, ships orders to) addresses belonging to other users.

### 1.2 Design defences

- **Deny by default.** Every endpoint that takes an object identifier must authorise the (caller, object) pair before access. Authorisation is not optional middleware; it is a precondition for the handler to run.
- **Scope queries to the principal.** Every query should include a `WHERE` clause that restricts to the caller's scope: `WHERE user_id = $caller_user_id` (single tenant), `WHERE tenant_id = $caller_tenant_id` (multi-tenant), `WHERE org_id IN (caller's accessible orgs)`. The application code constructs the predicate; never trust the caller-supplied identifier as the only filter.
- **Object capability pattern.** Issue references to objects as opaque, unforgeable tokens (signed, scoped, time-bound). The caller presents the token; the server validates and resolves it. Tokens bind the holder to the object.
- **Test coverage.** Every endpoint with an object identifier needs a test for (authorised access succeeds, unauthorised access fails, missing token fails). Without the negative test, the regression that introduces BOLA passes CI.
- **Static analysis.** Lint rules that flag queries lacking a `WHERE` clause on the principal's scope. Imperfect, but catches the common case.
- **Per-tenant database isolation.** For multi-tenant SaaS, consider per-tenant schemas / databases / row-level security in Postgres — the database refuses cross-tenant queries (see `multi-tenant-and-partner-api-threats.md` §5).

---

## 2. Mass assignment and excessive data exposure (BOPLA)

OWASP API3:2023 *Broken Object Property Level Authorisation* merged the 2019 categories *Excessive Data Exposure* (read side) and *Mass Assignment* (write side). Both stem from the same root: the server doesn't distinguish, per property, what the caller is allowed to see or modify.

### 2.1 Excessive data exposure (read side)

The handler returns the full database row when the client needs three fields. Twitter 2022 was a field-level information-disclosure incident on a misconfigured endpoint. Peloton 2021 returned PII fields (weight, age, gender, birthday) that the UI didn't show but the API did.

The recurring pattern: the response is the ORM object serialised to JSON. The serialiser includes every field. The UI filters in the browser.

**Design fix.** Define explicit response DTOs (Data Transfer Objects) per endpoint. The DTO names every field that goes out. New ORM fields don't leak; they have to be added to the DTO explicitly. Frameworks that support response schemas (FastAPI / Pydantic, Spring with `@JsonView`, .NET with explicit DTOs, OpenAPI-generated types) enforce this at the type level.

### 2.2 Mass assignment / over-posting (write side)

The handler accepts a JSON body and binds the incoming fields to the ORM object. The ORM object has a field the API didn't intend to expose for writes (`is_admin`, `role`, `tenant_id`, `created_at`, `password_hash`). A crafted body sets it.

```
POST /api/v1/users
{ "name": "alice", "email": "...", "is_admin": true }
```

In ASP.NET MVC the historical default was full property binding; in Rails (early versions) `attr_accessible` had to be opted into; Django's `ModelForm` similarly. Modern frameworks default safer but the pattern still appears.

**Design fix.** Define explicit input DTOs / serializers per endpoint. List the writable fields explicitly. Don't reuse the ORM model class as the API input class. For `PATCH` semantics, distinguish "field not provided" from "field set to null" — JSON Merge Patch (RFC 7396) and JSON Patch (RFC 6902) make this explicit.

### 2.3 Field-level authorisation in mixed-role responses

Some fields should be visible only to certain roles. A `User` resource may include `is_admin` (everyone), `email` (the owner and admins), `password_hash` (no one — never), `internal_notes` (admins only). Per-field authorisation is needed. Per-role DTOs are the simplest design (admin-DTO returns `internal_notes`; user-DTO does not).

---

## 3. BFLA — Broken Function Level Authorisation

OWASP API5:2023. The endpoint authenticates the caller and accesses a sensitive function (admin-only, partner-only, internal-only), but never checks the caller's role.

### 3.1 The recurring failure shape

```
DELETE /api/v1/users/{userId}   ← intended admin-only
PATCH  /api/v1/users/{userId}/role   ← intended admin-only
GET    /api/v1/admin/audit-log   ← intended admin-only
```

The handlers do whatever the URL suggests, with no role check, on the assumption that the UI hides the path. The path is not hidden — it's in the JavaScript bundle, in the OpenAPI schema, in the proxy logs. Anyone can call it.

Variants:

- **Path-based assumption.** `/admin/*` paths are protected; `/api/v1/users/{id}/role` is not, despite doing the same thing.
- **Verb-based assumption.** `GET` is fine for everyone; `DELETE` must be admin. But `DELETE` lacks the role check, and the framework's CSRF defence (which only fired for `POST`) was the only barrier.
- **Inconsistent decoration.** Half the methods in a controller have `@require_role("admin")`; one new method doesn't.
- **Internal-only assumption.** "We only call this from the back-office, so we don't need auth." The back-office talks to the same API the public uses; the endpoint is reachable from anywhere.

### 3.2 Design defences

- **Default-deny on every endpoint.** Annotate every endpoint with the required role / scope. Endpoints without an annotation fail closed. Frameworks like Spring Security, ASP.NET Core authorisation policies, FastAPI dependencies support this.
- **Separate admin surface.** Where admin functions are a small set, host them on a different sub-domain or gateway path with stricter authentication (mTLS, IP allow-list, hardware-key MFA on the calling user). Reduces blast radius if BFLA still slips through.
- **Test coverage with role variation.** Every endpoint tested with (admin, regular user, anonymous) and the expected result asserted.
- **Audit the OpenAPI schema.** The schema lists every endpoint. Review it for endpoints that should be admin-only and have no `security:` requirement.

---

## 4. SSRF in API parameters

OWASP API7:2023 *Server Side Request Forgery*. The API accepts a URL or hostname parameter and fetches it server-side. The fetch runs from the API host's network position — typically inside the cloud VPC, with reach to the Instance Metadata Service (IMDS), to internal admin consoles, to internal databases.

### 4.1 The recurring failure shape

```
POST /api/v1/webhooks
{ "callback_url": "http://169.254.169.254/latest/meta-data/iam/security-credentials/" }

POST /api/v1/images/from-url
{ "url": "http://internal-admin.svc.cluster.local/" }

POST /api/v1/oembed
{ "url": "file:///etc/passwd" }
```

The high-impact target on AWS is the Instance Metadata Service (Capital One 2019). On Kubernetes / Cloud Run / Cloud Functions, the equivalent metadata endpoints. On any cloud, internal-only management consoles.

### 4.2 Variants worth eliciting

- **Redirect-followed SSRF.** The API validates the initial URL against an allow-list, then follows a `302 Location: http://169.254.169.254/` redirect. Either re-validate on redirect or set the HTTP client to refuse redirects.
- **DNS-rebinding SSRF.** The API validates the URL against an allow-list by hostname. An attacker controls a DNS record that resolves to a public IP at validation time and to `169.254.169.254` at fetch time. Resolve DNS once and use the resulting IP for both validation and the fetch.
- **Scheme-based SSRF.** The API allows `http://` and `https://` but the URL parser accepts `gopher://`, `dict://`, `file://`, `ldap://`. Each scheme has its own attack surface (`gopher://` can craft arbitrary TCP payloads to internal services). Allow-list the scheme.
- **IPv6 SSRF.** IPv4 allow-list misses `[::1]`, `[fe80::]`, `[::ffff:169.254.169.254]`. Validate both address families.
- **CSV / spreadsheet SSRF.** A spreadsheet with `=WEBSERVICE("http://internal/")` imported by an API parser that respects formula evaluation. Disable formula evaluation in CSV / XLSX importers.
- **PDF / HTML processor SSRF.** PDF generators that follow external URL references; HTML-to-image renderers (Puppeteer, Playwright) that fetch external resources. Treat the renderer as an SSRF surface.
- **XXE (XML External Entities).** Adjacent to SSRF: an XML parser that resolves external entities can fetch arbitrary URLs. Disable external-entity resolution.

### 4.3 Design defences

- **Allow-list of permitted hosts** (not deny-list of bad ones). A deny-list of `169.254.169.254` misses every other internal address; an allow-list of `partner-api.example.com` is precise.
- **DNS resolution before validation.** Resolve once, then check the resulting IP against the allow-list, then fetch by IP with `Host:` header. Defeats DNS-rebinding.
- **Block private IP ranges at the egress proxy.** RFC 1918 (10/8, 172.16/12, 192.168/16), RFC 6890 reserved, link-local (169.254/16), loopback (127/8), IPv6 equivalents. The application code's allow-list is a check; the egress proxy is the backstop.
- **Hop limit on IMDS.** Cloud-specific: AWS IMDSv2 enforced with `--http-put-response-hop-limit 1` makes container-side SSRF unable to reach the instance metadata service (the response can't traverse the container network namespace). On EKS, this is the default behaviour with IRSA — `cloud-iam-and-identity.md` §4.
- **Separate network namespace** for outbound-fetching code. Run the URL-fetching code as a Lambda or a container with no network reach into the VPC.
- **Refuse following redirects** unless explicitly required; if required, re-validate every hop.
- **Refuse non-HTTP(S) schemes**; refuse content-type that isn't expected (don't fetch `text/html` when expecting `image/jpeg`).

---

## 5. HTTP parameter pollution

The same parameter name appears multiple times in a request. Different layers handle it differently:

```
GET /api/v1/orders?status=open&status=closed
```

- Most modern frameworks take the *last* value.
- Some take the *first*.
- Some take the *array*.
- Some join with a comma.
- The WAF / gateway might apply rules to one occurrence; the application might use a different one.

The threat: a WAF rule that blocks `status=admin` is bypassed by `status=user&status=admin` where the WAF inspects the first and the app uses the second. Authorisation checks that look at the first parameter occurrence and queries that use the last. Audit-log entries that record one occurrence and execution paths that use another.

Defences:

- **Reject duplicate parameter names** at the framework / gateway layer. Where duplicates are legitimate (`tags=red&tags=blue` for arrays), declare them explicitly in the schema.
- **Schema-first validation.** OpenAPI 3 declares whether each parameter is scalar or array; tools like `express-openapi-validator`, `connexion`, `FastAPI` enforce the schema.
- **Same parser at WAF and at app.** If the WAF and the app disagree about parsing, attackers exploit the disagreement. Where the WAF is enforcing, configure it to reject anything that doesn't roundtrip identically.

---

## 6. Content-type confusion

The handler dispatches on `Content-Type`. Threats:

- **Wrong content type accepted.** A JSON-only endpoint accepts `Content-Type: text/xml` and dispatches to an XML parser (XXE risk). Reject unexpected content types with `415 Unsupported Media Type`.
- **`Content-Type` ignored.** The handler parses based on the body shape, ignoring the header. A JSON-shaped body with `Content-Type: text/plain` slips past content-type-checking middleware.
- **Charset ambiguity.** `Content-Type: application/json; charset=utf-7` opens UTF-7 XSS pre-rendering — niche but real.
- **`multipart/form-data` size limits.** Without explicit limits, a multipart upload of many parts triggers parser DoS.
- **`text/plain` for sensitive endpoints.** Some browsers don't pre-flight CORS for `text/plain` POSTs — a CSRF surface against APIs that accept `text/plain`. Reject `text/plain` on sensitive endpoints.
- **Magic-byte mismatch.** Accept an upload as `image/jpeg` based on header; the file is actually a PDF with embedded malicious JS. Verify magic bytes / sniff content; never trust the header on untrusted uploads.

---

## 7. HTTP method override and verb tampering

Frameworks support method override via header or query parameter:

```
POST /api/v1/users/123
X-HTTP-Method-Override: DELETE
```

The handler routes as if it were `DELETE`. Threats:

- **Authorisation by verb.** Middleware authorises `POST` but not `DELETE`. The override bypasses.
- **CSRF defences by verb.** CSRF tokens required on state-changing verbs. The override turns a `POST` (CSRF-protected) into a `DELETE` (also CSRF-protected, presumably, but the middleware ran on the original `POST`).
- **WAF rules by verb.** WAF inspects `DELETE` requests; an override-tunnelled `DELETE` arrives as a `POST` and slips the rule.

**Defences.** Disable method override unless required. Where required, run authorisation *after* override resolution, not before. WAF inspects post-override.

Verb tampering generally: ensure each handler enforces the verb it expects. A handler reachable via `POST` and `GET` that only checks "is authenticated" on one and not the other has a BFLA gap.

---

## 8. HTTP request smuggling at the edge

When two HTTP layers parse the same request differently — typically a CDN / load balancer and the back-end — an attacker can craft a request that the front interprets as one request and the back interprets as two. The "second" request is smuggled, and inherits authentication / session context from a different user.

Smuggling techniques (James Kettle PortSwigger research):

- **CL.TE** (Content-Length / Transfer-Encoding): front uses CL, back uses TE.
- **TE.CL** (Transfer-Encoding / Content-Length): front uses TE, back uses CL.
- **TE.TE**: both honour TE but one obfuscates.
- **HTTP/2 → HTTP/1.1 downgrade smuggling**: HTTP/2 to the CDN, HTTP/1.1 to the origin; CRLF in HTTP/2 headers becomes new HTTP/1.1 requests.

Impact: a smuggled request can poison the cache, hijack the next legitimate user's session, or bypass authentication that ran on the visible request.

**Defences.** Use a single HTTP server in front of the application; if a CDN is in place, ensure HTTP/2 end-to-end or strict HTTP/1.1 conformance. Reject ambiguous requests (both `Content-Length` and `Transfer-Encoding`). Apply normalisation at the edge. PortSwigger's request-smuggling research has the catalogue.

This is largely an infrastructure concern, but it manifests at the API layer because the smuggled request is an API request. Treat it as a design concern for any team with their own CDN-to-origin path.

---

## 9. Path traversal and response splitting in path / header parameters

### 9.1 Path traversal

An endpoint accepts a path parameter used in a filesystem path or S3 key:

```
GET /api/v1/files/{filename}

Handler:
  return open(os.path.join("/data", filename)).read()
```

`filename=../../../etc/passwd` traverses out. Defences: reject `..` and `/` in path parameters; resolve the path and verify the canonical path is under the allowed prefix; prefer opaque IDs over user-controlled paths.

### 9.2 Response splitting / header injection

An endpoint reflects a parameter into a response header:

```
Location: https://example.com/?next={next_param}
```

`next_param=foo\r\nSet-Cookie: ...` injects extra headers. Defences: reject `\r` and `\n` in header values; use a hardened HTTP library that does this by default; URL-encode reflected values.

### 9.3 Open redirector in API responses

API endpoints that return redirects (`POST /api/v1/auth/callback`) that allow attacker-controlled `redirect_uri` values become open redirectors — see `oauth2-and-oidc-threats.md` §4 (RFC 9700 §4.1 / §4.11). Exact-string match the redirect target against an allow-list.

---

## 10. STRIDE on a REST endpoint

The full per-element walk for a typical REST endpoint:

| Element | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| **Request body** | Token theft via TLS misconfig | Mass assignment | Missing audit on `PATCH` / `PUT` | Body logged with PII | Oversized payload DoS | Body fields elevate role |
| **Path parameter `{id}`** | — | Path traversal | Audit gap on ID | BOLA leak by ID | Bulk ID amplification | BOLA — full enumeration |
| **Query parameter** | — | Parameter pollution | Audit captures one of multiple values | Reflected in error / logs | Cost-amplifying `?limit=999999999` | Authorisation bypass via duplicate name |
| **`Authorization` header** | Token forgery | Token tampering | Log without principal | Token logged | Token-validation CPU | Bearer-replay |
| **Other headers** | `Host` header injection | Header injection | — | Server fingerprinting | Header processing DoS | Header-based auth bypass (`X-User-Id`) |
| **Response body** | — | — | — | Excessive data exposure | Large response amplification | Property-level over-exposure (admin fields) |
| **Response headers** | — | Response splitting | — | Verbose error / internal hostnames | — | — |
| **Outbound fetch (if any)** | URL spoofing | URL tampering | Outbound fetch unlogged | SSRF — IMDS | Outbound flood | SSRF — elevation via internal services |

The walk is exhaustive enough for a small endpoint and serves as a workshop scaffold for a complex one.

---

## 11. Cross-references

*Cross-references:*
- For the API extension orientation, see `api-security-overview.md`.
- For OWASP API Top 10 entries (API1 BOLA, API3 BOPLA, API5 BFLA, API7 SSRF) summary, see `owasp-api-top10.md` §4.
- For OAuth / JWT validation upstream of the REST handlers, see `oauth2-and-oidc-threats.md`.
- For GraphQL analogues of BOLA, mass assignment, see `graphql-threats.md` §§5, 6.
- For webhook-specific SSRF (outbound), see `webhook-security.md` §3.
- For multi-tenant scoping in queries, see `multi-tenant-and-partner-api-threats.md` §5.
- For consolidated mitigations (rate limit, schema validation, gateway rules, contract testing), see `api-mitigations.md`.
- For STRIDE foundations, see `stride.md`.
- For incidents — T-Mobile, USPS, Peloton, Optus (all BOLA / BOPLA); Capital One (SSRF) — see `api-case-studies.md`.
- For the Shostack 7-point API checklist, see `processing-and-validation.md` §7.3.
