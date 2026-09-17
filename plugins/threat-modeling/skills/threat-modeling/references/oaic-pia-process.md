# OAIC Privacy Impact Assessment Process

> **Legal disclaimer.** This file identifies regulatory framing for threat-modelling purposes. It is not legal advice. Verify current obligations with appropriately qualified counsel.
>
> Sources, retrieved May 2026:
> - **OAIC Guide to undertaking privacy impact assessments** (`oaic.gov.au/privacy/privacy-impact-assessments`).
> - **OAIC 10 steps to undertaking a privacy impact assessment** (`oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/privacy-impact-assessments/10-steps-to-undertaking-a-privacy-impact-assessment`).
> - **Privacy (Australian Government Agencies — Governance) APP Code 2017** — making PIAs mandatory for Australian Government agencies on high-risk projects.
> - **Privacy Act 1988 (Cth)** — APP 1 (transparent management) reads the PIA into good privacy management. The Act is now amended by the *Privacy and Other Legislation Amendment Act 2024* (Act No. 128 of 2024; Royal Assent 10 December 2024) — see `australian-privacy-landscape.md` §4.
<!-- Audited 2026-05-20: source-list refreshed; PIA Guide URL trimmed to its current top-level hub; 2024 Privacy Act amendment Act number added. OAIC APP Guidelines Chapter 1 updated 3 October 2025; Chapter 3 updated 13 May 2026 (consult for current step-6 compliance check). -->
<!-- Audited 2026-09-16: both OAIC URLs above re-resolved 2026-09-16; the 10-steps page (published 29 April 2021) is unchanged and the step titles in §2 remain verbatim. Privacy (Australian Government Agencies — Governance) APP Code 2017 confirmed in force per legislation.gov.au/F2017L01396/latest/text (made 27 October 2017; no amendment or sunset shown). Privacy Act Tranche 2 exposure draft noted in §1.1 — not yet law. -->


The OAIC Privacy Impact Assessment (PIA) process is the canonical AU privacy-design discipline. For an Australian Government agency it is mandatory for high-risk projects; for the private sector it is recommended-and-routinely-expected. This file is the PIA process in operational terms, integrated with threat modelling so that the work is done once and serves both.

## Table of contents

1. What a PIA is and when it is required
2. The 10 steps verbatim
3. PIA vs privacy threat model — how they relate
4. PIA outputs as design-time inputs
5. The threshold assessment in detail
6. Running a PIA at sprint pace
7. Worked example — PIA for a new partner data-sharing arrangement
8. Cross-references

---

## 1. What a PIA is and when it is required

A Privacy Impact Assessment is a systematic evaluation of a project's impact on privacy, focused on identifying privacy risks and the recommendations to remove, minimise, or mitigate them.

### 1.1 When a PIA is mandatory

The **Privacy (Australian Government Agencies — Governance) APP Code 2017** binds Australian Government agencies (those subject to the Privacy Act 1988 as agencies — Commonwealth Government departments, statutory authorities). Under the Code, agencies must conduct a PIA for every *high-risk project*.

For the private sector, PIAs are not strictly mandatory under the Privacy Act, but:

- They are strongly recommended by the OAIC as part of good privacy management (APP 1).
- They are increasingly expected by regulators, customers, and counterparties.
- For CDR participants, PIAs are part of the accreditation evidence base.
- The 2024 Privacy Act amendments (`australian-privacy-landscape.md` §4) elevate the practical importance of documented privacy assessment.
- The second-tranche exposure draft — the *Privacy Amendment (Personal Data Protection) Bill 2026*, released 31 August 2026 with consultation closing 17 September 2026 — is not yet law; the Government's 2023 response to the Privacy Act Review agreed in principle to a statutory PIA requirement for high-privacy-risk activities (proposal 13.1), so check the draft and any Bill as introduced for whether private-sector PIAs become mandatory (`australian-privacy-landscape.md` §4). <!-- Audited 2026-09-16: Tranche 2 exposure-draft status per source-verification.md (retrieved 2026-09-16); the AGD consultation page did not resolve to WebFetch this pass, so whether the draft carries proposal 13.1 is unverified — deliberately phrased as a check, not a claim. -->

### 1.2 What is a *high-risk project*

The OAIC guidance frames high-risk projects as those that involve:

- New uses of personal information.
- Increased collection of personal information.
- Increased disclosure of personal information.
- New technologies that handle personal information (biometrics; AI / ML decisioning; large-scale aggregation; identity matching).
- Sensitive information categories.
- Substantial change to existing information-handling practices.

A practical rule-of-thumb: if the project changes any of *what personal information is collected*, *who has access*, *what it is used for*, *where it goes*, *how long it is kept*, or *how it is protected* — a PIA is in scope. The **threshold assessment** (step 1 of the 10 steps) formalises this.

### 1.3 PIA vs DPIA

The EU GDPR uses the term *Data Protection Impact Assessment (DPIA)*. The concept overlaps with PIA significantly. An organisation operating under both the Privacy Act and the GDPR can run a single integrated assessment satisfying both — provided the assessment addresses both regimes' requirements.

---

## 2. The 10 steps verbatim

The OAIC's *10 steps to undertaking a privacy impact assessment* (`oaic.gov.au`), retrieved May 2026:

| Step | Title | What it covers |
|---|---|---|
| 1 | **Threshold assessment** | Ask if any personal information will be collected, stored, used or disclosed in the project. |
| 2 | **Plan the PIA** | Consider scope, who conducts it, timeframe, budget, consultation plans. |
| 3 | **Describe the project** | Prepare a project description to provide context for the PIA. |
| 4 | **Identify and consult with stakeholders** | Engage stakeholders to identify risks and develop mitigation strategies. |
| 5 | **Map information flows** | Describe and map the project's personal information flows. |
| 6 | **Privacy impact analysis and compliance check** | Analyse how the project affects privacy and assess legislative compliance (APPs and any other applicable obligations). |
| 7 | **Privacy management — considering risks** | Consider options for removing, minimising, or mitigating any privacy risks. |
| 8 | **Recommendations** | Make recommendations to remove, minimise, or mitigate the risks identified. |
| 9 | **Report** | Prepare a report that sets out all the PIA information. |
| 10 | **Respond and review** | Monitor the implementation of the PIA recommendations; treat as an ongoing process. |

These are reproduced from the OAIC public quick-reference page, retrieved May 2026. The full Guide elaborates each step with sub-considerations and templates.

---

## 3. PIA vs privacy threat model — how they relate

The PIA and the privacy threat model address overlapping ground but with different framings:

| Dimension | PIA | Privacy threat model |
|---|---|---|
| **Primary audience** | Privacy officer; regulator; senior decision-makers; sometimes the public | Engineering team; designers; product managers; auditors |
| **Primary output** | A PIA report with recommendations | Filed bugs; updated DFD; agreed mitigations; controls integrated into the system |
| **Anchor** | APPs; relevant law | STRIDE / LINDDUN / Solove; threats elicited from the model |
| **Cadence** | Tied to project / change cycle | Continuous (CTM); per-feature; per-sprint |
| **Style** | Formal, structured, comprehensive | Operational, actionable, iterative |

They are complements, not substitutes. The PIA satisfies the regulatory expectation that *privacy was systematically assessed*; the threat model satisfies the engineering expectation that *risks were identified and bugs were filed*. Run them together where possible.

### 3.1 Integration patterns

- **PIA-aligned threat-model workshop.** A 1-day threat-modelling workshop (`time-pressured-threat-modelling.md` §2.3) where the morning is steps 5-6 (map flows; analyse) and the afternoon is steps 7-8 (consider risks; recommendations) of the PIA. The output simultaneously serves both.
- **Threat-model-informed PIA.** The team's continuous-TM output (`continuous-threat-modelling.md`) feeds the PIA step 6 (privacy impact analysis). The PIA's step 9 report references the threat model.
- **PIA as the upstream of the privacy-related bug backlog.** PIA recommendations are filed as bugs in the same tracker. Boundary object (`architecting-for-success.md` §7) is the bug tracker.

---

## 4. PIA outputs as design-time inputs

PIA outputs that shape downstream design:

- **The threshold determination** (step 1) — design-time documentation that a PIA was considered. Where the threshold finds no PIA needed, the documented decision is the audit trail.
- **The information-flow map** (step 5) — the canonical reference DFD with personal-information-handling annotations. Lives in the architecture wiki.
- **The privacy impact analysis** (step 6) — the threats list filtered for privacy implications. Maps directly to LINDDUN categories (`privacy-techniques.md` §6).
- **The recommendations register** (step 8) — the deferred-threats register's privacy subset. Each recommendation has owner, fix-by, status.
- **The PIA report** (step 9) — the durable artefact. Reviewed by privacy officer; signed off by accountable executive; reviewed periodically.
- **The review schedule** (step 10) — when the PIA is revisited. Project changes trigger early reviews.

These outputs serve as inputs into:

- The architectural risk register (`kickoff-and-first-week-deliverables.md` §4).
- The privacy collection notice (APP 5).
- The privacy policy update.
- The product / engineering backlog.
- The regulator-facing evidence base (if requested by the OAIC).
- The vendor processing-agreement scoping (`vendor-data-sharing-threats.md` §5).

---

## 5. The threshold assessment in detail

The threshold assessment is the gate. A few minutes well spent here saves disproportionate downstream effort.

### 5.1 Threshold questions

A useful checklist:

```
Threshold assessment — [project name]

1. Does the project collect, store, use, disclose, or
   handle personal information?  Y / N
2. Does the project involve sensitive information
   categories (health, financial, biometric, criminal,
   genetic, religious, racial, sexual orientation)?  Y / N
3. Does the project introduce new technology that
   handles personal information (biometrics, AI / ML
   decisioning, identity matching, large-scale
   aggregation)?  Y / N
4. Does the project substantially change existing
   information-handling practices?  Y / N
5. Does the project involve cross-border disclosure
   of personal information?  Y / N
6. Does the project handle personal information of a
   vulnerable population (children, people seeking
   asylum, people with disability, victims of domestic
   violence)?  Y / N
7. Does the project involve automated decision-making
   with a significant effect on individuals?  Y / N

If 1 = N: a PIA is generally not required. Document
the decision.

If 1 = Y and any other = Y: a full PIA is in scope.

If 1 = Y and all others = N: a short-form PIA may
be sufficient; assess with the privacy officer.
```

### 5.2 Documenting the threshold decision

Even when the threshold finds no PIA needed, the decision is documented (date, project, questions, answers, decision-maker). This is the audit trail — a project that bypasses PIA should be able to show *why bypass was appropriate*. Without the record, the bypass is hard to defend.

### 5.3 Re-running the threshold

The threshold is re-run when the project changes in any of the ways that would have triggered a PIA originally. The re-run is a 15-minute activity; treat it as a sprint-end refresh (`continuous-threat-modelling.md` §3 sprint cadence).

---

## 6. Running a PIA at sprint pace

Traditional PIA processes can take weeks. Sprint-pace work needs faster cadences. The compressed pattern:

### 6.1 The 1-week PIA

| Day | Activity |
|---|---|
| Day 1 | Threshold assessment + plan + project description (steps 1-3). |
| Day 2 | Stakeholder consultation kickoff + information-flow mapping (steps 4-5). |
| Day 3 | Privacy impact analysis and compliance check (step 6). |
| Day 4 | Risk consideration + recommendations (steps 7-8). |
| Day 5 | Report drafting + review + sign-off (step 9); plan for review (step 10). |

### 6.2 The full-day PIA (for smaller projects)

Half-day threshold + plan + project + stakeholder + flow. Half-day analysis + recommendations + report. Sign-off within a week.

### 6.3 The PIA-aligned 1-day threat model (integrated)

Morning: PIA steps 1-5 (threshold; plan; project; stakeholders; flow map).
Afternoon: PIA step 6 = the privacy threat-modelling pass (LINDDUN); PIA steps 7-8 = mitigation design and recommendations.
End of day: PIA step 9 = report skeleton; threat model bugs filed.
Within a week: signed-off report + bugs in flight.

### 6.4 Anti-patterns

- **PIA as a one-off document.** The OAIC step 10 explicitly contemplates *respond and review* — the PIA is a living artefact.
- **Privacy officer does the PIA alone.** The information-flow mapping needs engineering input; the stakeholder consultation needs product input.
- **PIA done after the design is locked.** The PIA's value is in shaping the design; doing it after locks in the design's flaws as residual risks. Run the PIA when the design is still malleable.
- **PIA without an information-flow diagram.** Step 5 is *map the flows* — without a diagram, the PIA is missing the boundary-object (`architecting-for-success.md` §7) that makes it actionable.

---

## 7. Worked example — PIA for a new partner data-sharing arrangement

A non-bank lender is adding a new broker partner. The broker will introduce customers via a webhook integration; the broker holds initial KYC data; the lender takes responsibility for credit assessment.

### 7.1 Threshold assessment (step 1)

- Collect personal information? Yes (introduced customer's KYC data flows in).
- Cross-border disclosure? Possibly — the broker is also exporting to a Singapore-based servicing partner.
- Sensitive information? Yes — identity documents.
- New technology? No (existing onboarding stack).
- Substantial change? Yes — new partner relationship, new data-sharing modality.

**Decision: PIA required.**

### 7.2 Plan the PIA (step 2)

- Scope: the broker-to-lender data-sharing arrangement; the broker-to-Singapore servicing partner; the customer-facing notice on first interaction.
- Conductor: privacy officer; supported by appsec engineer; consultation with broker.
- Timeframe: 2 weeks to draft + sign-off.
- Budget: internal; no external consultant.
- Stakeholder list: privacy officer; legal; product; engineering; appsec; broker partner manager; the broker.

### 7.3 Describe the project (step 3)

A short description of the integration, the parties, the data, the purpose, the timeline.

### 7.4 Identify and consult stakeholders (step 4)

Workshop with the broker; engineering review of the integration design; legal review of the broker contract draft; customer-research insight into broker-customer expectations.

### 7.5 Map information flows (step 5)

The DFD: customer → broker app → broker backend → broker's Singapore servicing partner → broker→lender webhook → lender ingestion → lender customer record → lender credit decision → customer notification.

Trust boundaries: customer-broker; broker-broker'sSingaporePartner; broker-lender; lender-internal.

### 7.6 Privacy impact analysis and compliance check (step 6)

- APP 3 — does the lender's collection of broker-introduced data have a lawful basis? Reasonable necessity.
- APP 5 — is the customer notified of the data-sharing? The broker's onboarding screen mentions onward sharing to lenders; the lender's first-contact notice references the broker introduction.
- APP 6 — is the use limited to credit assessment? Yes; the contract restricts secondary uses.
- APP 8 — the broker's Singapore servicing partner. Cross-border disclosure occurs. The broker bears APP 8 obligation for that disclosure; the lender's exposure is limited to whether the broker is permitted to disclose lender-side data to its servicing partner. The contract restricts this.
- APP 11 — security of the webhook, the integration, the storage at the lender.
- AML/CTF — KYC reliance considerations (`vendor-data-sharing-threats.md` §11).
- NCCP / RG 209 — responsible-lending obligations for the credit assessment.

LINDDUN sweep: linking (across broker and lender datasets), identifying (the introduced customer is identified), non-repudiation (broker-side authentication of the webhook is the audit anchor), detecting (the broker can tell the lender approved or declined — leakage of the lender's decision back to the broker is contractually constrained), disclosure of data (the integration itself), unawareness (does the customer understand the broker-to-lender flow), non-compliance (above analysis).

### 7.7 Privacy management — considering risks (step 7)

For each issue from step 6, options:

- Webhook signature validation; HMAC plus replay protection (`webhook-security.md`).
- Per-broker credential; per-broker rate limit; per-broker audit.
- Encryption at rest of broker-introduced customer records.
- Audit logging of all access by lender staff.
- The broker contract revisions: APP 8 obligation flow-down; data-return on broker exit; sub-processor inventory; incident notification within 24 hours.

### 7.8 Recommendations (step 8)

A numbered list of recommendations with owners and target dates. Examples:

- R1: Implement webhook signature verification with HMAC-SHA256 per Standard Webhooks. Owner: integration engineer. By: 2026-06-15.
- R2: Update privacy collection notice to name broker partners. Owner: privacy officer. By: 2026-06-30.
- R3: Add broker to vendor monitoring cadence. Owner: vendor manager. By: 2026-06-30.
- R4: Add the broker's Singapore servicing partner to the cross-border disclosure inventory (sub-processor of the broker). Owner: privacy officer. By: 2026-06-15.

### 7.9 Report (step 9)

The PIA report includes everything above plus a summary suitable for executive sign-off. The report is signed by the privacy officer; reviewed by legal; acknowledged by the accountable executive.

### 7.10 Respond and review (step 10)

The recommendations are tracked to closure. Quarterly review of the recommendations and the underlying analysis. Trigger for re-run: new broker; the broker adds a new servicing partner; an incident at the broker.

---

## 8. Cross-references

- For the AU privacy foundation (APPs, NDB, 2024 amendments) the PIA assesses against, see `australian-privacy-landscape.md`.
- For the universal PIA-related techniques (Solove, LINDDUN, Contextual Integrity), see `privacy-techniques.md` §§1, 3, 5, 6.
- For identity-document handling appearing in many PIAs, see `identity-document-handling.md`.
- For financial-services PIAs (APRA, NCCP, AML/CTF), see `financial-services-regulatory-frame.md`.
- For consequential-AI PIA considerations (ADM transparency under the 2024 amendments), see `regulated-ai-decisioning.md` §4.
- For vendor data-sharing arrangements typically requiring a PIA, see `vendor-data-sharing-threats.md`.
- For incidents (Optus, Medibank, Latitude, MediSecure) where post-incident PIAs would have caught issues, see `au-regulated-industry-case-studies.md`.
- For PIA integration with sprint-pace TM cadence, see `time-pressured-threat-modelling.md`, `continuous-threat-modelling.md`.
- For multi-squad coordination on PIAs spanning multiple squads, see `multi-squad-coordination.md`.
- For risk acceptance when a PIA recommendation is deferred, see `security-risk-negotiation.md` §4.
- For the boundary-object framing of the PIA's information-flow diagram, see `architecting-for-success.md` §7.
