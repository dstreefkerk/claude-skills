# Reference — analytical fallback

This is a minimal analytical reference used **only when the `threat-modeling` skill is not installed**. It carries enough STRIDE and threat content to produce a coherent artefact without the full analytical skill in the room.

**If the `threat-modeling` skill is installed, prefer it.** This file is intentionally thin — it's a safety net, not a replacement. The output the user gets is richer when the full analytical skill is available.

## The four questions (Shostack)

Every threat-modelling activity reduces to four questions:

1. **What are we working on?** Draw the system, usually a DFD with trust boundaries.
2. **What can go wrong?** Find threats — STRIDE is the workhorse technique.
3. **What are we going to do about it?** Mitigate.
4. **Did we do a good job?** Validate the mitigations.

Anchor any artefact in these four. A threat model document missing any of them is incomplete.

Reference: *Threat Modeling: Designing for Security*, Adam Shostack, Wiley, 2014.

## STRIDE

Six categories of threat:

| Letter | Threat | Violates |
|---|---|---|
| **S** | Spoofing | Authentication |
| **T** | Tampering | Integrity |
| **R** | Repudiation | Non-repudiation |
| **I** | Information disclosure | Confidentiality |
| **D** | Denial of service | Availability |
| **E** | Elevation of privilege | Authorisation |

The mnemonic "AINCAA" — Authentication, Integrity, Non-repudiation, Confidentiality, Availability, Authorisation — describes the property each threat violates.

STRIDE applies per-element of the DFD:

| Element | Threats apply |
|---|---|
| External entity | S, R |
| Process | S, T, R, I, D, E |
| Data store | T, R, I, D |
| Data flow | T, I, D |

Trust boundaries are not elements but cluster all six. The data flows crossing a boundary are where threats accumulate.

## DFD elements

| Element | Notation | Description |
|---|---|---|
| External entity | Rectangle | Users, other systems outside your control |
| Process | Circle | Your code running |
| Data store | Parallel lines (cylinder in Mermaid) | Files, databases, logs |
| Data flow | Arrow | Data moving between elements |
| Trust boundary | Dotted line | Where principals change |

**Trust boundaries are the most important element.** Threats cluster where they cross.

## Mitigation by STRIDE letter

| Letter | Primary mitigations |
|---|---|
| **S** | Authentication — passwords, tokens, certificates, MFA, federation |
| **T** | Integrity — hashes, signatures, ACLs, transport security |
| **R** | Non-repudiation — logging, signatures, secure timestamps, audit trails |
| **I** | Confidentiality — encryption (transit and rest), access control, data minimisation |
| **D** | Availability — rate limiting, capacity, redundancy, failover, DDoS protection |
| **E** | Authorisation — least privilege, role-based access, capability checks at every entry |

## Five risk strategies (Shostack Ch. 9)

When a threat is identified, choose one strategy:

- **Avoid** — remove the threat surface from the design.
- **Address** — implement controls (the most common).
- **Accept** — acknowledge the risk and don't mitigate; requires a documented business reason.
- **Transfer** — move the risk to a third party (insurance, vendor contract, accountability).
- **Ignore** — Shostack lists this for completeness but it is never the right answer; *"ignore"* is what happens when no risk strategy is chosen.

## Common threats by surface (quick reference)

The full `threat-modeling` skill has separate reference files for each of these surfaces with comprehensive coverage. This is a minimal subset.

### Public API (REST or GraphQL)

- Unauthenticated access (S).
- Token theft (S).
- Replay attacks (S, T).
- Authorisation bypass (E).
- Excessive data exposure (I).
- Rate limiting absent (D).
- Logging insufficient for incident response (R).
- For GraphQL: query depth, query complexity, batch attack, introspection in production.

OWASP API Security Top 10 (current edition) and OWASP Top 10 (web) cover these in depth.

### OAuth 2.0

- Client credential theft (S).
- Insufficient scope checks (E).
- Token replay (S).
- Audience confusion (S, E).
- PKCE not enforced (S).
- Refresh token mishandling (S).

RFC 6749 (OAuth 2.0), RFC 6819 (OAuth Threat Model), RFC 9700 (OAuth Best Current Practice).

### Webhook receivers

- Signature not verified (T, S).
- Replay (T).
- Inbound IP not restricted (S).
- Payload size attacks (D).
- Downstream effects from untrusted payloads (T, E).

### Data storage (PII)

- Encryption at rest absent or weak (I).
- Access not least-privileged (E, I).
- Backups not encrypted (I).
- Logs contain PII (I).
- Retention not enforced (I).
- Right-to-deletion not supported (compliance + I).

### LLM-integrated app

- Prompt injection — direct and indirect (T, E).
- Training-data extraction (I).
- Jailbreak (E).
- Excessive agency (E).
- Output filtering bypass (I, T).
- Supply chain — model artefact tampering (T).

OWASP LLM Top 10 (2025 edition) covers these.

### AI agent (tool-calling)

- Tool poisoning (T).
- Authority creep — agent gains tools it shouldn't (E).
- Memory poisoning (T).
- Cross-session contamination (I).
- Autonomy without oversight (E).

OWASP ASI Top 10 (2026 edition) covers these.

### Kubernetes cluster

- RBAC misuse — overly broad ClusterRoles (E).
- Insecure pod (privileged, hostPath, hostNetwork) (E).
- Image not signed (T).
- Secrets in env vars rather than mounted from a secret store (I).
- NetworkPolicy absent (I, T).
- etcd not encrypted (I).

OWASP Kubernetes Top Ten and the Microsoft Threat Matrix for Kubernetes cover these.

### CI/CD pipeline

- Source-control credential theft (T, E).
- Third-party Actions / plugins not pinned to digest (T).
- Pipeline runs in privileged context (E).
- Secrets exposed in build logs (I).
- Artefact signing absent — SLSA L0 (T).

OWASP CI/CD Top 10 covers these.

## Universal heuristics

A short selection from the `threat-modeling` skill. The full skill has seventeen; these five are the load-bearing ones:

1. **Start with a diagram and trust boundaries.** Threats cluster where boundaries cross.
2. **Be software-centric.** Don't start with attacker personas or asset lists.
3. **Play chess, not solitaire.** When you mitigate a threat, ask what the attacker does next.
4. **The best is the enemy of the good.** Ship reasonable mitigations and iterate; don't wait for NSA-grade.
5. **For LLMs and agents: treat the prompt as untrusted input.** The model cannot distinguish system prompt from user input from retrieved content.

## What this fallback does not cover

This file is intentionally minimal. It does **not** cover:

- The full STRIDE elicitation table per element (use `threat-modeling/references/stride.md`).
- Attack trees (use `threat-modeling/references/attack-trees.md`).
- Attack libraries — OWASP, CAPEC, MITRE ATT&CK (use `threat-modeling/references/attack-libraries.md` and friends).
- Privacy techniques — Solove, LINDDUN, Contextual Integrity (use `threat-modeling/references/privacy-techniques.md`).
- AI/ML specifics — adversarial ML, OWASP LLM Top 10, ATLAS, NIST AI RMF (use the AI files in the `threat-modeling` skill).
- Cloud-native specifics — Kubernetes threats, container supply chain, CI/CD, cloud IAM (use the cloud-native files).
- Domain-specific references — accounts/identity, human factors, cryptosystems.

When the user asks for any of these in depth, recommend installing the `threat-modeling` skill.

## How to use this fallback in artefacts

When a template or reference references analytical content:

- Default text: *"For STRIDE detail, see `threat-modeling/references/stride.md`."*
- Fallback text (when `threat-modeling` not installed): *"For STRIDE detail, see this skill's `references/analytical-fallback.md` §STRIDE."*

The agent should detect which case applies at generation time and emit the right pointer.
