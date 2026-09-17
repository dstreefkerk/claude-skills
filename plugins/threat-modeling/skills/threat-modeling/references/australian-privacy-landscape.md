# Australian Privacy Landscape — Privacy Act, APPs, NDB, 2024 Reforms

> **Legal disclaimer.** This file identifies regulatory framing for threat-modelling purposes. It is not legal advice. Verify current obligations with appropriately qualified counsel.
>
> Sources, retrieved May 2026:
> - **Privacy Act 1988 (Cth)** as currently in force (`legislation.gov.au`).
> - **Privacy and Other Legislation Amendment Act 2024** — Act No. 128 of 2024, Royal Assent 10 December 2024 (`legislation.gov.au/C2024A00128/asmade`); Norton Rose Fulbright, Ashurst, Allens, Minter Ellison published analyses, late 2024 / early 2025.
> - **OAIC Australian Privacy Principles quick reference** (`oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-quick-reference`).
> - **OAIC Australian Privacy Principles guidelines** (`oaic.gov.au/privacy/australian-privacy-principles/australian-privacy-principles-guidelines`) — Chapter 1 updated 3 October 2025; Chapter 3 updated 13 May 2026.
> - **OAIC Notifiable Data Breaches scheme — about and Part 4 guidance** (`oaic.gov.au/privacy/notifiable-data-breaches`).
> - **OAIC Privacy Impact Assessments hub** (`oaic.gov.au/privacy/privacy-guidance-for-organisations-and-government-agencies/privacy-impact-assessments`).
> - **Consumer Data Right** (`cdr.gov.au`); Treasury CDR Rules (amended September 2025); ACCC CDR.
> - **Identity Verification Services Act 2023** — Act No. 115 of 2023, Royal Assent 14 December 2023 (`legislation.gov.au/C2023A00115/asmade`).
> - **Privacy Amendment (Personal Data Protection) Bill 2026 — exposure draft** and consultation paper, Attorney-General's Department, released 31 August 2026; consultation closed 17 September 2026 (`ag.gov.au`). Retrieved September 2026. Exposure draft only — not law.
<!-- Audited 2026-05-20: source-list refreshed with Act numbers and OAIC APP Guidelines update dates (Chapter 3 updated 13 May 2026, one week before retrieval) per source-verification.md. -->
<!-- Audited 2026-09-16: added the Tranche 2 exposure draft to the source list; OAIC APP Guidelines (ch. 3, 13 May 2026), NDB scheme, PIA hub, IVS Act and CDR rows re-checked and unchanged per source-verification.md. -->


This file is the regulatory-frame foundation for Australian-operating systems. The 13 APPs are the canonical baseline against which `privacy-techniques.md` (Solove / LINDDUN / Contextual Integrity) maps. The Notifiable Data Breaches scheme is the incident-response forcing function. The 2024 amendments are the new posture every team operating in Australia must understand.

## Table of contents

1. The Privacy Act 1988 — scope and core concepts
2. The 13 Australian Privacy Principles — verbatim short names with threat-modelling implications
3. The Notifiable Data Breaches scheme
4. The *Privacy and Other Legislation Amendment Act 2024* — tiered penalties, statutory tort, ADM transparency
5. Consumer Data Right (CDR) — sector designations and accreditation
6. Identity Verification Services Act 2023
7. APP × threat-modelling table (planning aid)
8. AU privacy heuristics
9. Cross-references

---

## 1. The Privacy Act 1988 — scope and core concepts

The Privacy Act 1988 (Cth) is the federal privacy statute. It applies (broadly) to:

- Australian Government agencies.
- Private-sector organisations with annual turnover of more than AUD 3 million.
- Health service providers regardless of turnover.
- Credit reporting bodies, credit providers, and a defined set of other entities by regulation.
- Small businesses that trade in personal information, that contract with the Commonwealth, or that opt in.

The statute's operative obligations are mostly expressed through the **Australian Privacy Principles (APPs)** in Schedule 1 to the Act. The APPs are 13 numbered principles, each setting out what a regulated entity must or must not do in handling *personal information*.

**Personal information** (s 6) is information or an opinion about an identified individual, or an individual who is reasonably identifiable. **Sensitive information** is a sub-class with stricter handling rules (health information, racial or ethnic origin, political opinions, religious or philosophical beliefs, sexual orientation, criminal record, biometric data, genetic data).

The regulator is the **Office of the Australian Information Commissioner (OAIC)**, which has the Information Commissioner (a statutory office) plus the Privacy Commissioner and the Freedom of Information Commissioner functions. The OAIC publishes guidelines, conducts assessments, accepts complaints, undertakes own-motion investigations, and (post-2024 amendments) issues infringement notices and tiered civil penalties.

The Privacy Act exists alongside other privacy or quasi-privacy regimes:

- State privacy statutes — for example, the NSW *Privacy and Personal Information Protection Act 1998*; the Victorian *Privacy and Data Protection Act 2014*; Queensland's *Information Privacy Act 2009*. These apply to state public-sector bodies; private-sector privacy in Australia is federally regulated.
- *My Health Records Act 2012* — health-record-specific obligations on top of the APPs.
- *Spam Act 2003* — electronic marketing rules.
- *Telecommunications Act 1997* — Part 13 obligations on carriers and carriage service providers.
- Sector-specific obligations layered over the Act (financial services — see `financial-services-regulatory-frame.md`).

---

## 2. The 13 Australian Privacy Principles — verbatim short names with threat-modelling implications

The 13 APPs are reproduced from the OAIC quick reference, retrieved May 2026. The official short name appears in quotes; the threat-modelling implication that follows is design-time framing, not legal interpretation.

### APP 1 — *"Open and transparent management of personal information"*

Maintain a clearly expressed and up-to-date APP privacy policy. Make information about personal-information handling readily available.

**Threat-model implication:** the privacy policy is a *system artefact*. A system that handles data outside what the policy describes is in breach. Threat-model the policy as a contract — every data flow on the DFD must be reconcilable with the published policy. The deferred-threats register (`time-pressured-threat-modelling.md` §7) and the architectural risk register (`kickoff-and-first-week-deliverables.md` §4) name policy-conformance items.

### APP 2 — *"Anonymity and pseudonymity"*

Individuals must have the option of not identifying themselves, or of using a pseudonym, unless impracticable or specifically required by law.

**Threat-model implication:** identification is a design choice, not a default. Map every interaction where identification is assumed and ask whether anonymity / pseudonymity is feasible. Account creation flows that demand identifiers without justification fail APP 2 (`domain-accounts-identity.md` §4; Shostack on real-names requirements — *"Falsehoods Programmers Believe About Names"*).

### APP 3 — *"Collection of solicited personal information"*

Only collect personal information that is reasonably necessary for, or directly related to, one or more of the entity's functions or activities. Sensitive information requires (generally) consent.

**Threat-model implication:** every collected field is a liability. Apply the *minimisation* discipline from `privacy-techniques.md` §7.1 directly. The "we'll need it eventually" pattern is a recurring failure. For sensitive information, the consent path is a designed flow — not implied. The Optus 2022 and Latitude 2023 lessons (`au-regulated-industry-case-studies.md`) compound here: over-collected data is over-stored data is over-breached data.

### APP 4 — *"Dealing with unsolicited personal information"*

When the entity receives personal information it did not solicit, determine whether it could have collected it under APP 3. If not, destroy or de-identify it.

**Threat-model implication:** customer-support inboxes, contact forms, social-channel mentions, partner-uploaded files often deliver unsolicited PII. The system must have a path for *destroy or de-identify*. Audit the data ingress points; do not assume support tickets are inert.

### APP 5 — *"Notification of the collection of personal information"*

Notify individuals at or near collection: identity of the entity, fact of collection, purposes, consequences of not collecting, recipients of disclosure, cross-border disclosure possibilities.

**Threat-model implication:** the notification is a UI-and-data-flow concern. Privacy-collection notices appear at every collection point. Threat-model the notice content as part of the surface — a misleading or missing notice is the recurring user-acceptance failure (see `security-risk-negotiation.md` §5.3 on user acceptance and NEAT).

### APP 6 — *"Use or disclosure of personal information"*

Use or disclose personal information only for the primary purpose for which it was collected, unless a permitted exception applies (consent; secondary purpose the individual would reasonably expect; law enforcement; etc.).

**Threat-model implication:** every data flow on the DFD that ends at a non-primary-purpose system is a candidate APP 6 issue. Internal analytics, fraud detection, partner sharing, marketing reuse — each is a secondary purpose. Test every flow against *what did the individual reasonably expect when they handed over this data?* Contextual Integrity (`privacy-techniques.md` §5) is the practical lens.

### APP 7 — *"Direct marketing"*

Direct marketing using personal information is permitted only in specific circumstances; individuals must be able to opt out simply.

**Threat-model implication:** the opt-out mechanism is a critical-path control. Threat-model the opt-out flow (can it be circumvented? does it persist across channels? does revocation propagate to third-party processors?). Coupled with the *Spam Act 2003* for electronic marketing channels.

### APP 8 — *"Cross-border disclosure of personal information"*

Before disclosing personal information overseas, take reasonable steps to ensure the overseas recipient does not breach the APPs. The discloser remains accountable for the recipient's handling.

**Threat-model implication:** *every overseas processor is your APP 8 risk*. CDN providers, SaaS vendors, hosted analytics, LLM providers (OpenAI, Anthropic, Google) all trigger APP 8 if customer data leaves Australia. Detailed treatment in `vendor-data-sharing-threats.md`. The Singapore-hosted-vendor pattern is the modal APP 8 scenario.

### APP 9 — *"Adoption, use or disclosure of government related identifiers"*

Generally must not adopt a government identifier (Tax File Number, Medicare number, driver's licence number, passport number) as the entity's own identifier. Restrictions on use and disclosure.

**Threat-model implication:** never use a TFN, Medicare number, driver's licence number, or passport number as a primary key, account identifier, login identifier, or analytics ID. The historical anti-pattern of using government identifiers as system identifiers (US SSN; Australian TFN) fails APP 9 and produces data-toxicity (`identity-document-handling.md`). Identify and rename any government identifier used as a system identifier; treat it as data, not identity.

### APP 10 — *"Quality of personal information"*

Take reasonable steps to ensure personal information collected, used, and disclosed is accurate, up-to-date, complete, and (for use / disclosure) relevant.

**Threat-model implication:** stale data is a privacy risk, not just a data-quality nuisance. The APP 13 *Correction* obligation depends on quality discipline. Audit logs of corrections; data-refresh cadence; vendor reciprocation when a partner corrects shared data. ML training pipelines (`ai-pipeline-threats.md`) have specific quality concerns at the data-collection stage.

### APP 11 — *"Security of personal information"*

Take reasonable steps to protect personal information from misuse, interference, loss, unauthorised access, modification, or disclosure. Destroy or de-identify personal information no longer needed for any purpose authorised under the APPs.

**Threat-model implication:** *this is the APP that maps most directly to security threat modelling.* Almost every STRIDE finding has an APP 11 implication. The OAIC's civil penalty cases (Optus, Medibank, Latitude — see `au-regulated-industry-case-studies.md`) are all framed as APP 11 contraventions; the first civil penalty actually ordered under the Act — *Australian Information Commissioner v Australian Clinical Labs Limited* [2025] FCA 1224 (8 October 2025; AUD 5.8 million, of which 4.2 million for APP 11.1 and 1.6 million for NDB assessment and notification failures) — is now the benchmark (`au-regulated-industry-case-studies.md` §7.1). <!-- Audited 2026-09-16: Australian Clinical Labs first-ever Privacy Act civil penalty added per oaic.gov.au/news/media-centre/australian-clinical-labs-ordered-to-pay-penalties-in-relation-to-medlab-pathology-data-breach-in-first-for-privacy-act, retrieved 2026-09-16. --> The *reasonable steps* standard is read against the entity's size, resources, and the sensitivity / volume of the data. The retention obligation (destroy when no longer needed) is the source of the *verify-and-discard* design pattern (`identity-document-handling.md`).

### APP 12 — *"Access to personal information"*

Give the individual access to their personal information on request, subject to limited exceptions.

**Threat-model implication:** the access endpoint is a system surface. Threat-model it: authentication strength (the requester must be the data subject); access scope (only their own data — BOLA / BFLA per `rest-api-design-threats.md` §§1, 3); rate limit (defence against enumeration); audit trail (every access request logged).

### APP 13 — *"Correction of personal information"*

Correct personal information on request where the entity is satisfied it is inaccurate, out-of-date, incomplete, irrelevant, or misleading. Propagate corrections to recipients where required.

**Threat-model implication:** correction is a multi-step distributed process. Identify every downstream system or partner that received the data; corrections must propagate. Audit log of correction events. The "we corrected it in the CRM but not the analytics warehouse" failure is recurring.

---

## 3. The Notifiable Data Breaches scheme

Established by the *Privacy Amendment (Notifiable Data Breaches) Act 2017*. In force since 22 February 2018. Applies to APP entities.

### 3.1 What triggers the scheme

An **"eligible data breach"** occurs when:

1. There is unauthorised access to, unauthorised disclosure of, or loss of personal information.
2. The access, disclosure, or loss is likely to result in **serious harm** to one or more individuals.
3. The entity has not been able to prevent the likely risk of serious harm with remedial action.

*Serious harm* is contextual: nature of information, sensitivity, identity of those affected, mitigating measures, type of personal information involved. The OAIC guidance flags health, financial, identity, and credential data as carrying high serious-harm risk by default.

### 3.2 Assessment timeline

If an entity *suspects* an eligible data breach (but is not yet certain), it must take all reasonable steps to complete an assessment within **30 calendar days** of becoming aware. The Commissioner expects 30 days to be treated as a maximum, with most assessments completed faster.

If the entity has *reasonable grounds to believe* an eligible data breach has occurred, the assessment is short-circuited — proceed straight to notification.

### 3.3 Notification obligations

The entity must:

- Notify the **OAIC** as soon as practicable after forming the reasonable belief.
- Notify **each affected individual** (or, if not practicable, publish a notice).
- The notice must include: identity of the entity, description of the breach, kinds of personal information involved, recommended steps individuals should take.

### 3.4 Threat-modelling implications

- **Incident-response design.** The 30-day assessment window forces detection-and-response capability into the design. Logging on every data flow (APP 11 plus NDB); anomaly detection capable of distinguishing a credential misuse from normal traffic; a designated decision-maker for the *reasonable grounds to believe* step.
- **What gets logged.** Logs must enable the entity to determine (i) what data was accessed, (ii) by whom, (iii) when, (iv) under what authority. Without (i)-(iv), the assessment cannot conclude within 30 days, and the entity is in further difficulty.
- **Joint-controller and processor scenarios.** Where one entity holds the data and another processes it, NDB obligations attach to whoever has the relationship with the data. Contracts must allocate notification responsibility (`vendor-data-sharing-threats.md`).
- **Statistical context.** The 2020 OAIC report found 74% of notifying entities completed the assessment within 30 days. The remaining 26% needed an explanation for the delay. The trend has improved but the 30-day clock is real.

---

## 4. The *Privacy and Other Legislation Amendment Act 2024* — tiered penalties, statutory tort, ADM transparency

Passed by both Houses of the Australian Parliament; **Royal Assent on 10 December 2024** (Act No. 128 of 2024). Tranche 1 — most operative provisions — commenced on **11 December 2024**. The Act delivers the first tranche of the Privacy Act review reforms. A *second tranche* (consent, fair-and-reasonable handling test, employee record exemption review) was foreshadowed but not enacted as part of this Act.

<!-- Audited 2026-05-20: confirmed Royal Assent date 10 December 2024 and Tranche 1 commencement 11 December 2024 per legislation.gov.au/C2024A00128/asmade. -->

[Audit note 2026-05-20: second-tranche legislation status pending. Check `legislation.gov.au` and OAIC reform tracker for current state.]

**Tranche 2 status (as at 16 September 2026).** The Attorney-General's Department released an exposure draft of the *Privacy Amendment (Personal Data Protection) Bill 2026* with a consultation paper on 31 August 2026; consultation closed 17 September 2026. The draft proposes, among roughly forty measures, a *fair and reasonable* test for collection and use, stronger consent standards, a statutory controller / processor framework, a right of erasure aimed at large digital platforms, and restrictions on trading in personal data. **None of this is law.** Treat the draft as a signal of the direction of travel when choosing between design options — prefer the option that would survive a fair-and-reasonable test — but do not cite its provisions as obligations. Re-check the Bill's status at each design review.

<!-- Audited 2026-09-16: added Tranche 2 status — exposure draft Privacy Amendment (Personal Data Protection) Bill 2026 released 31 Aug 2026, consultation closed 17 Sep 2026, not yet introduced or enacted; per source-verification.md (ag.gov.au consultation page, retrieved 2026-09-16). -->

Key changes that matter for threat modelling:

### 4.1 Tiered civil penalty regime

The previous penalty regime had one tier — *serious or repeated interferences with privacy* — with a maximum of up to AUD 50 million (or other formulae) per contravention. The 2024 Act introduces **two additional lower tiers**:

- A mid-tier penalty (approximately AUD 660,000 maximum) for *interference with privacy not amounting to serious or repeated*.
- An administrative tier (approximately AUD 66,000 maximum, with infringement notices issued by the OAIC) for specific breaches of an administrative nature.

The OAIC can now issue **infringement notices** directly without recourse to the Federal Court, materially lowering the cost-to-action threshold for enforcement.

**Threat-model implication:** smaller breaches are now enforceable. Previously, only the most egregious incidents made it to civil penalty proceedings; now lower-severity breaches face credible regulatory consequence. The threat model must take *small breaches* more seriously.

### 4.2 Statutory tort for serious invasions of privacy

A new statutory tort: an individual may sue another party where that party has *seriously invaded the individual's privacy* by either:

- Intruding upon their seclusion.
- Misusing information relating to them.

The statutory tort **commenced in June 2025** (within 6 months of the assent date, by proclamation). It is now in operation.

<!-- Audited 2026-05-20: previously forward-dated as "practical commencement 10 June 2025"; the tort is now in force. -->

The tort is *fault-based*: the defendant must have invaded privacy intentionally or recklessly. Defences include consent, lawful authority, necessity, public interest journalism.

**Threat-model implication:** individuals can sue without involving the OAIC. The threat surface now includes plaintiff-led litigation, with statutory damages and the possibility of class action. The risk-acceptance form (`security-risk-negotiation.md` §4) now needs a *statutory-tort exposure* line for non-trivial personal-information design choices.

### 4.3 Automated decision-making (ADM) transparency

New disclosure obligations: where personal information is used in **automated decision-making processes** that have a *significant effect* on individuals, the entity must:

- Disclose in its privacy policy that ADM is used.
- Describe the kinds of personal information used and the kinds of decisions affected.

These provisions have a **2-year grace period** — they commence on **10 December 2026** (under three months after the 16 September 2026 audit date — *imminent*; disclosure language should already be drafted).

<!-- Audited 2026-05-20: ADM transparency obligations remain on 10 December 2026 commencement; flagged as imminent. -->
<!-- Audited 2026-09-16: ADM transparency commencement re-confirmed as 10 December 2026 (no deferral found; legislation.gov.au/C2024A00128/asmade, retrieved 2026-09-16); countdown wording updated. -->

**Threat-model implication:** the privacy policy is now also an *AI-disclosure surface*. Inventory every ADM use that affects individuals (credit decisions, fraud-detection blocks, eligibility determinations, employment decisions, insurance underwriting, content moderation). For each, draft the disclosure language well before December 2026. Detailed treatment in `regulated-ai-decisioning.md` §3.

### 4.4 Other changes worth noting

- Information-sharing in emergency declarations (the *eligible data breach* concept extended into emergency contexts).
- Children's privacy: a *Children's Online Privacy Code* is foreshadowed.
- Doxxing offences introduced into the *Criminal Code Act 1995*.
- Public-interest research framework changes.

[Audit note 2026-05-20: implementing regulations and OAIC guidance documents are issued progressively post-commencement. OAIC APP Guidelines Chapter 1 was updated 3 October 2025; Chapter 3 was updated 13 May 2026. Check `oaic.gov.au` for the current implementation state as of any specific design review.]

---

## 5. Consumer Data Right (CDR) — sector designations and accreditation

The CDR regime, established under Part IVD of the *Competition and Consumer Act 2010* (with the Privacy Act intersecting via the *CDR consumer data rule*), gives consumers the right to direct a business holding their data (the *data holder*) to share that data with an accredited recipient.

### 5.1 Sector designations and timeline

| Sector | Designation | Implementation |
|---|---|---|
| **Banking** | September 2019 | Foundational rules February 2020; live July 2020 |
| **Energy** | November 2021 (rule expansion) | Product data October 2022; consumer data November 2022 |
| **Telecommunications** | January 2022 | Live (subsequent) |
| **Non-bank lending** | December 2022 | Phased commencement — CDR Rules amended September 2025 extended CDR to non-bank lenders |

[Audit note 2026-05-20: CDR Rules amended September 2025 (Competition and Consumer (Consumer Data Right) Amendment (2025 Measures No. 1) Rules 2025); implementation status of telecommunications and non-bank lending varies; check `cdr.gov.au` for current state.]

### 5.2 Key concepts

- **Data holders.** Businesses required to share CDR data on consumer instruction. Initially banks, then energy retailers / AEMO, then telcos, then non-bank lenders.
- **Accredited data recipients (ADRs).** Businesses accredited by the ACCC to receive CDR data. Accreditation requires demonstrated information-security capability, privacy controls, and CDR-rules compliance.
- **Consumer data vs product data.** Consumer data is about an identified individual; product data is about the products offered.
- **CDR Rules.** Made by the Treasurer; administered by the ACCC; enforced by OAIC for privacy-related rules.

### 5.3 Threat-modelling implications

For an organisation that becomes a CDR data holder or ADR:

- **Strong-customer authentication on the consent flow.** Consent is the trust-establishing event. A weak consent flow is the breach surface.
- **Data minimisation in transfer.** Share only what the consent authorises; not the full record.
- **Per-consent audit.** Every consent grant, refresh, and revocation is auditable.
- **Sectoral interaction with APP 11.** CDR data is personal information; APP 11 reasonable-steps obligations layer over the CDR-specific rules.
- **ADR-specific compliance.** Accreditation requires audited controls — ISO 27001 / NIST CSF / equivalent typically expected. The accreditation maintenance pipeline is a continuous-compliance concern.

The CDR regime is the closest Australian analogue to PSD2 / Open Banking in the EU. The threat surfaces are similar — token theft on the consent grant, cross-recipient data leakage, accreditation lapse.

---

## 6. Identity Verification Services Act 2023

The IVS Act 2023 (Act No. 115 of 2023; Royal Assent 14 December 2023) provides a Commonwealth legislative basis for the identity verification services operated by the Attorney-General's Department:

<!-- Audited 2026-05-20: confirmed Act No. 115 of 2023; Royal Assent 14 December 2023 per legislation.gov.au/C2023A00115/asmade. The AG's Department has published its Annual Report on the IVS for 2023-24. -->


- **Document Verification Service (DVS).** Matches biographic information from an identity document against the source registry; returns a yes/no.
- **Face Verification Service (FVS).** Matches a person's facial image against the image on their government-issued ID.
- Other services in the broader *Identity Matching Services* portfolio.

The Act imposes:

- Privacy obligations on participating entities.
- Limitations on use and disclosure of the data exchanged through these services.
- Reporting and review obligations.

**Threat-modelling implication:** any system integrating with DVS / FVS for identity verification is subject to the Act and the operator's terms. Detailed treatment in `identity-document-handling.md`. The Act formalises what was previously a contractual / quasi-legislative regime and brings it inside the federal privacy framework.

The companion *Digital ID Act 2024* (accredited digital-ID providers; the Australian Government Digital ID System) is covered in `identity-document-handling.md` — note that private-sector accreditation to join AGDIS opens on 30 November 2026, which changes the relying-party landscape for verify-and-discard designs.

<!-- Audited 2026-09-16: added one-line Digital ID Act 2024 pointer (private-sector AGDIS accreditation opens 30 Nov 2026; Redress Framework Rules 2026 in consultation) per source-verification.md, digitalidsystem.gov.au retrieved 2026-09-16. -->

---

## 7. APP × threat-modelling table (planning aid)

A planning-aid table for elicitation: which STRIDE letters and which artefacts most strongly engage each APP.

| APP | Strongest STRIDE engagement | Most relevant skill file beyond this one | Recurring failure pattern |
|---|---|---|---|
| APP 1 — Transparency | R (audit) | `requirements-cookbook.md` §7 | Privacy policy doesn't reflect actual flows |
| APP 2 — Anonymity / pseudonymity | E (identity-imposition) | `domain-accounts-identity.md` §4 | Identification mandated without justification |
| APP 3 — Collection | I (over-collection); E (collected without lawful basis) | `privacy-techniques.md` §7.1 | "Collect now, decide later" |
| APP 4 — Unsolicited | I | — | Support inbox accumulates PII |
| APP 5 — Notification | R (no notice = no consent record) | `domain-human-factors.md` §9 (NEAT) | Notice missing or misleading |
| APP 6 — Use / disclosure | I (secondary purpose); E (unauthorised use) | `privacy-techniques.md` §5 (Contextual Integrity) | Analytics / partner reuse without consent |
| APP 7 — Direct marketing | I | — | Opt-out broken or non-portable |
| APP 8 — Cross-border | I (offshore exposure); S (untrusted offshore) | `vendor-data-sharing-threats.md` | Offshore processor handling unaccounted-for data |
| APP 9 — Gov identifiers | E (identifier as authentication) | `domain-accounts-identity.md` §4 | TFN / DL used as primary key |
| APP 10 — Quality | T (stale data treated as fresh) | — | Correction not propagated |
| APP 11 — Security | All STRIDE | `mitigations.md`; the whole skill | Inadequate reasonable steps |
| APP 12 — Access | E (access by wrong person); D (enumeration via access endpoint) | `rest-api-design-threats.md` §1 | BOLA on access endpoint |
| APP 13 — Correction | T (correction not propagated); R (no audit) | — | Correction in CRM, not warehouse |

---

## 8. AU privacy heuristics

Two heuristics this file supplies for negotiation and design review:

1. **If you operate in Australia, the regulatory frame is part of the threat model.** APP 11 is read against the entity's size, resources, and the sensitivity / volume of the data. *"We couldn't have known"* is not available against published guidance and prior comparable incidents. Cite the OAIC's published civil-penalty actions (Optus 2022, Medibank 2022, Latitude 2023 — `au-regulated-industry-case-studies.md`) when grounding a recommendation.
2. **Data the system never collects cannot be the subject of a breach notification.** The minimisation discipline (`privacy-techniques.md` §7.1) is the cheapest defence against APP 11, APP 8, the NDB scheme, and the statutory tort. Every collected field is a liability; every retained field is an ongoing liability.

---

## 9. Cross-references

- For the universal privacy techniques (Solove, LINDDUN, Contextual Integrity, PIA structure), see `privacy-techniques.md`.
- For OAIC PIA process detail and how a PIA integrates with threat modelling, see `oaic-pia-process.md`.
- For sector-specific layered regulation (APRA prudential standards, NCCP, AUSTRAC, ASIC), see `financial-services-regulatory-frame.md`.
- For identity document handling specifically (DVS, FVS, driver's licence per-state risk, verify-and-discard), see `identity-document-handling.md`.
- For ADM transparency requirements under the 2024 amendments applied to AI systems making consequential decisions, see `regulated-ai-decisioning.md`.
- For APP 8 cross-border disclosure and vendor processing arrangements, see `vendor-data-sharing-threats.md`.
- For worked Australian incident analyses (Optus 2022, Medibank 2022, Latitude 2023, HWL Ebsworth 2023, MediSecure 2024, Service NSW 2020), see `au-regulated-industry-case-studies.md`.
- For STRIDE foundations the APP × threat-modelling table draws on, see `stride.md`.
- For account-lifecycle and identity-document-handling foundations, see `domain-accounts-identity.md` §4.
- For account-recovery flows (Coinbase 2021 pattern; multi-channel recovery; OAIC consideration of recovery in privacy proceedings), see `domain-accounts-identity.md` §3.
- For risk acceptance and the regulatory consequence to negotiation, see `security-risk-negotiation.md` §5.
- For requirements patterns (Privacy by Design, MPSD, FIPs), see `requirements-cookbook.md` §7.
- For attackers (data brokers, identity thieves, intelligence agencies, marketers), see `attackers-and-assets.md` §6.
