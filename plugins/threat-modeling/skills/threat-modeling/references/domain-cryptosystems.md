# Domain — Threats to Cryptosystems

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 16 ("Threats to Cryptosystems").

Cryptography is the art of communicating securely in the presence of adversaries. Use crypto in addressing spoofing (authentication), tampering (integrity), repudiation (non-repudiation/signatures), and information disclosure (confidentiality). It is **not magic security dust** — applied incorrectly it can create overconfidence and worse outcomes than using nothing at all.

This file is a reference. It does not replace a real cryptography text. For anything beyond the largest building blocks, read Ferguson, Schneier, and Kohno's *Cryptography Engineering* (Wiley, 2012). To learn crypto, **start by breaking cryptosystems in a lab**, not by building them — if you try to build first you will inevitably have false confidence.

## Table of contents

1. Cryptographic primitives — basic, privacy, modern
2. Classic threat actors specific to cryptosystems
3. Attacks against cryptosystems
4. Building with crypto — choices, upgrades, key management, authenticating before decrypting
5. **The six things to remember about crypto** (verbatim)
6. Kerckhoffs's Principle
7. Post-quantum cryptography and crypto-agility

---

## 1. Cryptographic primitives

### 1.1 Basic primitives

| Primitive | Goal | Input | Output |
|---|---|---|---|
| Symmetric cryptography | Confidentiality | Plaintext (any length) | Ciphertext (same length) |
| Asymmetric (signature) | Authentication | Plaintext (any length) | Fixed-length signature |
| Asymmetric (key agreement) | Key agreement | Counterparty information | A session key |
| Hash | Fingerprint | Plaintext (any length) | Fixed-length message-dependent fingerprint |
| PRNG | Randomness | Various | Hard-to-predict bits |

#### Symmetric cryptography

Same key used to encrypt and decrypt. Caesar cipher is a (very simple) instance. Symmetric systems protect against information disclosure attacks **when the key is secure**. Establishing the key securely is hard; historically governments used couriered briefcases (expensive and slow).

Two flavours:
- **Block ciphers** — encrypt a fixed-size block (often 128 bits) with the key. Many constructions add an **initialisation vector (IV)** so identical plaintexts don't produce identical ciphertexts.
- **Stream ciphers** — produce a key stream XORed against the plaintext. Reusing a key stream is catastrophic (XOR of two ciphertexts reveals XOR of plaintexts).

**Simple rule for symmetric:** use AES in CBC or CTR mode. Avoid ECB ("electronic code book", or "Extreme Cryptographic Blunder" — the patterns in encrypted images using ECB are famous). Avoid RC4 — too hard to use securely (so much so that *Cryptography Engineering* doesn't even mention it).

#### Asymmetric cryptography

Two related keys: a **public key** anyone can use to encrypt to you or verify your signature, and a **private key** only you hold for decrypting or signing. Modern algorithms: RSA, ECC, etc. Asymmetric is much slower than symmetric — typical use is **hybrid**: asymmetric to agree on a symmetric session key, symmetric for the actual bulk encryption.

#### Hash functions

Take arbitrary-length input, produce fixed-length digest. Properties wanted:
- **Pre-image resistance** — given a hash, hard to find a message producing it.
- **Second pre-image resistance** — given a message, hard to find a different message producing the same hash.
- **Collision resistance** — hard to find any two messages with the same hash.

**Don't use MD5 or SHA-1** for security purposes. Use SHA-256 or SHA-3. SHA-1 was formally deprecated by NIST for digital-signature use in 2030 transition guidance; in new designs treat it as broken today.

#### PRNGs (pseudo-random number generators)

Cryptographic randomness must be **unpredictable**, not merely "random looking". Use the OS's CSPRNG (e.g. `/dev/urandom` on unix, `BCryptGenRandom` on Windows). Don't use C's `rand()`, Python's `random` module, or similar for security. Poor randomness silently destroys the security of every cryptosystem built on it.

### 1.2 Privacy primitives

For preventing information disclosure beyond just data confidentiality:

- **Steganography** — hiding messages. Encode a message in the least-significant bits of a photograph; also used for anti-piracy watermarking. Effective steganography hides the *fact of communication*. Best work appears at the Information Hiding Conference.
- **Mixes and mix networks** — take a set of messages, mix them together, send them out unlinked from the sender. Generally require latency.
- **Onion routing** — wraps messages in multiple layers of encryption that are unwrapped one at a time (like an onion). Tor is the best-known implementation.
- **Blinding** — sign a message without seeing its content. See `mitigations.md` §9.2.

### 1.3 Modern cryptographic primitives

When your problem fits one of these, use it rather than cobbling together from basic primitives.

- **Perfect Forward Secrecy (PFS)** — if a long-term key is later compromised, messages sent under PFS cannot be decrypted retrospectively.
- **Authenticated Key Exchange (AKE)** — establishing a confidential, authenticated, integrity-protected channel over an adversary-controlled connection. So hard that cryptographers are developing primitives specifically to address it. Related: ACCE (authenticated and confidential channel establishment). **Defer to experts** — start with Giesen's "On the Security of TLS Renegotiation" (2013).
- **Random oracles** — a construct that responds to any query with a randomly chosen response, always returning the same response for the same query. Used in mathematical proofs. **Today's hash functions are not random oracles.** Don't be fooled into thinking a proof "in the random oracle model" automatically means the system is secure against an attacker armed with actual hash functions.
- **Proven cryptosystems** — three caveats: (1) proofs may not cover what you're worried about; (2) proofs are sometimes mathematically too complex for non-mathematicians to follow; (3) most proofs rest on implicit assumptions that cryptographers expect their audience to understand (Koblitz, 2007).
- **Certificates and PKI** — a public key plus identity binding signed by a certificate authority. Three parts depending on how you count: public part (key + signature), private part (must never be shared), certificate file. Generate keys on the machine that will use them; never let private keys leave that machine.

---

## 2. Classic threat actors

Cryptographers use named participants so variables track readable identities:

- **Alice and Bob** — the parties trying to communicate securely. Introduced in the original RSA paper.
- Additional participants alphabetically (Carol, Chuck, Dave...) — but generally not "E" names, reserved for Eve.
- **Eve** — an *eavesdropper*. Taps into the network between Alice and Bob, but is *unwilling or unable* to modify communications. Eve takes advantage of *information disclosure* threats to violate confidentiality.
- **Mallory** — *active* attacker. Can create, destroy, modify communications. Usually also eavesdrops. Mallory takes advantage of spoofing, tampering, information disclosure, and DoS threats. Mallory's messages can implement repudiation as a second-order effect of successful spoofing or tampering.
- **Alice or Bob as traitor** — after betrayal, blackmail, or threat, Bob actively turns against Alice (or vice versa). These attacks usually subvert a shared secret or trick Alice's software into operations not intended by Alice. Maps less cleanly to STRIDE — usually information disclosure or EoP.
- **Trent** — a *trusted third party* who, by mutual agreement, can perform operations everyone will believe.
- **Victor** — also trusted, but only performs *verification* operations.

**Important note on "trust":** in cryptography, *"trusted"* describes what the party **can** do, not what you **expect** them to do. *"A trusted but not trustworthy person was caught selling secrets"* makes sense in cryptographer-speak. When you see a protocol assert trust in Trent or Victor, ask: do you want to *rely* on that party to behave well? What's the downside if they betray you? Are there alternatives that remove the need to rely on them at all? Terms like *"relied-upon"* are clearer than *"trusted"* but more awkward.

---

## 3. Attacks against cryptosystems

Successful cryptographic attacks usually lead to **information disclosure** or **tampering that the crypto is intended to prevent**.

A selective list (linear and differential cryptanalysis are intentionally omitted — they're mathematical attacks on cipher *design* and recommended algorithms have been vetted against them):

- **Known ciphertext** — Eve has only the ciphertext (and maybe addressing info). Radio intercept of an encrypted message.
- **Known plaintext** — Eve has matching plaintext and ciphertext, and tries to derive the key.
- **Chosen plaintext** — Eve can have arbitrary plaintexts encrypted (e.g. via Alice's automated encryption service) and observe the ciphertexts.
- **Chosen ciphertext** — Eve can have arbitrary ciphertexts decrypted (e.g. a system that returns "valid/invalid" responses for arbitrary submissions) and observe results. *Adaptive* chosen ciphertext is the same with Eve choosing each new query based on previous results — devastatingly powerful.
- **Side-channel attacks** — timing, power consumption, electromagnetic radiation, sound. Defend with constant-time cryptography, blinding, shielding. **For design-time positions on when side-channel hardening is required (physical-access adversary, co-tenancy, microarchitectural visibility) versus over-engineered for the threat surface, see `hardware-firmware-embedded.md` §4.** Side-channels covered there include the cache family (Spectre, Meltdown, MDS, Downfall), power analysis (SPA/DPA/CPA), EM emanations, acoustic, Rowhammer / DRAMA, and the 2025 TEE.fail DDR5 bus attack (covered in detail at `confidential-computing-and-tees.md` §7.1). <!-- Audited 2026-05-26: side-channel design-time pointer added per GitHub feature request #5. -->
- **Replay attacks** — capture a legitimate encrypted message and replay it later.
- **Man-in-the-middle (MITM)** — Mallory inserts himself between Alice and Bob, perhaps doing two separate key exchanges with each.
- **Downgrade attacks** — force the protocol into a weaker mode that's easier to break.
- **Padding oracle attacks** — exploit error messages that reveal whether decryption padding was valid.
- **Key recovery** — direct attempts to recover the secret key.

---

## 4. Building with crypto

### 4.1 Making choices

Make choices — don't offer an infinite list of options. An infinite-options API is hard to test, hard to upgrade, and easy to misconfigure. Pick the best option for the problem; expose configurability only when you genuinely have multiple use cases.

### 4.2 Preparing for upgrades

**Plan for upgrades from the start.** Cryptographic primitives age. SHA-1 was once standard; SHA-1 is now broken. Design every system so the algorithm can be replaced without breaking everything else.

Concrete patterns: versioning crypto outputs ("v1:<ciphertext>"), supporting multiple algorithms during transition, automated re-encryption on data access, periodic key rotation.

### 4.3 Key management

This is where most real-world systems fail. Key management ranges from secure storage of a long-term key on one machine, to coordinated multi-party key generation with backup. Get every layer:

- **Generation** — sufficient entropy, ideally on the machine that will use the key.
- **Storage** — hardware security modules (HSMs), OS-protected key stores, never in source code. For workloads that must prove their identity to a key-management service cryptographically (not merely via IAM-asserted identity), use TEE-resident keys with attestation-gated release — see `confidential-computing-and-tees.md` §§3-4. <!-- Audited 2026-05-25: TEE-resident key pattern noted per GitHub feature request #4. -->
- **Distribution** — how do legitimate parties get the keys they need? PKI, manual, key-agreement protocols?
- **Rotation** — how often, by what trigger, how to phase in.
- **Revocation** — when a key is compromised, how do you stop everyone from trusting it?
- **Expiry** — set sensible expiration; design renewal flows that don't break the system.

### 4.4 Authenticating before decrypting

**Always authenticate ciphertext before decrypting it.** Many attacks (padding oracles, Vaudenay attacks) work by feeding malformed ciphertext to a system that decrypts then reports errors. Use authenticated encryption (AES-GCM, ChaCha20-Poly1305) which combines confidentiality and integrity in one primitive. If you must compose separately, encrypt-then-MAC.

---

## 5. The six things to remember about crypto

Verbatim from Ch. 16 §"Things to Remember about Crypto":

### 5.1 Use a Cryptosystem Designed by Professionals

*"The design and analysis of new cryptosystems is a specialised field of mathematics, and the tools that cryptanalysts have developed over the last 40 years go through amateur systems like a chainsaw goes through puppies. Really. It's that ugly. If you don't know what an adaptive chosen plaintext attack is or why you'd need to worry about it, let me simplify this: use the highest-level protocol or system designed by professionals which meets your security requirements."*

The only exception: if you work for a national cryptographic agency, you may have in-house algorithms. (Shostack: *"Please send me a copy. I'll review them and let you know if they're acceptable."*)

### 5.2 Use Cryptographic Code Built and Tested by Professionals

Distinct from §5.1. Use the **crypto libraries** built into your OS, or an implementation that's solid and well tested. Subtle mistakes creep in if you implement your own. **Faster, cheaper, and more reliable to use crypto than to re-implement it.**

### 5.3 Cryptography Is Not Magic Security Dust

A powerful toolset for solving well-defined problems. Apply the tools appropriately. If you're coding an SSL connection (using a standard library, of course), have you thought through the failure modes and what should happen in each, and implemented that error-handling code? If you can't answer in detail, you don't have an SSL system — you have a "we tried to bolt on crypto" system.

### 5.4 Assume It Will All Become Public

Restatement of Kerckhoffs's Principle: *"the system must not require that it is a secret, and it must be able to fall into enemy hands."* Your system has two parts: a system (widely known and deployed) and a key (regularly and easily changed). The password management systems in Ch. 14 are the best we know how to do precisely because security experts have discussed them at length — **the only secrets are the passwords themselves**.

Common violation: **embedding a symmetric key in your code**. That key is available to everyone with a debugger. Don't do it.

### 5.5 You Still Need to Manage Keys

All the preceding advice aside, sometimes you must manage keys with local code or manually to ensure what's happening is what you think is happening. OpenSSL can't check whether the domain name matches the certificate (different layer). Windows' `CertGetCertificateChain()` will by default chain to any of the ~100 roots in the Root Certificate Store. Whatever you manage: ensure entropy on creation, secure storage, and appropriate revocation/expiry.

### 5.6 Secret Systems: Kerckhoffs and His Principles

(See §6 below for the full treatment.)

---

## 6. Kerckhoffs's Principle

Auguste Kerckhoffs (1883). Of his original six principles, two are routinely called "Kerckhoffs's Principle". The two most invoked:

1. *"[The cryptographic system] must not be required to be secret, and it must be able to fall into the hands of the enemy without inconvenience."*
2. *"Its key must be communicable and retainable without the help of written notes, and changeable or modifiable at the will of the correspondents."*

These survive because they carry subtle wisdom. The first part of his third principle (not quoted here) relates to useful properties of passwords. The core: the system must not be secret, implying we need something users can modify (a key).

**Read this carefully.** It's often glossed as *"security by obscurity doesn't work"*. That's true at one level — but security still requires that some things (keys) remain secret. Distinguish:
- **Obscurity** = hard to find.
- **Secret** = intentionally hidden.

**There is nothing inherently wrong with a system being secret, as long as everyone relying on its security has sufficient confidence that it has undergone sufficient scrutiny.** If your customers or prospects are arguing about your secret sauce, by definition they do not have that confidence.

### Physical vs digital secrecy

Secrecy works differently in physical and digital domains:

- **Physical** — an attacker who wants to steal the Colonel's secret recipe must enter the kitchen, watch as the herbs and spices are blended, and risk exposure / challenge / arrest. Even probing the security measures around the kitchen is risky.
- **Digital** — attackers can obtain a copy of a popular program, set up a computer, and probe at home with zero risk.

This difference is usually implicit and leads to different views of secrecy across communities. Protecting the location of a security camera makes less sense once you've released a brick-for-brick model of headquarters (Swire, 2004). Service operators may extract more value from obscurity than product shippers because services can observe probing — but only if you actually detect probes, analyse what you detect, and respond appropriately.

---

## 7. Post-quantum cryptography and crypto-agility

<!-- Audited 2026-05-20: section added per topic-additions.md §1. NIST finalised FIPS 203, 204, and 205 on 13 August 2024 per csrc.nist.gov/pubs/fips/203/final, /204/final, /205/final, retrieved 2026-05-20. -->

Shostack 2014 predates the operational arrival of post-quantum cryptography. NIST finalised the first post-quantum standards on **13 August 2024**:

- **FIPS 203 — ML-KEM** (Module-Lattice-Based Key-Encapsulation Mechanism, derived from CRYSTALS-Kyber). Replaces classical key-encapsulation for the confidentiality leg of hybrid encryption. Parameter sets: ML-KEM-512, ML-KEM-768, ML-KEM-1024.
- **FIPS 204 — ML-DSA** (Module-Lattice-Based Digital Signature Algorithm, derived from CRYSTALS-Dilithium). Replaces classical digital signatures (RSA, ECDSA) for authentication.
- **FIPS 205 — SLH-DSA** (Stateless Hash-Based Digital Signature Standard, derived from SPHINCS+). A hash-based alternative for signatures, slower but built on different mathematical assumptions to ML-DSA.

### 7.1 The threat-model shift

The threat is **"harvest now, decrypt later"** (HNDL): an attacker with sufficient resources captures encrypted traffic today and decrypts it once a cryptographically relevant quantum computer (CRQC) becomes available. Anything where the **confidentiality window is long** — health records, intelligence material, long-lived contracts, identity attributes, infrastructure secrets — must be modelled against this threat regardless of the current state of quantum hardware. Authentication and signatures have a different risk profile: a future CRQC cannot retroactively forge a signature that has already been verified, but it can forge a new signature against an old key.

### 7.2 Crypto-agility is the practical control

The single most important post-quantum design property is **crypto-agility** — the ability to swap algorithms without redesigning the system. This is Shostack's §4.2 *"prepare for upgrades"* restated under a sharper deadline. Concrete patterns:

- Versioned ciphertext envelopes (`v1:` for classical, `v2:` for hybrid, `v3:` for PQ-only).
- Algorithm identifiers as data, not as code paths.
- Negotiated cipher suites (TLS-style) rather than hardcoded primitives.
- Key-management systems that can rotate the underlying algorithm, not just the key.

If your system today cannot replace its KEM or its signature algorithm without a re-architecture, post-quantum migration will require that re-architecture anyway. Building agility now is cheaper than retrofitting it later.

### 7.3 Hybrid is the migration path

Most current deployments are moving through a **hybrid** stage — classical (X25519, ECDH) combined with post-quantum (ML-KEM) so that the result is secure if *either* primitive holds. TLS 1.3 implementations from Google, Cloudflare, and AWS have shipped hybrid key exchange in production. Hybrid signatures (e.g. ECDSA + ML-DSA) are following on a slower path. Pure post-quantum deployment without a classical fallback is appropriate where the protocol can absorb the larger key and signature sizes and where the implementation has been thoroughly reviewed.

### 7.4 What to verify in your system

- **Inventory the cryptography.** Where is RSA / ECDSA / ECDH used? Which protocols, which libraries, which embedded devices?
- **Classify by confidentiality window.** Data with long-lived confidentiality requirements is the migration priority.
- **Check vendor roadmaps.** TLS libraries, HSMs, code-signing systems, PKI products are at different stages of PQ readiness.
- **Plan for hybrid first.** Pure-PQ migration introduces interoperability risk; hybrid is the de-facto safe interim.
- **Treat signatures and KEMs separately.** They have different threat profiles and different operational impact (signature size affects throughput more than KEM size).

### 7.5 Current migration guidance

- **NIST IR 8547** — Transition to Post-Quantum Cryptography Standards. Still an **initial public draft** (published 12 November 2024; comment period closed 10 January 2025; no final version as of audit). The draft sets the planning horizon: quantum-vulnerable algorithms (RSA, ECDSA, ECDH at 112-bit security) deprecated after **2030** and disallowed after **2035**. Treat the dates as the migration deadline even though the document is not yet final. <!-- Audited 2026-09-16: NIST IR 8547 confirmed still IPD per csrc.nist.gov/pubs/ir/8547/ipd, retrieved 2026-09-16; 2035 removal target confirmed per csrc.nist.gov/projects/post-quantum-cryptography. -->
- **NIST SP 800-227** — *Recommendations for Key-Encapsulation Mechanisms* (final, 18 September 2025). The reference for how to use ML-KEM (and any KEM) correctly, including hybrid constructions.
- **HQC** — selected 11 March 2025 (NIST IR 8545) as a backup KEM built on code-based rather than lattice assumptions; a draft standard is expected but not yet published. **FIPS 206 (FN-DSA, derived from FALCON)** was likewise not yet published as a draft at audit. Neither changes the advice above — ML-KEM and ML-DSA remain the primary migration targets. <!-- Audited 2026-09-16: SP 800-227 final and HQC selection per csrc.nist.gov/projects/post-quantum-cryptography/news, retrieved 2026-09-16; FIPS 206 not found on csrc.nist.gov as draft or final at retrieval. -->
- **CISA Post-Quantum Cryptography Initiative** — government-sector roadmap and resources.
- **CNSA 2.0** — U.S. National Security Agency suite for National Security Systems, mandating ML-KEM and ML-DSA for relevant systems on a published schedule.

The six things to remember about crypto (§5) all still apply: use professionally designed cryptosystems (don't roll your own PQ primitives — they exist for a reason); use professionally built libraries; PQ is not magic security dust either; assume the algorithm will be public (Kerckhoffs); still manage keys (PQ keys are larger and have different storage characteristics); Kerckhoffs's principle still holds.

---

## Cross-references

- For the per-STRIDE-letter mitigation that uses cryptography (especially mitigating spoofing, tampering, info-disclosure), see `mitigations.md`.
- For privacy-specific crypto (blinding, mixes, differential privacy), see `privacy-techniques.md` §7.2.
- For the spoof/tamper/info-disclosure attack trees that involve crypto (B-3 spoof data flow, B-5 tamper data flow, B-9 info disclosure from process, B-10 info disclosure from data flow), see `attack-trees.md`.
- For requirements ("messages will be protected from tampering by a cryptographic integrity mechanism", etc.), see `requirements-cookbook.md` §8.
- For the broader rule "fuzzing is not a mitigation" and how custom crypto is risky and expensive, see `risk-and-tradeoffs.md`.
