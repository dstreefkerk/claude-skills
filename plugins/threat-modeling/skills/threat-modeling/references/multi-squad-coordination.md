# Multi-Squad Coordination — Threat Modelling Across Parallel Teams

> Sources: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014); the Threat Modeling Manifesto (`threatmodelingmanifesto.org`); Tarandach and Coles, *Threat Modeling: A Practical Guide for Development Teams* (O'Reilly, 2020); Schoenfield, *Secrets of a Cyber Security Architect* (CRC Press, 2019); Skelton and Pais, *Team Topologies* (IT Revolution, 2019); *Spotify Engineering Culture* video series; experimental approaches in `experimental-approaches.md` §1 (Seams). Patterns labelled *experience-derived playbook* are common patterns in working appsec practice rather than from a single canonical source.

The common situation: five squads, each owning a piece of a product, all working in parallel. Integration points are still being decided. Per-squad threat modelling produces five disconnected models; nobody owns the seams; the integration-point threats fall through the gap. This file is the coordination playbook.

The Manifesto principle *"Threat modeling must align with an organization's development practices and follow design changes in iterations that are each scoped to manageable portions of the system"* applies directly. *Manageable portions* across multiple squads requires explicit coordination — otherwise each squad's manageable portion adds up to an unmodelled whole.

## Table of contents

1. The shared-trust-boundary problem
2. The threat-model-of-threat-models pattern
3. Seam reviews
4. Per-squad ownership; cross-squad escalation
5. Coordination patterns by squad count
6. Decision-making models across squads
7. Avoiding duplicate work and avoiding blind spots
8. The system-architect role
9. Worked example — five-squad product
10. Cross-references

---

## 1. The shared-trust-boundary problem

Trust boundaries between components are usually owned by neither component alone. Squad A owns the API; squad B owns the consumer of the API; the trust boundary between them belongs to *both*. In practice, *both* often means *neither*. The classic failure:

- Squad A models the API and treats squad B as a trusted caller.
- Squad B models the consumer and treats squad A's API response as trusted.
- The threat — *what if the data crossing this boundary is tampered with, dropped, replayed, or maliciously shaped* — has no model and no owner.

The pattern repeats at every cross-squad boundary. With five squads, there are up to (5 × 4) / 2 = 10 cross-squad pairings; with eight squads, 28. Each pairing is a potential shared-trust-boundary gap.

The implication: **someone must own the seams as a first-class concern.** That someone is usually the security architect, the appsec engineer embedded in the program, or (in larger orgs) the platform-security team. The owner doesn't have to do all the work — but they own that the work happens.

---

## 2. The threat-model-of-threat-models pattern

The pattern, also known as the *system threat model* or *meta threat model*:

A single, lightweight, system-level threat model that:

- Names every squad and what they own (in terms of DFD elements).
- Names every cross-squad data flow (the *seams*).
- Identifies the trust boundary at each seam.
- Owns the STRIDE walk *of the seams* — not of squad-internal components.
- Points to each squad-level threat model for the within-squad detail.

The system-level model is small. It lists seams, not internal components. A five-squad product typically has 5-15 seams worth modelling; each gets a row in the system-level threats table; the per-squad threat models are linked, not duplicated.

**Worked example structure** for a five-squad product:

```
SYSTEM-LEVEL THREAT MODEL — Project Hydra
├── Squad A (Customer API)
│   ├── Owns: API gateway, customer endpoints, customer database
│   └── Detailed TM: /threat-models/squad-a-api.md
├── Squad B (Partner Integration)
│   ├── Owns: Webhook ingester, partner adapter, partner queue
│   └── Detailed TM: /threat-models/squad-b-partners.md
├── Squad C (Reporting)
│   ├── Owns: Analytics store, report generator, BI exports
│   └── Detailed TM: /threat-models/squad-c-reporting.md
├── Squad D (LLM Assistant)
│   ├── Owns: LLM proxy, RAG pipeline, conversation store
│   └── Detailed TM: /threat-models/squad-d-llm.md
└── Squad E (Platform)
    ├── Owns: Auth, secrets, gateway, observability
    └── Detailed TM: /threat-models/squad-e-platform.md

SEAMS (modelled here, not in squad TMs):
├── Customer API ↔ Auth (Squad A ↔ Squad E)
├── Customer API ↔ LLM Assistant (Squad A ↔ Squad D)
├── Partner Adapter ↔ Customer API (Squad B ↔ Squad A)
├── Reporting ↔ Customer Database (Squad C ↔ Squad A)
├── LLM Proxy ↔ Customer Data (Squad D ↔ Squad A)
└── Every squad ↔ Platform observability (Squads A-D ↔ Squad E)
```

For each seam, one threats row in the system-level table covers spoofing (who can pretend to be a legitimate caller across this seam?), tampering (can the payload be modified in transit?), repudiation (is the call audit-trailed?), information disclosure (what data flows; is any over-shared?), DoS (can one side flood the other?), and elevation (does the seam respect least-privilege?).

**Maintenance.** The system-level model is reviewed weekly during fast-moving delivery; monthly when delivery stabilises. The squad-level models are reviewed per their continuous TM cadence (`continuous-threat-modelling.md`).

This pattern is *experience-derived playbook* in this skill — the closest published precedent is Tarandach and Coles' team-modelling approach and Schoenfield's writing on scaling threat modelling, neither of which name the pattern exactly. The concept of nesting models by scope, however, is consistent with the Manifesto principle of scope-by-iteration.

---

## 3. Seam reviews

A *seam review* is a focused, time-boxed working session whose only purpose is to threat-model a seam between two squads. The pattern extends Shostack's *seam analysis* (`experimental-approaches.md` §1) — originally a code/QA concept — into the design-time threat-modelling space.

**Participants.** One person from each squad on either side of the seam. The seam owner (typically the security architect). Optionally one developer or tester per side. Five people maximum.

**Time-box.** 60 minutes. The seam is one trust-boundary crossing — the 60-minute MVTM (`time-pressured-threat-modelling.md` §2.1) is the right shape.

**Agenda:**

| Minutes | Activity |
|---|---|
| 0-10 | Both sides describe the contract — what flows, what auth, what error semantics, what rate, what retry behaviour. |
| 10-20 | Draw the seam: the data flow, the trust boundary, the auth, the audit. |
| 20-40 | STRIDE on the seam. Each letter; both sides chime in on whose responsibility it is. |
| 40-50 | Identify the gaps where neither side currently owns a threat. |
| 50-55 | Assign owners — typically to the side that controls the relevant code or contract. |
| 55-60 | File the bugs. |

**The seam-review output:** filed bugs (owned by named engineers on the squads), an updated seam contract (often a short markdown spec), and a note in the system-level threat model that the seam has been reviewed and with what outcome.

**When to run a seam review:**

- A new seam is being designed.
- An existing seam is being changed (new auth, new payload shape, new retry behaviour).
- A near-miss happened at the seam (a bug, an outage, an incident).
- The system-level threat model has marked the seam as unreviewed and the trigger event has fired.
- Quarterly, as a backstop.

**The seam-review anti-pattern.** A single squad runs the seam review alone, *assuming* the other side's behaviour. The result is half a seam contract and ongoing surprise. The fix: the seam review is by definition a cross-squad session; if the other side can't attend, postpone.

---

## 4. Per-squad ownership; cross-squad escalation

The per-squad ownership rule: **every threat has an owner, and the owner is on the squad that controls the code or contract for the affected component.** Cross-squad shared ownership is a tie; ties become unowned. Force the assignment.

**Escalation pattern (experience-derived):**

| Level | Who | When |
|---|---|---|
| Squad-internal | Squad tech lead | Within-squad threats; squad-owned mitigations |
| Cross-squad | Squad tech leads of both sides; security architect mediates | Seam threats; contract changes |
| Program-level | Engineering manager / program manager; security architect; appsec engineer | Threats requiring cross-squad re-planning |
| Org-level | CISO or security executive; product executive | Threats requiring re-scoping at the product level |

Escalate up the chain only when the level below cannot resolve. The most common failure is escalating immediately to a level where the audience can't engage with the technical detail; the second most common is *not* escalating when the squad level genuinely cannot resolve.

**The escalation written record.** Every escalation is logged: who escalated, when, to whom, what was decided. Without the record, the escalation is conversational; conversational decisions are forgotten and re-litigated. `security-risk-negotiation.md` covers the negotiation patterns under delivery pressure.

---

## 5. Coordination patterns by squad count

The coordination overhead grows non-linearly with squad count. Patterns that work at scale:

| Squad count | Pattern |
|---|---|
| **1-2 squads** | Direct collaboration. No formal seam reviews needed. Single shared threat model. |
| **3-4 squads** | System-level threat model + per-squad threat models. Bi-weekly seam-review cadence; ad-hoc when seams are designed. |
| **5-8 squads** | System-level + per-squad + seam reviews. Weekly system-level review during active delivery. A named seams owner (the security architect or appsec engineer). |
| **9-15 squads** | Add platform-security team if not already present. Seam reviews scheduled per integration-point design; appsec engineers embedded with the most security-sensitive squads. |
| **16+ squads** | Federated model: per-tribe / per-business-unit appsec engineers; central security architecture for cross-tribe seams. The Spotify and Team Topologies patterns apply (Stream-aligned teams + Platform team + Enabling team — the appsec team is *Enabling*). |

The *Team Topologies* framing is useful: the appsec team is typically an **Enabling team** — interacting with stream-aligned squads to lift their capability, not owning the squads' systems. The seam-review pattern is the Enabling team's primary mode of interaction during a project.

---

## 6. Decision-making models across squads

The Shostack `organisational-adoption.md` §4.5 catalogue applies — single decision-maker, consensus, voting, delegated. Across squads, the choice matters more because *the wrong decision model causes the seam to remain unowned*.

| Decision type | Recommended model | Why |
|---|---|---|
| Seam-level mitigation that affects both sides equally | **Negotiated agreement**, escalating to the security architect if not reached | Forces both sides to participate; default to the side that controls the contract |
| Squad-internal mitigation | **Delegated** to the squad tech lead | The squad owns its internals; the security architect advises |
| Architectural decision affecting multiple squads | **Single decision-maker** (typically the architecture lead or staff engineer) plus an ADR (`continuous-threat-modelling.md` §6) | Multi-squad architectural decisions need a clear owner; ADR captures the rationale |
| Risk acceptance under delivery pressure | **Single decision-maker** (PM or sponsor with the authority) plus written acceptance | See `security-risk-negotiation.md` §5 |
| Whether to add a control that lengthens the timeline | **Negotiated** between PM, security, and the squad tech lead | The trade-off is genuine; collaborative resolution prevents resentment |
| Whether a deferred threat is reactivated | **Delegated** to the security architect with input from the squad | The security architect tracks the triggers; the squad's input is the implementation context |

The anti-pattern: consensus on cross-squad seam mitigations. Consensus across squads is slow and often impossible; the seam remains undefended while consensus is sought. Default to the side that controls the contract — if squad A defines the API, squad A owns the API's defences and consults squad B.

---

## 7. Avoiding duplicate work and avoiding blind spots

Two opposing failure modes:

**Duplicate work.** Two squads each threat-model the same seam, producing different (possibly contradictory) threat lists. Mitigations conflict. Engineers do double work.

**Blind spots.** Neither squad threat-models a seam because each assumes the other has. The seam is unmodelled.

Both fail at the same root: ownership of the seam is unclear. The system-level threat model (§2) is the canonical fix — it names the seams and their owners.

**Operational practices to prevent both:**

- **Seam catalogue.** A spreadsheet or page listing every cross-squad seam, its owner, its status (modelled / under-review / unmodelled), and a link to the threat-model artefact. Lives in the same place as the system-level threat model.
- **Seam-naming convention.** Every seam has a stable name (`customer-api ↔ partner-adapter` for example). Threats and bugs reference the seam by name. Defeats the *"which boundary?"* ambiguity.
- **Squad-TM templates that reference the seam catalogue.** When a squad writes its threat model, the seams its components participate in are linked, not re-modelled. The squad-TM focuses on the squad's internals; the system-TM focuses on the seams.
- **Weekly stand-up across appsec embeds.** Each appsec engineer (or each squad's security champion if dedicated appsec embeds don't exist) reports the threats they've identified this week. Cross-squad relevance surfaces.
- **A single security backlog with squad and seam tags.** Threats / bugs filed with `squad:A`, `squad:B`, `seam:customer-api↔partner-adapter` tags so the system-level view is queryable.

---

## 8. The system-architect role

The system-level threat model needs a human owner. In most programs that's the **security architect** (or in smaller orgs, the appsec engineer embedded with the program). The role's threat-modelling responsibilities:

- Maintain the system-level threat model and seam catalogue.
- Schedule and chair seam reviews.
- Triage cross-squad threats; assign owners; escalate when ownership is contested.
- Read every squad-level threat model; flag cross-squad implications.
- Maintain the assumptions log at the program level.
- Maintain the deferred-threats register (`time-pressured-threat-modelling.md` §7) for cross-squad threats.
- Run the security one-pager (`kickoff-and-first-week-deliverables.md` §7) at the program level.
- Brief leadership at quarterly reviews.

The role is **not**:

- Doing every squad's threat-modelling work for them. That's the Manifesto anti-pattern *Hero Threat Modeler*. The system architect enables; the squads do.
- Sign-off authority for individual bugs. Squad leads own their bugs.
- A gatekeeper. The security architect produces material that helps squads ship safely; they do not block ships.

For small programs (≤ 3 squads), the role can be a part of the appsec engineer's responsibilities. For programs ≥ 5 squads, it's usually most of one person's job.

---

## 9. Worked example — five-squad product

A 6-week multi-squad initiative, kicking off Monday:

- Squad A — Customer API.
- Squad B — Partner integration (webhooks in, webhooks out).
- Squad C — ML model + LLM assistant.
- Squad D — Billing / lender integration.
- Squad E — Platform (auth, secrets, observability).

**Week 1 — kickoff and system-level frame.**

- Monday morning: kickoff (toolkit per `kickoff-and-first-week-deliverables.md`).
- Tuesday: draft the system-level DFD. Identify seams. Publish the seam catalogue.
- Wednesday-Thursday: 60-minute MVTMs with each squad. Goal: agree the squad-level scope; identify the squad-internal high-priority components.
- Friday: 4-hour seam-review workshop with all five squads. Walk every seam at the system level; assign owners.

**Week 2-4 — deep dives.**

- Per the triage (`time-pressured-threat-modelling.md` §3), the highest-priority components get 1-day or 4-hour treatments.
- Squad A's Customer API: 1-day deep TM (high blast radius; OWASP API Top 10 in scope).
- Squad B's webhook ingester: 4-hour TM (`webhook-security.md`).
- Squad C's LLM assistant: 4-hour TM (`llm-and-generative-ai-threats.md`).
- Squads D and E: 60-minute MVTMs each.

**Week 5 — integration period.**

- Seam reviews triggered by integration work. Several scheduled this week as integration points lock down.
- The system-level threat model updated weekly. Deferred-threats register reviewed.

**Week 6 — pre-launch validation.**

- System-level model re-walked. New seams or contract changes since week 1 modelled.
- Outstanding bugs prioritised for fix-before-ship vs accept-and-document (`security-risk-negotiation.md` §§3-5).
- Launch readiness review: model conforms to delivered system; bugs filed; non-requirements documented.

The pattern scales — six squads, eight squads. The cadence intensifies; the structure doesn't change.

---

## 10. Cross-references

- For the seam concept's origin (Shostack §"Seams") see `experimental-approaches.md` §1.
- For squad-internal threat-modelling at sprint pace, see `time-pressured-threat-modelling.md`.
- For continuous TM in delivery (the sprint cadence that the system-level model coordinates), see `continuous-threat-modelling.md`.
- For the kickoff toolkit that produces the first system-level model, see `kickoff-and-first-week-deliverables.md`.
- For risk acceptance and escalation patterns at program scale, see `security-risk-negotiation.md` §§5-6.
- For the Manifesto principles that frame the multi-squad coordination problem, see `threat-modelling-manifesto-and-maturity.md` §§1-2.
- For decision-making within sessions (consensus vs voting vs delegated), see `organisational-adoption.md` §4.5.
- For flow and cognitive load — why large multi-squad sessions stall — see `architecting-for-success.md` §§1, 3.
- For STRIDE at the seam level (boundary-crossing threats), see `stride.md` §3.
- For the API-specific seams (REST, GraphQL, webhooks), see `api-security-overview.md` and its sibling files.
- For cloud-native seams (service mesh, control plane / data plane), see `cloud-native-overview.md` §2 and `cloud-data-network-mesh.md`.
- For LLM-summarised seam candidates as a boundary object in seam reviews (two squad-level models condensed into one candidate seam-threat list for the room to correct), see `ai-assisted-threat-modelling.md` §6.3. <!-- Audited 2026-09-16: reciprocal cross-reference added to the ai-assisted-threat-modelling.md extension (authored 2026-05-26). -->

