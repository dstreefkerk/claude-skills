# Vendor and Third-Party Data Sharing — AU Regulatory and Threat-Model Frame

> **Legal disclaimer.** This file identifies regulatory framing for threat-modelling purposes. It is not legal advice. Verify current obligations with appropriately qualified counsel.
>
> Sources, retrieved May 2026:
> - **Privacy Act 1988 (Cth)** — particularly APP 8 (cross-border disclosure), APP 11 (security), APP 5 (notification).
> - **APRA Prudential Standard CPS 230 Operational Risk Management** — **in force from 1 July 2025**; §3 (Management of service providers); material service provider regime. **Targeted amendments finalised 30 April 2026, effective 1 July 2026** (limited contractual exemptions for non-traditional service providers; updated register template).
> - **APRA Prudential Standard CPS 231 Outsourcing** — **superseded by CPS 230 from 1 July 2025** for ADIs / insurers / RSEs; transitional arrangements ran until 1 July 2026 for existing contracts (now closed).
> - **OAIC APP 8 guidelines** and the OAIC overseas disclosure guidance (OAIC APP Guidelines Chapter 3 updated 13 May 2026).
> - **Modern Slavery Act 2018 (Cth)** — `legislation.gov.au`.
> - **Security of Critical Infrastructure Act 2018 (Cth)** (SOCI Act), as amended; risk-management programme obligations.
> - **AUSTRAC AML/CTF Act 2006 (Cth)** — third-party introduction and reliance.
> - **Latitude Financial 2023 incident**; **Medibank 2022 contractor-credential pattern**; **Codecov 2021** — cross-walked from `cicd-case-studies.md` and `au-regulated-industry-case-studies.md`.
<!-- Audited 2026-05-20: CPS 230 now in force (was forward-dated previously); CPS 231 supersession noted explicitly; OAIC APP Guidelines Chapter 3 update (13 May 2026) added; Codecov spelling normalised. -->
<!-- Audited 2026-09-16: CPS 230 targeted amendments (30 Apr 2026 / 1 Jul 2026) added; CPS 231 transition window closed; §13 sovereign-cloud offerings re-checked (AWS European Sovereign Cloud now launched, aws.eu). SOCI Act / CIRMP — no 2026 change found. Per apra.gov.au and source-verification.md, retrieved 2026-09-16. -->


This file is the threat-modelling treatment of *vendor and third-party data sharing* — distinct from software supply chain (`dependency-and-registry-threats.md`, `container-supply-chain.md`, `supply-chain-frameworks.md`, `cicd-case-studies.md`). Software supply chain covers code and build-time dependencies. Vendor data sharing covers *processors that handle your data on your behalf* — SaaS vendors, payment processors, KYC providers, hosted analytics, LLM APIs, BPO providers, hosted CRMs, legal counsel handling matter data, audit firms handling source-of-truth.

The Latitude 2023 pattern (a vendor's employee credential compromised at the vendor; the data was Latitude's customers; the impact was Latitude's regulatory and reputational hit) is the modal case the threat model must address.

## Table of contents

1. The vendor data-sharing trust model
2. APP 8 cross-border disclosure — what it requires
3. CPS 230 material service provider regime
4. CPS 231 — transitional state
5. Processing agreements as threat-model artefacts
6. Data residency considerations
7. Ongoing vendor monitoring
8. Breach notification chains
9. Modern Slavery Act 2018 — vendor due diligence touchpoint
10. SOCI Act — where applicable to client systems
11. AUSTRAC reliance and third-party introduction
12. The vendor threat-model checklist
13. Sovereign cloud and data-residency threat modelling
14. Cross-references

---

## 1. The vendor data-sharing trust model

The trust model:

- **Data controller / first party** — your organisation. The entity in the customer's eyes; bears the relationship with the data subject; named in the privacy policy; subject to APP 11 reasonable-steps obligation; the entity the OAIC investigates.
- **Data processor / vendor** — a third party that handles personal information on the first party's behalf. The vendor may itself be subject to the Privacy Act (most are; turnover and sectoral tests determine inclusion).
- **Sub-processor** — a fourth party engaged by the vendor. CPS 230 brings sub-processors explicitly into scope.
- **Downstream consumer** — partners, brokers, downstream lenders, regulators who receive data from the first party for legitimate purposes.

The first party's APP 8 obligation: *before disclosing personal information overseas, take reasonable steps to ensure the overseas recipient does not breach the APPs.* The first party remains accountable for the recipient's handling.

The result: every vendor trust-boundary crossing in the DFD is a *first-party-still-accountable* boundary. The vendor's breach is the first party's NDB and APP 11 exposure.

Three failure modes the threat model must address:

- **The vendor breach.** Latitude / DXC 2023; Medibank / contractor 2022; HWL Ebsworth 2023. The vendor's controls fail; the first party's data leaks.
- **The vendor scope creep.** The vendor accesses data outside the agreed scope. APP 6 (use / disclosure outside primary purpose) is triggered; the first party is in breach.
- **The vendor obligation drift.** Initial onboarding controls degrade over time as the vendor changes its sub-processors, its data location, or its security posture.

---

## 2. APP 8 cross-border disclosure — what it requires

APP 8 is the cross-border disclosure principle. The OAIC's interpretation (from the APP guidelines):

When an APP entity discloses personal information to an overseas recipient, it must take reasonable steps to ensure the overseas recipient does not breach the APPs in relation to the information.

### 2.1 What counts as a *disclosure*

Sending personal information to a third party in another jurisdiction. Where the receiving server is overseas, that is a disclosure even if the recipient is the entity's own foreign subsidiary, except in narrow within-organisation situations (the OAIC guidance details).

### 2.2 What *reasonable steps* looks like

- Contractual obligations on the recipient to handle the information in accordance with the APPs.
- Right to audit.
- Security obligations.
- Limits on use / disclosure / retention.
- Cooperation in NDB scheme operation.

### 2.3 Exceptions

The first party's accountability for the recipient is not retained where one of the APP 8.2 exceptions applies — for example, where the recipient is subject to a law substantially similar to the APPs and there is a mechanism for the individual to enforce protections; or where the individual consents after being expressly informed that APP 8 will not apply.

For most modern SaaS arrangements the *substantially similar law* exception is not relied on. The contractual route under APP 8.1 is the operative path.

### 2.4 Threat-model implications

- **Inventory every overseas processor.** SaaS hosting; analytics; LLM APIs; payment processors; hosted CRMs; BPO providers; backup providers.
- **For each, document the country / region of data residence**, the contractual obligations, the audit mechanism.
- **Update the privacy policy** under APP 5: the kinds of recipients in foreign countries; the countries likely to be involved. The policy is reviewed periodically as the vendor estate changes.
- **Treat new vendor onboarding as a threat-modelling activity.** A new vendor introduces new APP 8 obligations.

### 2.5 The Singapore / US / EU vendor patterns

Common overseas vendor patterns and threat-model implications:

| Vendor location | Typical category | Threat-model considerations |
|---|---|---|
| **Singapore** | Regional hubs of major SaaS (AWS Singapore region; Google Cloud `asia-southeast1`; Salesforce; partner integrators) | PDPA (Singapore) is broadly aligned with APP principles; contractual obligations still essential; lawful-access regime differences (Singapore government access powers) |
| **United States** | Major SaaS HQs (Salesforce; Atlassian; OpenAI; AWS US regions; Slack; Microsoft 365 US tenancies) | US sectoral privacy regime; FISA 702 and Cloud Act extraterritorial-access considerations; contractual SCC-style protections |
| **European Union** | EU-region hosted SaaS; EU-hosted partner | GDPR-aligned protections; EU AI Act considerations for AI vendors; SCCs and Schrems II considerations on EU↔US transfer if the vendor is multi-region |
| **India / Philippines** | BPO providers | Strong contractual obligations; sub-processor inventory; physical-security audits where the work involves identity documents |

The Schrems-II-style analysis (EU→US adequacy) does not directly apply in Australia, but the underlying concern — government-access regimes in the recipient country — is relevant to APP 8 reasonable-steps assessment for high-sensitivity data.

---

## 3. CPS 230 material service provider regime

CPS 230 §3 (Management of service providers) — **in force since 1 July 2025** for ADIs, insurers, and RSE licensees. For *material service providers* the regulated entity must:

<!-- Audited 2026-05-20: CPS 230 in-force status confirmed. -->


- Maintain a comprehensive service-provider management policy.
- Have a formal agreement.
- Conduct robust monitoring.
- Include the service provider in business-continuity and scenario testing.
- Receive timely incident reporting from the service provider.
- Maintain visibility of key subcontractor relationships.
- Submit a material service provider register to APRA (ADIs, RSE licensees, insurers — initial submission by 1 October 2025).

**Targeted amendments, effective 1 July 2026.** APRA finalised targeted amendments on 30 April 2026 that exempt arrangements with *non-traditional service providers* — central banks, clearing and settlement facilities, and similar bodies with which conformant contract terms cannot practicably be negotiated — from specific *formal agreement* requirements, and update the register template to record exempt providers. The exemption is contractual only: the provider stays on the register, stays a trust boundary on the threat model, and still needs monitoring and scenario testing. A SaaS vendor, cloud provider, KYC vendor or LLM API is not a non-traditional service provider. Detail in `financial-services-regulatory-frame.md` §3.

<!-- Audited 2026-09-16: CPS 230 targeted amendments paragraph added — finalised 30 April 2026, effective 1 July 2026, per apra.gov.au/operational-risk-management, retrieved 2026-09-16. -->

### 3.1 The materiality test

A *material service provider* is one whose disruption would materially impact the entity's operations, or that processes / stores material information assets. Board-level determination; documented criteria.

### 3.2 Subcontractor (fourth-party) treatment

CPS 230 expects regulated entities to know their providers' key subcontractor relationships. The fourth-party risk is now formally in scope.

### 3.3 Threat-model implications

For each material service provider:

- The vendor seam is a first-class trust boundary on the system-level threat model (`multi-squad-coordination.md` §2).
- A focused threat-modelling session (seam review per `multi-squad-coordination.md` §3) is run on the vendor relationship.
- The threat-model output names the controls that satisfy CPS 230 §3 obligations.
- Scenario testing includes the vendor (planned outage; cyber incident at the vendor; subcontractor failure).
- Sub-processor disclosures are tracked and triggered for re-review on change.

---

## 4. CPS 231 — superseded; transitional reference only

CPS 231 (Outsourcing) **has been superseded by CPS 230** for ADIs / insurers / RSEs **since 1 July 2025**, with transitional arrangements that ran until **1 July 2026** for existing contracts (now closed — every material service-provider agreement is expected to meet CPS 230 §3). For other APRA-regulated entities (some, depending on the entity type) CPS 231 may continue to apply. Substantive content is similar to the CPS 230 §3 requirements but expressed differently. The standard is published in the *Prudential Handbook* under `handbook.apra.gov.au/standard/cps-231-superseded`.

<!-- Audited 2026-05-20: section retitled to reflect explicit supersession. CPS 231 now historical/transitional reference. -->

[Audit note 2026-05-20: entity-type-specific commencement nuances vary. Check `apra.gov.au` for current state.]

---

## 5. Processing agreements as threat-model artefacts

The processing agreement (variously a Data Processing Addendum, DPA, or sub-contract clause) is the contractual instrument that operationalises APP 8 reasonable-steps and CPS 230 §3 formal agreement. Treat it as a threat-model artefact.

### 5.1 What a robust processing agreement covers

- **Scope of processing.** What data, what categories, what purposes, for how long.
- **Security obligations.** APP 11 reasonable-steps; specific controls (encryption at rest, encryption in transit, access logging, MFA on processor staff accounts, vulnerability management, incident response).
- **Sub-processor regime.** Approval before adding sub-processors; right to object; sub-processor flow-down of obligations.
- **Data location and transfers.** Permitted countries; notification on change.
- **Audit rights.** Right to inspect or have a third party inspect; cooperation with regulator-directed audits.
- **Incident notification.** Time-bounded notification on a security incident (typical: 24 hours of awareness for a confirmed incident; faster for known eligible data breaches). Sufficient information to enable the first party's NDB obligations.
- **Data return and destruction.** End-of-contract data return / destruction; evidence of destruction; preservation of legally required records.
- **Indemnities and liability cap.** Allocation of cost on a breach; cap, exclusions, sub-cap on personal-information breaches if applicable.
- **Insurance.** Cyber-insurance maintenance.
- **Modern Slavery and human-rights flow-down.** Where applicable (§9).
- **Compliance with applicable law.** Including the Privacy Act, the AML/CTF Act if the vendor is providing AML services, the IVS Act if providing identity verification, etc.

### 5.2 Threat-model use of the processing agreement

- **The agreement is the contract.** The threat model checks that the contract aligns with the system's actual operation.
- **Drift detection.** The vendor's actual practice may diverge from the agreement. Periodic review.
- **Pre-incident readiness.** The incident-notification clause is the operational forcing function on the vendor's side. Confirm the notification path works (in incident-response tabletops).
- **Exit-readiness.** The data-return / destruction clause sets exit criteria. Confirm operationally — practise an exit dry-run.

---

## 6. Data residency considerations

For systems handling AU customer personal information, data residency is a design choice with consequences.

### 6.1 Drivers for AU residency

- **APP 8 simplification.** Data that doesn't leave Australia avoids the APP 8 reasonable-steps obligation in its strictest form.
- **Customer expectation.** Government, finance, and health-sector customers increasingly require AU residency in their procurement requirements.
- **Regulatory access.** Australian law enforcement has clearer paths to data hosted in Australia.
- **Latency.** AU-hosted services typically have lower latency for AU users.

### 6.2 Drivers for offshore residency

- **Cost.** US and (sometimes) EU regions are cheaper than AU regions for some services.
- **Service availability.** Some services are not offered in AU regions; some preview features only in US-East-1.
- **Multi-region disaster recovery.** Cross-region backup or DR may require offshore destinations.
- **Workforce.** Follow-the-sun support models may require data accessibility outside AU.

### 6.3 The threat-model decision

Document the data-residency choice and the reason. For data that stays in Australia, note the controls that keep it in Australia (region selection; geo-fenced storage; egress filtering). For data that leaves, name the recipient, the country, the APP 8 path, the contractual instrument, the customer-facing disclosure.

---

## 7. Ongoing vendor monitoring

The threat-model defence against vendor obligation drift. CPS 230 makes this expressly a continuous discipline for material service providers.

### 7.1 What to monitor

- **Security posture.** Vendor's external posture (rating services; observable vulnerabilities; reported incidents); third-party audit reports (SOC 2 Type II; ISO 27001; AU ISM certification; PCI DSS attestation where relevant).
- **Sub-processor inventory.** Vendor's published or required-disclosure sub-processor list; changes notified.
- **Data location changes.** Where the vendor adds a new region.
- **Incident history.** Vendor's incident history including breaches affecting other customers.
- **Operational metrics.** Availability; latency; error rate; SLA compliance.
- **Contract renewal cycle.** Recontracting opportunities to update obligations (a recurring failure pattern: contract auto-renews with stale terms).

### 7.2 Monitoring cadence

- **Quarterly.** Operational metrics; published security posture; sub-processor inventory check.
- **Annually.** Third-party audit reports reviewed; right-to-audit exercised on a sample of material vendors; processing agreement reviewed for currency; threat-model refresh on the vendor seam.
- **Per material change.** New region; new sub-processor; security incident; significant feature change.

---

## 8. Breach notification chains

When the vendor is breached, the obligation chain runs vendor → first party → regulator + affected individuals. The chain must be operationally tested.

### 8.1 The chain in detail

| Step | Owner | Time pressure |
|---|---|---|
| Vendor detects incident | Vendor | As fast as the vendor's own controls allow |
| Vendor notifies first party | Vendor (per processing agreement clause) | Per the contracted time (24-72 hours typically) |
| First party assesses against NDB criteria | First party | 30 calendar days maximum per the NDB scheme |
| First party notifies OAIC (if eligible data breach) | First party | As soon as practicable after forming reasonable belief |
| First party notifies affected individuals | First party | As soon as practicable |
| Vendor cooperates with first party's notification and remediation | Vendor (per processing agreement clause) | Continuous |
| First party's regulator (APRA) notification (if regulated) | First party | Per CPS 234 (currently 72 hours of becoming aware of a material incident) |

### 8.3 Threat-model implications

- **The 30-day NDB window starts from the first party's awareness, not the vendor's awareness.** If the vendor takes 20 days to notify, the first party has 10 days remaining. The contracted notification timeline must align.
- **The notification content must support the first party's assessment.** What data was accessed; by whom; over what window. Vendors that notify with insufficient detail trigger a back-and-forth that consumes the 30-day window.
- **Multi-customer incidents.** A vendor breach affecting many first parties causes parallel notifications. The vendor's communication template must support each first party's distinct obligations.
- **Tabletops.** A tabletop exercise involving the vendor proves the chain. Cold-running the chain on a Friday afternoon is the test.

---

## 9. Modern Slavery Act 2018 — vendor due diligence touchpoint

The *Modern Slavery Act 2018 (Cth)* imposes annual reporting obligations on entities with consolidated revenue ≥ AUD 100 million (the *reporting entity* threshold). The annual modern slavery statement must address:

- The structure, operations, and supply chains.
- Risks of modern slavery in operations and supply chains.
- Actions taken to assess and address those risks.
- How effectiveness is assessed.

### 9.1 Threat-model implications

- The vendor due-diligence process is shared between privacy / security and modern-slavery teams. Aligning their assessments reduces duplication.
- High-modern-slavery-risk vendor categories (BPO providers in certain regions; manufacturing supply; cleaning services) are often the same vendors with high data-handling exposure. The combined assessment is stronger than two separate ones.
- The processing agreement (§5) includes modern-slavery flow-down clauses where applicable.
- Public-statement disclosure under the Act gives counterparties visibility into the entity's vendor assessment posture. Use it.

---

## 10. SOCI Act — where applicable to client systems

The *Security of Critical Infrastructure Act 2018 (Cth)* (SOCI Act), as amended (significantly in 2021 and 2022), applies to designated critical infrastructure sectors. Relevant sectors include:

- Communications (telco, broadcasting, domain-name systems).
- Financial services and markets (including ADIs, payment systems, financial-market infrastructure).
- Data storage or processing (where it serves a critical infrastructure sector).
- Defence industry.
- Education (higher education and research).
- Energy (electricity, gas, liquid fuels).
- Food and grocery.
- Healthcare and medical.
- Space technology.
- Transport.
- Water and sewerage.

### 10.1 Key SOCI obligations

- **Asset registration.** Responsible entities for critical infrastructure assets register and notify changes.
- **Risk-management programme.** Documented; addresses cyber, personnel, supply chain, physical and natural hazards; reported annually.
- **Cyber incident reporting.** Significant cyber incidents reported to the Australian Cyber Security Centre (ACSC) — varying timeframes (12 hours for critical incidents in some sectors; 72 hours for material).
- **Government assistance powers.** Government may exercise assistance powers in response to critical-infrastructure cyber incidents.
- **Enhanced cyber security obligations** for *systems of national significance* — additional, more detailed obligations.

### 10.2 Threat-model implications

For an entity within scope:

- Vendors and processors handling critical-infrastructure data inherit SOCI-flavoured obligations through contract.
- Incident-response capability is shaped by SOCI reporting timelines, not only NDB.
- The risk-management programme is an annual-cycle threat-model artefact at organisation level.
- For *systems of national significance*, additional uplift (vulnerability assessments, system-information sharing, cyber-incident-response planning, system-of-national-significance designation).

**For entities that operate OT or industrial control systems (energy, water and sewerage, transport, food and grocery, healthcare with medical-device fleets, defence industry), see `ot-ics-iot-threats.md` §8 for the CIRMP all-hazards framework applied to OT — including the Cyber Security Framework obligation (commenced 17 August 2024), the AESCSF (energy sector overlay), and the integration with IEC 62443 and NIST SP 800-82 Rev. 3.** <!-- Audited 2026-05-25: cross-reference to new OT/ICS/IoT extension added per GitHub feature request #3. -->

[Audit note 2026-05-20: SOCI scope and obligations evolve. Confirm current sectoral coverage on `homeaffairs.gov.au`.]

### 10.3 The 2024 cyber security legislative package

Two Acts from the November 2024 package (both Royal Assent 29 November 2024) sit alongside SOCI and bear directly on vendor arrangements:

- **Security of Critical Infrastructure and Other Legislation Amendment (Enhanced Response and Prevention) Act 2024** — clarifies that *data storage systems* holding business-critical data form part of the critical infrastructure asset (so a vendor-hosted data platform is inside the SOCI perimeter, not adjacent to it); gives the Government a power to direct a responsible entity to remediate deficiencies in its risk-management programme; and consolidates telecommunications-sector security obligations into the SOCI framework.
- **Cyber Security Act 2024** (Act No. 98 of 2024) — Part 3 imposes a **ransomware payment reporting obligation** (report to the Department of Home Affairs within 72 hours of making a payment; applies to SOCI responsible entities and to businesses above the turnover threshold set by the rules) that commenced 30 May 2025; Part 2 enables mandatory security standards for consumer *smart devices* (see `ot-ics-iot-threats.md` §7); Part 4 creates a limited-use protection for information voluntarily shared with the National Cyber Security Coordinator; Part 5 establishes the Cyber Incident Review Board.

**Threat-model implications:** a vendor incident that ends in a ransomware payment — by the vendor or by the entity — is a reportable event on a 72-hour clock in addition to NDB (§8) and any SOCI incident report; the processing agreement (§5) should allocate who reports and who is told, and the breach-notification chain (§8.1) needs a ransomware-payment branch. For SOCI entities, vendor-hosted data platforms need to be on the CIRMP as part of the asset, with the vendor's controls evidenced.

<!-- Audited 2026-09-16: added §10.3 — SOCI Enhanced Response and Prevention Act 2024 and Cyber Security Act 2024 (No. 98 of 2024, legislation.gov.au/C2024A00098, retrieved 2026-09-16); ransomware payment reporting commenced 30 May 2025. Neither Act was previously cited anywhere in the skill. Turnover threshold and Home Affairs guidance not re-verified — confirm on homeaffairs.gov.au. -->

---

## 11. AUSTRAC reliance and third-party introduction

The AML/CTF Act permits a reporting entity to *rely* on identification carried out by a third party in defined circumstances, or to be *introduced* by a third party.

### 11.1 Reliance

Where a customer was identified by a third party (an introducer or a connected entity), the reporting entity may, in defined circumstances, rely on that identification. The reliance must be documented, the third party must be subject to equivalent CDD obligations, and the records must be made available.

### 11.2 Threat-model implications

- The third party's CDD process is part of your AML/CTF control — its failures become yours.
- The agreement governing reliance must address record availability, equivalent CDD obligation, and termination.
- A change in the third party's CDD process may invalidate reliance.

---

## 12. The vendor threat-model checklist

A working checklist for a single vendor or processor:

```
Vendor / processor threat-model checklist

Identity:
- Vendor name and entity type
- Country / countries of operation
- Country / countries where data is hosted
- Relevant sub-processors

Data:
- Data categories shared (PII, sensitive, financial, health, identity-doc)
- Volume (count, scale, growth rate)
- Sensitivity level
- Retention period at vendor

Legal / regulatory:
- APP 8 applicability and reasonable-steps approach
- CPS 230 material service provider determination
- IVS Act applicability (if identity-verification)
- AML/CTF reliance (if applicable)
- Modern Slavery flow-down (if applicable)
- SOCI Act flow-down (if applicable)

Contractual:
- Processing agreement in place; version; renewal date
- Sub-processor regime
- Audit rights
- Incident notification clause and timing
- Data return / destruction at exit

Operational:
- Authentication / authorisation between us and vendor (mTLS, OAuth, API key)
- Encryption in transit
- Encryption at rest (and key custody)
- Logging at the integration boundary
- Monitoring (vendor side + our side)
- Annual security review
- Last threat-model review date

Continuity:
- Vendor in scenario tests
- Critical operation tolerance level
- Exit plan
- Replacement vendor identified

Status:
- Material service provider register entry (if APRA-regulated)
- Privacy policy mention (if APP 5)
- Risk register entry
```

The checklist anchors a seam review (`multi-squad-coordination.md` §3) per material vendor. For non-material vendors, a lighter pass is enough; for material vendors, the full checklist is the discipline.

---

## 13. Sovereign cloud and data-residency threat modelling

For Australian-operating entities under APP 8 cross-border disclosure obligations or sectoral overlays (CPS 230 material service provider §3 above; SOCI Act §10 above; sovereign-data classifications under the ACSC Information Security Manual), **sovereign cloud offerings are now a procurement option that changes the threat model** in specific ways.

<!-- Audited 2026-05-26: §13 added per GitHub feature request #9 (Disposition 9B in the issue #8 triage). Sources: AWS European Sovereign Cloud whitepaper (Sept 2025, launch 2025); ACSC IRAP guidance; ENISA EUCS draft (March 2024) — all retrieved 2026-05-26. -->

### 13.1 What sovereign cloud is — and what it is not

A *sovereign cloud* offering layers four architectural commitments on top of a public-cloud service:

1. **In-region operation.** Data planes, control planes and dependencies all run in the target jurisdiction; the offering remains operationally viable even if isolated from the parent provider's global infrastructure.
2. **In-region key custody.** Customer-managed keys and the underlying HSM root of trust sit in the target jurisdiction.
3. **In-region operator support.** Day-to-day operations, technical support, customer-service and incident-response are performed by residents of the target jurisdiction.
4. **Isolation from the parent provider's general operator population.** A separate operator population — vetted, residency-bound, separately managed — is the only personnel layer with access. Parent-provider operators outside the jurisdiction have no path in.

Sovereign cloud is **not** the same as data-residency-by-region. Choosing the AWS Sydney region for an S3 bucket pins the data at-rest to AU but does not change which AWS personnel can access the underlying infrastructure (AWS uses a global operator population with role-based access). Sovereign cloud is the architectural commitment that closes that gap.

### 13.2 Current offerings (retrieval 2026-05-26; re-checked 2026-09-16)

- **AWS European Sovereign Cloud** — launched in Brandenburg, Germany (announced target end-2025; AWS has since confirmed the launch and announced expansion via Local Zones in Belgium, the Netherlands and Portugal — `aws.eu`, retrieved 2026-09-16); €7.8B investment; a new AWS partition (parallel to AWS GovCloud (US) and AWS China). EU-resident-only operations; an EU-resident managing director (Stéphane Israël, appointed October 2025). Operationally independent — designed to keep running even if isolated from global AWS. Separate IAM and billing for the partition. Service coverage in the new partition lags the commercial partitions — verify each service the design depends on is available there before committing.
- **Azure Australian Government** regions (Canberra Central, plus Sydney / Melbourne classified-workload presence). Microsoft's Australian Government cloud is operated and supported by a separately-cleared AU-resident personnel population; PROTECTED-eligible per 2026 IRAP assessment (Neon Cloud, ASD-endorsed assessor). Distinct from Azure Australia regions for commercial workloads.
- **AWS Australia** under the parent partition has held IRAP PROTECTED assessment continuously; AWS *Sovereign Cloud in AU* is publicly anticipated but not yet launched as a separate partition at retrieval.
- **Google Cloud / Google Workspace** — current IRAP assessment evaluates AU regions against PROTECTED-level ISM controls; Google's sovereignty controls (Sovereign Controls by S3NS in France, Telekom-operated in Germany) are jurisdiction-specific outside AU.
- **OVHcloud, Stackit, T-Systems sovereign cloud** — European-headquartered alternatives where the sovereignty position is the foundational architecture, not an overlay on a US-headquartered base.

<!-- Audited 2026-09-16: AWS European Sovereign Cloud launch status confirmed via aws.amazon.com/compliance/europe-digital-sovereignty and aws.eu (retrieved 2026-09-16); exact GA date not pinned from a dated primary source. Azure Australian Government IRAP claim and AWS AU sovereign-partition status not re-verified this pass — carried forward. -->

[Audit note 2026-09-16: AWS "Sovereign Cloud in AU" as a separate partition — still not launched as far as this audit could determine; the IRAP PROTECTED assessment of AWS Australia commercial regions remains the operative AU position. Re-check at next audit.]

### 13.3 The Australian regulatory frame

Two overlays are central to AU sovereign-cloud TM:

- **IRAP and the ISM.** The Australian Cyber Security Centre (ASD) maintains the *Information Security Manual* (ISM) — the federal-government baseline of security controls. The *Information Security Registered Assessors Program* (IRAP) is the assessment scheme; ASD-endorsed assessors evaluate cloud providers against the ISM and produce IRAP assessment reports. Reports cover assessment scope (which services? which regions?) and the highest assessed classification (typically OFFICIAL or PROTECTED). The ACSC *Cloud Assessment and Authorisation Framework* governs how an agency consumes IRAP-assessed services. For consumer entities (government and regulated industry that adopts the ACSC posture), IRAP assessments are a procurement input, not a substitute for the customer-side TM.
- **APP 8 cross-border disclosure.** Where personal information would otherwise be disclosed to an overseas recipient under APP 8, sovereign-cloud architectures with binding contractual and architectural in-jurisdiction-only commitments materially change the *"the entity disclosed personal information overseas"* element. Whether disclosure has occurred is fact-specific; sovereign-cloud commitments are the strongest fact pattern in favour of *"no disclosure outside AU"*. See `australian-privacy-landscape.md` for APP 8's verbatim text and the OAIC's interpretation. <!-- Audited 2026-05-26: APP 8 cross-reference noted. -->

### 13.4 EU-side context (relevant where AU entities operate cross-border)

The **EU Cybersecurity Certification Scheme for Cloud Services (EUCS)** — ENISA-developed under the EU Cybersecurity Act — has three assurance levels: *basic*, *substantial*, *high*. An earlier draft included a sovereignty-restricted *high+* level (EU-headquartered providers; in-EU data localisation; jurisdictional exclusion of non-EU providers); the March 2024 draft removed the strict sovereignty requirements from *high+* — the sovereignty position now sits in member-state implementation and complementary legislation rather than EUCS itself. First EUCS certificates were anticipated mid-2025. Track ENISA for the current state.

[Audit note 2026-09-16: EUCS adoption as a Commission implementing act could not be confirmed from ENISA's certification site on retrieval (page not reachable); treat EUCS as a *candidate scheme* until a dated adoption notice is found and do not write "EUCS-certified" into a procurement requirement without checking `certification.enisa.europa.eu`. The EUCC (ICT products) scheme is the only adopted EU scheme this audit can vouch for.]

For AU entities with EU operational exposure, EUCS assurance levels are increasingly cited in procurement; the relationship to AU IRAP is *complementary, not equivalent*.

### 13.5 What sovereign cloud does *not* solve

Three limits practitioners frequently miss:

- **Silicon-vendor TCB problem persists.** Sovereign cloud changes *which operators* can reach the workload; it does not change *which silicon vendor* signs the attestation key chain. Intel, AMD, Arm and NVIDIA remain in the trust boundary regardless of which jurisdiction operates the rack. See `confidential-computing-and-tees.md` §7.4.
- **Application-layer threats are unaffected.** Sovereign cloud does not address weak IAM scoping, SSRF in customer code, BOLA / BFLA failures, dependency confusion, or any application-layer threat in the customer's own code. The cloud-baseline threat models (`cloud-iam-and-identity.md`, `cloud-data-network-mesh.md`, `api-security-overview.md`) apply identically.
- **Foreign legal compulsion through the parent.** AWS European Sovereign Cloud's operational independence is architectural; legal compulsion of the parent (US CLOUD Act, FISA 702) is a *legal* question rather than an architectural one. The parent's posture against compulsion of European-operated entities is part of the assurance — read the public commitments and the published legal opinions, do not assume.

### 13.6 Procurement-side TM workflow

For an entity choosing between commercial cloud, IRAP-assessed commercial cloud, and a sovereign-cloud offering:

1. **Scope the data classes and threat model.** Determine the threat model independent of vendor choice — what threats need to be addressed, which include the cloud-provider operator population, which do not.
2. **Match the architectural commitments to the threat model.** If the threat model includes parent-provider operator hostility, sovereign cloud is responsive. If it includes silicon-vendor compromise, sovereign cloud alone is not enough — combine with confidential computing (`confidential-computing-and-tees.md`).
3. **Verify the assessment trail.** Current IRAP report; current EUCS certificate (if EU); current SOC 2 / ISO 27001; current FedRAMP (if US federal-adjacent); cross-jurisdiction equivalencies.
4. **Procurement-side residual risk acceptance.** Use `security-risk-negotiation.md` §4 risk-acceptance form patterns; the *what would change this decision* field is critical where sovereign cloud is a 2-5x cost premium over commercial cloud — write down the conditions under which the cheaper option becomes acceptable.
5. **Continuous monitoring.** IRAP assessments are point-in-time; EUCS certificates are time-bound; sovereign-cloud architectural commitments can change at the vendor's discretion. Treat the assurance position as a state to monitor, not a property of the vendor relationship.

---

## 14. Cross-references

- For the AU privacy foundation (APP 8, NDB, 2024 amendments) underpinning every vendor decision, see `australian-privacy-landscape.md`.
- For the AU financial-services regulatory frame (CPS 230, CPS 231, AML/CTF, NCCP), see `financial-services-regulatory-frame.md`.
- For identity-document handling vendors (DVS gateway providers; OCR / KYC providers; biometric vendors), see `identity-document-handling.md` §§2, 5.
- For AI / ML vendor relationships (LLM providers as material service providers), see `regulated-ai-decisioning.md` §6.
- For PIA process applied to vendor changes, see `oaic-pia-process.md`.
- For incidents — Latitude / DXC 2023; Medibank / contractor 2022; HWL Ebsworth 2023 — see `au-regulated-industry-case-studies.md`.
- For software supply chain (distinct from vendor data sharing), see `dependency-and-registry-threats.md`, `container-supply-chain.md`, `supply-chain-frameworks.md`, `cicd-case-studies.md`.
- For seam reviews and multi-squad coordination patterns applied to vendor seams, see `multi-squad-coordination.md` §3.
- For continuous TM cadence including vendor-monitoring activity, see `continuous-threat-modelling.md` §3.
- For risk acceptance and vendor-related residual risk, see `security-risk-negotiation.md`.
- For STRIDE applied to the vendor data-flow DFD, see `stride.md`.
- For Manifesto principle 8 (supply-chain transparency), see `threat-modelling-manifesto-and-maturity.md` §1.4.
