# OAuth 2.0, OIDC, and JWT — Threats and Mitigations

> Sources: **RFC 6749** OAuth 2.0 Authorization Framework (October 2012); **RFC 6819** OAuth 2.0 Threat Model and Security Considerations (January 2013); **RFC 9700** OAuth 2.0 Security Best Current Practice (BCP 240, January 2025); **RFC 7636** PKCE (September 2015); **RFC 9449** OAuth 2.0 Demonstrating Proof of Possession (DPoP) (September 2023); **RFC 8705** OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens (February 2020); **RFC 7519** JSON Web Token (JWT) (May 2015); **RFC 8725** JSON Web Token Best Current Practices (BCP 225, February 2020); **RFC 7515 / 7516 / 7517 / 7518** JOSE specifications; **OAuth 2.1** Internet-Draft (`datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/`) — draft-ietf-oauth-v2-1-16 (3 September 2026) at retrieval; **RFC 10017** OAuth 2.0 for Browser-Based Applications (BCP 212, August 2026); **OIDC Core 1.0** incorporating errata set 2 (`openid.net/specs/openid-connect-core-1_0.html`, 15 December 2023); Neil Madden, *API Security in Action* (Manning, 2020); Daniel Fett, Pedram Hosseyni, Ralf Küsters research on OAuth (FAPI, Mix-Up); IdentityServer / Duende documentation; Philippe De Ryck research on OAuth client security.
<!-- Audited 2026-05-20: OAuth 2.1 draft pinned to draft-ietf-oauth-v2-1-15 (2 March 2026); OIDC Core 1.0 dated to errata set 2 (15 December 2023); RFC references verified against datatracker.ietf.org, retrieved 2026-05-20. -->
<!-- Audited 2026-09-16: OAuth 2.1 draft advanced to draft-ietf-oauth-v2-1-16 (3 September 2026; WG milestone for IESG submission December 2026) per datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/; RFC 10017 OAuth 2.0 for Browser-Based Applications (BCP 212, August 2026) added per datatracker.ietf.org/doc/rfc10017/; RFC 9700 / 8725 / 9449 / 8705 / 7636 and OIDC Core errata set 2 unchanged. Retrieved 2026-09-16. -->

OAuth 2.0 and OIDC are the dominant API-authentication substrate. They are also a recurring source of high-impact breaches when the threat model is incomplete. RFC 6819 was the original threat model (January 2013). RFC 9700 (January 2025) supersedes it as the current Best Current Practice and adds attacks discovered since: mix-up, PKCE downgrade, authorisation-code injection, token leakage at the resource server, and clickjacking on the consent screen. This file is the API-extension's compact reference to both.

This file assumes familiarity with the OAuth 2.0 grant types (RFC 6749) and the OIDC Core flows. If you need that foundation, read RFC 6749 §1.3 (Authorization Grant) first. For account-lifecycle and authenticator-strength fundamentals upstream, see `domain-accounts-identity.md`.

## Table of contents

1. Why OAuth-shaped systems need their own threat model
2. The RFC 6819 threat model — verbatim section structure
3. RFC 9700 — current Best Current Practice (verbatim recommendations)
4. The OAuth attack catalogue
5. JWT threats — RFC 8725 BCP verbatim
6. PKCE, DPoP, mTLS-bound tokens
7. Grant-type selection — fit and threats
8. OIDC-specific threats
9. Refresh tokens, token rotation, sender-constraining
10. STRIDE on an OAuth-shaped system
11. Mitigations cross-walk and live sources

---

## 1. Why OAuth-shaped systems need their own threat model

The participants in an OAuth-shaped system multiply the attack surface compared to a single-trust-domain web app:

- **Resource Owner** — the user.
- **Client** — the application requesting access on the user's behalf. Public (mobile, SPA) or confidential (server-side, can keep a secret).
- **Authorization Server (AS)** — issues tokens; often an identity provider (Auth0, Okta, Entra ID, Cognito, Keycloak, custom).
- **Resource Server (RS)** — the API the client calls with the token.
- **User Agent** — typically a browser, occasionally a mobile in-app browser or a system browser.

Each pair forms a trust boundary with its own threats. The classical OWASP Top Ten focused on browser ↔ web-server. OAuth adds browser ↔ AS, browser ↔ client, client ↔ AS, client ↔ RS, AS ↔ RS, and the four-way binding among them. The recurring breach pattern is a token issued in one binding being usable in another (mix-up, audience confusion, token replay at the resource server).

**The OAuth-specific universal heuristic** sits inside the API-extension heuristics: *every token has a sender, an audience, a scope, and a lifetime — model each separately.* A token used outside its intended sender / audience / scope / lifetime is an impersonation.

---

## 2. The RFC 6819 threat model — verbatim section structure

RFC 6819 *OAuth 2.0 Threat Model and Security Considerations* (January 2013) catalogues threats by participant. Use the structure as an elicitation outline when modelling an OAuth-shaped system. Section numbers and titles are preserved verbatim per the RFC.

| Section | Title (verbatim) |
|---|---|
| 4.1 | Clients |
| 4.2 | Authorization Endpoint |
| 4.3 | Token Endpoint |
| 4.4 | Obtaining Authorization |
| 4.4.1 | Authorization code |
| 4.4.2 | Implicit Grant |
| 4.4.3 | Resource Owner Password Credentials |
| 4.4.4 | Client Credentials |
| 4.5 | Refreshing an Access Token |
| 4.6 | Accessing Protected Resources |

Within each section, the RFC enumerates threats then countermeasures. The IDs of individual threats (e.g. *"Threats on the Authorization Code"* under 4.4.1) are stable across the document. Quote section numbers when referring back.

RFC 6819 remains correct in its taxonomy. What has changed since 2013 is the catalogue of *new* attacks (mix-up, PKCE downgrade), the deprecation of the Implicit and Resource Owner Password Credentials grants, and the introduction of new defences (PKCE became mandatory, DPoP and mTLS-bound tokens arrived). RFC 9700 (next section) is the current operative document.

---

## 3. RFC 9700 — current Best Current Practice (verbatim recommendations)

**RFC 9700** (January 2025) supersedes RFC 6819 as the practical guidance for new OAuth deployments. Treat it as the canonical source. Section structure verbatim:

| Section | Title (verbatim) |
|---|---|
| 2 | Best Practices |
| 2.1 | Protecting Redirect-Based Flows |
| 2.1.1 | Authorization Code Grant |
| 2.1.2 | Implicit Grant |
| 2.2 | Token Replay Prevention |
| 2.2.1 | Access Tokens |
| 2.2.2 | Refresh Tokens |
| 2.3 | Access Token Privilege Restriction |
| 2.4 | Resource Owner Password Credentials Grant |
| 2.5 | Client Authentication |
| 2.6 | Other Recommendations |
| 3 | The Updated OAuth 2.0 Attacker Model |
| 4 | Attacks and Mitigations |
| 4.1 | Insufficient Redirection URI Validation |
| 4.2 | Credential Leakage via Referer Headers |
| 4.3 | Credential Leakage via Browser History |
| 4.4 | Mix-Up Attacks |
| 4.5 | Authorization Code Injection |
| 4.6 | Access Token Injection |
| 4.7 | Cross-Site Request Forgery |
| 4.8 | PKCE Downgrade Attack |
| 4.9 | Access Token Leakage at the Resource Server |
| 4.10 | Misuse of Stolen Access Tokens |
| 4.11 | Open Redirection |
| 4.12 | 307 Redirect |
| 4.13 | TLS Terminating Reverse Proxies |
| 4.14 | Refresh Token Protection |
| 4.15 | Client Impersonating Resource Owner |
| 4.16 | Clickjacking |
| 4.17 | Attacks on In-Browser Communication Flows |

### 3.1 Key normative recommendations (verbatim or near-verbatim)

The verbatim phrasing for the most consequential recommendations:

- **Redirect URI matching.** *"Authorization servers MUST utilize exact string matching except for port numbers in `localhost` redirection URIs of native apps."* (RFC 9700 §2.1 / §4.1)
- **PKCE — clients.** *"Public clients MUST use PKCE"*; for confidential clients PKCE is *"RECOMMENDED"*. PKCE method *"SHOULD"* be `S256` (not `plain`). PKCE challenge or OIDC `nonce` *"MUST be transaction-specific and securely bound to the client and the user agent"*. (RFC 9700 §2.1.1)
- **PKCE — authorization servers.** *"Authorization servers MUST support PKCE"* and *"MUST enforce the correct usage of `code_verifier` at the token endpoint"*. They *"MUST mitigate PKCE downgrade attacks by ensuring that a token request containing a `code_verifier` parameter is accepted only if a `code_challenge` parameter was present"*. (RFC 9700 §2.1.1 / §4.8)
- **Implicit grant.** *"Clients SHOULD NOT use the implicit grant (response type `token`) or other response types issuing access tokens in the authorization response."* Use response type `code` instead. (RFC 9700 §2.1.2)
- **Resource Owner Password Credentials grant.** *"The resource owner password credentials grant MUST NOT be used."* (RFC 9700 §2.4)
- **Sender-constrained access tokens.** *"Authorization and resource servers SHOULD use mechanisms for sender-constraining access tokens, such as mutual TLS for OAuth 2.0 or OAuth 2.0 Demonstrating Proof of Possession (DPoP), to prevent misuse of stolen and leaked access tokens."* (RFC 9700 §2.2.1)
- **Refresh tokens (public clients).** *"Refresh tokens for public clients MUST be sender-constrained or use refresh token rotation."* (RFC 9700 §2.2.2 / §4.14)
- **Authorization response transport.** *"Authorization responses MUST NOT be transmitted over unencrypted network connections."* (RFC 9700 §2.1)
- **Client authentication.** *"Authorization servers SHOULD enforce client authentication"*; prefer *"asymmetric cryptography"* (`private_key_jwt`, mTLS) over shared-secret. (RFC 9700 §2.5)

Cite RFC 9700 with section number, not paraphrase, when justifying a recommendation in a threat model.

### 3.2 What RFC 9700 changes for the design review

If your current implementation does any of the following, RFC 9700 says fix it:

- Issues access tokens in the authorisation response (implicit grant). Migrate to `response_type=code` with PKCE.
- Uses the Resource Owner Password Credentials grant for first-party apps. Migrate to authorisation code with PKCE in a system browser (mobile) or a server-side BFF (SPA).
- Pattern-matches redirect URIs (`https://app.example.com/callback/*`). Switch to exact-string matching.
- Doesn't enforce PKCE on the token endpoint. Add the binding.
- Has long-lived non-rotating refresh tokens for public clients. Rotate, or sender-constrain via DPoP / mTLS.
- Has bearer access tokens with long lifetimes and no sender constraint. Shorten lifetime; consider DPoP if the protected resource is high-value.

---

## 4. The OAuth attack catalogue

The named attacks worth knowing for design-time analysis. Cross-references to RFC 9700 §4 where applicable.

### 4.1 Authorisation Code Injection (RFC 9700 §4.5)

Attacker obtains a valid authorisation code (e.g. by intercepting a victim's redirect via a redirect-URI misconfiguration, or by social engineering) and presents it to a victim's authorised client to log in as the attacker — but with the victim's confused session state. **Mitigation:** PKCE. The token endpoint requires the original `code_verifier`, which the attacker doesn't have.

### 4.2 PKCE Downgrade Attack (RFC 9700 §4.8)

Attacker strips the `code_challenge` from the authorisation request. If the AS doesn't enforce that a `code_verifier` at the token endpoint requires a prior `code_challenge`, the attacker can bypass PKCE. **Mitigation:** the AS-side requirement that token requests with `code_verifier` must have had a `code_challenge`.

### 4.3 Mix-Up Attacks (RFC 9700 §4.4)

A client supporting multiple authorisation servers is tricked into sending an authorisation code (or token) intended for AS1 to AS2 (the honest AS) — typically via a phishing redirect. The client treats AS2's response as if it came from the trusted AS. Fett, Hosseyni, Küsters (2016) catalogued the attack. **Mitigation:** the `iss` parameter in the authorisation response (RFC 9207) lets the client verify the response came from the AS it expected. Also: per-AS redirect URIs.

### 4.4 Access Token Injection (RFC 9700 §4.6)

Attacker injects an access token (one they hold, perhaps phished) into a victim's session, so the victim's subsequent calls authenticate as the attacker. **Mitigation:** sender-constrained tokens (DPoP, mTLS) — the injected token doesn't match the victim's key/cert.

### 4.5 Refresh Token Theft (RFC 9700 §4.14)

Refresh tokens are long-lived. Stolen refresh tokens unlock the user's account until manually revoked. **Mitigation:** refresh token *rotation* (each use issues a new RT and invalidates the prior; AS detects replay of an invalidated RT and revokes the whole chain) or *sender-constraining* (DPoP, mTLS).

### 4.6 Access Token Leakage at the Resource Server (RFC 9700 §4.9)

The resource server logs the `Authorization` header, or replays it on an outbound call, or returns it in an error message. **Mitigation:** never log bearer tokens; redact in logging middleware; sender-constrain tokens so a leaked bearer alone is insufficient.

### 4.7 Open Redirection (RFC 9700 §4.11)

The AS or the client has an open redirector reachable as part of the redirect URI chain. Attacker uses it to exfiltrate codes / tokens via the `Referer` header. **Mitigation:** exact-string redirect URI matching; no open redirectors on the host where redirect URIs live.

### 4.8 Cross-Site Request Forgery on the Redirect (RFC 9700 §4.7)

Attacker initiates an OAuth flow with their own AS account; victim's browser completes it; the victim's client now considers the victim logged in *as the attacker*. **Mitigation:** the `state` parameter, bound to the user agent's session and verified on the redirect. (And PKCE, which binds the verifier to the same agent.)

### 4.9 Token Substitution / Audience Confusion

A token issued for service A is accepted by service B because B doesn't validate `aud`. Effectively, the token is a universal pass within the trust circle. **Mitigation:** every resource server validates `aud` against its own identifier. RFC 8725 §3.9 (audience validation) is the JWT-specific obligation.

### 4.10 Scope Creep / Over-Privileged Tokens (RFC 9700 §2.3)

A token is requested with broad scope, used for the narrow purpose, but persists and can be replayed against unrelated endpoints. **Mitigation:** narrowly-scoped tokens per resource server; short lifetimes; downscope at token-exchange time (RFC 8693).

### 4.11 Authorisation Server Compromise

If the AS is compromised, every token it has issued is suspect. **Mitigation:** AS hardening as a first-class identity-tier system; key rotation; revocation infrastructure; separate signing keys per environment.

### 4.12 Clickjacking on the Consent Screen (RFC 9700 §4.16)

The AS consent screen is framed by a malicious page that overlays a fake "Cancel" button on top of the real "Allow". **Mitigation:** `X-Frame-Options: DENY` or `Content-Security-Policy: frame-ancestors 'none'` on the AS consent endpoint.

---

## 5. JWT threats — RFC 8725 BCP verbatim

**RFC 8725** *JSON Web Token Best Current Practices* (BCP 225, February 2020). The verbatim §2 (threats) and §3 (best practices) section structure:

### 5.1 Threats (RFC 8725 §2 verbatim)

| Section | Title (verbatim) |
|---|---|
| 2.1 | Weak Signatures and Insufficient Signature Validation |
| 2.2 | Weak Symmetric Keys |
| 2.3 | Incorrect Composition of Encryption and Signature |
| 2.4 | Plaintext Leakage through Analysis of Ciphertext Length |
| 2.5 | Insecure Use of Elliptic Curve Encryption |
| 2.6 | Multiplicity of JSON Encodings |
| 2.7 | Substitution Attacks |
| 2.8 | Cross-JWT Confusion |
| 2.9 | Indirect Attacks on the Server |

### 5.2 Best Practices (RFC 8725 §3 verbatim)

| Section | Title (verbatim) |
|---|---|
| 3.1 | Perform Algorithm Verification |
| 3.2 | Use Appropriate Algorithms |
| 3.3 | Validate All Cryptographic Operations |
| 3.4 | Validate Cryptographic Inputs |
| 3.5 | Ensure Cryptographic Keys Have Sufficient Entropy |
| 3.6 | Avoid Compression of Encryption Inputs |
| 3.7 | Use UTF-8 |
| 3.8 | Validate Issuer and Subject |
| 3.9 | Use and Validate Audience |
| 3.10 | Do Not Trust Received Claims |
| 3.11 | Use Explicit Typing |
| 3.12 | Use Mutually Exclusive Validation Rules for Different Kinds of JWTs |

### 5.3 The named JWT failures

- **`alg: none` accepted.** The validator accepts a JWT with `alg: none` and treats the unsigned token as valid. RFC 8725 §3.1: validate `alg` against an expected algorithm; never trust the JWT-header-supplied `alg` alone.
- **Algorithm confusion (key confusion).** Validator configured to accept both RS256 and HS256. Attacker submits a JWT signed with `HS256` using the public RSA key as the HMAC secret. The validator HMACs with the public key and accepts. RFC 8725 §3.1: bind the algorithm to the key, not the token.
- **Missing audience validation.** Token issued for service A accepted at service B. RFC 8725 §3.9.
- **Missing issuer validation.** Token from a rogue AS accepted because the validator trusts any issuer with a matching key ID. RFC 8725 §3.8.
- **Clock-skew over-permissive.** Tokens with `exp` 24 hours in the future accepted because clock skew was set to 86400 seconds. Set skew to seconds (RFC 8725 §3.10 implication).
- **Replay window.** Bearer JWT replayed from an exfiltrated log. The token is valid; the validator can't tell. **Mitigation:** sender-constraining via DPoP / mTLS, or short token lifetimes plus revocation.
- **`kid` injection.** `kid` header parameter used to load a key from a file path or URL the attacker controls. Treat `kid` as an opaque identifier into a known set; never use it as a path or URL.

---

## 6. PKCE, DPoP, mTLS-bound tokens

### 6.1 PKCE (RFC 7636)

PKCE prevents authorisation code interception attacks for public clients (mobile apps, SPAs). The client generates a high-entropy random `code_verifier`, derives `code_challenge = BASE64URL(SHA256(verifier))`, sends the challenge in the authorisation request, and presents the verifier at the token endpoint. The AS verifies the SHA-256 matches. An attacker who intercepts the authorisation code can't redeem it without the verifier.

RFC 9700 mandates PKCE for public clients and recommends it for confidential clients. Use `S256` only; never `plain`. Bind the verifier to the user agent (the client must store it server-side or in non-persistent memory; not in a cookie).

### 6.2 DPoP (RFC 9449)

DPoP (Demonstrating Proof of Possession) sender-constrains access tokens by tying them to a client-held key. The client generates a key pair, includes the public key (as a JWK thumbprint, `jkt`) in the token request, and signs a DPoP proof JWT for each API call. The AS issues an access token with `cnf.jkt = <thumbprint>`. The resource server verifies the DPoP proof matches the `cnf.jkt` claim. A stolen bearer token alone is insufficient — the attacker also needs the key.

DPoP works for both confidential and public clients (no infrastructure beyond what the client can already do). Use it where stealing the bearer token is plausible (SPAs in particular) and the protected resource is high-value.

### 6.3 mTLS-bound tokens (RFC 8705)

mTLS-bound tokens tie the access token to the client TLS certificate. The AS records the certificate thumbprint at issuance; the resource server verifies the same certificate is presented on every call. Stronger than DPoP because the binding is at the TLS layer; harder to deploy because every client must have a managed certificate.

Use mTLS-bound tokens for high-trust service-to-service (B2B partner APIs, financial APIs — Open Banking / FAPI profiles mandate it). DPoP is the pragmatic choice for browser-based or mobile clients.

### 6.4 When to choose what

| Client type | Recommended binding | Why |
|---|---|---|
| Server-side confidential client (server-to-server) | mTLS or `private_key_jwt` | Client can manage a certificate / key |
| Server-side B2B partner | mTLS-bound access tokens | Highest assurance; matches partner-API trust model |
| Native mobile app | PKCE plus DPoP | Public client; DPoP defeats bearer-token theft |
| SPA / browser | PKCE plus DPoP, or BFF pattern with httpOnly cookie | Bearer tokens in browser storage are too easy to steal |
| Service mesh (internal) | mTLS (SPIFFE / SPIRE) | Use the mesh's identity layer |

For the SPA / browser row, **RFC 10017** *OAuth 2.0 for Browser-Based Applications* (BCP 212, August 2026) is now the normative reference: it ranks the BFF pattern (tokens never reach the browser) as the most secure architecture, a token-mediating backend second, and browser-held tokens (with PKCE, DPoP, and short lifetimes) as the least-preferred option that must be justified. Cite it when a design review defends keeping access or refresh tokens in browser storage. <!-- Audited 2026-09-16: RFC 10017 (BCP 212, August 2026) added per datatracker.ietf.org/doc/rfc10017/, retrieved 2026-09-16. -->

---

## 7. Grant-type selection — fit and threats

| Grant type | Use case | Status (RFC 9700) | Primary threats |
|---|---|---|---|
| **Authorization Code with PKCE** | Web apps, native, SPAs | **Mandatory pattern** for first-party + third-party | Redirect URI manipulation, code injection, mix-up, PKCE downgrade |
| **Authorization Code without PKCE** | (legacy confidential client) | PKCE *RECOMMENDED* even for confidential | As above; the code-injection risk is partially mitigated by client authentication |
| **Client Credentials** | Service-to-service, machine-to-machine | Standard; no resource owner involved | Client secret theft, overly-broad scopes, missing audience validation, missing client authentication |
| **Refresh Token** | Long-lived sessions | Standard, but rotate or sender-constrain (RFC 9700 §2.2.2) | Refresh-token theft and replay |
| **Implicit (`response_type=token`)** | (historical SPA pattern) | **Deprecated** (RFC 9700 §2.1.2 — SHOULD NOT use) | Access-token leakage in URL fragment / browser history / referrer |
| **Resource Owner Password Credentials** | (historical first-party app) | **MUST NOT be used** (RFC 9700 §2.4) | User credentials sent to the client; not MFA-compatible; bypassed by federation |
| **Device Authorization (RFC 8628)** | Smart TVs, CLI, devices without browser | Standard | User code phishing, polling abuse |
| **CIBA (Client-Initiated Backchannel)** | High-assurance push-to-confirm flows | Standard (FAPI / Open Banking) | Notification phishing, client authentication strength |
| **Token Exchange (RFC 8693)** | Downscope across service boundaries | Standard | Misuse to escalate scope across resource servers |

For new designs, the default is Authorization Code + PKCE. Client Credentials for service-to-service. Everything else only with documented justification.

---

## 8. OIDC-specific threats

OIDC (OpenID Connect) layers identity (ID Token) on top of OAuth 2.0. The OAuth threats above still apply. OIDC-specific threats:

- **ID Token validation gaps.** The ID Token is a JWT; all RFC 8725 §3 best practices apply: validate `iss`, `aud`, `exp`, `nonce`, signature.
- **`nonce` not validated.** OIDC requires `nonce` in the authorisation request and validation at the client. Without it, ID-Token injection is possible. RFC 9700 §2.1.1 binds PKCE and `nonce` together: *"PKCE challenge or OpenID Connect nonce MUST be transaction-specific and securely bound to the client and the user agent."*
- **`at_hash` and `c_hash` not validated.** OIDC defines these claims to bind the ID Token to the access token / authorisation code it was issued alongside. Validation is optional in many libraries — enable it.
- **UserInfo endpoint impersonation.** UserInfo returns claims about the user. An access token from a different AS used at the wrong UserInfo endpoint can yield wrong-user data. Validate `iss` on UserInfo response if the AS supports `iss` in UserInfo (some don't — track which).
- **Discovery document tampering.** OIDC discovery (`/.well-known/openid-configuration`) returns the AS configuration. If served over HTTP, or via an attacker-controlled CDN, the JWKS URI and endpoints can be substituted. Discovery MUST be HTTPS; validate the certificate chain.
- **Front-channel logout / back-channel logout.** OIDC defines logout flows. Mis-implementation leaves stale sessions ("logged out" in the client but session still active at the AS, or vice versa). Test the full cross-product.
- **Hybrid flow (`response_type=code id_token`).** The ID Token returned at the authorisation endpoint can be used to validate the AS, but is exposed in the URL fragment. Avoid unless there's a compelling reason.

---

## 9. Refresh tokens, token rotation, sender-constraining

Refresh tokens are the longest-lived credential in an OAuth-shaped system. Treat them with the same care as a database root credential.

### 9.1 Storage

- **Confidential clients (server-side):** in an encrypted secret store keyed by user / session; never in logs, never in URL parameters.
- **Native mobile apps:** OS-provided secure storage (iOS Keychain, Android Keystore). Never in plain files.
- **SPAs:** ideally not in the browser at all — use the BFF (Backend-for-Frontend) pattern where the server holds the refresh token and sets an httpOnly session cookie. If the refresh token must live in the browser, expect compromise and rotate / sender-constrain.

### 9.2 Rotation (RFC 9700 §4.14)

Refresh-token rotation: each use returns a new refresh token; the AS marks the prior token as used. If the AS sees a *previously-used* refresh token, it treats this as a replay (the token was stolen and the legitimate client rotated past it; both copies now exist), revokes the entire chain, and forces re-authentication.

Rotation defeats refresh-token theft *eventually* — the next legitimate use trips the replay detection. The window between theft and detection is the time until the legitimate client refreshes. Shorter refresh-token lifetimes reduce the window.

### 9.3 Sender-constraining (RFC 9700 §2.2.2)

Public-client refresh tokens MUST be either sender-constrained (DPoP / mTLS) or rotated. Confidential clients should sender-constrain where the threat model warrants it.

### 9.4 Revocation

The AS must offer a revocation endpoint (RFC 7009). Clients should call it on logout. The resource server should consult revocation (or use short-lived tokens with no revocation) — bearer-token revocation is best-effort if validation is offline.

---

## 10. STRIDE on an OAuth-shaped system

Per-element STRIDE applied to the OAuth participants, as a workshop scaffold:

| Element | Spoofing | Tampering | Repudiation | Information Disclosure | Denial of Service | Elevation |
|---|---|---|---|---|---|---|
| **Client** | Client impersonation by stolen secret; impersonation by registering a similar redirect URI | Client code modified to leak tokens | No log of which OAuth flow ran | Client logs include tokens | Brute-force registration | Stolen client secret used to impersonate the client to AS |
| **Authorization Server** | AS impersonation via DNS / discovery tampering | Discovery document tampered; JWKS substituted | AS audit gap | AS leaks user claims via verbose error | Token-endpoint exhaustion | AS compromise → token forgery |
| **Resource Server** | RS spoofed via DNS to capture tokens | Tampered request bypasses scope check | RS missing principal in log | RS error reveals internal state | Resource exhaustion via token-validating CPU cost | Token without `aud` check accepted; BOLA per `owasp-api-top10.md` |
| **User Agent** | Phishing / fake AS UI | Hostile JS modifies the form | Browser history; cookie-stored token leakage | Tokens in URL fragment, `Referer`, history | Tab pinning; clickjacking | Hostile JS exfiltrates tokens |
| **Token** | Forged JWT (`alg: none`, key confusion) | JWT-header modification | Bearer tokens enable replay (no per-use audit) | Bearer token leaked in log / URL | Token-endpoint amplification | Scope bypass at the RS |

The STRIDE-per-element walk surfaces the same attacks RFC 9700 §4 enumerates. Use whichever lens is more legible to the team.

---

## 11. Mitigations cross-walk and live sources

| Threat | Mitigation file / RFC reference |
|---|---|
| All OAuth attacks | RFC 9700 §4 (full attack catalogue with mitigation) |
| JWT-specific | RFC 8725 §3 (best practices) |
| Public client | RFC 7636 PKCE; RFC 9449 DPoP |
| High-trust client | RFC 8705 mTLS-bound tokens |
| Refresh token | RFC 9700 §§2.2.2, 4.14 |
| Audience confusion | RFC 8725 §3.9; per-RS audience validation |
| AS hardening | `cloud-iam-and-identity.md` for the cloud identity tier; `domain-accounts-identity.md` for identity primitives |
| API-layer mitigations | `api-mitigations.md` §§1, 2 |

### 11.1 Live sources

- **RFC 9700** — `datatracker.ietf.org/doc/html/rfc9700`. The current Best Current Practice. Read this first.
- **RFC 6819** — `datatracker.ietf.org/doc/html/rfc6819`. The original threat model; structure is still useful as a workshop outline.
- **RFC 8725** — `datatracker.ietf.org/doc/html/rfc8725`. JWT BCP.
- **RFC 7636** — `datatracker.ietf.org/doc/html/rfc7636`. PKCE.
- **RFC 9449** — `datatracker.ietf.org/doc/html/rfc9449`. DPoP.
- **RFC 8705** — `datatracker.ietf.org/doc/html/rfc8705`. mTLS-bound tokens.
- **OAuth 2.1 Internet-Draft** — `datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/`. Rolls RFC 6749 + RFC 9700 + PKCE-required + grant-deprecations into a single spec. Status: active draft — draft-ietf-oauth-v2-1-16 (3 September 2026; WG milestone for IESG submission December 2026) at retrieval; check the live source for the latest revision. <!-- Audited 2026-09-16: draft-15 → draft-16 per datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/, retrieved 2026-09-16. -->
- **RFC 10017** — `datatracker.ietf.org/doc/html/rfc10017`. OAuth 2.0 for Browser-Based Applications (BCP 212, August 2026) — the browser-client companion to RFC 8252 (native apps); the normative home for the BFF-versus-token-in-browser decision in §6.4.
- **OpenID Connect Core 1.0** — `openid.net/specs/openid-connect-core-1_0.html` — incorporating errata set 2, 15 December 2023.
- **FAPI (Financial-grade API) profile** — `openid.net/wg/fapi/`. The strict profile for high-trust APIs (banking, healthcare).
- **OAuth Threat Working Group output** — research from Fett, Hosseyni, Küsters et al. (mix-up, FAPI security analysis, formal proofs).

*Cross-references:*
- For the API-extension orientation, see `api-security-overview.md`.
- For OWASP API2:2023 (Broken Authentication) summary, see `owasp-api-top10.md` §4.
- For account lifecycle and authenticator-strength foundations, see `domain-accounts-identity.md`.
- For cloud IAM and OIDC federation to cloud APIs, see `cloud-iam-and-identity.md` §3, §5.
- For workload-identity / mTLS in service mesh, see `cloud-data-network-mesh.md`.
- For cryptographic primitive choice (JWE, RSA-PSS vs RSA-PKCS#1, ECDH), see `domain-cryptosystems.md`.
- For mitigations consolidated, see `api-mitigations.md` §§1-3.
- For incidents driven by token / OAuth failure, see `api-case-studies.md` (Facebook View As 2018; Coinbase 2021).
- For requirements pattern for authentication-strength selection, see `requirements-cookbook.md` §8.1.
