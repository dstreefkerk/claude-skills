# OT / ICS / IoT threat modelling

> Sources (all retrieved 2026-05-25): IEC 62443 series — `isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards`; NIST SP 800-82 Rev. 3 (September 2023) — `csrc.nist.gov/pubs/sp/800/82/r3/final`; MITRE ATT&CK for ICS — `attack.mitre.org/matrices/ics/`; Purdue Reference Model via ANSI/ISA-95; Australian Security of Critical Infrastructure Act 2018 (Cth) as amended — `cisc.gov.au/legislation-regulation-and-compliance/soci-act-2018`; AESCSF v2 — `aemo.com.au/initiatives/major-programs/aescsf`; ETSI EN 303 645 (consumer IoT baseline); OWASP IoT Top 10; Dragos public reporting on Industroyer, Industroyer2, Pipedream and FrostyGoop.

<!-- Audited 2026-05-25: new reference file added per GitHub feature request #3. Tier-2 domain gap closed for the 12-year-post-Shostack assessment. All canonical sources retrieved 2026-05-25. -->
<!-- Audited 2026-09-16: first full audit. IEC 62443-4-2:2026 (published May 2026) supersedes the 2019 edition; NIST SP 800-82 Rev. 4 IPD exists (Rev. 3 remains operative); ATT&CK for ICS 12 tactics re-verified verbatim at attack.mitre.org/matrices/ics/ (v19.2 release, retrieved 2026-09-16); ETSI EN 303 645 current version V3.1.3 (2024-09); D3FEND OT extension noted; backlog pointers to issues #4/#5 replaced with the published extension files; Cyber Security Act 2024 Part 2 smart-device standards added. -->

This file is the OT / ICS / IoT extension. The skill's IT-centric baseline (`stride.md`, `processing-and-validation.md`, the cloud-native and API extensions) does not adequately handle systems where **a software change can injure a person, an animal, or the environment**. That is the through-line for everything below.

## Table of contents

1. Why OT/ICS/IoT needs its own lens
2. Purdue Reference Model — levels and trust boundaries
3. IEC 62443 — zones, conduits, and Security Levels (verbatim)
4. MITRE ATT&CK for ICS — 12 tactics verbatim
5. NIST SP 800-82 Rev. 3 (September 2023)
6. OT-specific STRIDE adaptations and the safety override
7. IoT-at-scale patterns (consumer and prosumer)
8. Australian SOCI Act, CIRMP, sector designations, AESCSF
9. Worked incidents — Triton, Industroyer / Industroyer2, Pipedream, Colonial Pipeline, Oldsmar, FrostyGoop
10. OT/ICS/IoT universal heuristics
11. Cross-references

---

## 1. Why OT/ICS/IoT needs its own lens

Five differences from the IT-centric baseline drive everything in this file:

- **Safety property overrides CIA.** In OT, the highest property is *no harm to people, animals, environment, or equipment*. Confidentiality and availability are subordinate. **A control that reduces a cyber threat but increases a safety risk is not a mitigation.** IEC 61511 / ANSI/ISA-84 Safety Instrumented Systems (SIS) exist because safety is a separately-engineered, separately-certified layer.
- **Deterministic real-time constraints.** A control loop running every 100 ms cannot tolerate a 500 ms TLS handshake. Many IT controls (deep packet inspection, in-line scanning, MFA prompts mid-session) are flat-out incompatible with deterministic-availability properties.
- **Decade-long device lifecycle.** A PLC commissioned in 2008 may still be running in 2028. Patch cadences measured in years; firmware that "shipped that way" is the dominant supply position; replacement costs are six-to-eight figures per asset.
- **Air-gap-as-myth.** Every audit since Stuxnet has found that supposedly air-gapped OT networks have inadvertent IT/OT bridges — engineering laptops, vendor remote-support modems, USB removable media, jump hosts, "temporary" RDP exceptions. Threat models that assume the air gap are wrong before they start.
- **Physical-process semantics.** The attacker target is rarely the data; it is **the physical process the system controls**. Triton targeted the SIS to disable a refinery's last-resort protection. FrostyGoop turned a heating system off in winter. The threat model must reason about what the process does, not just what data flows where.

Two universal OT heuristics (extending the SKILL.md list):

- **OT-1.** *In an OT threat model, list the safety functions first.* A safety function (overpressure trip; emergency shut-down; safety interlock) protects people, equipment, or environment. Threats that defeat or degrade a safety function are categorically more serious than threats to availability. See `requirements-cookbook.md` §6 on how this layers with compliance.
- **OT-2.** *Model the IT/OT boundary, not the air gap.* Every OT environment has IT/OT crossings (HMI workstations on the corporate domain, engineering laptops, vendor support, historian replication). Treat the boundary as the most-attacked trust boundary in the system and model it explicitly — the air gap is a control assumption, not a model element.

---

## 2. Purdue Reference Model — levels and trust boundaries

The **Purdue Enterprise Reference Architecture** (Williams 1989; subsumed into ANSI/ISA-95.00.01 — "Enterprise-Control System Integration") is the canonical level model for OT. Use it as the trust-boundary backbone of any OT DFD.

| Purdue Level | Layer | Typical assets | Trust boundary attention |
|---|---|---|---|
| Level 0 | Physical process | Sensors, actuators, motors, valves, the physical plant | Within-zone; cyber-physical boundary |
| Level 1 | Basic control | PLCs, RTUs, IEDs, drives, instruments | Boundary into safety zones; SIS isolation |
| Level 2 | Area supervisory | Local HMIs, SCADA RTUs, local control rooms | Local-network segregation |
| Level 3 | Site operations | Historian, MES, batch records, OEE, scheduling, local production IT | The OT-side of the IT/OT boundary |
| **Level 3.5** | **Industrial DMZ** | **Jump hosts, anti-malware aggregators, historian replication targets, OT patch repository** | **The most-monitored trust boundary in the model** |
| Level 4 | Site business | ERP, APS, financials, planning | The IT-side of the IT/OT boundary |
| (Level 5) | Enterprise / cloud | Corporate cloud, multi-site aggregation | Not in the canonical ISA-95 spec; some extended models add this layer |

<!-- Audited 2026-05-25: Purdue levels 0-4 plus optional 3.5 DMZ per ANSI/ISA-95.00.01; note that "Level 5" is not in the canonical ISA-95 spec — some industry extensions add it for cloud / multi-site contexts. Verified via isa.org/standards-and-publications/isa-standards/isa-95-standard, retrieved 2026-05-25. -->

**How to use in TM.** Draw the DFD with one swim-lane per Purdue level. Trust boundaries on the lane lines. Most attacker movement crosses Level 3.5 (the industrial DMZ) and Level 3 → Level 2 (site IT to local SCADA). The Colonial Pipeline 2021 attacker never reached Level 1 — the IT-side ransomware caused the company to shut down OT *as a precaution*. The Industroyer attacker reached Level 1 and manipulated breakers directly. Both are valid Purdue-level threat-modelling outputs.

**Cross-reference.** For trust-boundary fundamentals see `stride.md` §3; the OT-specific adaptation is that the trust boundary corresponds to a Purdue level transition rather than an organisational or process boundary.

---

## 3. IEC 62443 — zones, conduits, and Security Levels (verbatim)

ISA/IEC 62443 is the canonical industrial-automation cybersecurity standard family, published jointly by ISA and IEC. The most threat-modelling-relevant parts:

- **62443-1-1** — Terminology, concepts and models.
- **62443-3-2** — Security risk assessment for system design. *This is the DFD-analogue.*
- **62443-3-3** — System security requirements and security assurance levels (SL 1-4).
- **62443-4-1** — Secure product-development lifecycle.
- **62443-4-2** — Component security requirements. **Current edition IEC 62443-4-2:2026** (published May 2026), superseding 62443-4-2:2019. The 2026 edition adds mandatory provisions for zero-trust verification at OT/IT gateway components, firmware signature validation, and audit logging of remote configuration changes — component procurement specifications written against the 2019 edition should be re-checked against these.

<!-- Audited 2026-09-16: IEC 62443-4-2:2026 published 2026-05-05, superseding the 2019 edition, per ISA / IEC publisher overview (paywalled; source-verification.md, retrieved 2026-09-16). ISA-TR62443-2-2-2025 also published Dec 2025; parts 1-6, 2-2 and 6-2 under revision. -->

### Zones and conduits — verbatim definitions

<!-- Audited 2026-05-25: zone and conduit definitions paraphrased from IEC 62443-3-2 §3 and §6, verified via isa.org/standards-and-publications/isa-standards/isa-iec-62443-series-of-standards, retrieved 2026-05-25. The four Security Levels are paraphrased from IEC 62443-3-3 §5.4. IEC publications are paywalled; consult the standard directly for normative wording. -->

**Zone.** A logical or physical grouping of assets that share the same security requirements — specifically, the same target Security Level (SL-T). Zones replace the IT concept of *trust zone* in OT — a zone has explicit security requirements, an owner, and an enumeration of contained assets. Zones may nest.

**Conduit.** A logical grouping of communication channels between two or more zones (or, less commonly, within a single zone). Every connection between zones is a conduit. A conduit has its own SL-T, its own owner, and explicit enumeration of allowed traffic.

### The four Security Levels

Each zone and conduit is assigned an SL-T (target Security Level). The four SLs are:

- **SL 1** — Protection against casual or coincidental violation. Generic, unintentional security breaches.
- **SL 2** — Protection against intentional violation using simple means, low resources, generic skills and low motivation.
- **SL 3** — Protection against intentional violation using sophisticated means, moderate resources, IACS-specific skills and moderate motivation.
- **SL 4** — Protection against intentional violation using sophisticated means, extended resources, IACS-specific skills and high motivation.

The SL informs the controls required from IEC 62443-3-3 (system) and IEC 62443-4-2 (component). The SL is the OT analogue of a bug-bar threshold — see `risk-and-tradeoffs.md` §5.

### How zones and conduits map to a DFD

| DFD element | IEC 62443 element |
|---|---|
| Trust boundary | Zone boundary |
| Data flow crossing a trust boundary | Conduit |
| Process / data store inside a trust boundary | Asset inside a zone |
| External entity | Asset outside any zone you own (or asset in a partner-owned zone, connected via a conduit you must trust) |

Run STRIDE on every conduit and on every cross-zone interaction. SL-T mismatches between zones (a high-SL zone reachable through a low-SL conduit) are flagged threats by construction.

---

## 4. MITRE ATT&CK for ICS — 12 tactics verbatim

`attack.mitre.org/matrices/ics/` — the ICS matrix is a sibling of the Enterprise, Mobile, and Cloud matrices, with tactics specific to ICS adversary behaviour. Current matrix retrieved 2026-05-25; re-verified 2026-09-16 (ATT&CK v19.2).

<!-- Audited 2026-05-25: 12 ATT&CK for ICS tactics verbatim with TA IDs per attack.mitre.org/matrices/ics/, retrieved 2026-05-25. Tactic IDs are non-sequential because ICS shares some IDs with the Enterprise matrix. -->
<!-- Audited 2026-09-16: 12 tactics and TA IDs re-verified verbatim against attack.mitre.org/matrices/ics/ (v19.2, retrieved 2026-09-16) — no change. -->

| # | Tactic | TA ID | Lens |
|---|---|---|---|
| 1 | Initial Access | TA0108 | First foothold (often via IT/OT boundary, vendor remote support, removable media) |
| 2 | Execution | TA0104 | Running adversary code on an ICS asset |
| 3 | Persistence | TA0110 | Surviving controller reboots, firmware patches, network resets |
| 4 | Privilege Escalation | TA0111 | Moving to engineering / programming privileges |
| 5 | Evasion | TA0103 | Avoiding ICS-specific defences (operator HMI awareness, alarm aggregators) |
| 6 | Discovery | TA0102 | Mapping the OT network, identifying controllers and field devices |
| 7 | Lateral Movement | TA0109 | Movement within OT (often via engineering workstations, programming software, shared file shares) |
| 8 | Collection | TA0100 | Capturing process data, screenshots, controller programs |
| 9 | Command and Control | TA0101 | Maintaining adversary connectivity (often via IT-side beacons) |
| 10 | Inhibit Response Function | TA0107 | Defeating safety, alarms, operator views — Triton lives here |
| 11 | Impair Process Control | TA0106 | Changing parameters, firmware, programs to manipulate the physical process |
| 12 | Impact | TA0105 | Causing the intended physical-process effect (denial of control, denial of view, loss of safety, manipulation of control) |

**Two tactics are unique to ICS — Inhibit Response Function (TA0107) and Impair Process Control (TA0106).** These categorise attacks against the *safety and process layers*, which the Enterprise matrix does not address. Triton (Trisis) maps almost entirely to TA0107; Industroyer maps to TA0106 and TA0105 jointly.

**How to use in TM.** ATT&CK for ICS is an *elicitation lens*, not a threat list. For each Purdue level transition on the DFD, walk the 12 tactics and ask *"how would an attacker do this here?"*. The Inhibit Response Function and Impair Process Control tactics force the team to confront process-physical threats that an IT-trained analyst will miss.

**Cross-reference.** For the same lens applied to cloud-native (Enterprise + Cloud + Containers matrices), see `mitre-attack-cloud-and-containers.md`. For ATT&CK as elicitation lens generally, see the discussion there — the same pattern applies.

**Defensive counterpart.** MITRE D3FEND (ontology v1.6.0) now carries a *D3FEND for Operational Technology* extension (announced December 2025) that maps OT-specific defensive techniques against the ICS tactics above; use it to turn an ICS-tactic threat into a named countermeasure — see `d3fend-mitigation-mapping.md`. <!-- Audited 2026-09-16: D3FEND OT extension pointer added per d3fend.mitre.org (v1.6.0, released 2026-08-31; OT extension announced 2025-12-16), retrieved 2026-09-16. -->

---

## 5. NIST SP 800-82 Rev. 3 (September 2023)

`csrc.nist.gov/pubs/sp/800/82/r3/final` — *Guide to Operational Technology (OT) Security*. Supersedes Rev. 2 (June 2015) and reframes the publication from *Industrial Control Systems* to the broader *Operational Technology*.

<!-- Audited 2026-05-25: NIST SP 800-82 Rev. 3 verified as current at csrc.nist.gov/pubs/sp/800/82/r3/final (September 2023). Rev. 2 retired. Rev. 3 includes the OT overlay for NIST SP 800-53 Rev. 5 baselines (low / moderate / high). Updated threat landscape includes Pipedream (modular ICS malware, 2022), AI-assisted reconnaissance, and nation-state OT targeting. -->

[Audit note 2026-09-16: NIST has issued an **Initial Preliminary Draft of SP 800-82 Rev. 4** (comment period closed 23 February 2026; `csrc.nist.gov/pubs/sp/800/82/r4/iprd`). The draft realigns the guide with CSF 2.0, NIST IR 8286 Rev. 1 and SP 800-53 Rev. 5.2.0. It is not final — Rev. 3 remains the operative standard and is what this section describes. Re-check at the next audit.]

Key Rev. 3 changes from Rev. 2:

- **Scope broadened.** ICS → OT. Now covers building automation, transportation control, physical access systems, medical devices in clinical operational settings, etc.
- **CSF 2.0 alignment.** Tailored mapping of the six CSF 2.0 functions (Govern, Identify, Protect, Detect, Respond, Recover) to OT operational realities. See `requirements-cookbook.md` §6.2 for CSF 2.0 verbatim; Rev. 3 supplies the OT-specific overlay.
- **OT overlay for SP 800-53 Rev. 5.** Tailored control baselines (low-impact, moderate-impact, high-impact OT systems). For the base 800-53 control families see `requirements-cookbook.md` §6.3.
- **Updated threat landscape.** Pipedream (2022 modular ICS malware), AI-assisted reconnaissance, nation-state OT targeting are now first-class threats in the guide.
- **Risk-management framework integration.** Explicit hazard analysis incorporated into the RMF for OT.

**How to use in TM.** Rev. 3 is the *requirements* baseline for US federal OT, but its OT overlay for 800-53 is the most usable artefact for design-time TM — it tells you which controls to require for which impact-tier OT system. Pair with IEC 62443 SL-T as the technical-design layer.

---

## 6. OT-specific STRIDE adaptations and the safety override

STRIDE applies to OT — with adaptations.

| STRIDE letter | Standard reading | OT adaptation |
|---|---|---|
| **S**poofing | Identity of users / processes | Identity of *controllers, sensors, actuators*. A spoofed sensor reading drives a process to dangerous state. |
| **T**ampering | Data tampering | **Process tampering** — modifying control logic, setpoints, firmware. Stuxnet was a Tampering attack at the controller level. |
| **R**epudiation | Action denial | Less central in OT (operator logs and process historians are usually sufficient). Higher concern for vendor support actions. |
| **I**nformation disclosure | Confidentiality | Often the *lowest* priority — process state is rarely confidential. Exception: trade-secret recipes, proprietary process parameters. |
| **D**enial of Service | Service unavailability | **Deterministic-availability violation** — a 200ms latency added by a security control may already be a safety incident. DoS attacks include attacks that simply *slow* the system. |
| **E**levation of Privilege | Gaining higher rights | **Engineering / programming privilege escalation** — engineering workstations are the high-value target; once an attacker has engineering access they can change controller programs. |

### The safety override property

Add a sixth property to STRIDE for OT engagements: **Safety**. A threat that defeats, degrades, or bypasses a safety function (interlock, overpressure trip, emergency shut-down, SIS logic) is categorically more serious than any other STRIDE threat. **A mitigation that reduces a STRIDE threat but increases a safety risk is not a mitigation.**

Examples of safety-violating "mitigations" to refuse:

- Adding TLS to a deterministic real-time control loop that cannot tolerate the handshake latency.
- Requiring MFA for an operator to acknowledge a critical alarm.
- Installing endpoint EDR on a safety-rated workstation that voids the safety certification.
- Patching a controller's firmware mid-shift without scheduled-outage authority.

When the team disagrees about a control that has safety implications, escalate to the responsible safety engineer (the named individual under IEC 61511 / ANSI/ISA-84) — they hold the override authority, not the security team.

---

## 7. IoT-at-scale patterns (consumer and prosumer)

OT and IoT are *not the same problem*. Industrial OT runs decade-long devices in plants you own. Consumer / prosumer IoT runs thousands-to-millions of devices, deployed into uncontrolled environments, often by purchasers with no security expertise.

### Canonical references

- **ETSI EN 303 645** — Cyber Security for Consumer Internet of Things: Baseline Requirements. Most-cited consumer IoT security baseline; 13 provisions plus data-protection requirements. Current version **V3.1.3 (September 2024)**, which superseded V2.1.1 (June 2020) — cite the version, because V3 tightened several provisions and is the edition the UK PSTI regime and the EU CRA's harmonised-standards work reference. <!-- Audited 2026-09-16: ETSI EN 303 645 V3.1.3 (2024-09-24) confirmed as latest at etsi.org/deliver/etsi_en/303600_303699/303645/, retrieved 2026-09-16. -->
- **NIST SP 800-213 / 800-213A** — IoT Device Cybersecurity Guidance for the Federal Government / Capabilities Baseline.
- **OWASP IoT Top 10** — the 2018 list remains the foundational reference; no canonical 2024+ refresh has superseded it as of 2026-05-25. Track `owasp.org` for refreshes. [Audit note 2026-09-16: not re-verified this pass; carried forward.]
- **ENISA IoT Security** — periodic threat-landscape publications for the EU context.
- **Australian Cyber Security Act 2024 (Cth), Part 2 — security standards for smart devices.** Enables mandatory security standards for consumer *connectable products* supplied in Australia, made by rules and modelled on ETSI EN 303 645's first three provisions (no universal default passwords, vulnerability disclosure policy, minimum security-update period), with a manufacturer's statement of compliance. Treat the three provisions as hard requirements for any consumer IoT product sold into Australia and confirm the current rules and commencement on `homeaffairs.gov.au`. <!-- Audited 2026-09-16: Cyber Security Act 2024 (No. 98 of 2024, Royal Assent 29 Nov 2024) Part 2 added per legislation.gov.au/C2024A00098, retrieved 2026-09-16; the rules' commencement and exact product scope not re-verified — confirm before citing a date. -->

### Core IoT-at-scale threat surfaces

1. **Default credentials and shared secrets.** The Mirai 2016 botnet built itself on factory-default credentials in consumer CCTV. Threat model the *initial-login flow* and the *credential lifecycle* — see `domain-accounts-identity.md` for general patterns; the IoT-specific concern is that the default cannot be changed by the average purchaser.
2. **Over-the-air update mechanism.** OTA update is itself the highest-value attacker target — compromise the update channel and you compromise the entire fleet. Threat model the update channel as if it were a CI/CD pipeline (see `cicd-overview.md`); code-signing requirements and rollback resistance are non-negotiable.
3. **Insecure or unneeded device services.** Default-on services (Telnet, UPnP, debug ports, vendor backdoors). Apply *minimum service surface* discipline; the device cannot defend services it does not need.
4. **Long-tail lifecycle.** Consumer IoT is sold and forgotten by the manufacturer. Devices unsupported in five years still operate in homes for ten more. Threat-model the end-of-support state.
5. **Decommissioning and resale.** Used IoT devices retain stored credentials, Wi-Fi keys, account links. Threat model the decommissioning flow; design devices that *forget* on factory reset and *prove* they forgot.
6. **Fleet management compromise.** The vendor's fleet-management cloud is the single point of failure for a million-device fleet. Apply cloud-native and CI/CD threat modelling (`cloud-native-overview.md`, `cicd-overview.md`) to the fleet-management plane.

IoT at scale is largely about **identity, update, lifecycle, and decommissioning** — *not* the deterministic-real-time and safety-override concerns that drive OT.

---

## 8. Australian SOCI Act, CIRMP, sector designations, AESCSF

For Australian-operating entities in regulated critical-infrastructure sectors, the OT/ICS/IoT threat model is partly defined by the **Security of Critical Infrastructure Act 2018 (Cth)** as amended.

### SOCI Act current state

The Act has been amended progressively: the 2021 amendments expanded sector designations and added the cyber-incident reporting regime; the 2022 amendments added the Critical Infrastructure Risk Management Program (CIRMP) requirement; the 2024 amendments aligned with the broader 2023-2030 Cyber Security Strategy and tightened reporting timelines. See `cisc.gov.au/legislation-regulation-and-compliance/soci-act-2018` (Cyber and Infrastructure Security Centre, Department of Home Affairs) for the current text and Rules.

<!-- Audited 2026-05-25: SOCI Act state per cisc.gov.au/legislation-regulation-and-compliance/soci-act-2018, retrieved 2026-05-25. Act covers 11 sectors and 22 asset classes. CIRMP Cyber Security Framework obligation commenced 17 August 2024. -->
<!-- Audited 2026-09-16: no 2026 SOCI or CIRMP Rules change identified (cisc.gov.au not independently re-fetched; carried forward per source-verification.md). The "2024 amendments" above are the Security of Critical Infrastructure and Other Legislation Amendment (Enhanced Response and Prevention) Act 2024 (Royal Assent 29 Nov 2024) — data storage systems holding business-critical data confirmed as part of the asset; Government direction power to remediate CIRMP deficiencies; telecommunications security obligations consolidated into SOCI. The companion Cyber Security Act 2024 ransomware-payment reporting obligation (72 hours, from 30 May 2025) applies to SOCI responsible entities — see vendor-data-sharing-threats.md §10.3. -->

### Designated sectors (11 total)

Per CISC, the SOCI Act applies to responsible entities in these designated critical-infrastructure sectors:

1. Communications
2. Data storage or processing
3. Defence industry
4. Higher education and research
5. Energy
6. Financial services and markets
7. Food and grocery
8. Healthcare and medical
9. Space technology
10. Transport
11. Water and sewerage

Across these sectors, 22 asset classes are recognised as critical infrastructure assets. Sector specifics — exact threshold tests, the responsible regulator, applicable Rules — are at `cisc.gov.au`.

### Critical Infrastructure Risk Management Program (CIRMP)

Responsible entities for the designated subset of asset classes must adopt and maintain a written CIRMP, which takes an **"all hazards" approach** across four hazard vectors:

1. **Cyber and information security hazards** — the cyber-side discipline this skill addresses.
2. **Personnel hazards** — insider risk, hiring controls, off-boarding.
3. **Supply chain hazards** — vendor compromise, software-supply-chain (overlaps with `cicd-overview.md`, `vendor-data-sharing-threats.md`).
4. **Physical and natural-hazard security** — site access, environmental.

The CIRMP must be approved by the entity's board (or governing body) and reported on annually.

**The cyber security framework obligation** (Section 8 of the CIRMP Rules) requires alignment with one of a designated set of frameworks. As of 2026-05-25 the designated frameworks include:

- **AESCSF Framework Core** (for energy-sector entities — the most commonly cited choice in energy)
- **ASD Essential Eight** (Australian Signals Directorate; see `australian-privacy-landscape.md` for the broader ASD context)
- **NIST CSF** (CSF 2.0 — see `requirements-cookbook.md` §6.2 for the verbatim six functions)
- **ISO/IEC 27001:2022**
- Equivalent frameworks recognised by the responsible regulator.

The obligation commenced for the 2024–2025 CIRMP Annual Report cycle (effective 17 August 2024).

### AESCSF — Australian Energy Sector Cyber Security Framework

`aemo.com.au/initiatives/major-programs/aescsf` — the energy-sector overlay maintained by AEMO. AESCSF Framework Core is mapped to the NIST CSF and is the dominant choice for energy-sector CIRMP cyber-framework selection. AESCSF criticality assessment and the Maturity Indicator Levels (MIL-1 to MIL-3) are the maturity-tracking artefact for energy-sector CIRMP.

### How this layers with the threat model

For a CIRMP-affected entity, the threat model must:

- Reference the cyber-framework selection (which of the designated frameworks).
- Identify which CIRMP hazard vector each filed bug/risk addresses.
- Be reviewable in the annual CIRMP attestation cycle.

Cross-reference `vendor-data-sharing-threats.md` (APP 8 cross-border disclosure; SOCI material service provider analogues) for the supply-chain hazard vector specifically.

---

## 9. Worked incidents

### 9.1 Triton / Trisis — Saudi petrochemical (2017)

**Target.** Schneider Triconex SIS (Safety Instrumented System) at a Saudi petrochemical plant. **Method.** Custom malware deployed via an engineering workstation; modified SIS firmware to disable safety logic. **What went wrong.** The attackers' code crashed the SIS, which triggered an emergency shut-down (preventing the intended outcome — *the attacker wanted to disable safety, not invoke it*). **Lessons for design-time TM.** *Safety systems are attacker targets.* The SIS is the *last-resort* safety layer; if a TM does not have explicit threats against the SIS, the TM is incomplete. Map to ATT&CK for ICS Inhibit Response Function (TA0107). Attribution: TEMP.Veles / XENOTIME / Sandworm-adjacent.

### 9.2 Industroyer — Ukraine power grid (2016)

**Target.** Ukrainian electricity distribution. **Method.** First publicly-known ICS-tailored malware to manipulate grid breaker switches via IEC 60870-5-101/-104 and IEC 61850 protocols. **Impact.** Tens of thousands of customers without power for 1-6 hours. **Lessons.** *Protocol-native attacks* — the attacker spoke ICS protocols natively, not enterprise protocols. The threat model must include the ICS protocols (Modbus, DNP3, IEC 60870, IEC 61850) as attack surfaces. Map to ATT&CK for ICS Impair Process Control (TA0106) and Impact (TA0105).

### 9.3 Industroyer2 — Ukraine power grid (2022)

**Target.** Ukrainian high-voltage substations during the Russian invasion. **Method.** Evolution of Industroyer; targeted higher-voltage assets. **Impact.** Defended successfully — Ukrainian operators and ESET / CERT-UA disrupted the attack before grid impact. **Lessons.** *Detection and response in OT can work* when the team has prior incident experience and pre-positioned detection. Threat models should not assume OT is undetectable. Attribution: Sandworm Team.

### 9.4 Pipedream / Incontroller — modular ICS malware (April 2022)

**Discovery.** Identified before deployment by Mandiant / Dragos / Schneider Electric advisory. **Significance.** First *modular* ICS malware framework — designed to scan, identify, and attack multiple controller families (Schneider M340/M580, Omron NJ/NX, OPC UA servers). **Lessons.** *ICS malware is now framework-and-toolkit, not bespoke per-target.* The threat model must assume the attacker has a Pipedream-class tool ready, not that they must develop bespoke ICS malware per engagement. Captured in NIST SP 800-82 Rev. 3's threat landscape update.

### 9.5 Colonial Pipeline — US East Coast fuel pipeline (May 2021)

**Target.** Colonial Pipeline IT environment (not OT directly). **Method.** Ransomware (DarkSide). **Impact.** Pipeline shut down for ~6 days as a *precaution* — Colonial did not have confidence the IT compromise had not pivoted to OT. **Lessons.** *IT/OT boundary discipline matters even when OT is not directly attacked.* If the team cannot prove the IT compromise did not cross the boundary, the safe-state response is OT shutdown. Threat models should treat *forced precautionary shutdown* as an Impact outcome distinct from technical OT compromise.

### 9.6 Oldsmar water treatment — Florida, US (February 2021)

**Target.** Oldsmar water treatment plant HMI. **Method.** Internet-exposed TeamViewer; attacker raised sodium hydroxide setpoint by ~100×. **Detection.** Operator on shift noticed cursor movement, reverted the setpoint manually. **Lessons.** *The operator-in-the-loop saved this incident; the threat model must not assume that.* Threats against the HMI workstation include direct remote-access compromise; the obvious mitigation (remove internet exposure) is what was missing. Cross-reference `cloud-iam-and-identity.md` for analogous IAM patterns and `kubernetes-threats.md` for analogous management-plane exposure.

### 9.7 FrostyGoop — Lviv district heating, Ukraine (January 2024)

**Target.** Lvivteploenergo district-heating utility serving Lviv, Ukraine. **Method.** FrostyGoop malware — Golang, Windows-side, communicates directly with ICS via **Modbus TCP (port 502)**. Attackers downgraded firmware on ENCO heating controllers. **Impact.** Heating disabled for 600 buildings for ~2 days during sub-zero conditions. **Discovery.** Dragos, April 2024 (`dragos.com/blog/protect-against-frostygoop-ics-malware-targeting-operational-technology`). **Significance.** *Ninth publicly-known ICS malware family*; *protocol-direct manipulation via Modbus TCP* (not a stolen credential, not a misconfigured HMI — direct protocol-level commands). **Lessons.** *Modbus has no authentication.* Any IP-reachable Modbus device is at the mercy of any IP-reachable attacker. The threat model must treat unauthenticated industrial protocols as unauthenticated by default; if authentication is required, it must be layered (mTLS tunnels, zone-and-conduit enforcement, firewall ACLs).

---

## 10. OT/ICS/IoT universal heuristics

In addition to the two heuristics in §1 above (safety-functions-first; model-the-IT/OT-boundary-not-the-air-gap):

- **OT-3.** *Industrial protocols are unauthenticated by default — model them as such.* Modbus, DNP3 (without secure variants), Profinet, BACnet — none provide cryptographic authentication. Authentication must be layered above (mTLS tunnels, IEC 62443 conduits, secure protocol variants such as DNP3 Secure Authentication).
- **OT-4.** *The engineering workstation is the high-value target.* Engineering and programming privileges are the rough equivalent of cloud-admin privileges in IT. Most successful OT compromises pivot through the engineering workstation; STRIDE every engineering workstation, programming application, and the network paths into them.
- **OT-5.** *A patch is a safety event.* Treat OT patch decisions with the same gravity as physical-process change-management. Patch decisions need scheduled-outage authority, validation in a representative environment, and an explicit rollback plan. *"Patch immediately"* advice from IT is not transferable.
- **OT-6.** *For IoT at scale, the OTA-update channel is the attacker's prize.* If you would code-sign and reproducibly build server software (per `supply-chain-frameworks.md`), do at least that for IoT firmware. SLSA-style attestation applies; in regulated sectors EU CRA and UK PSTI will require it (see `hardware-firmware-embedded.md` §8 for the CRA — reporting obligations in force from 11 September 2026, full application 11 December 2027 — and PSTI). <!-- Audited 2026-09-16: replaced "issue #5 backlog" pointer with the published hardware-firmware-embedded.md extension. -->

---

## 11. Cross-references

- **For trust-boundary fundamentals (which the Purdue level transitions instantiate for OT)** — `stride.md` §3.
- **For NIST CSF 2.0 verbatim six functions (the OT overlay in 800-82 Rev. 3 tailors these)** — `requirements-cookbook.md` §6.2.
- **For NIST SP 800-53 Rev. 5 control families (the OT overlay tailors baselines from these)** — `requirements-cookbook.md` §6.3.
- **For ATT&CK as elicitation lens (the pattern this file extends to ICS)** — `mitre-attack-cloud-and-containers.md`.
- **For modern adversary catalogues (Sandworm, XENOTIME, TEMP.Veles all appear in ATT&CK Groups)** — `attackers-and-assets.md` §10.5.
- **For supply chain frameworks applied to OT vendor relationships (SBOM, SLSA, in-toto)** — `supply-chain-frameworks.md`. For OT-specific vendor sharing under SOCI material-service-provider rules, `vendor-data-sharing-threats.md`.
- **For CI/CD frameworks applied to OTA update channels** — `cicd-overview.md`, `supply-chain-frameworks.md`.
- **For cloud-native frameworks applied to IoT fleet-management planes** — `cloud-native-overview.md`, `cloud-iam-and-identity.md`.
- **For Australian regulatory frame layered over the cyber-side SOCI hazard vector** — `australian-privacy-landscape.md` (Privacy Act 1988 reasonable steps); `financial-services-regulatory-frame.md` (APRA CPS 234/230 for FS-sector critical infrastructure entities that are also APRA-regulated).
- **For confidential computing and TEEs (relevant where IoT devices have TEE-rooted attestation)** — `confidential-computing-and-tees.md` (TDX, SEV-SNP, Arm CCA, Nitro Enclaves, Apple PCC, RFC 9334 remote attestation). *[Audit note 2026-05-25: extension pending — issue #4 in the GitHub backlog covers TDX, SEV-SNP, Nitro Enclaves, Apple PCC, remote attestation.]* <!-- Audited 2026-09-16: extension now published; pointer updated. -->
- **For hardware, firmware and embedded TM (the device-side complement to this file's IoT coverage)** — `hardware-firmware-embedded.md` (EU CRA, UK PSTI, secure boot, TPM, MITRE EMB3D). *[Audit note 2026-05-25: extension pending — issue #5 covers EU CRA, UK PSTI, secure boot, TPM, MITRE EMB3D.]* <!-- Audited 2026-09-16: extension now published; pointer updated. -->
- **For medical devices in clinical operational settings (in Rev. 3's broadened OT scope) and for vehicles (ISO/SAE 21434 TARA, UN R155/R156)** — `medical-device-cybersecurity.md`, `automotive-cybersecurity.md`. <!-- Audited 2026-09-16: cross-references to the sector extensions authored after this file added. -->
- **For D3FEND defensive-technique mapping, including the D3FEND for OT extension** — `d3fend-mitigation-mapping.md`.
