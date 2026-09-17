# Time-Pressured Threat Modelling — The Sprint-Pace Playbook

> Sources: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014); the Threat Modeling Manifesto (`threatmodelingmanifesto.org`); Izar Tarandach and Matthew Coles, *Threat Modeling: A Practical Guide for Development Teams* (O'Reilly, 2020); Brook Schoenfield, *Secrets of a Cyber Security Architect* (CRC Press, 2019); Adam Shostack writings on continuous and fast threat modelling; Microsoft SDL Practice #3 *Perform security design review and threat modeling*; Autodesk Continuous Threat Modeling Handbook. Patterns labelled *experience-derived playbook* are not from a single canonical source — they are common patterns in working appsec practice.

This file is the lived-experience playbook for the situation a working appsec engineer faces most often: a deadline measured in days or weeks, lots of unknowns, and no luxury of a multi-week threat-model exercise. The 2014 Shostack book gives the techniques; this file is how to apply them at speed.

The Manifesto value *"Doing threat modeling over talking about it"* is the orienting principle here. A threat model produced under time pressure that yields three filed bugs and a shared diagram is more valuable than a perfect model that arrives after the system has shipped.

## Table of contents

1. The minimum-viable threat model
2. Time-box patterns — 60-minute, 4-hour, 1-day
3. Triage — which components get deep modelling
4. What to defer and how to defer it
5. Signals you're too fast
6. Signals you've over-engineered the model
7. The deferred-threats register
8. Sprint-pace heuristics
9. Cross-references

---

## 1. The minimum-viable threat model

The Manifesto principle that the *"outcomes of threat modeling are meaningful when they are of value to stakeholders"* sets the bar. A minimum-viable threat model (MVTM) is the smallest artefact that produces stakeholder value. Three components, none optional:

- **A diagram** — a Data Flow Diagram (DFD) or whiteboard sketch showing the system being modelled, the trust boundaries, and the principal data flows.
- **A threats list** — at least one threat per trust-boundary crossing, captured as a row in a table.
- **A bug per agreed-mitigation threat** — filed in the team's normal bug tracker, owned by a named engineer, with a fix-by date.

Anything beyond these three is the *good* (or the *best*). The MVTM is the *good enough for now*.

The MVTM scales down to a 60-minute session. It scales up to a multi-week formal threat model. The unit of value — *agreed diagram + filed bugs* — does not change.

What's *not* in the MVTM:

- A formal threat-model report document (write the MVTM in the DFD-plus-table form; convert to a report only if a stakeholder demands one).
- Per-element STRIDE-per-Interaction analysis (one STRIDE pass at the trust-boundary level is enough for the MVTM; deeper STRIDE later if the threat surface warrants).
- Attack trees for individual goals (defer unless one high-value flow demands it).
- Comprehensive assumption tracking (track only assumptions whose violation would change a bug; defer the rest — see `processing-and-validation.md` §5.4).

---

## 2. Time-box patterns — 60-minute, 4-hour, 1-day

Three time-boxed patterns matched to the situations a working appsec engineer faces.

### 2.1 The 60-minute threat model

**Situation.** A squad lead says they need a threat model for a new auth flow by end of day, and can give you one hour with the architect.

**Participants.** You (driver / moderator). The architect (domain expert). Optional: one developer or tester. No more than four people in the room — flow degrades fast above that.

**Agenda (60 minutes):**

| Minutes | Activity | Output |
|---|---|---|
| 0-5 | Frame the goal. "We are looking for design-time threats in the new auth flow. End deliverable: a diagram and 3-8 filed bugs by EOD tomorrow." | Shared understanding of scope |
| 5-20 | Draw the DFD on a whiteboard / Miro / Excalidraw. External entity → process → data store, with trust boundaries marked. | Diagram |
| 20-50 | Walk every trust-boundary crossing. For each, ask STRIDE one letter at a time. Capture threats inline as rows in a table. | Threats list |
| 50-55 | Prioritise: critical / high / low. Pick the top 3-5 for filing. | Triaged list |
| 55-60 | Agree owners and fix-by dates for the top threats. File the bugs. | Filed bugs |

**Exit criteria.** Filed bugs in the tracker. Diagram saved to a known location. Threats list pasted into the bugs as context.

**What you defer.** Attack trees. Comprehensive assumption tracking. Privacy-specific elicitation (unless the auth flow handles sensitive PII; if it does, allocate 90 minutes, not 60). Detailed mitigation design for each bug (the bug captures the threat; the mitigation discussion happens at fix time).

**When it fails.** If the auth flow is the *whole product*, 60 minutes is insufficient. Negotiate a 4-hour session — see §2.2.

### 2.2 The 4-hour threat model

**Situation.** A new feature spanning several services. Half-day workshop. Architect, lead developer, you, optionally a tester. Common pre-sprint preparation when a feature has known risk and the team has half a day to spare.

**Agenda (4 hours, with one 15-minute break):**

| Minutes | Activity |
|---|---|
| 0-10 | Frame, set ground rules, confirm scope. |
| 10-45 | Draw a system-level DFD. Trust boundaries explicit. |
| 45-60 | Identify the top 3-5 trust-boundary crossings worth deep treatment. |
| 60-75 | Break. |
| 75-180 | STRIDE-per-Interaction on the top crossings. Capture threats. |
| 180-210 | Privacy or domain-specific lens (LINDDUN if PII; OWASP API Top 10 if API-shaped; cloud-IAM threats if cloud-native). |
| 210-225 | Triage all threats. |
| 225-240 | File bugs with owners and dates. Agree follow-up. |

**Output.** Diagram. 8-20 filed bugs. A short threats table covering at least the top three boundaries. A list of assumptions deserving follow-up.

**What you defer.** Mitigation design. Test cases. Architecture re-work proposals — those follow the bug.

### 2.3 The 1-day threat model

**Situation.** A new product epic, or a significant architectural change. The squad has a full day for it. You bring two or three appsec engineers if available; otherwise yourself plus a champion.

**Structure.** Three blocks with breaks.

| Block | Focus |
|---|---|
| Morning (3 hours) | System-level DFD; whole-system trust boundaries; STRIDE pass at the boundary level; identify the 2-3 areas needing deep treatment in the afternoon. |
| Afternoon part 1 (2 hours) | Deep STRIDE-per-Element on the chosen areas. Attack trees on one high-value flow if relevant. |
| Afternoon part 2 (2 hours) | Domain-specific lens (privacy / API / cloud / AI as relevant). Triage and prioritise the full threats list. File bugs. |

**Output.** Diagram (often two — a system-level and one or two deep-dive). 20-50 filed bugs. A threats-by-element table. A short *deferred threats* list (§7) for what didn't make the day. An assumptions log.

The 1-day pattern produces enough material to anchor the next quarter of security work on the project. It is not a substitute for continuous threat modelling (`continuous-threat-modelling.md`) — but it is the strongest single-day output the format supports.

---

## 3. Triage — which components get deep modelling

When a project has many components and not all can be modelled deeply, triage by:

| Triage signal | What it indicates |
|---|---|
| **Crosses a major trust boundary** | High priority. The Shostack baseline: threats cluster at boundaries (`stride.md` §3). |
| **Touches sensitive data** (PII, credentials, secrets, regulated data) | High priority. Privacy-laden components warrant LINDDUN as well as STRIDE (`privacy-techniques.md`). |
| **Externally reachable** (API endpoint, webhook, public S3) | High priority. The Internet is hostile by default (`attackers-and-assets.md`). |
| **New technology** in the org's stack | High priority. Org muscle memory is weak; lessons not yet learned. |
| **High-blast-radius if compromised** (auth, billing, admin) | High priority. |
| **Iteration on stable existing functionality** | Low priority. The threat model that shipped is still mostly valid. Refresh only the delta. |
| **Internal-only with no PII** | Low priority unless someone makes a case otherwise. |
| **Vendor / SaaS integration where you don't own the code** | Boundary review only — focus on the contract, the data shared, the auth, the fallback when the vendor is down. |

**The 80/20 of triage.** Spending the day on the three components that score highest on the table above usually finds 80% of the threats worth filing. The other components get a 30-minute walkthrough each, file what jumps out, and move on.

**Worked example.** A new multi-squad project includes: a public REST API; a partner webhook ingester; an LLM-assisted chat feature; a billing-integration service; a reporting back-office. The triage:

- Public REST API → 1-day deep treatment (high blast radius, externally reachable).
- Webhook ingester → 4-hour treatment (externally reachable but constrained interface).
- LLM-assisted chat → 4-hour treatment with `llm-and-generative-ai-threats.md` (new technology; PII).
- Billing integration → 60-minute treatment focused on the partner trust boundary plus the billing-data flow.
- Reporting back-office → 30-minute walkthrough; file anything that surfaces; move on.

Total: roughly 2 days of TM time on a 6-week project. Catches the majority of threats worth catching.

---

## 4. What to defer and how to defer it

Deferral is a positive design decision, not failure. The rule: **defer with a record** — `deferred ≠ ignored`.

What to defer at sprint pace:

| Activity | Defer to | Why |
|---|---|---|
| Attack trees for non-critical flows | When the flow proves to be on the breach path | Attack trees are deep; they shine on a small number of high-value flows |
| Per-element STRIDE on low-priority components | The continuous TM cadence (`continuous-threat-modelling.md`) | The boundary-level pass catches most; the rest improves at iteration |
| LINDDUN sweep on systems with minimal PII | When PII enters the scope | Privacy elicitation is expensive; apply where it pays |
| Formal threat-model document | When a stakeholder requests it | The DFD-plus-bug-tracker form is the canonical deliverable (Shostack §"end with bugs and a diagram"); a Word document is overhead, not value |
| Comprehensive assumption tracking | The next iteration | Track only assumptions whose violation would change a bug |
| Test-case derivation from threats | Sprint planning that addresses the bugs | The bug is the unit of action; tests come at fix time |
| Cloud-IAM deep dive on internal services | The cloud-native sprint that touches IAM | If `cloud-iam-and-identity.md` applies, dedicate a focused session |
| Multi-tenant isolation review | When the system actually goes multi-tenant | Premature for single-tenant systems |

The deferral mechanism: an entry in the *deferred threats register* (§7) names what was deferred, why, what would trigger re-modelling, and who owns the re-modelling.

---

## 5. Signals you're too fast

The Manifesto anti-pattern *"Admiration for the Problem"* warns against endless analysis. The opposite anti-pattern — *"skim and ship"* — is the sprint-pace risk. Signals you're too fast:

- **Zero threats identified in a session.** Either the system has no trust boundaries (it does) or the team is rushing. Pause; review the diagram for missing boundaries.
- **All threats are low severity.** The team is recognising threats but not engaging with their impact. Stop on the next threat; talk through *what would actually happen* if it materialised.
- **No assumptions tracked.** Every threat-modelling session uncovers things the team doesn't know. Zero assumptions logged means assumptions are being made and not surfaced.
- **No domain-specific lens applied** where one is warranted. If the system is an API and the OWASP API Top 10 wasn't referenced (`owasp-api-top10.md`), the domain-specific lens was skipped.
- **The diagram is everyone's pre-existing mental model.** A useful diagram surfaces at least one disagreement about what the system actually is. If no disagreement surfaced, the diagram captured the conventional wisdom — which by definition isn't where the threats are.
- **No follow-up scheduled.** The MVTM is the *start*, not the *end*. Without a sprint-cadence follow-up, the model rots.
- **The PM didn't push back on anything you found.** Either there are no real risks (unlikely) or the PM hasn't engaged with the output. Make at least one bug visible enough that the PM has to acknowledge it.
- **You finished early.** The 60-minute slot ended at 40 minutes. Either the scope was wider than you used or you stopped before depth. Use the remaining time on one focused deep dive.

When the signal fires, the response is *not* to extend the session indefinitely — it's to schedule a focused follow-up with a clear question. *"We finished the auth-flow MVTM but didn't touch the partner integration trust boundary. Need 30 minutes Friday."*

---

## 6. Signals you've over-engineered the model

The opposite failure. Signals:

- **The threat model exists in a Word document and nowhere else.** Bugs not filed; diagram not in the architecture wiki; threats not in the tracker. The artefact is shelfware — the heuristic from `experimental-approaches.md` §6.1 applies: *Filed bugs, not reports*.
- **Hundreds of threats, no prioritisation.** Cognitive-load failure from `architecting-for-success.md` §3. A long undifferentiated list is unactionable.
- **Multi-page formal report for a single-sprint feature.** Effort exceeds value. The 60-minute MVTM format would have produced the same actionable output in less time.
- **Architecture-astronaut threats** without a plausible attacker. *"What if a nation-state attacks our internal beta?"* — possible, but not action-shaping for a beta. Use `attackers-and-assets.md` (Aucsmith's personas, RFC 3552 Internet Threat Model) to ground threats in plausible actors.
- **Defensive design without an identified threat.** Adding mTLS to every internal service because *"defence in depth is good"* — without a threat that mTLS addresses — is over-engineering. The Manifesto pattern *Theory into Practice* warns: use techniques where they fit, not as ritual.
- **The session ran past its time-box by 2x.** Either scope was wider than discussed (separate session needed for the rest) or the team is over-analysing. Re-set scope; defer the remainder explicitly.
- **The team is exhausted but the document isn't done.** Stop. Capture what's filed. Schedule the follow-up. A spent team produces low-quality threats.
- **The Manifesto anti-pattern *Hero Threat Modeler*** — you're the only person who can explain the model. Pair with someone; transfer ownership; make the model less dependent on you.

When the signal fires, the response is to *cut*. Cut the document. Cut the scope. File the top N bugs and accept the rest goes on the deferred register.

---

## 7. The deferred-threats register

Deferred work needs a name and a home. The register pattern:

A spreadsheet or table — co-located with the project's planning artefacts. Each entry:

| Field | Content |
|---|---|
| ID | Sequential identifier |
| Threat | One-line description |
| Component | Which DFD element / flow |
| STRIDE letter(s) | Which property is violated |
| Why deferred | Time, dependency, requires more context, awaiting design decision |
| Trigger to re-model | The event that promotes this to active work |
| Owner | Named engineer |
| Review-by date | Next time we look at this |
| Status | Deferred / Promoted / Closed-no-action / Closed-fixed |

**Worked example entries:**

| ID | Threat | Why deferred | Trigger | Review-by |
|---|---|---|---|---|
| D-001 | LLM prompt injection via free-text customer-support tickets fed into agent | Agent design not finalised | Agent design merged; or end of sprint 3 | 2026-06-15 |
| D-002 | Cross-tenant data leak via reporting endpoint | Reporting endpoint scoped to single-tenant for v1 | Multi-tenant requirements approved | When multi-tenant is on roadmap |
| D-003 | SSRF in webhook delivery URLs | Webhook delivery is sprint 5 work | Sprint 5 kickoff | 2026-07-01 |

The register is the audit trail. When something later goes wrong in an area that was deferred, the register shows *the team was aware; the trigger event hadn't fired*. That is materially different from *nobody thought of it*. The first is a controlled decision; the second is a process failure.

The register lives in the same place as the threats list. Treat the register as a backlog: refine it; promote entries to active threats at sprint planning; close entries when their trigger has fired and the work has happened.

---

## 8. Sprint-pace heuristics

Eight heuristics this file supplies. They are written to be quoted aloud in negotiations and design reviews:

1. **A 60-minute threat model that ships beats a 60-day threat model that doesn't.** The Manifesto value *Doing threat modeling over talking about it*. The MVTM in §1 is the design discipline.
2. **Track deferred threats. Deferred is not the same as ignored.** The register in §7 is the audit trail; without it, deferral degrades to amnesia.
3. **Filed bugs, not reports.** The Shostack canonical heuristic, re-stated for sprint pace: bugs are the unit of work, the unit of follow-through, and the unit of accountability.
4. **The diagram is the deliverable, not the document.** A correct diagram everyone agrees on, plus the bugs that came from it, is the threat-model deliverable. A Word document is overhead.
5. **Triage by trust-boundary crossings first.** Where boundaries cross, threats cluster. Where they don't cross, the threat surface is shallower. Spend time on the boundaries.
6. **No assumptions surfaced = not enough depth.** Sessions that produce zero assumptions are sessions where assumptions are happening invisibly. Push until at least three assumptions are explicit.
7. **Time-box every session, including deep ones.** A 4-hour session is 4 hours, not 6. If 4 hours isn't enough, the scope was wrong; a second session is the answer, not extending the first.
8. **The PM should push back on at least one finding.** If no push-back happens, either nothing actionable was found or the PM hasn't engaged. Make the top bug visible enough to force the conversation.

---

## 9. Cross-references

- For the elicitation techniques the time-boxed sessions use, see `stride.md`, `attack-trees.md` (when deeper analysis is warranted), `attack-libraries.md` (OWASP Top Ten, OWASP API Top 10, CAPEC).
- For the canonical *"filed bugs + agreed diagram = done"* exit criterion, see `processing-and-validation.md` §2.
- For *Playing Chess, not Solitaire*, and *Running from the Bear*, see `processing-and-validation.md` §4.
- For the *"best is the enemy of the good"* foundation, see `architecting-for-success.md` §8.
- For flow and cognitive load — why sessions stall — see `architecting-for-success.md` §§1, 3.
- For organisational adoption (introducing the practice in the first place; this file assumes adoption is happening), see `organisational-adoption.md`.
- For continuous TM in delivery (the sprint-cadence pattern the MVTM feeds into), see `continuous-threat-modelling.md`.
- For multi-squad coordination patterns at sprint pace, see `multi-squad-coordination.md`.
- For the kickoff toolkit that produces the first MVTM, see `kickoff-and-first-week-deliverables.md`.
- For negotiating scope and risk with the PM under delivery pressure, see `security-risk-negotiation.md`.
- For the Threat Modeling Manifesto, SAMM, BSIMM, Microsoft SDL framing of *what good looks like*, see `threat-modelling-manifesto-and-maturity.md`.
- For Shostack's *"7 things the high-trust side of an API must do"* applied at sprint pace, see `processing-and-validation.md` §7.3.
- For using LLM assistance to gain parallel coverage inside a time-boxed session (candidate threats drafted while the room draws the DFD — reviewed, never accepted unread), see `ai-assisted-threat-modelling.md` §§3, 6. <!-- Audited 2026-09-16: reciprocal cross-reference added to the ai-assisted-threat-modelling.md extension (authored 2026-05-26). -->

