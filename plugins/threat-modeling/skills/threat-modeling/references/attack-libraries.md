# Attack Libraries

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 5 ("Attack Libraries").

An attack library is a third elicitation building block (alongside STRIDE and attack trees). Libraries are richer in detail than STRIDE, and unlike attack trees they enumerate categories of attacks rather than mapping a goal to its decompositions.

## When to reach for a library

- The team is unfamiliar with attacker techniques and STRIDE feels too abstract.
- You're building in a well-trodden domain (web, cloud, mobile) where pattern catalogues exist.
- You want to provoke thought during a workshop with concrete examples ("here are five things that have actually been done").

**Don't** use a library as your only technique — libraries are static lists. Anything not in the list won't be found by the library. Use libraries to augment STRIDE, not replace it.

---

## Properties of attack libraries (Ch. 5 §"Properties of Attack Libraries")

Three decisions every library implicitly or explicitly makes:

1. **Audience** — who is the library for? "Library of Malware Traffic Patterns" targets IDS authors and network operators; it doesn't explain how malware works because that audience already knows. Get this wrong and the library is either patronising or impenetrable.
2. **Detail versus abstraction** — STRIDE sits at the abstract end; a checklist sits at the detailed end. Between them: OWASP Top Ten (relatively abstract); CAPEC (highly detailed). Shostack's Figure 5-1:

```
STRIDE          OWASP Top 10           CAPEC          Checklist
Abstract        ───────────────────────────────────►   Detailed
```

3. **Scope** — if it isn't seen in a network trace, it doesn't belong in a malware traffic library; if it doesn't impact the web, it doesn't belong in OWASP.

The "sweet spot" is detailed enough to provoke thought without becoming a tedious checklist. A good library reminds users it is **not complete** — for example, the Elevation of Privilege card game uses ace cards as wildcards giving an extra point for a threat not in the deck.

---

## Libraries vs. checklists

Checklists prevent *specific* known problems from recurring. They are concise and actionable. Atul Gawande's *The Checklist Manifesto* (2009) makes the positive case.

But the modelling work is **already done** when the checklist is written. A checklist helps you avoid the problems the author thought of; it will not help you find a threat the author didn't anticipate. Checklists are **narrower** than threat modelling.

**Rule for using a checklist responsibly:** treat it as a backstop after threat modelling, never as a replacement for trained judgement.

---

## Libraries vs. literature reviews

A literature review is essentially "consult prior knowledge of attacks on systems like ours". It is a natural starting point in threat modelling (Ch. 2).

A literature review *becomes* the seed of a library when you abstract the attacks and group them. Useful technique: **zoo it** — collect attacks in a wiki or shared document, with enough concrete detail per entry that an analyst can dig in, then iteratively group and regroup.

If you want multiple analysts to classify consistently (so-called "inter-rater consistency"), build a flowchart with stage-by-stage questions. Reading *Sorting Things Out: Classification and Its Consequences* (Bowker & Star, 2000) before launching a serious library project is time well spent — the grouping work is harder than it looks.

---

## CAPEC — Common Attack Pattern Enumeration and Classification

MITRE's catalogue. As of Shostack's 2014 writing, 476 attack patterns in 15 top-level groups. The catalogue has grown since — verify current counts and structure at MITRE's website before quoting numbers to a customer. <!-- Audited 2026-05-20: CAPEC current version 3.9 (24 January 2023), 559 attack patterns per capec.mitre.org, retrieved 2026-05-20. -->

The current CAPEC release is **v3.9** (24 January 2023; 559 attack patterns).

**The 15 CAPEC categories (per Ch. 5):**
1. Data Leakage Attacks
2. Resource Depletion
3. Injection (injecting control-plane content through the data plane)
4. Spoofing
5. Time and State Attacks
6. Abuse of Functionality
7. Probabilistic Techniques
8. Exploitation of Authentication
9. Exploitation of Privilege / Trust
10. Data Structure Attacks
11. Resource Manipulation
12. Network Reconnaissance
13. Social Engineering Attacks
14. Physical Security Attacks
15. Supply Chain Attacks

**A complete CAPEC entry contains:**

- Typical severity
- Description (summary + attack execution flow)
- Prerequisites
- Method(s) of attack
- Examples
- Attacker skills or knowledge required
- Resources required
- Probing techniques
- Indicators / warnings of attack
- Solutions and mitigations
- Attack motivation / consequences
- Vector
- Payload
- Relevant security requirements, principles, and guidance
- Technical context
- Bookkeeping fields (identifier, related patterns and vulnerabilities, change history)

Each entry is also tagged with a completeness rating (from "hook" to "complete") — *use this*. Hook-level entries are stubs and shouldn't be treated as definitive.

### How to use CAPEC

Two practical approaches:

- **Category review** — walk a system against each of the 15 categories. Faster (15 buckets) and avoids the trap of 40+ hours of work (475 entries × 5 minutes each).
- **Pattern review** — walk a system against individual patterns relevant to the domain. Use this for narrow, focused subsystems where the surface is small enough to make per-pattern review tractable.

A third approach: **training material**. Use CAPEC to seed a one-day class teaching the breadth of attack types.

### Exit criteria for CAPEC

When doing a category review, the bar is at least one issue identified per categories 1–11 (Data Leakage, Resource Depletion, Injection, Spoofing, Time and State, Abuse of Functionality, Probabilistic Techniques, Exploitation of Authentication, Exploitation of Privilege/Trust, Data Structure Attacks, Resource Manipulation) and possibly one per categories 12–15 (Network Reconnaissance, Social Engineering, Physical Security, Supply Chain). If a category yields no threats, document *why* — it's evidence of either thorough mitigation or unconsidered scope.

### Perspective on CAPEC

CAPEC's size and scope can be intimidating; the impression of completeness may suppress creative thinking from experienced analysts. The mitigation guidance per entry compensates somewhat — when you have an attack, CAPEC tells you how it is normally addressed.

Contrast with STRIDE: STRIDE is a set of *security properties* (you defend by preserving the property). CAPEC is a set of *attacks* (you defend by patching each path). CAPEC is a richer elicitation aid; STRIDE makes mitigation easier to reason about. They are complements, not substitutes.

---

## OWASP Top Ten

The Open Web Application Security Project publishes a Top Ten Risks list, refreshed every few years on the basis of OWASP volunteer input and real-world data. The current list is **OWASP Top Ten 2025** (released November 2025 at Global AppSec DC, supersedes the 2021 edition):

<!-- Audited 2026-05-20: updated from OWASP Top Ten 2013 to 2025 edition per owasp.org/www-project-top-ten/, retrieved 2026-05-20. Verbatim category list from canonical source. -->

1. A01:2025 – Broken Access Control
2. A02:2025 – Security Misconfiguration
3. A03:2025 – Software Supply Chain Failures
4. A04:2025 – Cryptographic Failures
5. A05:2025 – Injection
6. A06:2025 – Insecure Design
7. A07:2025 – Authentication Failures
8. A08:2025 – Software or Data Integrity Failures
9. A09:2025 – Security Logging and Alerting Failures
10. A10:2025 – Mishandling of Exceptional Conditions

For historical reference, the 2013 list (the one in Shostack) was: Injection; Broken Authentication and Session Management; Cross-Site Scripting; Insecure Direct Object References; Security Misconfiguration; Sensitive Data Exposure; Missing Function Level Access Control; Cross-Site Request Forgery; Components with Known Vulnerabilities; Invalidated Requests and Forwards.

The list has been revised since (refreshed roughly every three to four years). **Verify against owasp.org before quoting the list to a customer.** The structural advice in Ch. 5 still applies regardless of version.

Each entry carries: threat agents; attack vectors; security weaknesses; technical and business impacts; "am I vulnerable?" checklist; "how do I prevent this?" guidance.

**How to use OWASP Top Ten in threat modelling:**

- If you're building a web app, the Top Ten is a good *adjunct* to STRIDE.
- Two items (Cross-Site Scripting and Cross-Site Request Forgery) are arguably better as **test-planning input** than threat-modelling input — they're sufficiently well-understood that the modelling work is done.
- One promising hybrid: a "Top Ten per Element" framing analogous to STRIDE-per-Element, or check each item at points where a data flow crosses a trust boundary.

The OWASP Top Ten is part of several OWASP-suggested web security methodologies. Use them in concert:

<!-- Audited 2026-05-20: added explicit version references for ASVS, MASVS, WSTG, Proactive Controls per source-verification.md, retrieved 2026-05-20. -->
<!-- Audited 2026-09-16: OWASP Top Ten 2025, ASVS 5.0.0, API Security Top 10 2023, CI/CD Top 10 v1.0 and CAPEC 3.9 all re-verified as current with no change per owasp.org/Top10/2025/, owasp.org/www-project-application-security-verification-standard/, owasp.org/API-Security/, capec.mitre.org, retrieved 2026-09-16. -->

- **OWASP ASVS** (Application Security Verification Standard) — **v5.0.0** (30 May 2025; supersedes 4.0.3). ~350 requirements across 17 chapters; new chapters include V3 Web Frontend Security, V9 Self-Contained Tokens, V10 OAuth/OIDC, V17 WebRTC.
- **OWASP MASVS** (Mobile Application Security Verification Standard) — **v2.1.0** (18 January 2024). Eight control groups: MASVS-STORAGE, MASVS-CRYPTO, MASVS-AUTH, MASVS-NETWORK, MASVS-PLATFORM, MASVS-CODE, MASVS-RESILIENCE, MASVS-PRIVACY. Companion testing guide: **OWASP MASTG v2.0.0** (30 June 2026 — completes the multi-year refactor into modular, machine-readable tests, techniques, tools and demos). Companion weakness catalogue: **OWASP MASWE v1.0.0** (Mobile Application Security Weakness Enumeration, 17 August 2026 — first stable release; 78 weaknesses mapped to the eight MASVS control groups, with IDs that are never reused or renumbered). <!-- Audited 2026-09-16: MASVS v2.1.0 confirmed current; MASTG v2.0.0 (30 June 2026) and MASWE v1.0.0 (17 August 2026) added per github.com/OWASP/owasp-mastg/releases and github.com/OWASP/maswe/releases, retrieved 2026-09-16. -->
- **OWASP WSTG** (Web Security Testing Guide) — **v4.2** (3 December 2020; v5.0 in development). <!-- Audited 2026-09-16: WSTG v4.2 confirmed as latest stable, v5.0 still in development per owasp.org/www-project-web-security-testing-guide/, retrieved 2026-09-16. -->
- **OWASP Proactive Controls** — **v4 / 2024** (supersedes v3 / 2018). Ten controls: C1 Implement Access Control; C2 Use Cryptography to Protect Data; C3 Validate all Input & Handle Exceptions; C4 Address Security from the Start; C5 Secure By Default Configurations; C6 Keep your Components Secure; C7 Secure Digital Identities; C8 Leverage Browser Security Features; C9 Implement Security Logging and Monitoring; C10 Stop Server Side Request Forgery.
- **OWASP Cheat Sheet Series** — continuously updated.

### OWASP API Security Top 10

A separate OWASP list targeting REST and GraphQL APIs rather than HTML-rendering web applications. The **2023 edition** (current; supersedes 2019) is the canonical short-form attack library for API design-time threat modelling — use it as an OWASP-style adjunct to STRIDE, analogous to the web Top Ten. API1:2023 *Broken Object Level Authorization* is the dominant API failure mode across every recent breach report.

<!-- Audited 2026-05-20: OWASP API Security Top 10 2023 confirmed as current per owasp.org/API-Security/, retrieved 2026-05-20. No newer edition released. -->

For the full verbatim list with descriptions, STRIDE/AINCAA mappings, per-entry threats, and mitigation pointers see `owasp-api-top10.md`. For the orientation into the API security extension see `api-security-overview.md`.

### OWASP Top 10 CI/CD Security Risks

A separate OWASP list targets CI/CD-specific risks rather than web-application risks. Current version: **v1.0** (October 2022). Verbatim categories:

<!-- Audited 2026-05-20: OWASP Top 10 CI/CD Security Risks v1.0 (October 2022) confirmed as current per owasp.org/www-project-top-10-ci-cd-security-risks/, retrieved 2026-05-20. -->

1. CICD-SEC-1: Insufficient Flow Control Mechanisms
2. CICD-SEC-2: Inadequate Identity and Access Management
3. CICD-SEC-3: Dependency Chain Abuse
4. CICD-SEC-4: Poisoned Pipeline Execution (PPE)
5. CICD-SEC-5: Insufficient PBAC (Pipeline-Based Access Controls)
6. CICD-SEC-6: Insufficient Credential Hygiene
7. CICD-SEC-7: Insecure System Configuration
8. CICD-SEC-8: Ungoverned Usage of 3rd Party Services
9. CICD-SEC-9: Improper Artifact Integrity Validation
10. CICD-SEC-10: Insufficient Logging and Visibility

Use as a library when reviewing the security of a CI/CD pipeline. Maps to the deeper CI/CD references: each ID has a primary file in the CI/CD extension (`source-control-threats.md`, `build-environment-threats.md`, etc.). For the full verbatim list with descriptions and cross-references, see `supply-chain-frameworks.md` §10.

---

## Library vs. STRIDE vs. attack tree — which to reach for

| Situation | Reach for |
|---|---|
| Generalist team, broad system | STRIDE (start here) |
| Specific high-stakes node — "all the ways to spoof a client" | Attack tree (Appendix B has 18 ready-made trees) |
| Web application | OWASP Top Ten + STRIDE |
| Cloud-native or microservices | CAPEC categories + STRIDE-per-Interaction |
| Need to provoke a workshop | EoP card deck (a gamified library) |
| Highly specialised domain (ICS, automotive, voting) | Domain-specific tree or library (or build a literature-review zoo) |

---

*Cross-references:*
- For STRIDE itself, see `stride.md`.
- For attack-tree construction and Appendix B's 18 catalogued trees, see `attack-trees.md`.
- For matching CAPEC threats to standard mitigations, see `mitigations.md` §"Addressing CAPEC Threats".
- For the EoP game as a library-as-elicitation tool, see `eop-card-deck.md`.
- **For contemporary adversary-centric libraries — MITRE ATT&CK Enterprise (Cloud and Containers matrices), Microsoft Threat Matrix for Kubernetes, OWASP Kubernetes Top Ten, OWASP CI/CD Top 10, OWASP Serverless Top 10 — see `mitre-attack-cloud-and-containers.md`, `kubernetes-threats.md` §§2-3, `supply-chain-frameworks.md` §10, `serverless-and-event-driven.md` §10.** For AI/ML, see `mitre-atlas.md`.
