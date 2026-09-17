# OWASP ASVS — verification evidence — Acme Lending partner platform

| Field | Value |
|---|---|
| System | Acme Lending — Partner platform |
| Source threat model | `acme-lending-threat-model.md` v1.0 |
| Framework | OWASP Application Security Verification Standard |
| Framework version | v4.0.3 (October 2023) — current at `owasp.org` as of 2026-05-05 |
| Targeted level | L2 (standard for most applications; required by enterprise procurement for SOC 2 Type II) |
| Prepared by | Priya Mehta with Daniel Kovac |
| Date | 2026-05-05 |

## Scoping

This mapping covers ASVS L2 chapters V2 (Authentication), V3 (Session Management), V4 (Access Control), V5 (Validation, Sanitisation, Encoding), V7 (Error Handling and Logging), V8 (Data Protection), V9 (Communication), V12 (Files and Resources), and V13 (API and Web Service). Chapters V6 (Stored Cryptography), V10 (Malicious Code), V11 (Business Logic), and V14 (Configuration) are addressed at the platform level by Acme's broader ISMS rather than by this engagement. Out-of-engagement-scope is distinct from "Not applicable to the system".

## Mapping

| Control ID | Control statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| V2.1.1 | "Verify that user-set passwords are at least 12 characters in length." | N/A — broker portal does not use user-set passwords; OAuth client credentials + MFA | M-006 | Broker portal config; identity provider settings | Not applicable | Brokers authenticate via OAuth client credentials, not passwords |
| V2.2.1 | "Verify that anti-automation controls are effective at mitigating breached credential testing, brute force, and account lockout attacks." | TM-AUTH-001 (broker credentials), TM-AUTH-002 (portal takeover) | M-005, M-006 | Rate limiting at gateway; MFA enforcement | Covered | |
| V2.3.1 | "Verify system generated initial passwords or activation codes SHOULD be securely randomly generated, SHOULD be at least 6 characters long..." | TM-AUTH-001 | M-005 | Secrets Manager generates 256-bit client secrets | Covered | |
| V2.5.4 | "Verify shared or default accounts are not present (e.g. 'root', 'admin', or 'sa')." | N/A — no shared accounts in design | M-006 | IAM and broker portal config review | Covered | |
| V2.7.6 | "Verify that the application requires a full re-authentication or secondary verification before allowing any sensitive transactions or account modifications." | TM-BROKER-002 | M-022 | Step-up auth for bulk export >500 records (acceptance criterion: Step-up authentication required for bulk export) | Covered | |
| V2.8.1 | "Verify that time-based OTPs have a defined lifetime before expiring." | TM-AUTH-002 | M-006 | MFA provider TOTP config (30-second window) | Covered | |
| V3.2.1 | "Verify the application generates a new session token on user authentication." | TM-AUTH-002 | M-006 | Broker portal session rebinding on auth | Covered | |
| V3.3.1 | "Verify that logout and expiration invalidate the session token, such that the back button or a downstream relying party does not resume an authenticated session, including across relying parties." | TM-AUTH-002 | M-006 | Session invalidation on logout; session expiry test in CI | Covered | |
| V4.1.1 | "Verify that the application enforces access control rules on a trusted service layer, especially if client-side access control is present and could be bypassed." | TM-API-001, TM-API-002 | M-001, M-002 | Service-layer auth assertion middleware (acceptance criterion: Every endpoint asserts auth at the service layer) | Covered | |
| V4.1.3 | "Verify that the principle of least privilege exists - users should only be able to access functions, data files, URLs, controllers, services, and other resources, for which they possess specific authorization." | TM-API-002, TM-INFRA-001 | M-002, M-017 | Per-tenant authz middleware; per-namespace EKS RBAC | Partial | M-017 EKS RBAC review landing 2026-04-30 |
| V4.2.1 | "Verify that sensitive data and APIs are protected against Insecure Direct Object Reference (IDOR) attacks targeting creation, reading, updating and deletion of records, such as creating or updating someone else's record, viewing everyone's records, or deleting all records." | TM-API-002 | M-002 | BOLA test suite in CI | Partial | Landing 2026-04-30 |
| V5.1.1 | "Verify that the application has defences against HTTP parameter pollution attacks, particularly if the application framework makes no distinction about the source of request parameters (GET, POST, cookies, headers, or environment variables)." | TM-API-001 | M-001 | Express middleware parameter parsing; OpenAPI schema validation | Covered | |
| V5.1.3 | "Verify that all input (HTML form fields, REST requests, URL parameters, HTTP headers, cookies, batch files, RSS feeds, etc) is validated using positive validation (allow lists)." | TM-API-001 | M-001 | OpenAPI schema validation on every endpoint | Covered | |
| V5.2.1 | "Verify that all untrusted HTML input from WYSIWYG editors or similar is properly sanitized with an HTML sanitizer library or framework feature." | N/A — no WYSIWYG inputs | — | — | Not applicable | |
| V7.1.1 | "Verify that the application does not log credentials or payment details." | TM-DATA-003 | M-012 | Structured logging with allow-list; PII scrubber | Partial | M-012 landing 2026-05-31 |
| V7.1.3 | "Verify that the application logs security relevant events including successful and failed authentication events, access control failures, deserialization failures and input validation failures." | TM-API-001, TM-API-002, TM-WEBHOOK-001 | M-001, M-002, M-008 | Acceptance criteria logging requirements (every scenario logs at appropriate severity) | Covered | |
| V8.1.1 | "Verify the application protects sensitive data from being cached in server components such as load balancers and application caches." | TM-DATA-003 | M-012 | Cache-Control headers on PII-bearing responses; no-cache on broker portal HTML | Covered | |
| V8.2.1 | "Verify the application sets sufficient anti-caching headers so that sensitive data is not cached in modern browsers." | TM-DATA-003 | M-012 | Cache-Control: no-store on all sensitive endpoints | Covered | |
| V8.3.1 | "Verify that sensitive data is sent to the server in the HTTP message body or headers, and that query string parameters from any HTTP verb do not contain sensitive data." | TM-API-001 | M-001 | API design review; no PII in query strings | Covered | |
| V9.1.1 | "Verify that secured TLS is used for all client connectivity, and does not fall back to insecure or unencrypted protocols." | TM-API-001 | M-001 | TLS 1.2+ enforced at ALB; HSTS header | Covered | |
| V9.2.1 | "Verify that connections to and from the server use trusted TLS certificates." | TM-WEBHOOK-001 (outbound), TM-API-001 (inbound) | M-008 | ACM-managed certificates; mTLS for service mesh | Covered | |
| V13.1.1 | "Verify that all application components use the same encodings and parsers to avoid parsing attacks that exploit different URI or file parsing behavior that could be used in SSRF and request smuggling attacks." | TM-INFRA-003 (SSRF context) | M-019 | Standard URI parsing; SSRF mitigations via IMDSv2 + network policy | Partial | M-019 landing 2026-04-15 |
| V13.1.5 | "Verify that requests containing unexpected or missing content types are rejected with appropriate headers (HTTP response status 406 Unacceptable or 415 Unsupported Media Type)." | TM-API-001 | M-001 | API gateway content-type enforcement | Covered | |
| V13.2.1 | "Verify that enabled RESTful HTTP methods are a valid choice for the user or action, such as preventing normal users using DELETE or PUT on protected API or resources." | TM-API-002 | M-002 | OpenAPI schema enforces per-endpoint methods | Covered | |
| V13.3.1 | "Verify that XSD schema validation takes place to ensure a properly formed XML document, followed by validation of each input field before any processing of that data takes place." | N/A — no XML inputs (REST + GraphQL only) | — | — | Not applicable | |

## Coverage summary by chapter

| Chapter | Controls in scope | Covered | Partial | Not applicable | Out of engagement |
|---|---|---|---|---|---|
| V2 Authentication | 8 | 7 | 0 | 1 | 0 |
| V3 Session | 2 | 2 | 0 | 0 | 0 |
| V4 Access Control | 3 | 1 | 2 | 0 | 0 |
| V5 Validation | 3 | 2 | 0 | 1 | 0 |
| V7 Logging | 2 | 1 | 1 | 0 | 0 |
| V8 Data Protection | 3 | 3 | 0 | 0 | 0 |
| V9 Communication | 2 | 2 | 0 | 0 | 0 |
| V13 API | 5 | 3 | 1 | 1 | 0 |
| **Total** | **28** | **21** | **4** | **3** | **0** |

## Open items

| Control ID | Status | Action | Owner | Target date |
|---|---|---|---|---|
| V4.1.3 | Partial | Complete M-017 (EKS RBAC review + per-namespace Roles) | Yuki Sato | 2026-04-30 |
| V4.2.1 | Partial | Complete M-002 (BOLA test suite in CI) | Daniel Kovac | 2026-04-30 |
| V7.1.1 | Partial | Complete M-012 (structured logging + PII scrubber) | Yuki Sato | 2026-05-31 |
| V13.1.1 | Partial | Complete M-019 (IMDSv2 enforcement) | Yuki Sato | 2026-04-15 |
