# Regulated AI Decisioning — AU Governance Frame for Consequential AI

> **Legal disclaimer.** This file identifies regulatory framing for threat-modelling purposes. It is not legal advice. Verify current obligations with appropriately qualified counsel.
>
> Sources, retrieved May 2026:
> - **Australia's AI Ethics Principles 2019** — Department of Industry, Science and Resources (DISR), `industry.gov.au/publications/australias-artificial-intelligence-ethics-framework/australias-ai-ethics-principles`.
> - **Australia's Voluntary AI Safety Standard** (DISR, 5 September 2024) — 10 guardrails.
> - **DISR Guidance for AI Adoption** (21 October 2025; both editions re-issued 5 May 2026) — 6 essential practices (evolution of the 10 guardrails); now the Government's primary practical guidance (`industry.gov.au/publications/guidance-for-ai-adoption`).
> - **National AI Plan** (Australian Government, December 2025) — confirmed economy-wide mandatory high-risk AI guardrails are not proceeding; sector regulators apply existing law. Retrieved September 2026.
> - **Privacy and Other Legislation Amendment Act 2024** — automated decision-making transparency provisions (commence 10 December 2026).
> - **EU AI Act (Regulation (EU) 2024/1689)** — high-risk obligations (relevant where AU firms have EU customers or operations), as amended by **Regulation (EU) 2026/1744** (the AI "Digital Omnibus", in force 27 July 2026; `eur-lex.europa.eu/eli/reg/2026/1744/oj`, retrieved September 2026).
> - **APRA Prudential Standard CPS 230** — operational risk including model risk and material service provider use of AI / external models; targeted amendments effective 1 July 2026.
<!-- Audited 2026-09-16: source list updated — National AI Plan (Dec 2025) and EU Digital Omnibus (Reg (EU) 2026/1744) added; GfAA re-issue date and CPS 230 amendments noted. Per source-verification.md, retrieved 2026-09-16. -->
> - **ASIC Regulatory Guide 209** *Credit licensing: Responsible lending conduct*.
> - **NCCP Act 2009 (Cth)** — responsible lending obligations.
> - **AUSTRAC AML/CTF Act 2006 (Cth)** and AUSTRAC guidance — automated monitoring.

The Australian regulatory frame around AI for *consequential decisions* (lending, insurance, employment, credit, eligibility, fraud, anti-money-laundering monitoring, content moderation, predictive policing) is a fast-moving convergence of voluntary principles, sectoral prudential obligations, an amended Privacy Act, and (for AU firms with EU exposure) the EU AI Act. This file is the governance map an Australian threat modeller needs when the system uses AI to make or assist decisions that materially affect people.

For the *technique* side (adversarial ML, prompt injection, model extraction, MITRE ATLAS, NIST AI RMF) see `ai-ml-overview.md` and the AI extension files (`adversarial-ml-attacks.md`, `llm-and-generative-ai-threats.md`, `agentic-ai-threats.md`, `ai-pipeline-threats.md`, `ai-mitigations.md`, `ai-privacy-techniques.md`, `ai-governance-and-requirements.md`). This file is the *regulatory frame* a working Australian appsec engineer applies on top.

## Table of contents

1. The AU AI governance stack — what applies to what
2. Australia's 8 AI Ethics Principles (verbatim)
3. Australia's Voluntary AI Safety Standard — 10 guardrails (verbatim)
4. ADM transparency under the 2024 Privacy Act amendments
5. EU AI Act overlay — high-risk classification for AU firms with EU exposure
6. APRA's model-risk expectations under CPS 230
7. Sectoral overlays — NCCP, AML/CTF, ASIC RG 271
8. The consequential-AI threat-modelling pattern
9. Worked example — ML-assisted credit decision
10. Cross-references

---

## 1. The AU AI governance stack — what applies to what

A working organisation may be subject to several layers. Mapping them out before threat-modelling avoids confusion:

| Layer | Subject | Force | Where it matters |
|---|---|---|---|
| **AI Ethics Principles 2019** | All AI applications | Voluntary; underpins assurance frameworks | Org-level posture; government procurement preferences |
| **Voluntary AI Safety Standard (Sep 2024)** | Organisations developing or deploying AI | Voluntary; the mandatory high-risk guardrails it foreshadowed are **not proceeding** (National AI Plan, Dec 2025) | Operating posture; due-diligence by counterparties; still the 10-guardrail structure counterparties cite |
| **Guidance for AI Adoption (Oct 2025)** | Organisations adopting AI — *foundations* and *implementation guidance* editions | Voluntary; the Government's primary practical guidance, six essential practices | Operating posture for organisations that have moved from the 10 guardrails to the 6 practices |
| **Privacy Act 1988 + 2024 amendments** | Use of personal information in AI; ADM transparency | Statute | Universal — applies to every AU-regulated entity that uses PI |
| **EU AI Act** | AI placed on the EU market or affecting EU subjects | Regulation; binding extraterritorially; high-risk obligations deferred to 2 Dec 2027 (Annex III) / 2 Aug 2028 (Annex I) | AU firms with EU customers / operations |
| **APRA CPS 230** | AI as part of operational and model risk; external AI services as material service providers | Prudential | ADIs, insurers, RSEs |
| **NCCP / RG 209** | AI assisting credit decisions | Statute / regulator guide | Credit licensees |
| **AML/CTF Act** | Automated monitoring | Statute | AUSTRAC reporting entities |
| **ASIC RG 271** | Internal dispute resolution; AI involvement | Regulator guide | AFS / credit licensees handling disputes |
| **My Health Records Act** | AI accessing health records | Statute | Health-sector AI |

The minimum stack for a fintech using ML for credit decisions: Privacy Act + 2024 amendments + Voluntary AI Safety Standard (or its six-practice condensation in *Guidance for AI Adoption*) + NCCP / RG 209 + APRA CPS 230 (if APRA-regulated) + AML/CTF (for AML monitoring). Each layer produces requirements; the threat model maps requirements to controls.

<!-- Audited 2026-09-16: governance-stack table corrected — mandatory high-risk guardrails abandoned (National AI Plan, Dec 2025); Guidance for AI Adoption row added; EU AI Act high-risk deferral dates added per Reg (EU) 2026/1744. Retrieved 2026-09-16. -->

---

## 2. Australia's 8 AI Ethics Principles (verbatim)

Published by DISR in November 2019. The basis for Australia's 2024 Voluntary AI Safety Standard. Verbatim from DISR (`industry.gov.au/publications/australias-ai-ethics-principles`):

1. **Human, societal and environmental wellbeing** — AI systems should benefit individuals, society and the environment.
2. **Human-centred values** — AI systems should respect human rights, diversity, and the autonomy of individuals.
3. **Fairness** — AI systems should be inclusive and accessible, and should not involve or result in unfair discrimination against individuals, communities or groups.
4. **Privacy protection and security** — AI systems should respect and uphold privacy rights and data protection, and ensure the security of data.
5. **Reliability and safety** — AI systems should reliably operate in accordance with their intended purpose.
6. **Transparency and explainability** — There should be transparency and responsible disclosure so people can understand when they are being significantly impacted by AI.
7. **Contestability** — When an AI system significantly impacts a person, there should be a timely process to allow that person to challenge the use or output of the AI system.
8. **Accountability** — People responsible for the different phases of the AI system lifecycle should be identifiable and accountable for the outcomes of the AI systems, and human oversight of AI systems should be enabled.

<!-- Audited 2026-05-20: Principles 6 and 7 aligned with canonical DISR text per industry.gov.au/publications/australias-ai-ethics-principles. Prior wording included additional clauses not present in canonical source. -->


### How the Principles map to threat modelling

| Principle | Threat-model artefact |
|---|---|
| Fairness | Bias-testing harness; protected-attribute audit; proxy-variable analysis |
| Privacy protection and security | APP-compliant data flows; APP 11 reasonable steps; the AI-pipeline threat model (`ai-pipeline-threats.md`) |
| Reliability and safety | Drift monitoring; canary deployments; revert procedure; SLA on model performance |
| Transparency and explainability | Disclosure language (APP 5 + 2024 ADM amendments); explainability reports (SHAP, LIME, or domain-appropriate equivalent) |
| Contestability | Dispute / appeal flow on the DFD; human-review queue; communication channel |
| Accountability | Named owner for the model; named owner for the decision; audit log of who deployed what when |

---

## 3. Australia's Voluntary AI Safety Standard — 10 guardrails (verbatim)

Published by DISR on 5 September 2024. Originally framed as the voluntary precursor to mandatory guardrails for high-risk AI; the mandatory regime did not proceed (see *Voluntary vs mandatory* below). The 10-guardrail structure remains published and is still what counterparties cite. Verbatim from DISR and DISR-aligned legal summaries:

1. **Establish, implement and publish an accountability process** including governance, internal capability and a strategy for regulatory compliance.
2. **Establish and implement a risk management process** to identify and mitigate risks.
3. **Protect AI systems**, and implement data governance measures to manage data quality and provenance.
4. **Test AI models and systems** to evaluate model performance and monitor the system once deployed.
5. **Enable human control or intervention** in an AI system to achieve meaningful human oversight.
6. **Inform end-users** regarding AI-enabled decisions, interactions with AI and AI-generated content.
7. **Establish processes for people impacted by AI systems to challenge use or outcomes.**
8. **Be transparent with other organisations across the AI supply chain** about data, models and systems to help them effectively address risks.
9. **Keep and maintain records** to allow third parties to assess compliance with the above guardrails.
10. **Engage your stakeholders** and evaluate their needs and circumstances, with a focus on safety, diversity, inclusion and fairness.

<!-- Audited 2026-05-20: Guardrail 9 wording aligned to canonical DISR text ("to assess compliance with the above guardrails") per industry.gov.au/publications/voluntary-ai-safety-standard. -->

### Voluntary vs mandatory

The first 9 voluntary guardrails replicate the 9 proposed *mandatory* guardrails for high-risk AI announced in the same window. The 10th differs: the voluntary 10th is stakeholder engagement; the proposed mandatory 10th was *conformity assessment* — a third-party or self-assessed compliance verification analogous to the EU AI Act's conformity assessment.

[Audit note 2026-05-20: the mandatory-guardrail regime's legislative status remains pending as of retrieval. Check `industry.gov.au` for current state. DISR published *Guidance for AI Adoption* on 21 October 2025 consolidating the 10 guardrails into 6 essential practices; the 10-guardrail Voluntary AI Safety Standard remains the canonical published structure cited by counterparties.]

**Status as at September 2026 — mandatory guardrails are not proceeding.** The *National AI Plan* (December 2025) confirmed the Government would not legislate economy-wide mandatory guardrails for high-risk AI "at this time". The operative position for a consequential-AI system is therefore: existing law applied by existing sector regulators (OAIC on the Privacy Act and ADM transparency — §4; APRA on CPS 230 — §6; ASIC on RG 209 / RG 271 and AUSTRAC on AML/CTF — §7; ACCC, eSafety and AHRC in their domains), plus voluntary guidance. The *Guidance for AI Adoption* (National AI Centre, October 2025; re-issued 5 May 2026) is now the Government's primary practical guidance and condenses the 10 guardrails into **six essential practices** — see `ai-governance-and-requirements.md` §4 for the verbatim six and the practice-to-guardrail mapping; do not restate them here. Commonwealth agencies are separately bound by the public-sector mandatory AI policy from 15 June 2026. On 15 July 2026 the Prime Minister announced an intention to legislate "Australian Standards for AI" and established an Office of AI within PM&C — a stated intent, not law, with no published content; re-check at each design review. For threat-modelling purposes nothing in the table below changes: the guardrails remain the best-structured AU articulation of what a consequential-AI control set should contain, and the sector regulators named above will read a system against them in substance if not by name.

<!-- Audited 2026-09-16: mandatory high-risk guardrails abandoned (National AI Plan, Dec 2025); Guidance for AI Adoption six essential practices cross-referenced to ai-governance-and-requirements.md rather than duplicated; PM 15 Jul 2026 "Australian Standards for AI" intent noted as not law. Per industry.gov.au/publications/guidance-for-ai-adoption and source-verification.md, retrieved 2026-09-16. -->

### Mapping the guardrails to threat-modelling work

| Guardrail | Threat-model expression |
|---|---|
| 1 Accountability process | Org-level RACI; named model owner; security architect role from `multi-squad-coordination.md` §8 |
| 2 Risk management process | Risk register; threat-model output integrated with the enterprise risk framework |
| 3 Protect AI systems and data governance | `ai-pipeline-threats.md`; `ai-privacy-techniques.md`; APP 11 |
| 4 Test models and monitor | Pre-deployment evaluation; drift monitoring; red-teaming (`ai-mitigations.md` §10) |
| 5 Human control | Approval flow for high-impact decisions; override path; meaningful (not rubber-stamp) human review |
| 6 Inform end-users | APP 5 collection notice + 2024 ADM transparency disclosure + product-level explanation |
| 7 Challenge processes | Customer-facing dispute pathway; internal-dispute-resolution (IDR) under ASIC RG 271 if AFS / credit |
| 8 Supply-chain transparency | AIBOM where applicable; vendor model-card disclosure; `vendor-data-sharing-threats.md` |
| 9 Records | Model registry; training-data lineage; deployment audit; decision audit |
| 10 Stakeholder engagement | Beyond the threat model; community / consumer-advocate engagement; consultation processes |

---

## 4. ADM transparency under the 2024 Privacy Act amendments

The *Privacy and Other Legislation Amendment Act 2024* (Act No. 128 of 2024; Royal Assent 10 December 2024) introduces, with a **2-year grace period** to **10 December 2026** (under three months from the 16 September 2026 audit date — disclosure language should be drafted now), a new obligation on APP entities:

When personal information is used in **automated decision-making (ADM) processes** that have a *significant effect* on individuals, the entity must:

- Disclose in the privacy policy that ADM is used.
- Describe the kinds of personal information used and the kinds of decisions affected.

<!-- Audited 2026-05-20: ADM transparency obligations remain on 10 December 2026 commencement; six and a half months out from this audit — flagged as imminent. -->
<!-- Audited 2026-09-16: ADM transparency commencement re-confirmed 10 December 2026, no deferral (legislation.gov.au/C2024A00128/asmade, retrieved 2026-09-16). Tranche 2 exposure draft (Privacy Amendment (Personal Data Protection) Bill 2026, 31 Aug 2026) does not alter the ADM provisions — see australian-privacy-landscape.md §4. -->

[Audit note 2026-05-20: implementing regulations and OAIC guidance on the meaning of *"significant effect"* are issued progressively. OAIC APP Guidelines Chapter 3 was updated 13 May 2026. Check `oaic.gov.au` for current state.]

### 4.1 What counts as automated decision-making

The provision is intentionally broad. Likely-in-scope examples:

- Credit decisions (approve / decline; pricing tier).
- Insurance underwriting (eligibility; premium).
- Employment screening (resume filtering; interview routing).
- Fraud-detection blocks (transaction declined; account suspended).
- Eligibility determinations for services.
- Content-moderation actions (suspension; demonetisation).

### 4.2 Threat-model implications

- **Inventory every ADM use.** For each, draft the privacy-policy disclosure language before the December 2026 commencement.
- **Significance assessment.** Threshold question: does this decision have a *significant effect*? If yes, in scope. If close to the line, document the reasoning.
- **Layered disclosures.** The privacy policy is the top-level disclosure. Closer-to-decision UI disclosures (during the application; at the point of decision) reinforce the requirement and the AI Ethics Principles 6-7 (transparency, contestability).
- **Couple with contestability.** A disclosure without a path to challenge the decision is non-compliant in spirit. Ensure the IDR / appeal pathway is reachable from the disclosure.
- **Recordkeeping.** Each ADM decision is logged with the inputs, the model version, the outcome. Without the audit, contesting becomes impossible — and APP 12 / 13 (access / correction) become impossible.

---

## 5. EU AI Act overlay — high-risk classification for AU firms with EU exposure

The EU AI Act (Regulation (EU) 2024/1689) applies extraterritorially: an AU firm with EU customers, or that places AI on the EU market, falls within scope.

### 5.1 Risk tiers (verbatim concept; check the Act for exact text)

- **Unacceptable risk** — prohibited (e.g. social scoring; certain biometric categorisation).
- **High risk** — subject to conformity assessment, risk-management system, data governance, technical documentation, transparency, human oversight, accuracy, robustness, cybersecurity.
- **Limited risk** — transparency obligations (e.g. "you are talking to an AI").
- **Minimal risk** — no specific obligations.

### 5.2 Annex III high-risk uses relevant to AU financial-services and consequential decisioning

- **Employment, workers management, access to self-employment** — AI for screening, recruitment, evaluation, performance, dismissal.
- **Access to and enjoyment of essential private services and essential public services and benefits** — including **creditworthiness evaluation** and life or health insurance risk assessment.
- **Law enforcement** — narrow uses.
- **Education and vocational training** — admissions; performance.
- **Migration, asylum and border control management**.
- **Administration of justice and democratic processes**.

### 5.3 Threat-model implications for AU firms with EU exposure

An AU firm using ML for credit decisioning that includes EU residents is providing a *high-risk AI system* under the Act. The substantive high-risk obligations for Annex III stand-alone systems (which includes creditworthiness evaluation) apply from **2 December 2027**; for AI embedded in Annex I regulated products, from **2 August 2028** — both deferred by the Digital Omnibus (Regulation (EU) 2026/1744) from the original 2 August 2026 / 2 August 2027 dates. Obligations include:

- Conformity assessment before placing on the EU market (or significant modification).
- Risk-management system documented and operated.
- Data governance — training, validation, testing datasets must meet quality criteria; checks for bias.
- Technical documentation (Annex IV).
- Record-keeping (automated logging of operation).
- Transparency to deployers and end-users.
- Human oversight (Article 14) — meaningful, not rubber-stamp.
- Accuracy, robustness, and cybersecurity (Article 15).

The Voluntary AI Safety Standard's 10 guardrails align broadly with the EU AI Act high-risk obligations. An AU firm building to the AU Voluntary Standard is already close to EU-Act-readiness for the substantive controls; the EU-specific elements (CE marking, conformity assessment, EU deployer obligations) are the additional layer.

[Audit note 2026-05-20: EU AI Act phase-in schedule per source-verification.md — 2 February 2025 (prohibited practices + AI literacy), 2 August 2025 (GPAI + governance bodies), **2 August 2026** (high-risk Annex III systems + Article 50 transparency + sandboxes — *imminent*), 2 August 2027 (Article 6(1) + GPAI legacy compliance), 31 December 2030 (Annex X large-scale systems). Implementing acts, harmonised standards, and supplementary delegated acts are being issued progressively. Confirm current state with both regulators.]

[Audit note 2026-09-16: the schedule above is superseded for high-risk systems. Regulation (EU) 2026/1744 (the AI "Digital Omnibus"), in force 27 July 2026, deferred the Annex III stand-alone high-risk obligations from 2 August 2026 to **2 December 2027** and the Annex I embedded-product high-risk obligations from 2 August 2027 to **2 August 2028**. Article 50 transparency obligations (including deployer disclosure that a person is interacting with an AI system), GPAI obligations (2 August 2025) and Article 5 prohibitions (2 February 2025) were *not* deferred — Article 50 commenced 2 August 2026 as scheduled. For an AU credit-decisioning system serving EU residents the practical effect is that the transparency layer is live now and the conformity-assessment layer has a 2027 deadline; use the time, do not defer the work. Per `eur-lex.europa.eu/eli/reg/2026/1744/oj`, retrieved 2026-09-16; fuller treatment in `ai-governance-and-requirements.md` §2.]

---

## 6. APRA's model-risk expectations under CPS 230

APRA's CPS 230 *Operational Risk Management* — **now in force (effective 1 July 2025)** — brings model risk explicitly into operational-risk management for ADIs, insurers, and RSEs. Targeted amendments effective 1 July 2026 add limited contractual exemptions for *non-traditional service providers* (central banks, clearing and settlement facilities); they do not touch the model-risk or AI-vendor expectations below — a model-as-a-service vendor is not a non-traditional provider (`financial-services-regulatory-frame.md` §3).

<!-- Audited 2026-05-20: CPS 230 was forward-dated in prior version; now in force. -->
<!-- Audited 2026-09-16: CPS 230 targeted amendments (finalised 30 Apr 2026, effective 1 Jul 2026) noted; no change to model-risk expectations. Per apra.gov.au/operational-risk-management, retrieved 2026-09-16. -->


### 6.1 What CPS 230 says about AI / models

- Models — including AI / ML models — used in operational processes are subject to the operational-risk-management framework.
- Material AI systems supplied by third parties are *material service providers* (see `financial-services-regulatory-frame.md` §3) — included on the material service provider register; covered by formal agreements; monitored.
- Business-continuity arrangements include scenarios where the model degrades or is unavailable.
- Internal controls test model performance, accuracy, bias, drift.

### 6.2 Threat-model implications

- **Model registry.** Every production model has an entry: owner, purpose, training-data summary, validation results, deployment date, retirement plan.
- **Material service provider treatment of LLM and AI vendors.** OpenAI, Anthropic, Google Cloud AI, AWS Bedrock — any vendor providing AI services materially supporting the entity's operations — is a material service provider. Inclusion on the register; contractual obligations; monitoring; incident-reporting.
- **Drift and degradation as operational risk.** Continuous monitoring of model performance is mandatory. A model that has silently degraded is an operational-risk event.
- **Scenario testing.** Severe-but-plausible scenarios include the model returning incorrect outputs; the model being unavailable; the model being compromised. Each is testable.
- **Board reporting.** Model risk is reported up to the board (or its risk committee). The threat-model outputs feed this reporting.

### 6.3 Cross-walk to AI extension techniques

| CPS 230 expectation | AI-extension reference |
|---|---|
| Data quality and provenance | `ai-pipeline-threats.md` §§2-3; `ai-mitigations.md` §6 (provenance artefacts) |
| Model accuracy / robustness | `ai-mitigations.md`; `adversarial-ml-attacks.md` |
| Drift monitoring | `ai-pipeline-threats.md` §9 (monitoring) |
| Model risk in vendor relationships | `vendor-data-sharing-threats.md`; `multi-tenant-and-partner-api-threats.md` |
| Incident response | `processing-and-validation.md`; `cicd-overview.md` if pipelines are involved |

---

## 7. Sectoral overlays — NCCP, AML/CTF, ASIC RG 271

### 7.1 NCCP / RG 209 — responsible lending and AI assistance

A credit licensee's *not unsuitable* determination must be defensible. AI / ML assistance is permitted; *sole-AI decision* without human review is generally not acceptable for retail credit at scale.

**Threat-model implications:**

- The AI's role is documented as *assistance*. A human credit officer reviews, signs off, and bears the regulatory responsibility.
- The factors the model uses are reviewed annually for relevance, lawfulness, and absence of indirect discrimination.
- Edge cases (hardship indicators; unusual but legitimate income patterns) route to human review.
- AFCA complaints involving AI-assisted decisions must be defensible — the audit log shows what the model said, what the human concluded, why the conclusion differs from the model where it does.

### 7.2 AML/CTF — automated monitoring

Automated monitoring is required (`financial-services-regulatory-frame.md` §7). False positives freeze customers' funds; false negatives miss real ML/TF activity. Both have regulatory consequence.

**Threat-model implications:**

- Tuning the model's threshold balances false-positive and false-negative rates. Documented; reviewed annually; aligned to the entity's ML/TF risk assessment.
- An SMR triggered by the model must still be reviewed by a compliance officer (tipping-off offences, materiality assessment).
- Tipping-off considerations (s 123 of the AML/CTF Act) mean automated communications to customers about flagged activity are restricted.

### 7.3 ASIC RG 271 — Internal Dispute Resolution

When a customer complaints about a decision (including an AI-assisted decision), the entity must follow the IDR procedures in RG 271. Time-bounded; written reasons; right of external review (AFCA).

**Threat-model implications:**

- The dispute interface must accept AI-decision-related complaints.
- The audit log must enable the IDR officer to reconstruct what happened.
- The written reason must be in plain language; the model's contribution is described in terms the consumer can engage with.

---

## 8. The consequential-AI threat-modelling pattern

A pattern that combines the AI extension techniques with the AU regulatory frame. Use it when modelling an AI system that makes or assists decisions affecting people.

### 8.1 Inputs to the model

- The training data: provenance (`ai-pipeline-threats.md` §2), bias check, lawfulness (APP 3 for personal information), consent path.
- The features (input variables): each must be lawful, relevant, non-discriminatory, justified.
- The labelling process: human labellers; cross-validated; not introducing bias.

### 8.2 The model itself

- The model registry entry: owner, version, purpose, scope.
- The performance characteristics: accuracy, precision, recall, calibration, false-positive and false-negative rates by sub-group.
- The bias test results: protected-attribute disparate impact tested and documented.
- The explainability tooling: SHAP, LIME, decision-rule extraction, or domain-appropriate equivalent.
- The robustness: tested against adversarial inputs where applicable.

### 8.3 The decisioning flow

- The DFD shows: input → preprocessing → model → post-processing → decision → action.
- Where the decision crosses a *significant-effect* threshold, the ADM disclosure applies.
- Where the consumer is on the receiving end, the contestability path is on the DFD (not implied).
- The human-review point: meaningful (with authority to override; not rubber-stamp).
- The audit log of decision: inputs, model version, output, override (if any), final decision.

### 8.4 Monitoring and feedback

- Drift detection: distribution of inputs; distribution of outputs; accuracy on labelled validation; performance by sub-group.
- Feedback loops: outcomes inform retraining; bias from feedback is monitored (Tay 2016 pattern — `ai-case-studies.md`).
- Revoke path: a model identified as flawed is retired; rollback to previous version; manual processing during the retirement window.

### 8.5 The audit-and-evidence layer

- Records to allow third-party review (guardrail 9 of the Voluntary AI Safety Standard; CPS 230 expectations; EU AI Act Article 12 logging where in scope).
- Model card; datasheet; deployment record; decision audit log.
- Retention period aligned with regulatory obligation (typically 7 years for AML/CTF; varies for other regulators).

---

## 9. Worked example — ML-assisted credit decision

Scenario: a non-bank lender using ML to score consumer-credit applications. The model is *assistance* — a credit officer makes the final decision. Customers include AU residents and a small EU resident population. The lender is an APRA-regulated non-bank lender (post-CPS 230 commencement) and a credit licensee (NCCP).

### 9.1 The applicable layers

- Privacy Act + 2024 ADM amendments — collection lawfulness, APP 11 security, ADM transparency by 10 December 2026.
- Voluntary AI Safety Standard — all 10 guardrails as operating posture.
- NCCP / RG 209 — responsible lending; model as assistance; documented criteria.
- AML/CTF — KYC integration; automated monitoring of behaviour.
- CPS 230 — operational risk; the ML model on the model registry; vendor (cloud / model-as-a-service) as material service provider.
- EU AI Act — high-risk obligations for EU residents (Annex III, from 2 December 2027); conformity assessment for the model; Article 50 transparency already live.

### 9.2 The threat-model artefacts the design produces

- DFD with the model as a process, the training-data store, the inference path, the decision endpoint, the audit log, the contestability path, the human-review queue, the override audit.
- Model registry entry.
- Bias audit document.
- Privacy collection notice (APP 5 + 2024 ADM amendments + lender-specific NCCP notices).
- Material service provider register entry for the cloud / model vendor.
- Threats list with at least entries covering: training-data poisoning; feature drift; protected-attribute proxy; adversarial input gaming the model; vendor model degradation; decision-audit gap; explainability failure on AFCA complaint.

### 9.3 Where the threats translate into bugs

- Bug: bias audit by gender / age / ethnicity must run pre-deployment; current automation flags only gender. Owner: ML platform tech lead.
- Bug: ADM disclosure language not drafted for the privacy policy update; deadline 10 December 2026. Owner: privacy officer.
- Bug: contestability path on the website routes to the IDR officer email; should route through the IDR tracking system per RG 271. Owner: customer-operations lead.
- Bug: model registry entry missing the EU-conformity-assessment evidence; required for EU residents before 2 December 2027. Owner: compliance lead.
- Bug: vendor (model-as-a-service provider) not on the CPS 230 material service provider register; due 1 October 2025. Owner: vendor management.

---

## 10. Cross-references

- For AI-specific techniques (adversarial ML, prompt injection, model extraction, training-data extraction), see `adversarial-ml-attacks.md`, `llm-and-generative-ai-threats.md`, `agentic-ai-threats.md`.
- For the AI pipeline threats across data → model → deployment → monitoring, see `ai-pipeline-threats.md`.
- For AI mitigations (adversarial training, content provenance, structural separation, red-teaming), see `ai-mitigations.md`.
- For AI privacy techniques (DP, federated learning, training-data extraction defences, PLOT4AI), see `ai-privacy-techniques.md`.
- For NIST AI RMF, EU AI Act (including the Digital Omnibus deferrals), ISO 42001, Voluntary AI Safety Standard and the *Guidance for AI Adoption* six essential practices (verbatim) in their broader form, see `ai-governance-and-requirements.md`.
- For worked AI incident analyses, see `ai-case-studies.md`.
- For the AU privacy foundation that underpins this file, see `australian-privacy-landscape.md` §4 (ADM transparency).
- For the financial-services regulatory frame (CPS 230, NCCP, AML/CTF, RG 271), see `financial-services-regulatory-frame.md`.
- For identity-document handling (often a pre-step to AI-assisted KYC), see `identity-document-handling.md`.
- For vendor-and-third-party data sharing (model-as-a-service providers as material service providers), see `vendor-data-sharing-threats.md`.
- For PIA process applied to a new AI feature, see `oaic-pia-process.md`.
- For incidents — Medibank (insurer; APRA-regulated); Latitude (credit; APRA-regulated) — see `au-regulated-industry-case-studies.md`.
- For STRIDE applied to an AI decisioning DFD, see `stride.md`.
- For risk acceptance under regulatory consequence, see `security-risk-negotiation.md` §§3-5.
