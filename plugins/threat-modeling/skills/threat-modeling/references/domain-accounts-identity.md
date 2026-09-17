# Domain — Accounts and Identity

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 14 ("Accounts and Identity").

Accounts sit at the intersection of the human and the machine. Threats cluster there — across the whole account life-cycle, every authentication factor, every recovery flow, and every identifier choice. This file is a compact, checklist-style reference for design-time analysis of those systems.

## Table of contents

1. Account life-cycle — creation, maintenance, termination
2. Authentication — login, login failures, threats to know/have/are, passkeys
3. Account recovery — time, e-mail, KBA, social, attacker-driven, multi-channel
4. Names, IDs, and SSNs — names, identity documents, SSNs, identity theft

Each section ends with a **checklist designed to be read aloud at a meeting**. You're in a bad state if, for any question, you can't answer yes, can't articulate and accept the implications of a no, or don't know.

---

## 1. Account life-cycle

### Account creation

Two questions to resolve up front:

- **Who can create an account?** From "anyone with a working e-mail address" through "validated credit card" to "two authorised admins with notification". See the requirements list in `requirements-cookbook.md` §8.1 — 15 staged options.
- **How will the account name be reserved or recycled?** Recycling creates name-confusion threats; not recycling risks exhausting the namespace.

### Account maintenance

For each account attribute that can be changed (e-mail, recovery question, billing address, password), ask: does the change notify the person behind the account? Through which channels? An attacker who's taken over the account will turn notifications off if they can.

### Account termination

When an account terminates, what happens to:
- The account name (recycled? reserved?).
- Data the user generated (deleted immediately? after a cooling-off period? retained for regulatory compliance?).
- Data shared with the account (other people's data referencing this account).
- Authentication factors (e.g. revoke any device-bound keys).
- Pending transactions (subscriptions, scheduled actions).

### Account Life-Cycle Checklist

1. Do we have a list of how accounts will be created?
2. Do all accounts represent a single person?
3. Can we update each element of an account?
4. Does each update notify the person behind the account?
5. Do we have a way to terminate accounts?
6. Do we know what happens to all the data associated with an account when it's terminated?

---

## 2. Authentication

Authentication = checking that someone is who they claim to be. Distinct from authorisation (what they're allowed to do — Al Cohol may indeed be Al Cohol, but that doesn't entitle him to a free drink).

For API-shaped systems (REST, GraphQL, OAuth flows) see `oauth2-and-oidc-threats.md` for the OAuth 2.0 / OIDC / JWT threat model and `owasp-api-top10.md` API2 for the API-centric authentication failure taxonomy.

**The simple model:** enroll → authenticate. Either step is subject to the full STRIDE / attack-tree analysis.

The traditional three factors: **something you know, something you have, something you are**. Plus useful additions: **someone you know** (vouching, social authentication) and **what channel are you on** (network or device context).

### 2.1 Login

For every login event, decide what the system stores and shows on failure (see §2.2). For sensitive accounts, consider per-factor enrolment (re-prove "something you have" if the device fingerprint changes).

### 2.2 Login failures

Failure messages are an information-disclosure surface. Three positions, each with trade-offs:

- "Username unknown" → enumerates valid usernames.
- "Username or password incorrect" → standard, balances security and usability.
- "Auth failed" → less helpful, less informative.

Rate-limit failures per account and per source IP. Account-lock policies are a DoS risk against legitimate users; lock-out from a single source IP is usually safer than account-wide lockout.

### 2.3 Threats to "What You Have"

The factor can be:
- A device (phone, hardware token).
- A cryptographic credential (private key in software, smart card, TPM).
- An e-mail account being used as a recovery channel.

Threats:
- Loss of the device.
- Theft of the device.
- Cloning (especially software keys).
- The "have" being something only marginally hard to obtain (e.g. an SMS to a phone that can be SIM-swapped).

### 2.4 Threats to "What You Are"

Biometric factors: fingerprint, face, voice, iris, behavioural.

- **No revocation.** Once a biometric is exfiltrated, it can't be re-issued.
- **False accept and false reject rates** must be set on a curve — there's no free lunch.
- **Spoofing.** Fingerprint readers defeated by gummy candy and laser printers (Matsumoto, 2002); facial recognition defeated by a photograph (Nguyen, 2009).
- **Behavioural biometrics** can change with injury, fatigue, age.

Pair biometrics with a possession factor (smartphone-stored template + on-device biometric unlock) to limit damage when the biometric is compromised.

### 2.5 Threats to "What You Know"

Passwords. The most-studied authentication failure surface.

- **Storage.** Use cryptographically strong storage — modern KDFs with salt (bcrypt, scrypt, argon2). Hashing alone fails for low-entropy data.
- **Reuse.** Users reuse passwords across sites. Breaches of one site compromise others.
- **Expiry.** *Normal people don't change their passwords unless forced.* Forced expiry creates predictable patterns (`Spring2026!` then `Summer2026!`). The cost of forced expiry is hard to justify on security grounds alone; the main reason it persists is compliance programmes.
- **Strength meters.** Visible feedback during creation; deny outright when entropy is too low.
- **Pasted credentials and managers.** Allow paste; disabling paste defeats password managers and pushes users toward weaker passwords.

### 2.6 Passkeys, WebAuthn, and FIDO2

<!-- Audited 2026-05-20: section added per topic-additions.md §2. WebAuthn Level 2 is the current W3C Recommendation; Level 3 reached Candidate Recommendation status on 13 January 2026 per www.w3.org/TR/webauthn-3/, retrieved 2026-05-20. -->
<!-- Audited 2026-09-16: updated from WebAuthn Level 3 Candidate Recommendation to full W3C Recommendation (25 August 2026), superseding Level 2 (8 April 2021), per www.w3.org/TR/webauthn-3/, retrieved 2026-09-16. -->

Shostack 2014 predates passkeys as a mainstream consumer authentication mechanism. Since 2023–2024, Apple, Google, and Microsoft have shipped passkey support across their major OS and browser surfaces; passkeys are now a credible default for consumer authentication and an increasingly common option for workforce authentication.

A **passkey** is a discoverable FIDO2 credential — a public/private key pair where the private key never leaves the user's authenticator (a phone, a hardware key, or a platform credential store). Authentication is by **public-key cryptography** rather than a shared secret. The relevant standards are **W3C WebAuthn Level 3** (W3C Recommendation, 25 August 2026 — the current standard, superseding Level 2 of April 2021; adds the PRF extension for deriving encryption keys from a credential, Related Origin Requests, the Signal API for keeping authenticator and relying-party state in sync, and conditional create) and the FIDO Alliance's **CTAP2** as the client-to-authenticator protocol.

Threat-model differences from passwords:

- **Phishing-resistance.** The browser binds the credential to the relying party's origin. A phishing site at `attacker.example` cannot present a credential bound to `bank.example` because the browser refuses to release one. This is the single largest threat-model shift — passwords are reusable across sites; passkeys are not.
- **Replay-resistance.** Each authentication uses a fresh challenge signed by the private key. Capturing a successful authentication does not let an attacker replay it.
- **No shared secret on the relying party.** The relying party stores only the public key. A breach of the credential store does not yield reusable credentials.

But passkeys introduce new threats specific to their ecosystem:

- **Device loss.** When a passkey lives on a single device, losing the device locks the user out. Most consumer passkey systems mitigate by **syncing** through the platform's cloud account (iCloud Keychain, Google Password Manager, Microsoft Authenticator). The sync provider becomes part of the trust boundary — compromise of the user's Apple ID or Google account compromises every synced passkey. Hardware-bound passkeys (on a security key) avoid sync but have a sharper device-loss problem.
- **Cross-device sync.** Passkeys synced across an ecosystem are only as strong as the weakest link in that ecosystem. If the platform account is protected by a weaker factor (an SMS recovery code; a recoverable cloud password), the chain falls back to that factor.
- **Recovery codes.** Most consumer passkey systems offer recovery via the platform account; some relying parties also issue recovery codes. Recovery codes are the new password — the attacker who gets the recovery code bypasses the passkey. Treat recovery codes as high-value secrets with the same diligence as the passkey itself.
- **Cross-device authentication flow (CDA, hybrid transport).** When a user authenticates on a desktop using a passkey from a phone, the flow involves a QR code, Bluetooth proximity, and a temporary tunnel. Pre-2024 implementations had usability and security tension; check the current state of CDA in your relying party.
- **Account-binding spoofing.** During enrolment, an attacker who hijacks the account at the moment of passkey registration can bind their own authenticator. Existing account-recovery and notification disciplines (§3) apply.
- **Phishing of fallback paths.** Many relying parties still offer password fallback or OTP fallback for users without a passkey. Attackers will phish the fallback. Passkey-only enforcement closes this gap but raises the device-loss risk.

For the OAuth 2.0 / OIDC protocol layer that often sits above passkey authentication, see `oauth2-and-oidc-threats.md` (covers RFC 9700 OAuth 2.0 Security BCP, January 2025; RFC 7636 PKCE; RFC 9449 DPoP). For the API-centric authentication failure taxonomy see `owasp-api-top10.md` (API2:2023 — Broken Authentication).

### Authentication Checklist

1. Do we have an explicit list of what data is used in authentication?
2. Is it easy for us to add factors to that list?
3. Do we have easy-to-understand error messages?
4. If we're hiding authentication factors, what's our estimate of how long it would take for an attacker to find out about each?
5. Have we reviewed at least the information in the book for each authentication factor?
   - a. Have we looked up the relevant references?
   - b. Have we looked for additional threats based on those references?
6. Are we storing passwords using a cryptographically strong approach?

---

## 3. Account Recovery

The *"Forgot your password?"* feature. Famous failure: Sarah Palin's e-mail account was taken over via KBA questions including birth date, ZIP code, and "Where did you meet your husband?" (Campanile, 2008). Modern API example: Coinbase 2021 SMS-recovery flow bypassed MFA — `api-case-studies.md` §5.

**Design principle: focus on restoring account access, not on retrieving the password.** Storing passwords in plaintext to enable recovery is unnecessary in almost all cases. The exception is when an encryption key is derived from the password — investigate alternatives (backup keys) instead of plaintext password storage.

On recovery, consider **discarding information an attacker would exploit** — payment details, mailing address (useful for chained-auth attacks and stalking). Users can usually re-enter; explain why the data is gone.

### 3.1 Time and account recovery

Time is an underused ally. Two patterns:

- **Disable account recovery for a window after a successful login.** Users rarely need recovery within five minutes — or five days — of a normal login. (Tempting to offer *fake* recovery options during the window, but real users get frustrated.)
- **Recovery is initiated; notify on every available channel.** Notifications should explain the situation, instruct the recipient if they didn't initiate, and apologise for the "spam". Notifications matter more when other risk factors are present (e.g. account normally logs in from one IP, today logs in from the other side of the world).

After successful recovery, what happens? Some designers think they're done when a new password is set. If the password was changed by an attacker, **how does the rightful user recover?** Plan for that loop.

### 3.2 E-mail for account recovery

The most common approach. Simple, broadly secure when the e-mail account itself is well-protected. Threats:

- E-mail account compromise → cascading takeover of all dependent accounts.
- E-mail forwarding rules silently set by attacker.
- Reset links sent to former addresses if e-mail change wasn't verified.

Send recovery links over HTTPS; expire quickly (15-30 minutes); one-time use.

### 3.3 Knowledge-Based Authentication (KBA)

The familiar "secret question" pattern. Highly imperfect:

- **"Your Porn Star Name" game.** Trivia games online ask people for their pet's name plus the street they grew up on — and that's exactly the KBA question pair.
- **Spouses, family, friends, neighbours** can often answer KBA.
- **Public records data brokers** sell biographical detail.
- **Breach data** is widely available.
- **Forced lies.** When users invent answers ("first car: rutabaga"), they forget them.

KBA is the weakest authentication factor in widespread use. Treat it as essentially unsafe for high-value accounts.

### 3.4 Social Authentication

Two flavours:

- **Active social authentication** — at recovery time, the user must contact and verify themselves with named contacts (or pre-selected trustees). The "attacks by friends" problem: trustees may be the people who'd want to compromise the account (estranged spouses, abusive parents).
- **Passive social authentication** — the system uses the user's social graph as a check (e.g. show photos of contacts; match names).

### 3.5 Attacker-driven analysis of account recovery

A useful methodology: enumerate the attackers (random Internet attacker, ex-partner, criminal who's bought your data, stalker, journalist) and walk each through the recovery flow. Many KBA designs survive only the random Internet attacker.

### 3.6 Multi-channel recovery

When recovery requires user response across multiple channels (mobile SMS plus e-mail plus a delay), the attacker must compromise all of them. Physical mail is a slow but effective additional channel — by the time a paper letter arrives, the rightful user may have noticed.

### Account Recovery Checklist

1. Do we have explicit reasons that we need an online account recovery feature?
2. Have we investigated active social authentication as an approach?
3. If you're using active social authentication, have we tried to address the attacks-by-friends problem?
4. Have we tested the usability and efficacy of our approach for both the authorised customer and one or more sorts of attacker?

If you've decided to use a knowledge-based authentication system, also:

1. Will our system use only information that only we and our customer should know?
2. Will our system resist attacks like "Your Porn Star Name" game?
3. Will our system resist attack by spouses?
4. Will our system resist attackers who have broken in and scraped the account?
5. Will our system resist attackers who have access to information bought and sold by data brokers?
6. Have we considered the various usability aspects of knowledge-based authentication?
7. Do we use time and account-holder notification as allies?

---

## 4. Names, IDs, and SSNs

For Australian identity-document handling specifically (driver's licences, passports, DVS, FVS, Digital ID, IVS Act 2023, per-state DL format, verify-and-discard design, post-Optus / Latitude lessons), see `identity-document-handling.md`. The APP 9 *government-related identifiers* obligation prohibits using TFN / Medicare / DL / passport as a system identifier — see `australian-privacy-landscape.md` §2 (APP 9).

System designers make assumptions about human names and identifiers that are often false. A good model limits what you expect from these identifiers.

### 4.1 Names

*"What's in a name?"* — Shakespeare. A name is an identifier; many people use more than one (diminutives, nicknames, married names). Useful names are relative — "mom" or "my wife" mean different people. "Mike" at work could be three people at once.

**"Real names" requirements** are widely believed to ease validation and reduce abuse. Both claims are demonstrably false:

- South Korea rolled out and then scrapped a real-name regulation, having found it did not prevent abusive messages or false rumours (Chosunilbo, 2011).
- Disqus analysed its comment data: 61% of commenters obviously used pseudonyms; only 4% used what appeared to be a real name. Both real-name and pseudonym comments were marked as spam at roughly the same rate (9% vs 11%).
- Google+'s real-name "name police" enforcement (the *"nymwars"*) was dramatically harmful to G+'s adoption.

If you insist on real names, expect to also build a fair appeals process. And expect to disadvantage real users with unusual names (the "Falsehoods Programmers Believe About Names" list is long).

### 4.2 Identity documents

Passports, driver's licences, national IDs. Threats:

- Forgery — increasingly easy.
- Stolen / copied documents.
- Storage of scanned documents creates a high-value information-disclosure target.
- Documents that don't exist in some jurisdictions (refugees, undocumented people, transgender folk between documents).

**If you store copies of identity documents, sign off on the resulting risk explicitly** — and treat the storage as toxic waste (see `privacy-techniques.md` §7.1).

### 4.3 Social Security Numbers and other national identity numbers

The U.S. SSN was never designed as an authenticator and has been broadly compromised for decades. Many systems still use it as both an identifier and a *secret*. Both uses fail:

- As an identifier: not unique, can be reissued, can be wrong.
- As a secret: published in breaches, sold by brokers, sometimes printed on ID cards.

Other countries have similar identifiers (Australia: TFN; UK: NINO; Canada: SIN). All face the same dual-use trap. Use them only for the regulatory purpose they were intended; never as authentication; never store more than required.

### 4.4 Identity theft

The class of harm that follows when someone impersonates another person using stolen identifiers. Difficult to undo. The threat-modelling implication: design systems that don't *enable* identity theft against your users — i.e. don't collect more identifying information than you need; don't store it longer than required; assume any stored identifiers will be breached.

### Names, IDs, and SSNs Checklist

1. Do we know who controls our account namespace?
2. Do we have a way for our customers to assign a meaningful ID to things they need to securely identify?
3. Do we know what trade-offs we've made between global, meaningful, and secure?
4. Are we relying on identity documents? If so, are we storing copies of those documents, and who has signed off on that risk?
5. Are we using SSNs or similar identifiers at all?

---

## Cross-references

- For STRIDE/attack-tree application to the auth model in Figure 14-1, see `stride.md` and `attack-trees.md`.
- For mitigations across login and account-recovery flows, see `mitigations.md` §1 (Authentication) and §3 (Non-Repudiation).
- For privacy considerations around identifiers and identity documents, see `privacy-techniques.md`.
- For the AINCAA requirements that drive account-life-cycle design, see `requirements-cookbook.md` §8.1.
- For human-factors design around login flows and warnings (NEAT), see `domain-human-factors.md`.
