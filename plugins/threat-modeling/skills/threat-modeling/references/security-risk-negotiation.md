# Security-Risk Negotiation — Playbook for Delivery-Pressure Conversations

> Sources: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 9 (`risk-and-tradeoffs.md`) and Ch. 17 (`organisational-adoption.md`); the Threat Modeling Manifesto (`threatmodelingmanifesto.org`); Schoenfield, *Secrets of a Cyber Security Architect* (CRC Press, 2019); Kim, Behr, Spafford, *The Phoenix Project* (IT Revolution, 2013); Kim, Humble, Debois, Willis, *The DevOps Handbook* (IT Revolution, 2016); Forsgren, Humble, Kim, *Accelerate* (IT Revolution, 2018); Roger Fisher and William Ury, *Getting to Yes* (Houghton Mifflin, 1981, with later editions). Patterns labelled *experience-derived playbook* are common patterns in working appsec practice rather than from a single canonical source.

The hardest moment in appsec is when delivery pressure meets a security finding. A PM is pushing back; the squad lead wants to ship; the threat is real but the fix is expensive. The negotiation that follows determines whether the threat gets addressed, deferred, accepted, or quietly ignored. This file is the playbook for that conversation.

The Manifesto value *"People and collaboration over processes, methodologies, and tools"* applies directly. Security negotiations work best when they are real conversations about real trade-offs — not procedural rituals where the appsec engineer asserts authority and the PM either complies or routes around them.

## Table of contents

1. Why negotiation, not enforcement
2. The non-negotiable security items list
3. The hold-the-line vs accept-and-document decision
4. The risk-acceptance form pattern
5. Three forms of acceptance — risk, business, user (sprint-pace restatement)
6. Escalation paths
7. Disagree-and-commit — recording dissent visibly
8. Conversation patterns — what to say in the room
9. Recovering from a "no"
10. Cross-references

---

## 1. Why negotiation, not enforcement

Appsec engineers without enforcement authority must negotiate. Appsec engineers *with* enforcement authority must *still* negotiate, because:

- Pure enforcement breaks the collaborative relationship that produces durable security improvements.
- A *no* from appsec without engaged discussion gets routed around — features ship with the security control disabled, the threat-model conversation skipped, the next sprint's PR not flagged. The threat surfaces, but appsec is now outside the loop.
- The Manifesto anti-pattern *Hero Threat Modeler* applies: when appsec is the lone authority, the practice doesn't spread to the squad. Negotiation distributes ownership.

Where enforcement is appropriate: hard regulatory obligations (Australian Privacy Act / APP 11; PCI-DSS; industry-specific rules); credential-handling and key-management baselines that the org has formally signed up to. Where negotiation is appropriate: most other security work, where the trade-off between security and delivery is genuine and the decision belongs to whoever owns the product P&L.

`organisational-adoption.md` §6 covers the structural objection patterns (resource, value, plan). This file covers the specific *delivery-pressure* conversation — the one happening this week, not the one about adopting the practice in general.

---

## 2. The non-negotiable security items list

Some items are non-negotiable in any negotiation. The list is small; keep it small.

The pattern: each item must have a *consequence* — a regulator action, a known incident class, a written contractual obligation. If you can't name the consequence, the item belongs in the *strongly preferred but negotiable* list, not the *non-negotiable* list.

**Standard non-negotiable items (adapt to your context):**

| Item | Consequence if violated |
|---|---|
| Production data does not appear in non-production environments unscrubbed | APP 11 / GDPR / state breach notification triggers; production data in dev / staging is a breach the moment dev / staging is reachable |
| Credentials (passwords, API keys, secrets, private keys, tokens) are not stored in source control | Universal incident class; standard automated detection |
| Authentication is required on every Internet-reachable endpoint that handles non-public data | Optus 2022 incident class; APP 11 obligation |
| Encryption in transit for sensitive data over networks crossing trust boundaries | APP 11 obligation; PCI-DSS if cards; standard expectation |
| Logging and audit on actions that affect customer data and on authentication / authorisation decisions | Regulatory expectation; incident response impossible otherwise |
| Backups exist and have been tested to restore | Ransomware incident class; data-loss incident class |
| Known-critical CVEs are patched within a documented SLA (typical: 14 days for critical, 30 for high) | Standard expectation; auditor finding |
| Vendor / third-party data-handling commitments are in writing before customer data is sent | APP 8 / GDPR Article 28; contractual obligation |
| Bearer tokens / OAuth secrets are not in URL query strings or in logs | Token leakage incident class; multiple public incidents (`api-case-studies.md`) |
| Database queries are parameterised; SQL injection defences exist | OWASP Top Ten A05:2025 *Injection* (was A03:2021); standard expectation |

<!-- Audited 2026-09-16: OWASP Top Ten category identifier updated from the 2021 numbering (A03 Injection) to the 2025 edition (A05:2025 Injection) per owasp.org/Top10/2025/, retrieved 2026-09-16. -->


These are non-negotiable *for this organisation*. They are short, defensible, and *each has a named consequence*. The PM cannot reasonably push back on them; if they do, the consequence is the answer.

**The discipline.** Keep the list short. Each addition risks turning the *non-negotiable list* into a *checklist* the squads then perform compliance-theatre against. Better: a small set of genuine non-negotiables, each backed by a real consequence, plus a strong negotiating posture on everything else.

---

## 3. The hold-the-line vs accept-and-document decision

For everything not on the non-negotiable list, the question is: do I hold the line, or do I accept-and-document?

| Holding the line is right when | Accept-and-document is right when |
|---|---|
| The fix is small relative to the threat | The fix is expensive relative to the threat |
| The threat is high impact × high probability | The threat is low impact OR low probability |
| Skipping it sets a precedent that affects other work | The exception is genuinely one-off |
| The PM has the option to descope the feature | The feature is the project; descoping isn't an option |
| Regulatory or contractual obligation applies | No external obligation; the choice is purely commercial |
| Customer trust is on the line in a way the PM hasn't grasped | The customer impact is genuinely small |
| The fix can be done in this sprint with reasonable effort | The fix requires capacity the team doesn't have without dropping something material |
| The team's threat-modelling discipline is shaky and this would normalise skipping | The team's discipline is strong and this is a defensible exception |

**The discipline of choosing.** Most negotiations are not the dramatic high-stakes confrontation; they are quiet exchanges where one side decides to push or yield. Practice deciding in advance. When the PM brings up the threat in the stand-up, your answer should not be improvised.

**Worked example — hold the line.** PM: *"We don't need rate limiting on the partner endpoint this week. We'll add it sprint 5."* Appsec: *"Partner endpoint goes live to the first partner on Monday; no rate limit means the first partner can DoS the platform whether they mean to or not. The fix is half a day at the gateway level. Holding the line — needs to ship with the feature."*

**Worked example — accept and document.** PM: *"We don't have time to implement DPoP for the mobile-app tokens. Bearer is shipping."* Appsec: *"Bearer with 15-minute access tokens, refresh rotation, and the keychain store is the baseline; DPoP is the upgrade. Bearer is acceptable for v1 because mobile-app token-theft on a non-jailbroken device is genuinely low probability. Accept-and-document; DPoP is a deferred threat on the register with trigger *high-value transactions go live* or *we observe token-theft incidents*."*

The wording matters. *"Holding the line"* names the position. *"Accept-and-document"* names the alternative. Both make the decision visible.

---

## 4. The risk-acceptance form pattern

When the decision is *accept-and-document*, the acceptance must be written down. The risk-acceptance form is the artefact.

**Structure:**

```
Risk acceptance form

Date: [date]
Project: [project]
Risk ID: [from the architectural risk register]

Risk:
[One paragraph description.]

Probability: Low / Medium / High
Impact: Low / Medium / High
Threat-model reference: [link to the threat model / file / line]

Mitigation considered but not adopted:
[What would address this risk; why it isn't being done now.]

Compensating controls (if any):
[What partial controls reduce the residual risk.]

What changes the decision (re-modelling triggers):
[The conditions under which this acceptance is revisited.]

Owner: [the person who would action the mitigation if it
were undertaken]
Accepted by: [the person with the authority to accept this risk]
Date accepted:
Review-by date: [no acceptance is open-ended; default 90 days]

Acknowledged by appsec: [your name]
```

**Worked example:**

```
Risk acceptance form

Date: 2026-05-20
Project: Project Hydra
Risk ID: R-014

Risk:
The LLM assistant feature sends conversation context to the
OpenAI API. Conversation context may include partial customer
PII (names, application IDs) that hasn't been redacted in v1.

Probability: Medium  (the prompt-content does include PII)
Impact: Medium  (OpenAI enterprise contract limits training-data
use but the data is in OpenAI's systems for at least 30 days)
Threat-model reference: project-hydra-tm.md §4.3

Mitigation considered but not adopted:
Server-side PII redaction before the prompt is sent. Estimated
3 sprints to build and validate. The roadmap commits to it in
Q3.

Compensating controls:
- OpenAI enterprise contract: no training-data use; 30-day
  retention; deletion on request.
- Customers are notified (T&C update) that conversations may
  involve a third-party LLM provider.
- Conversation content is logged on our side for 90 days
  for retrieval / deletion-on-request.
- Customer support staff have a documented process for
  customer deletion requests including LLM-conversation deletion.

What changes the decision:
- Privacy regulator clarifies position on third-party LLM
  data processing → re-model.
- Major LLM provider incident → re-model.
- Customer concentration with PII-sensitive partners (banks,
  governments) → re-model.

Owner (if mitigation undertaken): Mei Lin (Squad C tech lead)
Accepted by: Jen Park (Product Director, Lending)
Date accepted: 2026-05-20
Review-by date: 2026-08-20 (90 days)

Acknowledged by appsec: [appsec engineer name]
```

The form is short, specific, and signed. It lives alongside the architectural risk register (`kickoff-and-first-week-deliverables.md` §4). The accept-and-document decision is recoverable months later — auditors, regulators, the engineering team, and the appsec engineer's successor can all see what was accepted, why, and by whom.

**The 90-day review-by default.** Open-ended acceptances rot. The default review interval forces a re-look. At review: is the risk still acceptable? Has the trigger fired? Has the compensating control been preserved? If yes-yes-yes, extend; otherwise revisit.

---

## 5. Three forms of acceptance — risk, business, user (sprint-pace restatement)

The Shostack `risk-and-tradeoffs.md` §5 framing — *risk acceptance, business acceptance, user acceptance* — restated for sprint-pace negotiation:

### 5.1 Risk acceptance (sprint pace)

You take the risk on behalf of the business. The risk-acceptance form (§4) records the decision. Permitted when the affected party is the business itself, not customers.

**Worked sprint-pace example:** the build pipeline doesn't yet have SLSA L3 attestation. The risk is in-house (a tampered build affects the team's own deployment). Accept-and-document; review when the org's compliance posture changes.

### 5.2 Business acceptance (sprint pace)

The business accepts the risk on behalf of customers. **Subject to legal duty** — Australian Privacy Act 1988, GDPR if EU customers, sectoral rules. **Subject to fitness-for-purpose** — software sold with a security expectation cannot silently fail it.

**Worked sprint-pace example:** the customer-data API ships without per-tenant rate limits in v1; the business accepts the risk that a noisy customer affects others, given the business model is internal pilot only for the first 30 days. Acceptance is bounded — *until external customers exist*. The trigger fires at general-availability.

**Constraint:** silent business acceptance affecting customers is not available where regulatory duty applies. The customer must be told *what the system does and does not do* (`requirements-cookbook.md` §9 non-requirements).

### 5.3 User acceptance (sprint pace)

The end user decides. Appropriate when the user has both the information and the authority to choose. NEAT warning design applies (`domain-human-factors.md`).

**Worked sprint-pace example:** the LLM-assistant feature is opt-in; users see a NEAT warning explaining that conversations may involve a third-party LLM provider; they tick a box to consent before first use. The risk is the user's to accept.

**Constraint:** user acceptance does not absolve the operator of risk that the user couldn't reasonably evaluate. If the choice is *"opt out of an essential feature or accept a risk you don't understand,"* it is *not* genuine user acceptance — it's coerced acceptance, which fails NEAT and may fail regulatory duty.

---

## 6. Escalation paths

When negotiation at the level you're at fails, escalation is the next step. The escalation discipline:

| Level | Who | Trigger |
|---|---|---|
| Engineer ↔ engineer | Squad tech lead and you | Most first conversations |
| Engineer ↔ PM | Squad PM and you | The decision is product-shaped, not engineering-shaped |
| Engineer ↔ engineering manager | EM and you | The squad cannot resolve; the decision needs team-level authority |
| Cross-squad | Security architect and the relevant squad leads | The decision affects multiple squads |
| Program-level | Program manager / engineering director and security architect | Program-wide implications |
| Org-level | CISO or security executive and product executive | Organisational policy or risk-tolerance decision |

**Escalation discipline:**

- **Escalate up one level at a time.** Skipping levels disengages the levels you skipped; their cooperation matters for execution.
- **State the disagreement, not the conclusion.** *"Squad lead Alice and I disagree on whether the partner endpoint needs rate limiting in v1; we want EM input."* Not: *"Alice is being unreasonable about rate limiting."*
- **Bring the artefacts.** The threat model. The risk-acceptance draft. The fix options. The estimated cost and impact of each. Leadership decides better when the trade-offs are explicit.
- **Be willing to lose.** Sometimes you escalate and the decision goes against you. That's a legitimate outcome; the escalation surfaced the decision to the right level. Disagree-and-commit (§7) follows.
- **Log every escalation.** Even informally. Future audits, future incidents, future you all benefit from the record.

**Anti-patterns:**

- Escalating without first having the engineer-level conversation. Burns goodwill.
- Escalating in public. Slack channels, all-hands meetings, dashboards. Escalation works in private; public escalation is a power move and reads as one.
- Escalating *to* leadership *about* leadership. If your manager is the obstacle, the escalation path is HR or skip-level, with documented attempts to resolve first. This is rare and deeply unpleasant; consult someone outside the immediate chain first.

---

## 7. Disagree-and-commit — recording dissent visibly

The Amazon-popularised pattern. When you disagree with a decision but the decision belongs to someone with the authority to make it, you commit to executing the decision while ensuring the disagreement is *visible in the record*.

**The pattern in security context:**

- Decision: the squad ships v1 without DPoP, with the bearer-token configuration.
- Your disagreement: bearer tokens on a mobile app are a higher residual risk than your role recommends.
- Recorded: in the risk-acceptance form (§4) under *acknowledged by appsec*, you note that appsec did not recommend acceptance but the business made the decision.
- Your commitment: you help the squad ship as planned; you do not undermine the decision in side channels; you flag the trigger that would re-open the decision.

**Why visibility matters.** A future incident, audit, regulator query, or successor appsec engineer must be able to find the record. *"Appsec recommended otherwise; the business accepted the risk on date X; acceptance was reviewed on date Y; trigger Z fired on date W."*

**What disagree-and-commit is not:**

- Silent compliance. Compliance without recording the disagreement leaves no audit trail; from the record's perspective, appsec endorsed the decision.
- Stage-managed dissent. Going through the motions of disagreement while signalling assent. Wastes everyone's time.
- Refusal to execute. Disagree-and-commit means commit. If you cannot commit (regulatory, ethical), escalate further or seek a different role for the work; do not half-execute as a protest.

**Worked example.** A decision is made to ship a feature with a known SSRF surface, accepting the risk on the basis of low expected volume. You disagree — you believe the risk should be holding-the-line, not accept-and-document. You escalate; the engineering director sides with the PM. Disagree-and-commit: in the risk-acceptance form, you record *appsec's recommendation was hold-the-line; business accepted on commercial grounds; trigger to re-open is any SSRF-class incident anywhere or 90-day review*. You then help the squad ship safely as designed and ensure the compensating controls are in place.

---

## 8. Conversation patterns — what to say in the room

Phrases that work in delivery-pressure negotiations. Each accompanied by the framing it expresses.

| Phrase | What it expresses |
|---|---|
| *"What problem are we actually trying to solve here?"* | Resets when the conversation has drifted to positions; brings it back to interests. (Fisher & Ury *Getting to Yes*.) |
| *"Help me understand the delivery constraint."* | Invites the PM to surface what's actually under pressure. Often the constraint is narrower than the initial ask suggested. |
| *"What's the worst outcome if this fix doesn't ship in v1?"* | Forces engagement with the threat consequence, not the abstract threat. |
| *"Walk me through the fix option you're rejecting and what you'd need to make it acceptable."* | Surfaces the actual cost; sometimes reveals the fix is cheaper than assumed. |
| *"If we accept this for now, what would change our mind later?"* | Sets up the deferred-threats trigger; reframes acceptance as conditional. |
| *"I can support that decision if X is also true."* | Trades concession for compensating control. |
| *"Let me draft the risk-acceptance form so we can see what we're signing up to."* | Moves from verbal to written; often the act of drafting clarifies the disagreement. |
| *"This is on the non-negotiable list. Here's why."* | Names the constraint; cites the consequence. Don't invoke unless genuinely true. |
| *"I don't have authority to overrule you on this. I do have authority to escalate it. Do you want to resolve it here or move it up a level?"* | Names the escalation option without threatening; lets the other side choose. |
| *"I'll disagree-and-commit, but I want the decision recorded as-is."* | Closes the negotiation; preserves the record. |

**Phrases to avoid:**

- *"You can't ship without this."* — almost never true; reads as bluff.
- *"This is industry best practice."* — vacuous unless followed by a specific source and threat consequence.
- *"It's just one more sprint of work."* — minimises a cost; the PM has heard it from every other vector.
- *"Security says no."* — reduces security to an authority-figure; loses the collaboration.
- *"I'm not comfortable with this."* — appropriate to surface in private; in the negotiation, replace with the specific threat and consequence.

---

## 9. Recovering from a "no"

The PM said no. The decision went against your recommendation. The disagree-and-commit form is signed. What now?

| Action | Why |
|---|---|
| **Execute the commit.** Help the team ship the decision as agreed. | Disagree-and-commit means commit. Trust is built by execution. |
| **Maintain the compensating controls.** Whatever offsets were agreed, see them through. | The acceptance was conditional on the controls. |
| **Watch the trigger.** The form names the conditions under which the decision is revisited. Track them. | A trigger fires; you're ready to re-open the conversation with evidence. |
| **Don't re-litigate immediately.** The decision was made; constant re-opening is exhausting and erodes the relationship. | The 90-day review is the right cadence. |
| **Bank the credibility.** You disagreed; you executed; you didn't sabotage. Next time the negotiation is easier because you've demonstrated good faith. | Trust is the currency of the next conversation. |
| **Learn the case.** If the threat materialises, the record protects you. If it doesn't, you learn that your prior over-estimated the risk; calibrate. | Either outcome is a calibration signal. |

The longer-arc lesson: **most security decisions are reversible.** The fix can be added later. The control can be tightened later. The token scheme can be hardened later. The cost of being *wrong* on most decisions is the cost of a sprint or two to fix later. The cost of *not engaging* on a decision is the cost of a relationship with a squad that no longer brings you in. Engage; lose sometimes; preserve the relationship; the next decision goes better.

---

## 10. Cross-references

- For the foundational risk strategies (avoid, address, accept, transfer, ignore), see `risk-and-tradeoffs.md` §1.
- For the three forms of acceptance (risk, business, user) in their canonical Shostack form, see `risk-and-tradeoffs.md` §5.
- For non-requirements (the artefact where accepted-and-documented risks appear), see `requirements-cookbook.md` §9.
- For the Bug Bar and threat-ranking patterns used in triage, see `risk-and-tradeoffs.md` §4.
- For organisational adoption patterns, the objection families, and how to convince management, see `organisational-adoption.md`.
- For time-pressured TM that drives the negotiations covered here, see `time-pressured-threat-modelling.md`.
- For multi-squad coordination and cross-squad escalation, see `multi-squad-coordination.md`.
- For continuous TM as the cadence within which most negotiations happen, see `continuous-threat-modelling.md`.
- For the kickoff-toolkit that sets the engagement model early, see `kickoff-and-first-week-deliverables.md`.
- For the Manifesto framing, see `threat-modelling-manifesto-and-maturity.md` §§1-2.
- For NEAT (the user-acceptance warning pattern), see `domain-human-factors.md`.
- For the *"the threat model has changed"* concept and the question-of-requirements vs question-of-threats distinction (relevant when the PM cites a changed threat model as justification), see `architecting-for-success.md` §9.1.
- For escalating regulatory consequence to the negotiation (APP, GDPR, sectoral), see `requirements-cookbook.md` §6 and `privacy-techniques.md`.
