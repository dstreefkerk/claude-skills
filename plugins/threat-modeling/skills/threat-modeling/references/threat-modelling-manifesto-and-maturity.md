# Threat Modelling Manifesto and Maturity Models

> Sources, all retrieved May 2026:
> - **Threat Modeling Manifesto** — `threatmodelingmanifesto.org`. Authored by Zoe Braiterman, Adam Shostack, Jonathan Marcil, Stephen de Vries, Irene Michlin, Kim Wuyts, Robert Hurlbut, Brook S.E. Schoenfield, Fraser Scott, Matthew Coles, Chris Romeo, Alyssa Miller, Izar Tarandach, Avi Douglen, Marc French.
> - **OWASP SAMM v2** — *Threat Assessment* security practice (`owaspsamm.org/model/design/threat-assessment/`).
> - **BSIMM** — Building Security In Maturity Model v16 (`bsimm.com`, redirects to `blackduck.com/services/security-program/bsimm-maturity-model.html`), Attack Models (AM) activities. <!-- Audited 2026-05-20: updated from BSIMM v13 to BSIMM16 (published January 2026, 111 contributing organisations). Retrieved 2026-05-20. -->

> - **Microsoft Security Development Lifecycle (SDL)** — current practices (`microsoft.com/en-us/securityengineering/sdl/practices`), particularly Practice #3 *Perform security design review and threat modeling*.
> - **NIST SP 800-218 SSDF v1.1** — Practice PW.1 *Design Software to Meet Security Requirements and Mitigate Security Risks*.

This file is the *what good looks like* reference. The Manifesto frames the values; SAMM and BSIMM frame the maturity progression; Microsoft SDL and NIST SSDF frame the place threat modelling holds in a broader secure-development lifecycle. Use this file when you need to ground a recommendation in canonical authority, or when planning the longer-arc maturity extension of a programme.

## Table of contents

1. The Threat Modeling Manifesto — values, principles, patterns, anti-patterns (verbatim)
2. OWASP SAMM — Threat Assessment practice (verbatim)
3. BSIMM — Attack Models (AM) activities (verbatim)
4. Microsoft SDL — Practice #3 and the Agile guidance
5. NIST SP 800-218 SSDF — Practice PW.1
6. Using maturity models to plan the next 6-12 months
7. Mapping the maturity ladder onto the sprint-pace extension
8. Cross-references

---

## 1. The Threat Modeling Manifesto — values, principles, patterns, anti-patterns (verbatim)

The Threat Modeling Manifesto, published at `threatmodelingmanifesto.org`, is the consensus document from a broad group of threat-modelling practitioners. Treat as the canonical *what good looks like* statement. The full content is preserved verbatim below; cite section names when invoking the Manifesto in conversation.

### 1.1 Authors

Zoe Braiterman, Adam Shostack, Jonathan Marcil, Stephen de Vries, Irene Michlin, Kim Wuyts, Robert Hurlbut, Brook S.E. Schoenfield, Fraser Scott, Matthew Coles, Chris Romeo, Alyssa Miller, Izar Tarandach, Avi Douglen, Marc French.

### 1.2 Values (verbatim)

The Manifesto is structured as *"we value X over Y"* statements, in the style of the Agile Manifesto:

1. **A culture of finding and fixing design issues** over checkbox compliance.
2. **People and collaboration** over processes, methodologies, and tools.
3. **A journey of understanding** over a security or privacy snapshot.
4. **Doing threat modeling** over talking about it.
5. **Continuous refinement** over a single delivery.

### 1.3 Principles (verbatim)

Four core principles:

1. *"The best use of threat modeling is to improve the security and privacy of a system through early and frequent analysis."*
2. *"Threat modeling must align with an organization's development practices and follow design changes in iterations that are each scoped to manageable portions of the system."*
3. *"The outcomes of threat modeling are meaningful when they are of value to stakeholders."*
4. *"Dialog is key to establishing the common understandings that lead to value, while documents record those understandings, and enable measurement."*

### 1.4 Patterns that mature your practice (verbatim)

Five patterns:

| Pattern | Description (verbatim) |
|---|---|
| **Systematic Approach** | *"Achieve thoroughness and reproducibility by applying security and privacy knowledge in a structured manner."* |
| **Informed Creativity** | *"Allow for creativity by including both craft and science."* |
| **Varied Viewpoints** | *"Assemble a diverse team with appropriate subject matter experts and cross-functional collaboration."* |
| **Useful Toolkit** | *"Support your approach with tools that allow you to increase your productivity, enhance your workflows, enable repeatability and provide measurability."* |
| **Theory into Practice** | *"Use successfully field-tested techniques aligned to local needs, and that are informed by the latest thinking on the benefits and limits of those techniques."* |

### 1.5 Anti-patterns to avoid (verbatim)

Four anti-patterns:

| Anti-pattern | Description (verbatim) |
|---|---|
| **Hero Threat Modeler** | *"Threat modeling does not depend on one's innate ability or unique mindset; everyone can and should do it."* |
| **Admiration for the Problem** | *"Go beyond just analyzing the problem; reach for practical and relevant solutions."* |
| **Tendency to Overfocus** | *"Do not lose sight of the big picture, as parts of a model may be interdependent. Avoid exaggerating attention on adversaries, assets, or techniques."* |
| **Perfect Representation** | *"It is better to create multiple threat modeling representations because there is no single ideal view, and additional representations may illuminate different problems."* |

### 1.6 Using the Manifesto

Two practical uses:

- **As a framing in negotiations.** Quoting *"Doing threat modeling over talking about it"* or *"Outcomes of threat modeling are meaningful when they are of value to stakeholders"* moves a conversation from procedural to substantive.
- **As a self-check at the end of a session.** Did this session match the values? Did we hit any anti-patterns (especially *Admiration for the Problem* — analysing without reaching conclusions; *Hero Threat Modeler* — one person doing all the work)?

The Manifesto does not prescribe technique. STRIDE, attack trees, LINDDUN, PASTA, OCTAVE, TRIKE, and others are all compatible with the Manifesto. The values are technique-agnostic. For when to choose each — including PASTA's seven stages verbatim, the SEI hTMM, Trike methodology vs tool, VAST honest assessment, and quantitative variants (QTMM, FAIR-CAM) — see `methodology-comparison.md`. <!-- Audited 2026-05-25: cross-reference added per GitHub feature request #2. -->

---

## 2. OWASP SAMM — Threat Assessment practice (verbatim)

The OWASP Software Assurance Maturity Model (`owaspsamm.org`), currently at v2, organises secure-development capabilities into five business functions, each with security practices. The **Design** business function includes the **Threat Assessment** security practice.

<!-- Audited 2026-05-20: SAMM v2 confirmed current per owaspsamm.org/model/design/threat-assessment/ (retrieved 2026-05-20). Threat Assessment Stream A and Stream B descriptions verified verbatim. No v3 release as of audit date. -->
<!-- Audited 2026-09-16: SAMM v2.0 re-confirmed current per owaspsamm.org (5 business functions, 15 security practices unchanged); no 2026 release per source-verification.md, retrieved 2026-09-16. -->


Threat Assessment is divided into two streams:

- **Stream A: Application Risk Profile**
- **Stream B: Threat Modeling**

Each stream has three maturity levels. Verbatim from `owaspsamm.org/model/design/threat-assessment/`, retrieved May 2026:

### 2.1 Stream A — Application Risk Profile

| Level | Description (verbatim) |
|---|---|
| 1 | *"A basic assessment of the application risk is performed to understand likelihood and impact of an attack."* |
| 2 | *"Understand the risk for all applications in the organization by centralizing the risk profile inventory for stakeholders."* |
| 3 | *"Periodically review application risk profiles at regular intervals to ensure accuracy and reflect current state."* |

### 2.2 Stream B — Threat Modeling

| Level | Description (verbatim) |
|---|---|
| 1 | *"Perform best-effort, risk-based threat modeling using brainstorming and existing diagrams with simple threat checklists."* |
| 2 | *"Standardize threat modeling training, processes, and tools to scale across the organization."* |
| 3 | *"Continuously optimization and automation of your threat modeling methodology."* |

(Note: the *"Continuously optimization"* phrasing is verbatim from the SAMM page; the slight grammatical irregularity is preserved.)

### 2.3 Using SAMM in planning

The SAMM levels are useful as a planning target. A team at SAMM B-Level 1 is doing threat modelling ad hoc, on important projects, with checklists. The maturity arc to Level 2 is *training, processes, and tools at organisational scale*. The arc to Level 3 is *continuous optimisation and automation* — which is what the continuous-TM extension in this skill helps a team achieve.

The Application Risk Profile (Stream A) is sometimes neglected by teams that go deep on threat modelling without ever building the organisation-wide risk inventory. Building the system-level threat-model-of-threat-models (`multi-squad-coordination.md` §2) is one practical step toward Stream A Level 2.

---

## 3. BSIMM — Attack Models (AM) activities (verbatim)

The Building Security In Maturity Model (`bsimm.com`) catalogues activities observed across hundreds of organisations' software-security programmes. It is descriptive (what mature programmes do) rather than prescriptive. BSIMM organises activities into 12 practices across 4 domains.

Threat-modelling activities are concentrated in the **Attack Models (AM)** practice (in the *Intelligence* domain). The activity identifiers and verbatim descriptions below are drawn from BSIMM v13 (`github.com/CycloneDX/official-3rd-party-standards/blob/main/standards/BSIMM/bsimm-v13.cdx.json`); the current edition is **BSIMM16** (published January 2026 by Black Duck, 111 contributing organisations) — the AM activity IDs and core wording are stable across versions. Retrieved 2026-05-20.

<!-- Audited 2026-05-20: BSIMM is now at v16 (January 2026, blackduck.com/services/security-program/bsimm-maturity-model.html). Verbatim AM activity descriptions below were captured from the BSIMM v13 CycloneDX inventory; AM activity IDs and core wording are preserved across BSIMM editions. For the latest observational data (top activities by adoption percentage), consult the current BSIMM16 publication. -->
<!-- Audited 2026-09-16: BSIMM16 re-confirmed as the current edition per blackduck.com/services/security-program/bsimm-maturity-model.html, retrieved 2026-09-16 — no BSIMM17 (the report cycle is annual; expect the next edition around the turn of the year). BSIMM16 headline per source-verification.md: AI has overtaken all other forces reshaping security priorities for the first time in BSIMM's history. AM1.1 / AM1.4 / AM3.2 / AM3.3 gaps below remain unresolved — the BSIMM16 report PDF is gated behind a Black Duck download form. -->


### 3.1 AM activities — Level 1

| ID | Activity (verbatim) |
|---|---|
| **AM1.2** | *"Use a data classification scheme for software inventory."* |
| **AM1.3** | *"Identify potential attackers."* |
| **AM1.5** | *"Gather and use attack intelligence."* |

[Audit note 2026-05-20: AM1.1 and AM1.4 were not enumerated in the BSIMM v13 JSON inventory retrieved; consult the current BSIMM16 publication (`blackduck.com/services/security-program/bsimm-maturity-model.html`, published January 2026) for the full Level 1 activity set.]

### 3.2 AM activities — Level 2

| ID | Activity (verbatim) |
|---|---|
| **AM2.1** | *"Build attack patterns and abuse cases tied to potential attackers."* |
| **AM2.2** | *"Create technology-specific attack patterns."* |
| **AM2.5** | *"Maintain and use a top N possible attacks list."* |
| **AM2.6** | *"Collect and publish attack stories."* |
| **AM2.7** | *"Build an internal forum to discuss attacks."* |

### 3.3 AM activities — Level 3

| ID | Activity (verbatim) |
|---|---|
| **AM3.1** | *"Have a research group that develops new attack methods."* |

[Audit note 2026-05-20: AM3.2 and AM3.3 were not present in the retrieved JSON inventory; consult the current BSIMM16 publication for additional Level 3 activities.]

### 3.4 Using BSIMM in planning

BSIMM activities are *observations* of what mature programmes do, not steps in a recipe. Two practical uses:

- **Benchmark.** Read your programme against the AM activities. AM1.2 (data classification) and AM1.3 (identify attackers) are foundational; if your organisation lacks both, that's where to invest before pursuing higher-numbered activities.
- **Roadmap source.** The activities at the level above your current level suggest the next investments. AM2.5 (*top N possible attacks list*) is a tractable activity that bridges from ad-hoc to consistent practice — see `experimental-approaches.md` §3 for the related *Broad Street* concept.

BSIMM does not say *do everything*. The data shows that mature programmes do many but not all activities — the activity set is a menu, not a checklist.

---

## 4. Microsoft SDL — Practice #3 and the Agile guidance

The Microsoft Security Development Lifecycle (`microsoft.com/en-us/securityengineering/sdl`) is the longest-running published secure-development practice. Microsoft's current 10 SDL practices, verified verbatim against `microsoft.com/en-us/securityengineering/sdl/practices` (retrieved 2026-05-20):

<!-- Audited 2026-05-20: Microsoft SDL 10 practices verified verbatim against the canonical page. Microsoft's framing on the page notes the practices will be updated as the SDL evolves; no list change since prior retrieval. Microsoft has marked 20 years since the original SDL release. -->
<!-- Audited 2026-09-16: the 10 SDL practice titles re-verified verbatim against microsoft.com/en-us/securityengineering/sdl/practices, retrieved 2026-09-16 — unchanged. -->


1. *"Establish security standards, metrics, and governance"*
2. *"Require use of proven security features, languages, and frameworks"*
3. *"Perform security design review and threat modeling"*
4. *"Define and use cryptography standards"*
5. *"Secure the software supply chain"*
6. *"Secure the engineering environment"*
7. *"Perform security testing"*
8. *"Ensure operational platform security"*
9. *"Implement security monitoring and response"*
10. *"Provide security training"*

Practice #3 names threat modelling as a first-class secure-development practice, paired with security design review. Microsoft's framing: threat modelling happens *during design*, ideally before substantial code exists.

### 4.1 SDL Agile guidance

Microsoft's Agile guidance, evolved since the original *SDL for Agile* release in the early 2010s, distinguishes:

- **One-time activities** — done once per project (architecture-level threat model; initial training).
- **Every-sprint activities** — done in every sprint (running tools that check for known vulnerabilities; code review).
- **Bucket activities** — done over a defined period across multiple sprints (deeper analyses, training, model refresh).

The pattern aligns with the continuous-TM cadence (`continuous-threat-modelling.md` §3). The vocabulary differs but the structure is the same: foundational TM up front; incremental TM every sprint; deeper refresh at quarterly or release intervals.

### 4.2 The 2024 evolution

Microsoft updated SDL guidance in 2024 to address modern threats — post-quantum cryptography, AI security, memory-safe languages. The framing of *"continuous SDL"* explicitly aligns with continuous threat modelling. The threat-modelling practice itself is unchanged in role: a design-time activity that produces threats and mitigations, integrated into the team's normal cadence rather than as a separate gate.

---

## 5. NIST SP 800-218 SSDF — Practice PW.1

NIST Special Publication 800-218 — the **Secure Software Development Framework (SSDF)**, v1.1, published February 2022 — codifies secure-development practices for organisations to adopt.

<!-- Audited 2026-05-20: NIST SP 800-218 v1.1 (February 2022) confirmed current per csrc.nist.gov/publications/detail/sp/800-218/final, retrieved 2026-05-20. No revision since 2022. -->
<!-- Audited 2026-09-16: SSDF v1.1 remains the operative final standard. A v1.2 Initial Public Draft (SP 800-218r1, issued 17 December 2025 under Executive Order 14306; comment period closed 30 January 2026) is pending final publication per csrc.nist.gov/pubs/sp/800/218/a/ipd, retrieved 2026-09-16. Re-check PW.1 wording against the final v1.2 at the next audit. -->

[Audit note 2026-09-16: SSDF v1.2 is at Initial Public Draft (December 2025); v1.1 is still the citable final. If v1.2 is finalised before the next audit, re-verify the PW.1 / PW.1.1 wording and the practice count (v1.1: 19 practices, 42 tasks) before quoting.]


The practice that maps to threat modelling is **PW.1 — Design Software to Meet Security Requirements and Mitigate Security Risks**.

PW.1.1 (verbatim, paraphrased title — see the standard for the full text): *"Use forms of risk modeling — such as threat modeling, attack modeling, or attack surface mapping — to help assess the security risk for the software."*

Other PW practices touch threat modelling indirectly: PW.4 (use of secure-by-default components), PW.5 (secure coding practices), PW.6 (configure compilation, interpreter, and build processes to improve executable security), PW.7 (review and analyse human-readable code), PW.8 (test executable code), PW.9 (configure software to have secure settings by default).

The SSDF is the U.S. federal expectation for software supplied to the U.S. government following the May 2021 Executive Order 14028; the June 2025 Executive Order 14306 directed the v1.2 revision now in draft. Australian organisations supplying U.S. customers, or aligning with Essential Eight + ISM, increasingly reference the SSDF as a baseline.

PW.1 in practice: the threat-modelling work this skill describes is precisely the SSDF PW.1 evidence. The artefacts produced by `kickoff-and-first-week-deliverables.md` (DFD, risk register, threat list, filed bugs) are the deliverables a customer or auditor expects to see when asking *"how do you do PW.1?"*.

---

## 6. Using maturity models to plan the next 6-12 months

A pragmatic combination of the above to plan a programme of work:

| Stage | Indicators | Investments |
|---|---|---|
| **Starting (SAMM B-L0 / B-L1)** | TM happens ad hoc; some projects, not all; no consistent template | The kickoff toolkit (`kickoff-and-first-week-deliverables.md`). 60-minute MVTM pattern (`time-pressured-threat-modelling.md` §2.1). Manifesto values posted in the team's space. BSIMM AM1.2 (data classification) and AM1.3 (attackers) as first activities. |
| **Consistent (SAMM B-L1, moving to B-L2)** | TM on most significant projects; team has a template; bugs filed | Add continuous-TM cadence (`continuous-threat-modelling.md` §3). Security champions per squad. ADR template. SAMM A-L1 (application risk profile per project). BSIMM AM2.5 (top N attacks list). |
| **Scaling (SAMM B-L2)** | TM in normal SDLC; tools used; cross-team consistency | Threat-model-as-code (pytm / Threagile / IriusRisk). PR-level integration. System-level threat model for multi-squad work (`multi-squad-coordination.md` §2). Organisation-wide risk profile. BSIMM AM2.1, AM2.2, AM2.6, AM2.7. |
| **Optimising (SAMM B-L3)** | Continuous TM with automation; cross-team measurement; programme metrics | Drift detection between TM and live system. Automated DFD generation. Internal research / threat-intelligence feeding the threat library (BSIMM AM3.1). Annual benchmarking against BSIMM peer set. |

The Manifesto principle *"Threat modeling must align with an organization's development practices"* applies at each stage: the right next investment depends on what the org actually does day-to-day, not on the maturity model's idealised state.

**Anti-pattern.** Treating SAMM Level 3 as a finish line. Maturity models help with planning; they don't replace organisational judgement about where the marginal investment is most valuable. A SAMM-L3 programme with low engineer engagement is worse than a SAMM-L1 programme with strong engineer engagement.

---

## 7. Mapping the maturity ladder onto the sprint-pace extension

How the files in this sprint-pace extension correspond to maturity-model investments:

| Extension file | Maturity stage | What it gives you |
|---|---|---|
| `time-pressured-threat-modelling.md` | SAMM B-L1 — making TM happen even under delivery pressure | The 60-minute / 4-hour / 1-day patterns; deferred-threats register |
| `kickoff-and-first-week-deliverables.md` | SAMM B-L1 / A-L1 — getting started on a new project | The kickoff toolkit; first-cut DFD; pre-mortem; engagement model |
| `multi-squad-coordination.md` | SAMM B-L2 — scaling across teams | System-level threat model; seam reviews; coordination patterns |
| `continuous-threat-modelling.md` | SAMM B-L2 / B-L3 — sprint-cadence and partial automation | CTM pattern; sprint cadence; ADRs; pytm / Threagile / IriusRisk |
| `security-risk-negotiation.md` | All stages — applicable wherever TM happens in a delivery context | Non-negotiables; risk-acceptance form; escalation; disagree-and-commit |
| `threat-modelling-manifesto-and-maturity.md` (this file) | All stages — framing and planning | Canonical reference; planning the next 6-12 months |

The extension as a whole shifts a team from SAMM B-L1 toward B-L2 / B-L3 in practical operational terms — not by promising the maturity-level achievement, but by making the work each level requires actually happen.

---

## 8. Cross-references

- For the four-questions framework all canonical sources reference, see `SKILL.md`.
- For the techniques (STRIDE, attack trees, libraries, LINDDUN) the Manifesto is technique-agnostic about, see `stride.md`, `attack-trees.md`, `attack-libraries.md`, `privacy-techniques.md`.
- For organisational adoption foundations, see `organisational-adoption.md`.
- For the cognitive and structural success factors that determine whether a programme matures, see `architecting-for-success.md`.
- For the time-pressured patterns, see `time-pressured-threat-modelling.md`.
- For multi-squad coordination, see `multi-squad-coordination.md`.
- For kickoff and first-week deliverables, see `kickoff-and-first-week-deliverables.md`.
- For continuous-TM operating model, see `continuous-threat-modelling.md`.
- For risk negotiation and acceptance, see `security-risk-negotiation.md`.
- For BSIMM AM as an attack-library reference (in addition to a maturity reference), see `attack-libraries.md`.
- For MITRE ATT&CK / CAPEC as the attack-pattern sources BSIMM AM2.1 and AM2.2 typically draw on, see `attack-libraries.md` and `mitre-attack-cloud-and-containers.md`.
- For the Microsoft SDL TM Tool and contemporary commercial tooling, see `tools-catalogue.md` and `continuous-threat-modelling.md` §7.
- For the *what good looks like* statement in any negotiation, the Manifesto §1.2 values list is the canonical quote.
