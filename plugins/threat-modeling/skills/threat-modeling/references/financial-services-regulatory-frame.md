# Australian Financial-Services Regulatory Frame

> **Legal disclaimer.** This file identifies regulatory framing for threat-modelling purposes. It is not legal advice. Verify current obligations with appropriately qualified counsel.
>
> Sources, retrieved May 2026:
> - **APRA Prudential Standard CPS 234 Information Security** (effective 1 July 2019; `apra.gov.au/information-security`) — remains in force; not superseded by CPS 230.
> - **APRA Prudential Standard CPS 230 Operational Risk Management** — **now in force (effective 1 July 2025)**; `apra.gov.au/operational-risk-management`; *Prudential Handbook* `handbook.apra.gov.au/standard/cps-230`. Existing service-provider agreements must comply by the earlier of next renewal or 1 July 2026. **Targeted amendments finalised 30 April 2026, effective 1 July 2026** (limited exemptions from specific contractual requirements for *non-traditional service providers*; updated material service provider register template).
> - **APRA Prudential Standard CPS 231 Outsourcing** — **superseded by CPS 230 from 1 July 2025** for ADIs / insurers / RSE licensees. Historical reference only (`handbook.apra.gov.au/standard/cps-231-superseded`).
> - **APRA Prudential Practice Guide CPG 234 Information Security** (June 2019).
> - **APRA Prudential Standard CPS 220 Risk Management**.
> - **ASIC Regulatory Guide 209** *Credit licensing: Responsible lending conduct* (`asic.gov.au`).
> - **National Consumer Credit Protection Act 2009 (Cth)** (`legislation.gov.au`).
> - **Anti-Money Laundering and Counter-Terrorism Financing Act 2006 (Cth)** and **AUSTRAC guidance** (`austrac.gov.au`); **Anti-Money Laundering and Counter-Terrorism Financing Amendment Act 2024** — Act No. 110 of 2024 (`legislation.gov.au/C2024A00110`) — reformed obligations for existing reporting entities from 31 March 2026; tranche 2 sectors from 1 July 2026.
> - **ASIC ePayments Code** (`asic.gov.au`).
> - **Banking Code of Practice** (Australian Banking Association).
<!-- Audited 2026-05-20: CPS 230 now in force (was forward-dated in prior version); CPS 231 explicitly superseded by CPS 230 from 1 July 2025 for ADIs/insurers/RSE licensees per apra.gov.au. -->
<!-- Audited 2026-09-16: added CPS 230 targeted amendments (finalised 30 Apr 2026, effective 1 Jul 2026) per apra.gov.au/operational-risk-management; added AML/CTF Amendment Act 2024 (No. 110 of 2024) commencement dates per legislation.gov.au/C2024A00110; CPS 234 unchanged. Retrieved 2026-09-16. -->


For Australian-operating organisations in financial services (ADIs, general and life insurers, RSE licensees, credit licensees, AFS licensees, AML/CTF reporting entities), the privacy frame in `australian-privacy-landscape.md` is the floor. Above it sit the prudential standards (APRA), market-conduct rules (ASIC), and financial-crime obligations (AUSTRAC). Each layer produces specific threat-modelling requirements.

## Table of contents

1. APRA and the prudential frame — who is regulated and how
2. CPS 234 Information Security — verbatim key requirements with threat-model implications
3. CPS 230 Operational Risk Management — what changes from 1 July 2025
4. CPS 231 Outsourcing — transitional state
5. CPS 220 Risk Management — outline
6. ASIC RG 209 / NCCP responsible lending — implications for ML / consequential-AI decisions
7. AUSTRAC AML/CTF obligations and the KYC threat-model implications
8. ASIC ePayments Code — consumer-facing payment threats
9. Cross-references

---

## 1. APRA and the prudential frame — who is regulated and how

The Australian Prudential Regulation Authority (APRA) regulates:

- **Authorised Deposit-taking Institutions (ADIs)** — banks, building societies, credit unions, foreign-bank branches.
- **Insurance** — general insurers, life insurers, private health insurers.
- **Superannuation** — RSE (Registrable Superannuation Entity) licensees.

APRA's tools are **prudential standards** (binding rules issued under the regulating Acts) and **prudential practice guides** (non-binding good-practice guidance). Each standard has an identifier and a short title.

| Standard | Subject | Status (September 2026) |
|---|---|---|
| **CPS 234** | Information Security | In force since 1 July 2019 — remains the dedicated information-security standard; not superseded |
| **CPS 230** | Operational Risk Management | **In force from 1 July 2025**; supersedes CPS 231 + CPS 232 for ADIs / insurers / RSEs. Transition window for existing service-provider agreements closed 1 July 2026. **Targeted amendments effective 1 July 2026** (non-traditional service provider contractual exemptions) |
| **CPS 231** | Outsourcing | **Superseded by CPS 230** for ADIs / insurers / RSEs from 1 July 2025 |
| **CPS 232** | Business Continuity Management | Superseded by CPS 230 from 1 July 2025 |
| **CPS 220** | Risk Management | In force |
| **CPS 511** | Remuneration | In force (relevant where remuneration links to risk outcomes) |
| **CPS 510** | Governance | In force |
| **CPS 520** | Fit and Proper | In force |

<!-- Audited 2026-05-20: CPS 230 in-force status confirmed (effective 1 July 2025); CPS 231 supersession noted explicitly. -->


This file focuses on CPS 234, CPS 230, CPS 231 (transitional), and CPS 220 because those are the most directly threat-model-shaping. For the full set see `apra.gov.au`.

The board of an APRA-regulated entity is ultimately responsible for the entity's information security and operational risk management. The threat-modelling implication: **threat-modelling outputs that touch a CPS standard belong in the evidence base reviewed by the board and its risk committees.** Cite the standard's clause in the bug or in the risk-acceptance form (`security-risk-negotiation.md` §4) when the issue intersects.

---

## 2. CPS 234 Information Security — verbatim key requirements with threat-model implications

CPS 234 is APRA's information-security prudential standard. Effective 1 July 2019. The objective: *to minimise the likelihood and impact of information security incidents on the confidentiality, integrity or availability of information assets, including information assets managed by related parties or third parties.*

The **key requirements** are that an APRA-regulated entity must (paraphrased from APRA's published summary, retrieved May 2026):

| # | Requirement (summary) | Threat-model implication |
|---|---|---|
| 1 | Clearly define information-security-related roles and responsibilities of the Board, senior management, governing bodies and individuals. | Owners on every threat-model finding. Board-level visibility into significant residual risk. Named accountabilities, not nominal ones. |
| 2 | Maintain an information-security capability commensurate with the size and extent of threats to its information assets, and which enables continued sound operation of the entity. | The threat model defines the size and extent of threats. *Commensurate* is a function of size, sector, and prior incident exposure. A small credit union has different commensurate controls from a Big Four bank. The threat model justifies the *level* of investment in controls. |
| 3 | Implement controls to protect its information assets commensurate with the criticality and sensitivity of those information assets, and undertake systematic testing and assurance regarding the effectiveness of those controls. | Asset classification (data, system, application, infrastructure) drives control selection. Systematic testing (pen testing, red teaming, control self-assessment) is mandatory. Testing must produce evidence the board can review. |
| 4 | Notify APRA of material information security incidents. | The threshold for *material* and the mechanism for notification (currently within 72 hours of becoming aware) is the operational-readiness forcing function. The notification path is itself a control to be modelled — communications during incident must be reliable, audited, and not dependent on the systems that may be unavailable. |

The CPS 234 *information security capability* requirement is the broadest of the four. CPG 234 (Prudential Practice Guide) elaborates on what APRA expects to see:

- Documented policy framework — information security policy approved by the board; supported by detailed policy and procedure documents.
- Asset identification and classification — every information asset is on the inventory; classifications drive handling.
- Control implementation aligned to classification — access control, encryption, network segmentation, secure development, logging and monitoring, incident response, third-party assurance.
- Testing programme — penetration testing, vulnerability scanning, code review, security architecture review, internal-audit review.
- Third-party assurance — every related party or third party handling the entity's information assets must be assured against equivalent controls.
- Incident response — capable of detecting, containing, eradicating, recovering, and learning from incidents within the notification timeline.

**Threat-modelling implications across the four requirements:**

- Every threat-model finding has a named owner (req 1).
- Every information asset on the DFD has a classification (req 2 / req 3).
- Every control on the DFD is testable, and the test results are archived for audit (req 3).
- The incident-detection capability is itself threat-modelled — what if the SIEM is down; what if the runbook is in an unreachable wiki; what if the on-call rotation is misconfigured (req 4).

---

## 3. CPS 230 Operational Risk Management — in force from 1 July 2025

CPS 230 consolidates and replaces CPS 231 (Outsourcing) and CPS 232 (Business Continuity Management) for ADIs, insurers, and RSE licensees. The standard has been in force since **1 July 2025**. Transitional arrangements: for existing service-provider arrangements, the requirements applied from the earlier of the next contract renewal or **1 July 2026** — that window has now closed; every material service-provider agreement is expected to be compliant.

<!-- Audited 2026-05-20: CPS 230 was forward-dated in prior version; now in force. Section title updated accordingly. -->

**Targeted amendments (effective 1 July 2026).** APRA finalised targeted amendments to CPS 230 on 30 April 2026, effective 1 July 2026. The amendments provide limited exemptions from specific contractual requirements (§3.1, *management of service providers*) for arrangements with **non-traditional service providers** — central banks, clearing and settlement facilities, and similar bodies with which a regulated entity cannot practicably negotiate CPS 230-conformant terms — and update the material service provider register template to record exempt providers. The threat-modelling implication: an exempt provider is still a material service provider on the register and still needs a trust boundary, a monitoring path, and a scenario test; only the *contractual* lever is unavailable, so compensating controls (monitoring, exit planning, concentration analysis) carry more of the load. Do not read the exemption as removing the provider from the threat model.

<!-- Audited 2026-09-16: added CPS 230 targeted amendments paragraph — finalised 30 April 2026, effective 1 July 2026, per apra.gov.au/operational-risk-management and source-verification.md, retrieved 2026-09-16. -->


### 3.1 Three key obligations

CPS 230 imposes three substantive obligations on regulated entities:

| Obligation | Substance | Threat-model implication |
|---|---|---|
| **Operational risk management** | A comprehensive framework to identify, assess, manage, monitor, and report operational risks across the business; controls must be effective; control failures and incidents must be remediated. | Operational risk extends beyond cyber; includes process, people, technology, vendor, and event risk. The threat model contributes to operational risk visibility for the cyber subset. |
| **Business continuity** | Critical operations identified; tolerance levels (maximum tolerable disruption) defined and approved by the board; tested business-continuity plan; periodic testing. | Critical operations are an asset-classification step. The threat-model output identifies threats whose materialisation would breach tolerance levels — those are highest-priority. |
| **Management of service providers** | All material service providers identified; comprehensive service-provider management policy; formal agreements; robust monitoring; incident reporting from providers; scenario testing inclusion. | The vendor threat-modelling work in `vendor-data-sharing-threats.md` is now a prudential obligation, not just a privacy or supply-chain concern. Each material service provider needs an annotated trust boundary, contractual obligations, and a tested incident-response path. |

### 3.2 Material service provider definition

A *material service provider* is one whose disruption would materially impact the entity's business operations, or that processes / stores material information assets. The board (or board delegate) determines materiality; APRA expects the criteria to be documented and consistently applied.

### 3.3 Material service provider register

ADIs, RSE licensees, and insurers must submit a **material service provider register** to APRA by **1 October 2025** (initial submission), and maintain it thereafter.

### 3.4 Subcontractor disclosure

CPS 230 expects service providers to disclose key subcontractor relationships. The fourth-party risk (your vendor's vendor) is now in scope. `vendor-data-sharing-threats.md` §3 covers the threat-modelling treatment.

### 3.5 Scenario testing

Regulated entities must conduct scenario testing of business continuity arrangements. Test scenarios should include severe but plausible disruptions (cyber incident, vendor failure, infrastructure failure). Vendors are expected to participate in relevant tests.

### 3.6 Practical impact on threat modelling

CPS 230 makes vendor and operational threat modelling a board-evidence concern. For each material service provider:

- A current threat model exists.
- The relationship is on the material service provider register.
- The contract includes operational-risk and incident-reporting clauses.
- Scenario tests have been conducted and the results documented.
- Subcontractor relationships are known.

The `multi-squad-coordination.md` §§3, 7 seam-review pattern adapts cleanly to vendor seams; CPS 230 makes the practice mandatory for material service providers.

**Methodology choice for CPS-evidence threat models.** The risk-centric output that CPS 230 and CPS 234 evidence trails favour aligns naturally with the PASTA methodology (UcedaVelez & Morana 2015) — PASTA Stage 1 makes the business-objective frame explicit and Stage 7 produces risk-and-impact analysis traceable back through attack modelling to the stated objectives. For engagements where the threat model must feed a board-reviewed risk programme, consider PASTA over STRIDE for the *risk-articulation* layer (STRIDE remains valid for the threat-elicitation layer). See `methodology-comparison.md` §1 for PASTA's seven stages verbatim and the choose / do-not-choose criteria.

---

## 4. CPS 231 Outsourcing — superseded; transitional reference only

For ADIs, insurers, and RSE licensees, **CPS 231 has been superseded by CPS 230 since 1 July 2025**, with transitional arrangements that ran until 1 July 2026 for existing contracts (now closed). The standard is published in the *Prudential Handbook* under `handbook.apra.gov.au/standard/cps-231-superseded`. For other APRA-regulated entities (some, depending on entity type), CPS 231 may still apply.

<!-- Audited 2026-09-16: CPS 231 transition window (1 July 2026) has now passed; tense updated. -->

<!-- Audited 2026-05-20: CPS 231 supersession confirmed; section retitled to make supersession explicit. Substantive content retained as historical / transitional reference. -->

CPS 231's core requirements (high-level, historical):

- Board approval for material outsourcing.
- A documented outsourcing policy.
- Due diligence on prospective service providers.
- A legally binding contract addressing required matters (audit rights, data return, business continuity, sub-contracting, dispute resolution).
- Ongoing monitoring of performance.
- Plans for ending the arrangement.

**Threat-modelling implication:** the audit-rights clause is the inspection-path the entity uses to verify the threat model on the vendor side. The data-return / data-destruction clauses are the exit-condition for personal information held by the vendor.

---

## 5. CPS 220 Risk Management — outline

CPS 220 establishes the overall risk-management framework expected of APRA-regulated entities. Key features:

- Board accountability for the risk-management framework.
- Risk-management strategy aligned to strategic objectives.
- Risk appetite statement.
- Risk-management function with sufficient authority, independence, and resources.

**Threat-modelling implication:** the *risk appetite statement* sets the bar against which residual risk is measured. The threat model contributes to the residual-risk picture. Findings that breach risk appetite are escalated to the board (via the risk committee). Findings within appetite are accepted and documented per the risk-management framework. The risk-acceptance form (`security-risk-negotiation.md` §4) feeds the framework.

---

## 6. ASIC RG 209 / NCCP responsible lending — implications for ML / consequential-AI decisions

The *National Consumer Credit Protection Act 2009 (Cth)* imposes responsible-lending obligations on credit providers. ASIC publishes **Regulatory Guide 209 — Credit licensing: Responsible lending conduct** as the operational guidance.

Core obligations: a credit licensee must make reasonable inquiries about the consumer's requirements and objectives; make reasonable inquiries about the consumer's financial situation; take reasonable steps to verify the consumer's financial situation; assess whether the credit contract is *not unsuitable*.

### 6.1 Where this intersects threat modelling

The decision *not unsuitable* is increasingly assisted by ML / AI models — affordability calculators, fraud-detection scoring, credit-decision orchestration. For these systems:

- The decision must be explainable enough to defend in a complaint or AFCA proceeding.
- The factors used must be relevant and lawful (no discrimination on protected attributes; no proxy for protected attributes).
- The training data must reflect the population, not historical lender bias.
- Override paths must exist for atypical applicants.

This is the *consequential AI* problem under Australian financial-services regulation. Treatment continues in `regulated-ai-decisioning.md`.

### 6.2 Hardship and vulnerability obligations

The NCCP, ASIC RG 96, and the Banking Code of Practice add hardship-handling obligations. A system that automatically takes action against a customer in financial difficulty (account closure, debt-collector referral, credit-default listing) without an appropriate hardship pathway is non-compliant.

**Threat-model implication:** include the hardship flow on the DFD. Test that the automated path does not bypass it. The threat is not only the malicious actor — it is the system inadvertently denying a regulated process.

---

## 7. AUSTRAC AML/CTF obligations and the KYC threat-model implications

The *Anti-Money Laundering and Counter-Terrorism Financing Act 2006 (Cth)* (the AML/CTF Act), administered by AUSTRAC, applies to *reporting entities* — entities providing designated services listed in the Act. This includes banks, money remitters, gambling operators, designated digital currency exchanges, and (from 1 July 2026, under the Tranche 2 reforms — §7.3) lawyers, accountants, and real estate agents.

### 7.1 Core obligations

- **Customer due diligence (CDD).** Identify and verify customers before providing designated services. Initial CDD plus ongoing CDD. KYC information is collected and verified; ML/TF risk is assessed.
- **AML/CTF programme.** A documented programme with Part A (general risk management) and Part B (CDD).
- **Reporting.** Suspicious matter reports (SMRs); threshold transaction reports (TTRs); international funds transfer instruction (IFTI) reports.
- **Record-keeping.** Records of identification, transactions, designated services for prescribed periods.
- **Ongoing customer due diligence.** Monitor customer behaviour; revisit KYC where ML/TF risk indicators change.

### 7.2 Threat-model implications

- **KYC data is sensitive.** Identity documents, source-of-funds documentation, customer profiles — all carry APP 11 plus AML/CTF-record-keeping obligations. Treat as high-classification (`identity-document-handling.md`).
- **SMR confidentiality.** *Tipping-off* offences (s 123 of the AML/CTF Act) make disclosure of an SMR — even to the subject — a criminal offence. Threat-model the access controls around SMR data; misconfiguration can criminalise an internal user.
- **Automated monitoring.** Most CDD-ongoing-monitoring uses rules / ML. Same consequential-AI concerns as RG 209 (`regulated-ai-decisioning.md`). False positives may freeze accounts inappropriately; false negatives miss real ML/TF activity. Both have regulatory consequences.
- **Record retention.** Mandatory retention periods conflict with APP 11's *destroy when no longer needed* principle. The AML/CTF retention obligation is the controlling rule — keep for the prescribed period, then destroy.
- **Reporting-entity integrations.** Webhook / API integrations with AUSTRAC's online portal must be authenticated, audited, and resilient (`webhook-security.md`).

### 7.3 Tranche 2 reforms

The Tranche 2 AML/CTF reform expanded coverage to *designated non-financial businesses and professions* (lawyers, accountants, real estate agents, trust and company service providers, dealers in precious metals and stones). The reform commenced phased implementation under amending legislation in 2024-2025; new sectors face implementation timelines.

[Gap — full Tranche 2 sectoral commencement dates evolve; check `austrac.gov.au` for current state.]

**Commencement (as at September 2026).** The *Anti-Money Laundering and Counter-Terrorism Financing Amendment Act 2024* (Act No. 110 of 2024, Royal Assent 10 December 2024) set two operative dates: the reformed obligations (simplified AML/CTF programme structure, revised CDD, updated tipping-off offence) applied to **existing reporting entities from 31 March 2026**; the newly regulated **tranche 2 sectors became reporting entities from 1 July 2026**, with an enrolment window for those sectors running from 31 March 2026. Both dates have now passed — a system serving a law firm, accounting practice, real estate agency, or TCSP is serving a reporting entity, and the KYC / monitoring / reporting / record-keeping obligations in §7.1 apply in full. The *AML/CTF Rules 2025* replaced the 2007 Rules to implement the amended Act; consult `austrac.gov.au` for the current Rules text and sector-specific guidance.

<!-- Audited 2026-09-16: added AML/CTF Amendment Act 2024 (No. 110 of 2024, legislation.gov.au/C2024A00110) commencement dates — 31 Mar 2026 existing reporting entities, 1 Jul 2026 tranche 2 sectors. austrac.gov.au reform pages timed out on retrieval 2026-09-16; dates taken from the Act's commencement table and the coordinator's source briefing. -->

For systems supplying these new reporting entities, the AML/CTF obligations cascade into the design — KYC, monitoring, reporting, record-keeping all become product-level requirements.

---

## 8. ASIC ePayments Code — consumer-facing payment threats

The ASIC ePayments Code is voluntary but adopted by most banks, building societies, and credit unions. It governs electronic payment facilities, including liability allocation between subscriber and customer.

### 8.1 Key concepts for threat modelling

- **Pass-code security obligations** on customers (don't disclose, don't write it down where readable).
- **Liability allocation** when transactions are unauthorised: customer is generally not liable except where they have contributed to the loss (compromise of pass-code via disclosure / negligence).
- **Authority obligations** on subscribers: investigate complaints promptly; restore loss within a defined timeframe where the subscriber is liable.

### 8.2 Threat-model implications

- **Unauthorised-transaction detection.** Subscriber-side systems must detect anomalous activity; without detection, liability allocation gets resolved by other means (regulator, court, AFCA).
- **Fraud claim investigation.** The customer-facing channel for raising a claim must be reliable, accessible, and free of friction barriers. Threat-model the friction barriers — they are sometimes designed to deter claims; that backfires under the Code.
- **Logging.** The audit trail of authentication, transaction, and contact events must support investigation. Without it, the subscriber cannot demonstrate the customer's contributory factor and bears the liability.
- **Push-payment scams.** Authorised-but-defrauded payments (the customer was scammed into authorising). The Code's current treatment is evolving; recent industry attention (and proposed amendments) push reimbursement obligations onto subscribers in defined scenarios. Threat-model the scam flow (`domain-human-factors.md` Stajano-Wilson scam principles).

---

## 9. Cross-references

- For the foundational privacy regime, see `australian-privacy-landscape.md` (the floor every financial-services system sits on).
- For identity document handling (driver's licences, passports, DVS) intersecting AML/CTF KYC, see `identity-document-handling.md`.
- For ML / AI for consequential decisions (responsible lending, AML/CTF monitoring, eligibility), see `regulated-ai-decisioning.md`.
- For vendor and third-party data sharing under CPS 230 §3 and CPS 231, see `vendor-data-sharing-threats.md`.
- For PIA process used when adding new financial-services flows, see `oaic-pia-process.md`.
- For incidents — Optus 2022 (telco, but PII at scale), Medibank 2022 (insurer), Latitude 2023 (consumer credit), MediSecure 2024 (health) — see `au-regulated-industry-case-studies.md`.
- For requirements patterns layering compliance over threat modelling, see `requirements-cookbook.md` §6.
- For risk acceptance under regulatory consequence, see `security-risk-negotiation.md` §§3-5.
- For board-level reporting on threat-modelling outputs, see `organisational-adoption.md` §3.
- For STRIDE applied to financial-system DFDs, see `stride.md`.
- For account-lifecycle and authentication design intersecting AML/CTF CDD, see `domain-accounts-identity.md`.
- For the cloud-IAM layer underneath any APRA-regulated cloud deployment, see `cloud-iam-and-identity.md`.
- For the OAuth / API layer underneath any consumer-facing fintech surface, see `oauth2-and-oidc-threats.md`, `owasp-api-top10.md`.
- For CDR designation triggering the data-recipient regime, see `australian-privacy-landscape.md` §5.
