# Automotive cybersecurity

> Sources (all retrieved 2026-05-26): ISO/SAE 21434:2021 *Road vehicles — Cybersecurity engineering*; UN Regulation No. 155 (UNECE WP.29; in force July 2022 for new vehicle types, all new vehicles from July 2024); UN Regulation No. 156 (Software Update Management System; in force 2022); SAE J3061 (historical predecessor); ENISA *Good practices for the security of smart cars* (current edition); ASRG (Automotive Security Research Group) public materials; Uptane (cross-referenced from `hardware-firmware-embedded.md` §6.2).

<!-- Audited 2026-05-26: new reference file added per GitHub feature request #14 (Disposition 6A in the issue #8 triage). Closes the automotive cybersecurity gap deferred from issue #5 (hardware/firmware/embedded). All canonical sources retrieved 2026-05-26. -->
<!-- Audited 2026-09-16: first full audit — light pass. ISO/SAE 21434:2021 remains the current edition (entered ISO systematic review 15 July 2026 — no new edition); UN R155 / R156 — amendment proposals in progress at GRVA / TFCS through 2026 but no new series of amendments adopted (globalautoregs.com/rules/226 shows the 01 series plus interpretation documents up to ECE/TRANS/WP.29/2023/45, retrieved 2026-09-16); SAE J3061, ENISA smart-car good practices, Uptane carried forward unchanged. No adopted-text changes made. -->

This file is the automotive-cybersecurity extension. UN R155 makes a Cybersecurity Management System (CSMS) mandatory for vehicle type approval in 60+ contracting parties (EU, UK, Japan, South Korea, Australia, others) since July 2022 for new types and **July 2024 for all new vehicles produced and sold**. ISO/SAE 21434 is the dominant standard for the engineering activities the regulation expects. TARA (Threat Analysis and Risk Assessment) is automotive's own methodology — substantively distinct from STRIDE though not incompatible with it.

**Apply this file** when designing an automotive electronic control unit (ECU); a vehicle telematics or infotainment unit; a V2X / V2I / V2N communication stack; an automotive OTA update channel; an aftermarket connected-vehicle product; or when scoping a manufacturer's CSMS submission. **Safety-first framing applies** — see `ot-ics-iot-threats.md` §6 (safety-override property) — automotive ISO 26262 (functional safety) is a parallel regime; cybersecurity decisions cannot violate safety constraints.

## Table of contents

1. When this file applies — scope
2. ISO/SAE 21434 cybersecurity engineering lifecycle
3. TARA — Threat Analysis and Risk Assessment process
4. UN R155 — CSMS and type approval
5. UN R156 — Software Update Management System (SUMS)
6. In-vehicle threat model (ECUs, CAN/Ethernet, IVI, telematics, V2X)
7. Aftermarket and supply chain
8. Worked example — a connected ECU with OTA update
9. Cross-references

---

## 1. When this file applies — scope

Apply when **any** of the following is in scope:

- A vehicle ECU (electronic control unit) — body, powertrain, chassis, ADAS, infotainment, telematics, gateway.
- A vehicle OTA update channel; a SUMS submission for UN R156 type approval.
- A vehicle CSMS organisational submission for UN R155 type approval.
- A V2X / C-V2X / DSRC stack; vehicle-to-infrastructure or vehicle-to-cloud back-end communication.
- An aftermarket connected-vehicle product (dongles; ELDs; insurance telematics; fleet-management retrofits).
- A supply-chain automotive component subject to ISO/SAE 21434 supplier requirements (Tier-1, Tier-2 suppliers; semiconductor vendors; system integrators).

Two universal automotive heuristics (extending the SKILL.md list):

- **AUTO-1.** *Functional safety (ISO 26262) and cybersecurity (ISO/SAE 21434) are parallel regimes; cybersecurity controls must respect the ASIL of the function they touch.* A control that introduces latency in an ASIL-D control loop is not a control — the safety case rules. Cross-reference `ot-ics-iot-threats.md` §6 and `medical-device-cybersecurity.md` §1.
- **AUTO-2.** *The CSMS is an organisational property, not a per-vehicle property; the type-approval grant is per-vehicle.* The TM submission for UN R155 type approval requires both the organisational evidence (CSMS) and the vehicle-level evidence (TARA outputs, mitigations, residual risk). Both must be current.

---

## 2. ISO/SAE 21434 cybersecurity engineering lifecycle

ISO/SAE 21434:2021 — *Road vehicles — Cybersecurity engineering*. Joint ISO and SAE publication. Replaces the earlier SAE J3061 (2016, retired). Recognised consensus standard for UN R155 compliance in most contracting parties.

[Audit note 2026-09-16: ISO/SAE 21434:2021 entered ISO *systematic review* on 15 July 2026 — the periodic confirm / revise / withdraw ballot, and the first formal step toward a possible second edition. No new edition or amendment is published; the 2021 text (including the Clause 15 TARA steps and the informative Annex E CALs below) remains current. Re-check `iso.org/standard/70918.html` at the next audit; if a revision is opened, expect the CAL material to be the most likely area of change.]

The standard organises cybersecurity engineering across the vehicle lifecycle:

- **Concept phase** — TARA (§3); item definition; cybersecurity goals; cybersecurity concept.
- **Product development phase** — security requirements; secure design (cybersecurity architecture); secure implementation; cybersecurity verification and validation.
- **Cybersecurity validation phase** — final pre-release evidence that the goals are met.
- **Operations and maintenance phase** — vulnerability management; incident response; post-market monitoring.
- **End of cybersecurity support** — explicit communication; end-of-life security obligations.
- **Decommissioning** — end-of-vehicle cybersecurity considerations.

Plus organisation-wide processes:

- **Cybersecurity culture** — workforce training; competency management.
- **Management** of cybersecurity activities — governance; roles and responsibilities.
- **Distributed cybersecurity activities** — supplier interface requirements; cybersecurity interface agreement (CIA) between OEM and Tier-1 supplier.

For threat-modelling, the dominant interaction is Clauses 8 (Continual Cybersecurity Activities) and 15 (TARA) — TARA is the activity that produces the bulk of design-time TM artefacts. Clauses 10 (Concept), 11 (Product Development), and 13 (Cybersecurity Validation) consume TARA outputs.

---

## 3. TARA — Threat Analysis and Risk Assessment process

ISO/SAE 21434 Clause 15 specifies the TARA process. TARA is the canonical automotive TM methodology; it differs from STRIDE in the risk-quantification approach (impact rating; attack feasibility rating; explicit risk-determination matrix).

### TARA process steps

ISO/SAE 21434 Clause 15 defines the TARA process in seven steps:

1. **Asset identification** — Identify cybersecurity assets (item, data, functions). Each asset has cybersecurity properties (confidentiality, integrity, availability, authenticity) that, if violated, harm a stakeholder.
2. **Threat scenario identification** — For each asset and cybersecurity property, identify how the property could be violated. Threat scenarios describe *what the threat would mean for the stakeholder*, not the technical attack path.
3. **Impact rating** — For each threat scenario, rate the impact across four damage categories: **Safety**, **Financial**, **Operational**, **Privacy** (SFOP). Each rated on a scale (typically Negligible / Moderate / Major / Severe).
4. **Attack path analysis** — For each threat scenario, identify one or more attack paths (sequences of attack steps) that achieve the scenario. Cross-references to ATT&CK and CAPEC are common.
5. **Attack feasibility rating** — For each attack path, rate the feasibility on factors including elapsed time, specialist expertise, knowledge of the item, window of opportunity, and equipment. Multiple feasibility-rating schemes are allowed; CVSS-derived and attack-potential-derived schemes dominate.
6. **Risk determination** — Combine impact and attack feasibility per a documented matrix to assign a risk value (typically 1–5).
7. **Risk treatment decision** — For each risk: *Avoiding* (remove the asset / function), *Reducing* (apply controls), *Sharing* (transfer; e.g. via supplier contract), *Retaining* (accept). Cross-reference `risk-and-tradeoffs.md` §1 — the five risk strategies map closely.

### How TARA compares to STRIDE

- **STRIDE** is per-element threat elicitation; TARA is per-asset risk analysis. The two can co-exist — STRIDE produces threat scenarios; TARA structures the risk rating.
- **STRIDE** does not natively address SFOP impact categorisation; TARA does.
- **STRIDE** scales to broader-than-automotive systems; TARA is automotive-specific.

Practitioners commonly use STRIDE-driven elicitation feeding into the TARA framework for the rating and treatment.

### Cybersecurity Assurance Levels (CALs)

ISO/SAE 21434 Annex E discusses Cybersecurity Assurance Levels (CALs) — analogous to SIL / ASIL in functional safety. CALs are informative (not normative) in the 2021 edition; the OEM and Tier-1 negotiate CAL claims per component as part of the cybersecurity interface agreement.

---

## 4. UN R155 — CSMS and type approval

UN Regulation No. 155 (UNECE WP.29). In force for new vehicle types since **July 2022**; mandatory for all new vehicles produced and sold from **July 2024** in 60+ contracting parties (EU, UK, Japan, South Korea, Australia, others). No new vehicle can be registered in R155 contracting parties without a valid CSMS certificate and vehicle-level cybersecurity type approval.

<!-- Audited 2026-05-26: UN R155 status verified per UNECE WP.29 / EUR-Lex OJ L 2025 5, retrieved 2026-05-26. Two-tier compliance: organisational CSMS Certificate of Compliance + per-vehicle-type cybersecurity type approval. -->

[Audit note 2026-09-16: UN R155 and R156 are in an active amendment cycle — proposals tabled for GRVA-26 (May 2026) and further Task Force on Cyber Security and OTA (TFCS) proposals in July 2026 — but **no new series of amendments has been adopted** as of this audit; `globalautoregs.com/rules/226` lists the 01 series of amendments plus interpretation documents up to ECE/TRANS/WP.29/2023/45 (mutual recognition of CSMS Certificates of Compliance between Contracting Parties' Approval Authorities). The dates, two-tier structure and Annex 5 content in this section are unchanged. Re-check WP.29 adoption status at the next audit before citing any post-2023 amendment.]

### Two-tier compliance structure

R155 operates on two levels:

1. **CSMS Certificate of Compliance** — organisational. The manufacturer demonstrates to the type-approval authority that the organisation has adequate cybersecurity processes, governance, and capabilities. Valid for three years; renewable.
2. **Vehicle-type cybersecurity type approval** — per-vehicle-type. The manufacturer applies the CSMS to a specific vehicle type, produces the TARA-based evidence, demonstrates that cybersecurity risks are addressed, and obtains the cybersecurity type approval.

### CSMS Annex requirements

R155 Annex 5 specifies what the CSMS must address. Process areas include:

- Cybersecurity governance.
- Cybersecurity risk management (organisation-wide).
- Cybersecurity activities across the vehicle lifecycle (design, production, post-production).
- Cybersecurity monitoring (post-production threat-intelligence; vulnerability monitoring).
- Cybersecurity response (incident response; coordinated disclosure).
- Supplier interface management.

### Vehicle-type evidence

For each vehicle type, the manufacturer must demonstrate:

- TARA-based identification and assessment of cybersecurity risks.
- Mitigations implemented for each risk above the acceptance threshold.
- Residual risk accepted and documented.
- Vehicle-level testing demonstrating that the cybersecurity goals are met.

### Cascading supply-chain impact

R155 obligates the manufacturer (OEM), but the obligations cascade through the supply chain via the cybersecurity interface agreement (CIA) between the OEM and Tier-1 / Tier-2 suppliers. Suppliers without an ISO/SAE 21434 process cannot meet OEM expectations and will be deselected from new programmes.

---

## 5. UN R156 — Software Update Management System (SUMS)

UN Regulation No. 156. In force since 2022; dual certification with R155 is required for type approval.

R156 establishes minimum requirements for the Software Update Management System (SUMS). The SUMS demonstrates that vehicle software updates are carried out safely, functionally, traceably, and compliantly. Key obligations:

- **OTA updates execute only under safe conditions** — stationary; sufficient battery; key off where required.
- **Recovery mechanism in case of update failure** — typically A/B partition; rollback to known-good; bricking is non-acceptable.
- **User notification** — clear information about what changed and why.
- **Traceability** — every update tied to a documented decision, an approval, and a verifiable artefact.
- **Three-year SUMS certificate renewal cadence**.

### Connection to Uptane

The Uptane framework (`hardware-firmware-embedded.md` §6.2) is the dominant open-source SUMS-compatible technical implementation. Uptane provides the cryptographic-attestation and rollback-resistance properties that R156 demands. Most production automotive OTA systems implement an Uptane-compatible or proprietary equivalent.

### Connection to general firmware-update patterns

Cross-reference `hardware-firmware-embedded.md` §6 for the broader firmware-update lifecycle (NIST SP 800-147 / 800-193; TUF; SUIT RFC 9019). The automotive-specific overlay is the safety-condition gating (only when stationary; only with sufficient battery), the recovery mechanism, and the user-notification requirement.

---

## 6. In-vehicle threat model (ECUs, CAN/Ethernet, IVI, telematics, V2X)

The in-vehicle threat model has multiple distinct subsystems that interact through automotive-specific buses and gateways.

### 6.1 ECUs and their gateway

A modern passenger vehicle contains 50-150+ ECUs. The gateway ECU brokers traffic between domains (powertrain, body, ADAS, infotainment, telematics). Threats include:

- Compromise of a low-trust ECU (e.g. tyre-pressure monitoring) pivoting to a higher-trust domain (e.g. brake control) via gateway misconfiguration.
- Privilege escalation from the IVI (richest software stack; most internet exposure) into the CAN bus.

### 6.2 Vehicle buses

- **CAN / CAN-FD** — the dominant in-vehicle bus. *Designed without authentication.* Any node on the bus can transmit any message; spoofing is trivial without secure-onboard-communication (SecOC) overlays. Threat-model every ECU on the CAN as fully-trusting other ECUs unless SecOC is deployed.
- **LIN** — lower-cost variant; same lack of authentication.
- **FlexRay** — time-triggered; safety-critical use cases; same authentication gap.
- **Automotive Ethernet** — modern; BroadR-Reach / 100BASE-T1 / 1000BASE-T1 physical layer; supports IP / TCP / TLS where the OEM chooses to use it. The migration from CAN to Ethernet is gradual and partial.

Cross-reference the OT/ICS heuristic on unauthenticated protocols (`ot-ics-iot-threats.md` §10, OT-3) — the automotive analogue holds.

### 6.3 In-Vehicle Infotainment (IVI)

The IVI is the largest software stack in the vehicle (often Android Automotive, Linux, QNX). Internet-facing via cellular / Wi-Fi / Bluetooth. Apps; voice assistants; navigation. Threats: app-supply-chain compromise; remote IVI exploitation; Bluetooth / Wi-Fi attack surface; voice-assistant injection.

### 6.4 Telematics Control Unit (TCU)

The TCU is the vehicle's persistent cellular connection — eCall, fleet telematics, OTA control plane, V2N. The TCU is **the highest-value remote attack target** in the vehicle; it is the bridge from outside-vehicle adversaries to in-vehicle systems.

### 6.5 V2X / C-V2X / DSRC

Vehicle-to-everything communications (DSRC at 5.9 GHz historically; C-V2X over LTE / 5G NR sidelink increasingly dominant). Public-key-infrastructure (SCMS in the US; ETSI EU PKI in the EU) for message authentication. Threats: PKI compromise; misbehaviour detection failures; replay; rogue actor injection of false safety messages.

### 6.6 ADAS sensors

LIDAR, radar, camera, ultrasonic. Adversarial attacks on perception (cross-reference `adversarial-ml-attacks.md` for ML evasion in ADAS perception); sensor-spoofing; jamming. The cybersecurity / functional-safety overlap is densest here — ADAS perception failures can cause safety incidents directly.

---

## 7. Aftermarket and supply chain

Aftermarket connected-vehicle products (OBD-II dongles, insurance telematics, fleet trackers, ELDs) are a separate threat surface — typically lower assurance than OEM systems, but with broad CAN access via OBD-II. Threats: aftermarket-device cellular-backend compromise giving CAN access to many vehicles; supply-chain compromise of the aftermarket device.

The OEM supply chain (Tier-1, Tier-2, semiconductor vendors) is governed by ISO/SAE 21434 distributed cybersecurity activities. The cybersecurity interface agreement (CIA) is the contractual artefact; HBOM (`supply-chain-frameworks.md` §4) is the technical artefact.

---

## 8. Worked example — a connected ECU with OTA update

A telematics control unit (TCU) with cellular OTA update capability. ASIL-B safety classification; cybersecurity TARA risk values from 2-4 on a 1-5 scale.

**DFD:**

- **External entities** — OEM cloud OTA service; mobile network operator (cellular); ITS infrastructure (V2I, V2N).
- **Internal entities** — TCU SoC; cellular modem; secure element (key storage); in-vehicle gateway ECU; CAN bus.
- **Data flows** — OTA update package (OEM cloud → TCU); telematics report (TCU → OEM cloud); CAN signals to/from gateway.

**Trust boundaries:**

- Around the secure element (signing-key custody).
- Around the cellular interface (external network → vehicle).
- Around the gateway ECU (TCU → CAN domains).
- Around the OTA control plane on the OEM cloud side.

**TARA (selected threat scenarios):**

- **Asset:** TCU firmware. **Property:** Integrity. **Threat:** Unauthorised firmware substitution. **Impact:** Safety (Major — degraded telematics affects safety functions); Financial (Major); Operational (Major); Privacy (Moderate). **Attack path:** OTA cloud compromise → push of unsigned malicious firmware. **Feasibility:** Low (requires OEM-cloud compromise and signing-key access). **Risk:** 3. **Treatment:** Reduce — signed updates per UN R156; HSM-backed signing; A/B partition recovery; per-ECU pinning.
- **Asset:** CAN signals between TCU and gateway. **Property:** Authenticity. **Threat:** Spoofed CAN frames from compromised TCU. **Impact:** Safety (Severe — affects ASIL-B functions); F/O/P moderate. **Attack path:** TCU code execution → CAN frame injection. **Feasibility:** Moderate (requires code execution on the TCU). **Risk:** 4. **Treatment:** Reduce — SecOC for safety-relevant CAN messages; gateway message-validation; TCU runtime integrity monitoring.
- **Asset:** Cellular telematics data. **Property:** Confidentiality. **Threat:** Cellular intercept. **Impact:** Privacy (Major); Safety (Negligible). **Attack path:** Cellular MITM. **Feasibility:** Moderate. **Risk:** 2. **Treatment:** Reduce — TLS 1.3 to OEM backend; certificate pinning; mutual auth.

**Regulatory artefacts produced.**

- ISO/SAE 21434 Clause 15 TARA report.
- UN R155 vehicle-type cybersecurity submission with the TARA as supporting evidence.
- UN R156 SUMS evidence — signing process, recovery mechanism, user-notification mechanism.
- Cybersecurity interface agreement with the Tier-1 TCU supplier.

---

## 9. Cross-references

- **For embedded device-level concerns (TPM 2.0, secure boot, JTAG, physical attacks, firmware supply chain)** — `hardware-firmware-embedded.md`. The automotive-specific overlay layers on the device-level baseline; Uptane is the SUMS-compatible firmware-update framework noted in `hardware-firmware-embedded.md` §6.2.
- **For OT-side safety-override pattern that automotive's ISO 26262 / ISO/SAE 21434 split mirrors** — `ot-ics-iot-threats.md` §6.
- **For supply-chain frameworks (SBOM, SLSA, in-toto, Sigstore, HBOM) that apply to the ECU build pipeline** — `supply-chain-frameworks.md`.
- **For CI/CD pipeline patterns applied to ECU firmware builds** — `cicd-overview.md`.
- **For ATT&CK and attack-pattern catalogues that TARA's attack-path analysis consumes** — `mitre-attack-cloud-and-containers.md` (cloud and IT side; ATT&CK for ICS where the OEM cloud has industrial-protocol exposure) and `attack-libraries.md` (CAPEC).
- **For adversarial ML attacks against ADAS perception (camera / radar / LIDAR sensor spoofing)** — `adversarial-ml-attacks.md`.
- **For confidential computing in vehicle TEEs (where in-vehicle TEEs are used for attestation or key custody)** — `confidential-computing-and-tees.md`.
- **For risk-strategy framing — TARA's risk-treatment options map closely to the five risk strategies** — `risk-and-tradeoffs.md` §1.
- **For Australian-side regulatory context — automotive falls under TGA / ACCC depending on classification; SOCI Act 2018 covers some transport-sector entities** — `vendor-data-sharing-threats.md` §10 (SOCI), `ot-ics-iot-threats.md` §8.
