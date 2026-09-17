# Mitigations — Defensive Tactics and Technologies

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 8 ("Defensive Tactics and Technologies").

After you have a list of threats, the fastest and easiest path is to match each threat to a **standard, well-tested mitigation**. Reach for risk acceptance, custom mitigation, or fuzzing-as-a-defence only when the standard route is closed. This file is organised by STRIDE letter (because that's how you most likely found the threats), plus the chapter's coverage of patterns, CAPEC, and privacy mitigations.

## Table of contents

1. Authentication — mitigating Spoofing
2. Integrity — mitigating Tampering
3. Non-Repudiation — mitigating Repudiation
4. Confidentiality — mitigating Information Disclosure
5. Availability — mitigating Denial of Service
6. Authorisation — mitigating Elevation of Privilege
7. Tactic and Technology Traps
8. Addressing Threats with Patterns (Standard Deployments; CAPEC)
9. Mitigating Privacy Threats — Minimisation, Cryptography, Compliance and Policy

---

## 1. Authentication — mitigating Spoofing

For API and OAuth-shaped systems specifically (JWT validation, PKCE, DPoP, mTLS-bound tokens, refresh-token rotation, gateway-layer authentication), see `api-mitigations.md` §§1, 3 and `oauth2-and-oidc-threats.md`.

### Tactics

Authenticate remote machines either with cryptographic trust or (less reliably) by IP/DNS heuristics. Non-cryptographic methods (including double-reverse DNS) are unreliable today. PKI delegations limit liability — *check the CA's stated liability before relying on a certificate for high-value transactions*.

### Developer-time mitigations

- Use full and canonical path names for libraries, pipes, and so on. Don't trust shared directories (unix `/tmp`, similar Windows directories).
- For networked systems in a single trust domain, use OS mechanisms — Active Directory, LDAP.
- Across trust domains, use persistence or PKI. If domains change rarely, manually cross-validate keys, or use a contract to specify who owns the risk.
- Use cryptographic identity binding (see `domain-cryptosystems.md`).

### Operational mitigations (after the system is built)

- Pressure developers to improve authentication.
- Tunnel with DNSSEC, SSH, or SSL to add/improve authentication.
- Use network-provider outbound filtering to make spoofing harder (helpful but not reliable).

### Authentication Technologies

**For authenticating computers / computer accounts:**
- IPSec
- DNSSEC
- SSH host keys
- Kerberos authentication
- HTTP Digest or Basic authentication
- "Windows authentication" (NTLM)
- PKI systems (SSL/TLS with certificates)

**For authenticating bits (files, messages):**
- Digital signatures
- Hashes

**For authenticating people** (four factors):
- Something you know — a password
- Something you have — an access card
- Something you are — a biometric, including photographs
- Someone you know who can authenticate you

**For maintaining authentication across connections:**
- Cookies (flawed, but generally fewer flaws than re-authenticating with passwords)

**For phishing-resistant authentication of people (post-2014):**
- **Passkeys / WebAuthn / FIDO2** — origin-bound public-key credentials; W3C WebAuthn Level 3 is a full Recommendation (25 August 2026), with FIDO CTAP2 as the authenticator protocol. Replaces the shared-secret "something you know" factor for consumer and workforce login; see `domain-accounts-identity.md` §2.6 for the passkey-specific threats (sync-provider trust, recovery codes, fallback-path phishing). <!-- Audited 2026-09-16: passkeys cross-reference added as a Spoofing mitigation; WebAuthn Level 3 W3C Recommendation per w3.org/TR/webauthn-3/, retrieved 2026-09-16. -->

**For authenticating boot-time identity (hardware-rooted):**
- **Secure Boot / verified boot / measured boot** — verifies the booted system's identity against signed reference values; measured boot records the booted configuration in TPM PCRs for downstream attestation. Use for any device where *"is this the firmware / OS I expect to be running?"* is a Spoofing concern (consumer IoT, embedded products, regulated EU CRA / UK PSTI scope). See `hardware-firmware-embedded.md` §3. <!-- Audited 2026-05-26: secure boot as Spoofing mitigation added per GitHub feature request #5. -->

---

## 2. Integrity — mitigating Tampering

### Tactics

Three main routes:
1. **System defences** (permissions): ACLs, unix file permissions, `.htaccess`.
2. **Cryptographic primitives**: hashes and signatures. Hashes detect tampering when stored protected; signatures use a private key + hash so anyone with the public key can validate.
3. **Logging + audit** as a deterrent. Weak third in the list — useful for recovery, not prevention.

### Implementation

- Use a **single reference monitor** (permissions kernel). One place to check all permissions: no bugs from synchronisation failures, only one place to fix. Reference monitors are intricate — review the literature before building one.
- For cryptographic defence, see `domain-cryptosystems.md`.
- For audit, make logging *fast enough that people leave it on*; log successes *and* failures; provide a usable read path; protect log data from attackers (ideally off-system to an isolated logging system).

### Operational mitigations

- Integrity mechanisms only work if integrity failures **generate operational exceptions that get investigated**. Signatures with no investigator equal no protection.
- Use SSH/SSL tunnelling or IPSec to address network tampering.
- Tripwire, OSSEC, L5 for system integrity. Whitelists reduce risk at an operational cost.

### Integrity Technologies

**Protecting files:**
- ACLs or permissions
- Digital signatures
- Hashes
- Windows Mandatory Integrity Control (MIC)
- Unix immutable bits

**Protecting network traffic:**
- SSL
- SSH
- IPSec
- Digital signatures

**Protecting workload identity and configuration (hardware-rooted):**
- **Remote attestation** — cryptographic proof, signed by a silicon-vendor-rooted key, that a named workload with measured firmware and microcode is executing inside a Trusted Execution Environment. Attestation closes the gap between *"the code I deployed"* and *"the code that is actually running"* — useful against Tampering threats where a hostile cloud-provider operator or compromised host OS could substitute the workload. See `confidential-computing-and-tees.md` §4 for the IETF RATS architecture (RFC 9334) and §3.1 for the AWS KMS attestation-condition-key pattern. <!-- Audited 2026-05-25: remote attestation as Tampering mitigation added per GitHub feature request #4. -->
- Hardware security modules (HSMs); confidential VMs (Intel TDX, AMD SEV-SNP, Arm CCA, AWS Nitro System) — see `confidential-computing-and-tees.md` §2.
- **Verified boot and measured boot** for device-level Tampering — protects against post-factory firmware substitution and bootkit installation. Different control surface from cloud-side attestation. See `hardware-firmware-embedded.md` §3. <!-- Audited 2026-05-26: device-level verified-boot mitigation added per GitHub feature request #5. -->
- **Signed and rollback-protected firmware updates** (TUF, Uptane, SUIT / RFC 9019) for ongoing protection of firmware against tampering across the device lifecycle — see `hardware-firmware-embedded.md` §6.2.

---

## 3. Non-Repudiation — mitigating Repudiation

Repudiation bridges into the business layer. Four pieces: **prevent fraudulent transactions**, **note contested issues**, **investigate them**, **respond to them**. Anyone can publish a complaint; the system must accept and investigate complaints.

Repudiation is sometimes a feature (Off-the-Record messaging is secure *and* deniable). This duality is also in LINDDUN — see `privacy-techniques.md`.

### Tactics

Three technical elements: **fraud prevention**, **logs**, **cryptography**.

**Fraud prevention** splits into internal (embezzlement — see Wells, *The Corporate Fraud Handbook*, 2011) and external. Internal: good account management, no shared passwords forced by bad tooling, audited logs. External: keep your customers in control of their accounts; talk to your peers under NDA (state of the art changes quickly).

**Stability** is your friend in fraud detection. Someone buying two romance novels a month for a decade from the same address is probably the person who just ordered another. Sudden moves to the other side of the world ordering Slovakian technical books on a new card with a Philippines billing address is probably a problem (though could be true love).

### Tools for preventing fraud by external parties

From CyberSource's annual fraud report (2013 era — verify current state):

- **Validation services** — CVV/CVN; address verification (AVS); postal address verification; Verified by Visa / MasterCard SecureCode (both since retired in favour of EMV 3-D Secure 2.x, branded Visa Secure and Mastercard Identity Check); telephone number verification and reverse lookup; public records services; credit checks; "out-of-wallet" / "in-wallet" verification. <!-- Audited 2026-09-16: noted retirement of the Verified by Visa / SecureCode brand names in favour of EMV 3-D Secure 2.x per emvco.com/emv-technologies/3-d-secure/, retrieved 2026-09-16. Tool status only; Shostack's fraud-tool categories preserved. -->
- **Proprietary data and customer history** — customer order history; in-house negative lists (problematic customers); positive lists (VIPs and reliable customers); order velocity monitoring; company-specific fraud models (manual/statistical/ML on past fraudulent orders); customer-website behavioural analysis.
- **Multi-merchant data** — shared negative lists; multi-merchant purchase velocity (nominally also done by card processors and clearing houses, so the marginal value may be transient).
- **Purchase device tracing** — device fingerprinting; IP geolocation.

Manual review is one of the most expensive components of an anti-fraud programme — invest in tooling that puts all data in one place to improve analyst productivity.

### Implementation

- **Log as much as you can keep for as long as you need to keep it.** Storage gets cheaper; logging gets easier. For a web transaction, consider IP, current geolocation of that IP, browser details.
- **Distinguish digital signatures from electronic signatures.** Digital signatures are mathematical and irrefutable (modulo possession of the key and any human intent behind use). Electronic signatures are a U.S. legal term of art that covers everything from genuine math to "press 1 to agree".
- Privacy implications of what you log/transfer — check your privacy policy.

### Operational mitigations

When customers/partners attempt repudiation, *someone investigates*. Frequent repudiation means dedicated people and specialised tools.

### Non-Repudiation Technologies

- Logging
- Log analysis tools
- Secured log storage
- Digital signatures
- Secure time stamps
- Trusted third parties
- Hash trees
- All the fraud-prevention tooling listed above
- **Remote attestation reports as audit evidence** — a signed attestation result (RATS Attestation Result per RFC 9334) is a non-repudiable record that a specific workload, with specific measurements, executed at a specific time inside a TEE. Useful where the audit question is *"did the workload I think I deployed actually run, and did it run unmodified?"*. See `confidential-computing-and-tees.md` §4. <!-- Audited 2026-05-25: remote attestation as Repudiation mitigation added per GitHub feature request #4. -->

---

## 4. Confidentiality — mitigating Information Disclosure

### Tactics

Within the system, use ACLs. Outside the system, use cryptography.

- Protecting **content** of communication — traditional cryptography.
- Protecting **who communicates with whom** and how often — cryptographic mix or onion network.
- Protecting **the fact of communication at all** — steganography.

### Implementation

- If your system acts as a reference monitor and controls all data access, use permissions.
- Otherwise encrypt either the **data** (file on disk, record in DB, e-mail in transit) or its **container** (filesystem, database, network channel — e.g. all e-mail between two systems, or all packets between client and server).
- Always consider **who needs access to the keys**. For file encryption, often the OS stores the key for the user. **Encrypted data is not integrity-controlled** — without integrity, an attacker can replace your encrypted salary with the CEO's encrypted salary even without knowing either value.
- Password storage is a special case — see `domain-accounts-identity.md`.

### Operational mitigations

Add ACLs to a developed system; use `chroot` or sandboxes to restrict what code can access; add a Windows SID and inherited deny ACL (may or may not break things). Add disk or file encryption to protect data at rest. Disk crypto works "by default" with the usual key-management caveats — works against adversarial custody, not against written-down passwords. SSH/SSL tunnelling or IPSec for network channels.

### Confidentiality Technologies

**Protecting files:**
- ACLs / permissions
- Encryption
- Appropriate key management

**Protecting network data:**
- Encryption
- Appropriate key management

**Protecting communication headers or the fact of communication:**
- Mix networks
- Onion routing
- Steganography

"Appropriate key management" isn't a *technology* but it is so important it sits in the list.

---

## 5. Availability — mitigating Denial of Service

### Tactics

Two forms of DoS:
- **Brute force** — bring 100 people to a 25-seat restaurant. In code: large packet floods (DDoS), `while(1){fork();}`, or zip-bomb expansion (a 3-byte description of 65,535 zeroes expands to 64KB — 21,000× magnification).
- **Clever** — bring 20 people each making escalating demands. In code: SSL v2 client master key challenge causes expensive public-key decryption at the server while the client does almost nothing. Address with **proof-of-work** style protocols where the client demonstrably worked harder than the server.

**But:** Ben Laurie and Richard Clayton's "Proof-of-Work Proves Not to Work" shows proof-of-work fails against botnets and politically-motivated DDoS volunteers.

Second-line tactic: **ensure your attacker can receive data**. Modern SYN-flood defences calculate parts of the response with cryptography and store no state until the new connection is verified.

### Implementation

Look for resources an attacker might consume; limit them on a per-user basis. Understand that across a trust boundary, response must be operational — provide mechanisms for operators.

### Operational mitigations

- Brute force: get more resources or apply limits so one bad actor can't ruin it for others. Multi-user OS quotas; business ISP filtering of certain sources.
- Clever attacks: usually need implementation changes, not ops.

### Availability Technologies

- ACLs
- Filters
- Quotas (rate limiting, thresholding, throttling)
- High-availability design
- Extra bandwidth
- Cloud services

---

## 6. Authorisation — mitigating Elevation of Privilege

For API authorisation specifically — BOLA, BFLA, BOPLA, SSRF, ABAC / RBAC / scopes / capabilities / Zanzibar-relationship models, policy-as-code (OPA / Cedar / OpenFGA) — see `api-mitigations.md` §2 and `rest-api-design-threats.md` §§1-4. For GraphQL field-level authorisation see `graphql-threats.md` §5.

### Tactics

Reference monitor + limited attack surface. **Each program does few things** and carefully manages its input (user input, environment, etc.). Sandbox each program. Layer defences so an anonymous Internet user can't get to admin in a single bug. The first code that listens on the network runs as a limited user, not root.

A **comprehensible permission system** — admins setting permissions need to understand them, or they'll set them incorrectly (and the system will permit actions that policy intended to forbid).

### Implementation

- Allow-list input validation for the *defined purpose*. Reject non-matches rather than trying to clean them up.
- Each program runs as its own limited user. **Not "nobody"**: when unix made "nobody" the default services account, "nobody" accumulated tremendous authorisation.
- Apply all the sandboxing you can.

### Operational mitigations

Run as a normal/limited user, never as administrator/root. Principle of least privilege. Add layered defences ("defence in depth"): network filters, application firewalls, host hardening, monitoring.

### Authorisation Technologies

- ACLs
- Group or role membership
- Role-Based Access Control (RBAC)
- Claims-based access control
- Windows privileges (`runas`)
- Unix `sudo`
- Chroot, AppArmor, or other unix sandboxes
- The "MOICE" Windows sandbox pattern (Microsoft Office Isolated Conversion Environment)
- Input validation for a defined purpose

Note: many Windows privileges are functionally equivalent to administrator and may be less helpful than they look (see Margosis, 2006).

---

## 7. Tactic and Technology Traps

Two places to waste time when working through Ch. 8:

1. **Premature risk management.** The tactics and technologies in this chapter are the best place to start. They're easier to implement than custom risk management approaches and they work better. If you can address a threat by changing a network endpoint to a local endpoint, do so — don't engage in cost-estimation or risk-acceptance theatre.
2. **Categorisation theatre.** If you found a threat via brainstorming or free-flowing ideation, don't let the STRIDE-organised structure of Ch. 8 tempt you into arguing about which letter the threat belongs to. Focus on the fix. Teams can spend longer arguing categorisation than implementing the change.

---

## 8. Addressing Threats with Patterns

Christopher Alexander's *A Pattern Language* (1977) introduced architectural patterns; software adopted the concept (the three-tier enterprise app is the canonical example). Security patterns *seem* like a natural way to group tactics and technologies — but **in practice they have not been popular**. Reasons aren't clear; investors in pattern-based security would benefit from studying why uptake has been low.

Plausible factors: engineers don't know to reach for such a text; security patterns are presented as a separate subset apart from other patterns (one web-patterns book — Van Duyne, 2007 — embeds security patterns where non-specialists would find them; this seems like a useful pattern).

### Standard Deployments

In larger orgs, an operations group has a standard way (or a few standard ways) to deploy systems based on data sensitivity. The ops group can document what threats their standard deployment mitigates and provide that document at on-boarding. Example statement: *"network information disclosure is an accepted risk for risk categories 1–3."*

### Addressing CAPEC Threats

CAPEC patterns include defences in their "Solutions and Mitigations" section. If your threat list came from CAPEC, mitigation guidance is already in each pattern. See `attack-libraries.md` for the 15 CAPEC categories.

---

## 9. Mitigating Privacy Threats

Three approaches: **minimisation**, **cryptography**, **compliance and policy**. Cryptography is a technology; the other two are tactics.

### 9.1 Minimisation

You cannot misuse what you don't have. Minimisation is more reliable than any policy control on collected data. Trade-off: minimisation eliminates analytical utility.

**Holly Towle's ten principles for handling personally identifying information (the "toxic waste" framing):**

1. Do not touch it unless you have to.
2. If you have to touch it, learn how or whether to do so — mistakes can be fatal or seriously damaging.
3. Do not use normal methods to transport (transfer) it.
4. Attempt to crack the whip over contractor handling.
5. Do not store some of it at all.
6. Store what you need, in a manner avoiding spills; limit access.
7. Be alert for suspicious odours and other red flags.
8. Report spills to relevant people and agencies.
9. Dispose of it only by special means.
10. Get ready to be sued or incur unreasonable expenses no matter how much care you take.

### 9.2 Cryptography for privacy

Each maps to a specific privacy threat:
- **Hashing or encrypting data** — accidental viewing / simple DB query risk. *Warning:* hashing fails for low-entropy data (SSN is ~10⁹ values; a dictionary attack is cheap).
- **Split-key systems** — unauthorised decryption risk. Encrypt with multiple keys so cooperation is required; or use a k-of-n scheme for availability.
- **Private Information Retrieval (PIR)** — DB owner watching client queries. Bandwidth-intensive.
- **Differential Privacy** — DB client running many queries to violate the DB owner's policy. Measure leakage; stop answering when budget is spent. Strong but precise definition.
- **Mixes** — traffic analysis. Pool messages, release in batches; use a network of mixes operated by different parties. Interactive-time (Tor-like) vs batch.
- **Blinding** — surveillance using crypto keys as identifiers. Alice multiplies her key by a blinding factor; CA signs the product; Alice divides the factor out. Maths is commutative.

Read the proper cryptographic literature before implementing any of these — see `domain-cryptosystems.md`.

### 9.3 Compliance and Policy

Two layers:
- **Organisational policies** — vague to start ("only authorised people will be allowed access"), but a useful first step toward technical requirements ("only members of security group X").
- **Regulatory requirements** — vary by jurisdiction (Australia: Privacy Act 1988 and APPs; EU: GDPR; California: CCPA/CPRA; etc.). Verify current state before quoting law to a customer.

**Policy point from Ch. 8:** organisations are sometimes required by law to collect and protect data they would rather not hold, at great expense. There is a legitimate case for industry groups to argue against such mandates and to roll back existing ones.

---

## Cross-references

- For mapping each STRIDE letter back to its underlying threats, see `stride.md`.
- For Appendix B's per-tree mitigation tables, see `attack-trees.md`.
- For five-strategy risk framing (avoid / address / accept / transfer / ignore) when standard mitigations don't fit, see `risk-and-tradeoffs.md`.
- For the underlying crypto, see `domain-cryptosystems.md`.
- For account-handling specifics (login failures, recovery, KBA), see `domain-accounts-identity.md`.
- For privacy-mitigation context, see `privacy-techniques.md`.
- **For cloud-native control families — Zero Trust (NIST SP 800-207), workload identity, policy as code (OPA/Gatekeeper, Kyverno), runtime security (Falco, Tetragon), image signing (Sigstore cosign v3.x), secrets management, CIS Benchmarks — see `cloud-native-mitigations.md`.** For AI/ML mitigations, see `ai-mitigations.md`. For API-specific mitigations (JWT validation, PKCE, DPoP, mTLS-bound tokens), see `api-mitigations.md`. For CI/CD mitigations (SLSA build provenance v1.2, SSDF v1.1 — v1.2 Initial Public Draft December 2025, OpenSSF Scorecard v5.5.0, SBOM verification, signed commits, ephemeral runners), see `cicd-mitigations.md`. <!-- Audited 2026-05-20: cross-references confirmed; added explicit pointers to api-mitigations.md and cicd-mitigations.md. --> <!-- Audited 2026-09-16: Sigstore cosign v3.x (v3.1.3, August 2026), SLSA v1.2, OpenSSF Scorecard v5.5.0 and NIST SP 800-207 confirmed current; SSDF v1.2 IPD (SP 800-218r1 ipd, 17 December 2025) noted, v1.1 remains the final standard, per csrc.nist.gov/pubs/sp/800/218/r1/ipd, retrieved 2026-09-16. -->
