# Medical device cybersecurity

> Sources (all retrieved 2026-05-26): FDA *Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions* (final guidance issued February 2026, superseding the 27 June 2025 final, which superseded the 27 September 2023 final; docket FDA-2021-D-1158; `fda.gov/media/119933/download` — retrieved 2026-09-16); IEC 62304:2006/A1:2015 *Medical device software — Software life cycle processes* and IEC 62304 Edition 2 in progress; IEC 81001-5-1:2021 *Health software and health IT systems safety, effectiveness and security — Part 5-1: Security — Activities in the product life cycle*; IMDRF *Software as a Medical Device: Possible Framework for Risk Categorization* and IMDRF/SaMD WG/N81 (January 2025); TGA SaMD guidance (August 2025; `tga.gov.au/regulation-software-medical-device`); MDIC *Medical Device Cybersecurity* playbooks; MITRE *Medical Device Cybersecurity Regional Incident Preparedness and Response Playbook*.

<!-- Audited 2026-05-26: new reference file added per GitHub feature request #13 (Disposition 7A in the issue #8 triage). Closes the medical-device-cybersecurity gap deferred from issue #5 (hardware/firmware/embedded). All canonical sources retrieved 2026-05-26. -->
<!-- Audited 2026-09-16: first full audit. FDA premarket cybersecurity guidance citation corrected — the file cited the September 2023 final; FDA has since issued a June 2025 final and then a February 2026 final retitled "Quality Management System Considerations..." (fda.gov/regulatory-information/search-fda-guidance-documents/cybersecurity-medical-devices-quality-management-system-considerations-and-content-premarket, retrieved 2026-09-16; page states it supersedes the 27 June 2025 final). Same media ID 119933. IEC 81001-5-1:2021, IMDRF N81 (Jan 2025) and TGA SaMD guidance (Aug 2025) unchanged; IEC 62304 Ed. 2 status not re-verified. -->

This file is the medical device cybersecurity extension. It is the medical-domain complement to `hardware-firmware-embedded.md` (device-level) and `ot-ics-iot-threats.md` (clinical operational systems). Use it when designing:

- Class II / Class III medical devices for FDA submission.
- Software as a Medical Device (SaMD) under TGA, FDA or EU MDR.
- Health-software systems (EHR-adjacent) that meet IEC 81001-5-1 scope.
- Clinical operational systems with medical devices in the data path (HL7 / FHIR / DICOM gateways; infusion-pump networks; imaging modalities).

**Safety-first framing applies, as in `ot-ics-iot-threats.md` §6.** A control that reduces a cyber threat but increases a patient-safety risk is not a mitigation. The IEC 62304 software-safety classification and the IEC 81001-5-1 cybersecurity classification are intentionally distinct; cybersecurity decisions cannot be made in isolation from the safety classification.

## Table of contents

1. When this file applies — scope
2. FDA Premarket Cybersecurity Guidance (February 2026 final; supersedes June 2025 and September 2023)
3. IEC 62304 software life cycle
4. IEC 81001-5-1 security activities
5. IMDRF SaMD risk categorisation framework
6. TGA Australian regulatory overlay
7. Medical-device-specific threats and TM patterns
8. Worked example — an infusion-pump-fleet TM
9. Cross-references

---

## 1. When this file applies — scope

Apply when **any** of the following is in scope:

- A regulated medical device (FDA Class II / III; EU MDR Class IIa / IIb / III; TGA Class IIa / IIb / III / AIMD).
- Software as a Medical Device (SaMD) — software where the medical purpose is the software itself rather than a hardware accessory.
- Health software in the IEC 81001-5-1 scope (broader than regulated medical devices — includes hospital information systems and clinical IT where IEC 80001 risk-management is required).
- Clinical operational systems where medical devices are in the data path (HL7 / FHIR / DICOM integration points).

Do **not** apply for: consumer wellness apps that disclaim medical-device status; healthcare IT systems outside IEC 81001-5-1 scope (where general IT security frames suffice). Match the file to the regulatory scope, not to the marketing claim.

**Two universal medical-device heuristics** (extending the SKILL.md list):

- **MED-1.** *Patient safety overrides cybersecurity.* The IEC 62304 software-safety class C device's safety-critical function is non-negotiable. Cybersecurity controls that introduce delay (TLS handshake), interruption (MFA prompt during an emergency), or modal locking (re-authentication during a procedure) must be evaluated against the safety case before deployment.
- **MED-2.** *Maintain post-market cybersecurity for the device's full clinical lifetime.* Medical devices remain in clinical use for 10-15 years after end-of-sale; cybersecurity support obligations extend to the clinical end-of-life, not the manufacturer's commercial end-of-life. FDA 524B(d) and IEC 81001-5-1 §6.2 codify this.

---

## 2. FDA Premarket Cybersecurity Guidance (February 2026 final)

`fda.gov/media/119933/download` — *Cybersecurity in Medical Devices: Quality Management System Considerations and Content of Premarket Submissions*. The current final guidance was issued in **February 2026** and supersedes the **27 June 2025** final, which in turn superseded the **27 September 2023** final (the first version to implement Section 524B) and the 2014 / 2018 guidances. Codifies expectations for premarket submissions (510(k), De Novo, PMA, HDE) for devices with cybersecurity considerations. The FDA re-uses media ID 119933 for each revision, so a saved PDF is not evidence of currency — check the issue date on the cover page.

<!-- Audited 2026-05-26: FDA Premarket Cybersecurity Guidance verified at fda.gov/media/119933/download, finalised 27 September 2023. Section 524B(d) PATCH Act of 2022 background noted. -->
<!-- Audited 2026-09-16: citation corrected from the September 2023 final to the February 2026 final ("Quality Management System Considerations..."), which supersedes the 27 June 2025 final; the June 2025 revision finalised the March 2024 draft and added Section VII (Section 524B cyber-device recommendations); the February 2026 revision retitled the guidance to align with the Quality Management System Regulation (21 CFR Part 820 as amended, effective 2 February 2026). Retrieved 2026-09-16 from the FDA guidance page (docket FDA-2021-D-1158). The submission-component list below was not rewritten — verify against the current PDF before relying on any single item. -->

**Revision history that matters for a submission today.**

- **September 2023** — first final to address Section 524B "cyber devices"; introduced the SBOM, post-market plan and update-procedure expectations in the list below.
- **27 June 2025** — finalised the March 2024 draft; added **Section VII** consolidating the Section 524B(b) recommendations (cyber-device definition, the 524B(b)(1)–(3) elements: post-market plan, reasonable assurance of cybersecurity, SBOM) and updated the premarket-documentation recommendations.
- **February 2026** — retitled *Quality Management System Considerations* to align with the Quality Management System Regulation (QMSR) that replaced the Quality System Regulation on 2 February 2026 and incorporates ISO 13485:2016 by reference. Substantive premarket content carried forward; the quality-system integration language in this section should be read against the QMSR, not 21 CFR Part 820 as it stood in 2023.

### Required submission components

Premarket submissions for cyber devices (per FDA Section 524B(d) of the FD&C Act, established by the 2022 PATCH Act) must include:

- **Plan to monitor, identify and address post-market cybersecurity vulnerabilities.** The post-market monitoring plan is itself a submission item — not a deferred commitment.
- **Procedures to release updates and patches** on a regular cycle and out-of-cycle for critical vulnerabilities.
- **Software Bill of Materials (SBOM).** Commercial, open-source and off-the-shelf software components. Cross-reference `supply-chain-frameworks.md` §4 for the SBOM format guidance (SPDX / CycloneDX) and §4a for VEX as the exploitability companion.
- **Cybersecurity risk management documentation.** Threat model; cybersecurity risk assessment; identification of known vulnerabilities (with CISA KEV catalogue cross-reference); cybersecurity testing.
- **Security architecture views** — context, multi-patient harm view, updateability and patchability, security use cases.
- **Cybersecurity testing artefacts** — vulnerability scanning; penetration testing; software composition analysis; static and dynamic application security testing.
- **Cybersecurity labelling** — what the user needs to know to operate the device securely (default credentials, network requirements, supported update channel, end-of-support date).

### Quality System integration

The guidance integrates cybersecurity into the quality management system under 21 CFR Part 820 — since 2 February 2026 the **Quality Management System Regulation (QMSR)**, which incorporates ISO 13485:2016 by reference and replaced the earlier Quality System Regulation — design controls, risk management, complaint handling, corrective and preventive action (CAPA). Cybersecurity findings flow into the same quality-system trails as safety findings. A manufacturer already holding ISO 13485 certification maps the cybersecurity activities onto the existing QMS clauses rather than onto the legacy QSR subparts. <!-- Audited 2026-09-16: QSR → QMSR (effective 2 Feb 2026) reflected; the February 2026 guidance retitle follows this change. -->

### Approach to threat modelling

The guidance is explicit that **threat modelling is expected** as part of the cybersecurity submission — the threat model is one of the *Security Architecture Views* required content elements. The choice of methodology is not prescribed; STRIDE, PASTA, LINDDUN (for SaMD with PII) and combinations are all acceptable. The skill's default (STRIDE + supporting extensions; see SKILL.md) is fully compatible.

---

## 3. IEC 62304 software life cycle

IEC 62304:2006/A1:2015 — *Medical device software — Software life cycle processes*. The dominant standard for medical-device software development; cited in FDA, EU MDR, TGA, Health Canada, and Japanese PMDA regulatory frameworks. **IEC 62304 Edition 2** is in development at retrieval; major change is a move from three software safety classes (A / B / C) to two software-process-rigour levels (Level I / Level II) to align with IEC 81001-5-1's two-level cybersecurity scheme. [Audit note 2026-09-16: Edition 2 publication status not re-verified this pass (IEC text paywalled); Edition 1 + A1:2015 remains the edition cited by FDA, TGA and EU MDR recognised-standards lists as far as this audit could determine. Re-check `iec.ch` at the next audit.]

### Current (Edition 1) software safety classes

- **Class A** — No injury or damage to health is possible. *Lowest rigour.*
- **Class B** — Injury is possible, but not serious. *Moderate rigour.*
- **Class C** — Death or serious injury is possible. *Highest rigour.*

The classification flows from the safety risk-management analysis (per ISO 14971); software that mitigates a hazard or whose failure could contribute to a hazardous situation cannot be Class A.

### Lifecycle process areas

IEC 62304 organises requirements into eight process areas:

1. Software development planning.
2. Software requirements analysis.
3. Software architectural design.
4. Software detailed design.
5. Software unit implementation and verification.
6. Software integration and integration testing.
7. Software system testing.
8. Software release.

Plus three supporting processes:

- Software risk management process.
- Software configuration management process.
- Software problem resolution process.

For threat-modelling, the relevant interactions are:

- **Software architectural design** — the threat model is anchored here; the DFD is part of the architecture description.
- **Software risk management** — cybersecurity risks flow into the same risk-management process as safety risks (in alignment with IEC 81001-5-1 — see §4).
- **Software problem resolution** — post-market vulnerabilities flow into the problem-resolution process; CAPA is the closure.

---

## 4. IEC 81001-5-1 security activities

IEC 81001-5-1:2021 — *Health software and health IT systems safety, effectiveness and security — Part 5-1: Security — Activities in the product life cycle*. The cybersecurity counterpart to IEC 62304's safety frame. Harmonises with IEC 62304 Edition 2's two-level scheme. Adopted by FDA, EU MDR, TGA as a recognised consensus standard.

### Two security classes

- **Security Level I** — Low security risk; standard security activities.
- **Security Level II** — Elevated security risk; full security-activity set including threat modelling, secure design review, secure coding practices, vulnerability disclosure, post-market vulnerability handling.

The Security Level is determined by the security risk assessment, not by the IEC 62304 safety class. A safety-Class A device can be Security Level II (e.g. a remote-update channel for any device class carries security risk regardless of safety class).

### Security activities across the lifecycle

IEC 81001-5-1 specifies security activities for each lifecycle phase:

- **Concept** — security risk assessment; security requirements.
- **Development** — secure design; threat modelling; secure coding; static / dynamic security testing.
- **Pre-release** — penetration testing; vulnerability scanning; cybersecurity test report.
- **Post-release** — vulnerability handling; security update mechanism; coordinated disclosure programme; security update management; end-of-support communication.

### Threat-modelling expectation

IEC 81001-5-1 §5.4.2 explicitly requires threat modelling as a development-phase activity for Security Level II products. The methodology is not prescribed; the output is required (the threat model, the risks, the mitigations, the residual risks accepted).

---

## 5. IMDRF SaMD risk categorisation framework

International Medical Device Regulators Forum (IMDRF) publishes the cross-jurisdictional SaMD framework — adopted by TGA, FDA, Health Canada, EU and Japanese regulators as the common SaMD categorisation basis.

### IMDRF SaMD characterisation (two factors)

SaMD is characterised by two factors:

- **Significance of information provided by the SaMD to the healthcare decision** — *treat or diagnose*, *drive clinical management*, or *inform clinical management*.
- **State of healthcare situation or condition** — *critical*, *serious*, or *non-serious*.

These factors combine into four risk categories (lowest to highest): **I, II, III, IV**.

### IMDRF documents in scope

- *SaMD: Possible Framework for Risk Categorization and Corresponding Considerations* (2014) — the original categorisation framework.
- *SaMD: Quality Management System* (2015) — QMS specific to SaMD.
- *SaMD: Clinical Evaluation* (2017).
- **IMDRF/SaMD WG/N81 (January 2025)** — Software-Specific Risk characterisation supplementing the 2014 framework; applies regardless of software technology and platform.

For threat modelling, the SaMD risk category drives the rigour of the cybersecurity programme — IV-category SaMD demands the most thorough threat modelling, post-market monitoring, and disclosure programme. Cross-reference `risk-and-tradeoffs.md` §5 for the bug-bar discipline; SaMD risk category drives where the bar sits.

---

## 6. TGA Australian regulatory overlay

The Therapeutic Goods Administration (TGA) regulates medical devices in Australia. Cybersecurity expectations align with FDA / EU MDR practice with AU-specific overlays.

### TGA SaMD guidance (August 2025)

`tga.gov.au/regulation-software-medical-device` — comprehensive SaMD guidance published August 2025. Key elements:

- **Classification aligned with IMDRF** — uses the IMDRF SaMD risk categorisation.
- **Required documentation** — clinical justification, risk management, cybersecurity, lifecycle processes.
- **AI / adaptive algorithm focus** — strong emphasis on AI / ML SaMD; ties to NIST AI RMF and Australia's Voluntary AI Safety Standard. Cross-reference `ai-governance-and-requirements.md` and `regulated-ai-decisioning.md`.
- **Cybersecurity** — IEC 81001-5-1 is a recognised consensus standard for SaMD cybersecurity activities.

### TGA post-market vigilance

- **Adverse-event reporting** — cybersecurity incidents that affect device safety must be reported under the *Therapeutic Goods Act 1989* mandatory reporting requirements.
- **Recall management** — cybersecurity-driven recall (e.g. for an actively exploited vulnerability) follows the TGA recall framework.

### AU privacy overlay

For SaMD that handles health information, the Privacy Act 1988 health-information provisions and state health-records legislation apply (Victoria *Health Records Act 2001*; NSW *Health Records and Information Privacy Act 2002*; ACT *Health Records (Privacy and Access) Act 1997*). Cross-reference `australian-privacy-landscape.md`.

### Cyber-incident reporting under SOCI

Critical healthcare infrastructure (where the medical device sits within a designated SOCI asset class) carries cyber-incident reporting obligations per the SOCI Act 2018. Cross-reference `vendor-data-sharing-threats.md` §10 and `ot-ics-iot-threats.md` §8.

---

## 7. Medical-device-specific threats and TM patterns

Six threat classes drive the bulk of medical-device-specific TM work:

### 7.1 Clinical workflow disruption

A cybersecurity event that causes the device to fail, lock out clinicians, or display incorrect information disrupts patient care. Threat-model the clinical workflow as part of the DFD: which device functions are time-critical (alarm, infusion-rate change, defibrillation); which require clinician credentials; which involve modal locking that would be unsafe during an emergency.

Pattern: avoid security controls that introduce modal locking on time-critical functions. The Oldsmar 2021 incident (`ot-ics-iot-threats.md` §9.6) is the closest analogue — the operator-in-the-loop saved the situation; medical devices may not have that operator latency budget.

### 7.2 Infusion-pump-class device tampering

Networked infusion pumps and similar drug-delivery devices are the canonical high-impact threat target. Threats include: dose-rate tampering; library-server compromise that pushes malicious drug-library updates; remote-access exposure of pump management interfaces. Threat-model the drug-library distribution as a software supply chain (cross-reference `supply-chain-frameworks.md`).

### 7.3 Imaging modality compromise

CT, MRI, ultrasound, X-ray modalities run on long-lifecycle embedded operating systems (often Windows 7 / Windows 10 IoT LTSC) with DICOM network protocols. Threats: unauthorised image access; image tampering (DICOM image manipulation; clinical decisions made on tampered images); modality used as a network beachhead into the hospital domain. Cross-reference `hardware-firmware-embedded.md` §1 (embedded device with extended lifecycle).

### 7.4 EHR / HL7 / FHIR integration

Medical devices that integrate with electronic health records via HL7 v2, HL7 FHIR, or HL7 CDA face injection threats at the integration boundary. Threat-model the integration as an API surface (`api-security-overview.md`); FHIR is a REST API.

### 7.5 Connected-implant remote-access compromise

Implantable cardioverter-defibrillators, pacemakers, insulin pumps, neurostimulators with telemetry and remote-programming interfaces. The St. Jude / Abbott Merlin@home vulnerabilities (2016-2017) and the Medtronic CareLink / 2090 disclosures (2018-2019) are the canonical historical incidents. Threat-model the telemetry channel and the programmer-device authentication.

### 7.6 Cybersecurity-driven device end-of-support

A device that cannot be patched is a hazard. Threat-model the lifecycle end-of-support — when does support end, what is the communicated clinical end-of-life, what is the migration plan for clinical sites with the device deployed. FDA Section 524B(d) and IEC 81001-5-1 §6.2 codify this; the TM artefact is the end-of-support plan.

---

## 8. Worked example — an infusion-pump-fleet TM

A networked smart-infusion-pump platform: pumps in patient rooms, a wireless network, a drug-library server, an EHR-integration gateway (HL7), and a cloud-fleet-management plane.

**DFD elements:**

- **External entities** — clinicians (patient room), drug-library administrator (pharmacy), EHR system, cloud-fleet-management operator.
- **Processes** — pump firmware, drug-library server, EHR-integration gateway, fleet-management cloud service.
- **Data stores** — pump local drug library, server master library, EHR medication orders, audit-log store.
- **Data flows** — drug-library update (server → pump); medication order (EHR → pump); audit log (pump → server → cloud); pump status (pump → cloud-management plane).

**Trust boundaries:**

- Around each pump (the safety-critical embedded device).
- Around the drug-library server (high-value asset; tampering threatens many patients).
- Between the hospital network and the cloud-management plane.
- Around the EHR integration (medication-order injection vector).

**STRIDE pass (selected threats):**

- **S (Spoofing)** — counterfeit pump identity on the hospital wireless; spoofed drug-library server; spoofed EHR system.
- **T (Tampering)** — drug-library tampering (most impactful single threat — library applies to many pumps); medication-order tampering; firmware tampering.
- **R (Repudiation)** — no audit trail of who configured the library; no audit of medication-order changes.
- **I (Information disclosure)** — patient medication data; clinician credentials.
- **D (Denial of service)** — pump network flood; library-server unavailability degrading new pumps to a safe default.
- **E (Elevation of privilege)** — clinician credential cache abuse; library-admin credential reuse.

**Safety override (MED-1).** Any proposed mitigation that delays dose-rate change beyond clinical-protocol time budget is rejected. The drug-library tamper detection must not cause the pump to lock out during active dosing; it must alert and continue.

**End-of-support (MED-2).** The migration plan from current to next-generation pump must include clinical-site cutover; the cybersecurity end-of-support date and the clinical end-of-life date are both documented and committed.

**Regulatory artefacts.**

- FDA premarket submission cybersecurity components per §2.
- IEC 81001-5-1 Security Level II activities — threat modelling, secure design, vulnerability handling, coordinated disclosure programme.
- TGA SaMD overlay applied where the device's software is itself a SaMD (drug-library decision support).
- HL7 / FHIR integration treated per the API extension in addition.

---

## 9. Cross-references

- **For embedded device-level concerns (firmware, secure boot, JTAG, physical attacks)** — `hardware-firmware-embedded.md`.
- **For clinical operational systems with medical devices in the data path (HL7 / FHIR / DICOM gateways; building automation in hospitals)** — `ot-ics-iot-threats.md`.
- **For API security applied to FHIR REST APIs and HL7 v2 over TCP** — `api-security-overview.md` and `rest-api-design-threats.md`.
- **For SBOM, VEX and CSAF — FDA Premarket Guidance requires SBOM** — `supply-chain-frameworks.md` §§4-4b.
- **For AU privacy frame applied to health information** — `australian-privacy-landscape.md`.
- **For SaMD with AI / adaptive algorithms** — `ai-governance-and-requirements.md` and `regulated-ai-decisioning.md`; for AI-specific threats see the AI/ML extension family (refs 21-30 in SKILL.md).
- **For risk management and bug-bar discipline driven by SaMD category and IEC 62304 safety class** — `risk-and-tradeoffs.md`.
- **For the safety-override principle that applies in medical devices the same way it applies in OT** — `ot-ics-iot-threats.md` §6.
