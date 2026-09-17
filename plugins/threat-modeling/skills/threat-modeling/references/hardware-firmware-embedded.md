# Hardware, firmware and embedded threat modelling

> Sources (all retrieved 2026-05-26): EU Regulation (EU) 2024/2847 *Cyber Resilience Act* (`eur-lex.europa.eu/eli/reg/2024/2847/oj/eng`); EU Commission CRA summary (`digital-strategy.ec.europa.eu/en/policies/cra-summary`); UK *Product Security and Telecommunications Infrastructure Act 2022* (`legislation.gov.uk/ukpga/2022/46`) and *Product Security and Telecommunications Infrastructure (Security Requirements for Relevant Connectable Products) Regulations 2023*; CISA *Secure by Design* joint guidance (`cisa.gov/resources-tools/resources/secure-by-design`); MITRE EMB3D Threat Model v2.0 (`emb3d.mitre.org`, 22 April 2025); Trusted Computing Group TPM 2.0 Library (`trustedcomputinggroup.org/resource/tpm-2-0-library/`); NIST SP 800-147 *BIOS Protection Guidelines* (April 2011) and NIST SP 800-193 *Platform Firmware Resiliency Guidelines* (May 2018); IETF RFC 9019 *A Firmware Update Architecture for Internet of Things* (SUIT, April 2021); Australia *Voluntary Code of Practice — Securing the Internet of Things for Consumers* (DHA, September 2020).

<!-- Audited 2026-05-26: new reference file added per GitHub feature request #5. Closes the device-level (chip + firmware + boot chain) gap distinct from issue #3's system-level OT/ICS/IoT coverage. All canonical sources retrieved 2026-05-26. -->
<!-- Audited 2026-09-16: first full audit. EU CRA reporting obligations now IN FORCE (11 Sep 2026, ENISA Single Reporting Platform) — §8.1 reframed from future to present; EMB3D v2.0 → v2.0.2 maintenance release (1 Jun 2026); AU Cyber Security Act 2024 Part 2 smart-device standards added to §8.3; backlog pointer to issue #8 replaced with the published automotive and medical-device extensions. UK PSTI, TPM 2.0, SP 800-147/193, RFC 9019, CISA Secure by Design unchanged. Retrieved 2026-09-16. -->

This file is the **device-level** hardware / firmware / embedded extension. Issue #3's `ot-ics-iot-threats.md` covers the system level (Purdue, IEC 62443 zones, ATT&CK for ICS). This file covers what is inside the chip, the firmware blob, the boot chain, and the update mechanism — the layer where EU CRA, UK PSTI, and MITRE EMB3D operate.

**When this file applies.** Use it when the team designs hardware, ships firmware, or has devices in physically accessible locations. Do **not** use it for IT cloud workloads, managed SaaS, or pure server-side software — bug-bar your actual threats (`risk-and-tradeoffs.md` §5) before reaching for hardware-rooted controls you do not need.

## Table of contents

1. When this file applies — scope and anti-scope
2. Hardware roots of trust — TPM 2.0, Secure Enclave, TrustZone, Pluton, HSM
3. Secure boot chain — UEFI Secure Boot, verified boot, measured boot
4. Side-channel attacks — design-time relevance, not exploit catalogue
5. Physical attacks — JTAG, glitching, chip-off
6. Firmware supply chain and updates — NIST 800-147 / 800-193, TUF / Uptane / SUIT, HBOM
7. MITRE EMB3D — threat-model framework for embedded devices
8. Regulatory frame — EU CRA, UK PSTI, AU Voluntary Code, CISA Secure by Design
9. Worked example — connected consumer device DFD walk
10. Cross-references

---

## 1. When this file applies — scope and anti-scope

Apply this file when **any of the following** is true of the system being modelled:

- The team designs hardware (a board, a chip, a SoC, a TPM-using product).
- The team ships firmware that runs outside a managed cloud-provider environment.
- Devices are in physically accessible locations (consumer homes, industrial floors, retail kiosks, vending machines, public transit, automotive interiors).
- A regulatory regime applies (EU CRA, UK PSTI, AU IoT Voluntary Code, US CISA Secure by Design for federal procurement, sectoral overlays).
- The threat model includes an adversary with physical access, supply-chain interdiction capability, or co-tenant access to shared silicon.

Do **not** apply this file when the system is a managed SaaS, a cloud workload running on provider-managed hosts, or a server-side service with no physical-access surface. The cloud-provider operator is in the threat model for confidential-computing engagements (see `confidential-computing-and-tees.md`); a physical adversary with a JTAG probe is not. Match the file to the threat surface.

**Two universal device-level heuristics** (extending the SKILL.md list):

- **DEV-1.** *A hardware root of trust is part of a defence-in-depth chain, not a substitute for software TM.* TPM 2.0, Secure Enclave, and Pluton each address specific threats (key extraction, measured boot integrity, sealed storage). None addresses application-layer logic bugs, supply-chain compromise of firmware, or weak post-deployment update processes. Threat model the entire chain, not the silicon alone.
- **DEV-2.** *Devices in physically accessible locations have a different threat model from devices in a rack.* Physical access enables JTAG, chip-off forensics, voltage glitching, and bus interposition. If physical access is in scope, design-time mitigations (disabled debug ports, anti-tamper meshes, encrypted external memory) are the layer; patch-time mitigations cannot recover.

---

## 2. Hardware roots of trust — TPM 2.0, Secure Enclave, TrustZone, Pluton, HSM

Five hardware-rooted trust anchors dominate practice. Each addresses different threats.

### 2.1 TPM 2.0 (Trusted Platform Module)

Trusted Computing Group specification (`trustedcomputinggroup.org/resource/tpm-2-0-library/`). A discrete or firmware-integrated module providing:

- **Cryptographic key generation and sealed storage** — keys generated inside the TPM, never exposed; sealed to PCR (Platform Configuration Register) measurements.
- **Measured boot** — each boot-chain stage measures the next into PCRs; remote attestation can prove the system booted a known configuration (cross-reference `confidential-computing-and-tees.md` §4).
- **NVRAM with monotonic counters** — anti-rollback for credentials and licences.

**Threats addressed.** Offline key extraction (keys never leave the TPM); rollback (monotonic counters); boot-time tampering (PCR-sealed secrets release only on a known configuration).

**Threats not addressed.** Runtime exploits in the application running atop the TPM; supply-chain compromise of the TPM firmware itself; TPM-Fail-class side-channel attacks (2019) that broke constant-time ECDSA in specific TPMs.

### 2.2 Apple Secure Enclave

A dedicated processor (separate die or partitioned subsystem) on Apple SoCs running its own OS, isolated from the application processor. Houses biometric template matching, key generation, and the SEP-OS-managed Keychain crypto operations. Threats addressed are similar to TPM 2.0; the architectural difference is that Secure Enclave is integrated into the SoC and tightly bound to Apple's secure-boot chain.

### 2.3 Arm TrustZone (Cortex-A and Cortex-M variants)

A processor extension that partitions execution into a **Secure World** and a **Normal World**, each with its own MMU, interrupts, and I/O. Trusted applications (TAs) run in the Secure World; the rich OS (Linux, Android) runs in the Normal World. TrustZone-A is for application-class cores; TrustZone-M is for microcontroller-class cores (Cortex-M23, M33, M35P, M55).

**Threats addressed.** Compromise of the Normal World cannot directly read Secure World memory; key material can be kept in the Secure World.

**Threats not addressed.** Vulnerabilities in the Secure World itself (which have been demonstrated repeatedly — Boomerang, BluePill, multiple Qualcomm and Samsung TrustZone CVEs). TrustZone reduces, not eliminates, the attack surface.

### 2.4 Microsoft Pluton

Microsoft's security processor specification, integrated into Windows-on-Arm and recent x86 platforms (AMD Ryzen 6000+, Qualcomm 8cx Gen 3+, Intel Lunar Lake). Pluton consolidates root-of-trust, TPM, and credential-storage functions into a single CPU-integrated security processor with Microsoft-controlled firmware updates via Windows Update. Threat model is similar to discrete TPM 2.0; the differences are *who controls the firmware update path* (Microsoft, via Windows Update) and *whether discrete physical-bus interposition is possible* (Pluton is CPU-integrated, so no exposed bus — defeats some attack classes against discrete TPMs).

### 2.5 Hardware Security Modules (HSMs)

FIPS 140-3 certified (current standard; FIPS 140-2 transition complete since 2026). PKCS#11 interface for application use. AWS CloudHSM, Azure Dedicated HSM, GCP Cloud HSM, on-prem Thales, nCipher, Utimaco, etc. For cloud-KMS framing of HSMs see `cloud-data-network-mesh.md` §2; the design-time question this file adds is *"is the HSM the right boundary for the threat, or is a TEE attestation pattern (`confidential-computing-and-tees.md`) the right choice?"*. HSMs are unmatched for high-assurance long-term key custody; TEEs are unmatched for workload identity tied cryptographically to a specific measurement.

### 2.6 The vendor-in-the-TCB problem

In every hardware-rooted trust design, **the silicon vendor stays in the TCB**. TPM vendor (Infineon, Nuvoton, STMicro, ST), Apple, Arm, Microsoft, AMD, Intel, Qualcomm — each is inside the trust boundary for the products that use their roots. The pattern from `confidential-computing-and-tees.md` §7.4 (the trust-the-vendor problem) applies identically here.

---

## 3. Secure boot chain — UEFI Secure Boot, verified boot, measured boot

A **chain of trust** is a sequence of boot stages where each stage cryptographically verifies the next before transferring control. Three implementations dominate.

### 3.1 UEFI Secure Boot

The UEFI Forum specification for x86 / Arm server / Arm laptop secure boot. Trust anchored in firmware-stored keys:

- **PK** (Platform Key) — owned by the platform vendor or owner; authorises updates to KEK.
- **KEK** (Key Exchange Key) — authorises updates to db / dbx.
- **db** (signature database) — bootloaders the firmware will load.
- **dbx** (forbidden signature database) — bootloaders and hashes the firmware will refuse to load.

The boot order: UEFI firmware → signed bootloader (db-listed) → signed OS kernel → user space. Each stage runs only if the previous stage's verification succeeds.

**Threats addressed.** Replacement of the bootloader (bootkit), persistent OS-substitution.

**Threats not addressed.** Vulnerabilities in the UEFI firmware itself (BlackLotus 2023 bypassed Secure Boot via CVE-2022-21894; CVE-2023-24932 affected dbx propagation). Threats above the kernel. Compromise of the PK / KEK custody.

### 3.2 Verified boot (Android, ChromeOS)

Cryptographic verification of partition contents at boot time. Android Verified Boot 2.0 (AVB) hashes the boot partition (and optionally the system partition) and verifies against a vendor-signed root hash. ChromeOS Verified Boot extends the chain through the read-only EC firmware, BIOS, and ChromeOS kernel; supports rollback protection via the TPM.

**Threats addressed.** Tampering with on-disk OS images; downgrade attacks (when paired with rollback protection).

**Threats not addressed.** Runtime exploits; supply-chain compromise of the signing infrastructure.

### 3.3 Measured boot

Each boot stage *measures* the next (computes a hash) into TPM PCRs before transferring control. The PCRs accumulate the measurements; the resulting set is a fingerprint of the booted configuration. Remote attestation (per `confidential-computing-and-tees.md` §4) compares PCRs against expected values.

**Threats addressed.** *Detection* of tampering — measured boot does not prevent tampering, but a TPM-sealed secret released only on a known PCR set means a tampered system cannot decrypt the secret.

**Threats not addressed.** Anything that happens before the first measurement is unmeasurable; TOCTOU between measurement and use.

### 3.4 Chain-of-trust as a DFD pattern

Draw each boot stage as a process. Each stage has two data flows out:

- One *signature-verifies* the next stage's image (or *measures* it into the TPM).
- One *transfers control* to the verified-and-measured next stage.

Trust boundaries sit between stages — a compromise at stage N controls all later stages but cannot retroactively rewrite the PCR measurements from earlier stages (measured boot's property) and cannot bypass signature verification at later stages without breaking the cryptographic primitive (verified boot's property).

Run STRIDE on each transition: Spoofing (forged signature), Tampering (modified image, modified PCRs), Repudiation (claim "I booted the signed image" when you booted something else), Information Disclosure (leak boot-time secrets), Denial of Service (refuse to boot), Elevation of Privilege (early-boot stage gains rights it shouldn't have).

---

## 4. Side-channel attacks — design-time relevance, not exploit catalogue

A full side-channel catalogue is out of scope. The design-time question is *"does the threat model include adversaries with physical access, co-tenancy, or microarchitectural visibility?"*. If yes, side-channels are design-time work.

### 4.1 Classes of side channel

- **Cache side channels** — Spectre (2018), Meltdown (2018), MDS family (Fallout, ZombieLoad, RIDL, 2019), Downfall (2023). Relevant when designing multi-tenant compute; mitigations are silicon and microcode primarily, with software disciplines (constant-time crypto, cache flush at context switch) layered above.
- **Power analysis (SPA, DPA, CPA)** — measure power consumption while a chip executes secret-dependent operations. Relevant for any device with physical access risk; the AES round-by-round key recovery via DPA is well documented since the 1990s.
- **Electromagnetic emanations** — measure the EM emissions from a chip; can recover keys from distances measured in metres for some implementations.
- **Acoustic** — keyboard typing pattern, fan modulation. Niche; documented for cryptographic key extraction in limited setups.
- **Rowhammer and DRAMA** — induce bit flips in DRAM via repeated access; defeats memory isolation. ECC memory mitigates but does not eliminate (Half-Double, BlackSmith, TRRespass).

### 4.2 Design-time positions

- If the threat model includes co-tenancy on shared silicon: assume cache and microarchitectural side channels are possible. Cross-reference `cloud-native-overview.md` for the cloud-tenant boundary; cross-reference `confidential-computing-and-tees.md` §7 for the TEE-side limitations including TEE.fail (2025).
- If the threat model includes physical access: power, EM, and glitching are within scope. Design-time mitigations include constant-time / constant-power cryptographic implementations (see `domain-cryptosystems.md`), anti-tamper meshes, and TPM/secure-element offload of secret operations.
- If neither: bug-bar your real threats first. Side-channel hardening is expensive and is the wrong investment if your actual threats are credential theft and exposed APIs.

---

## 5. Physical attacks — JTAG, glitching, chip-off

Physical-access adversaries change the threat model materially. Five attack classes dominate:

- **JTAG / SWD debug interfaces.** Engineering convenience interfaces frequently left enabled or insufficiently protected in shipped products. Design-time mitigation: disable on production silicon; if must remain enabled, require authenticated access (signed JTAG-unlock challenge-response).
- **UART / serial consoles.** Debug headers on PCBs. Same pattern — disable in production, or require auth.
- **Voltage and clock glitching.** Brief deviations from nominal supply voltage or clock can corrupt instruction execution, skipping security checks. Mitigations: voltage and frequency monitors, glitch-resistant code patterns (check-twice, redundant comparisons), TEEs / secure elements that detect glitches.
- **Chip-off forensics and microprobing.** Decapping the chip and probing internal nets. Mitigations: anti-tamper meshes on top metal layers; on-die memory encryption.
- **Bus interposition.** Probing or replacing data on the memory bus, the SPI flash bus, or the I2C bus. Mitigations: encrypted external memory; signed firmware images held in external SPI flash with measured boot; the TEE.fail (2025) attack against DDR5 confidential-computing memory shows the bar that adversary capability has reached.

For each accessible-location product, scope the physical-attack threat at design time, not after deployment.

---

## 6. Firmware supply chain and updates — NIST 800-147 / 800-193, TUF / Uptane / SUIT, HBOM

The supply-chain layer that `supply-chain-frameworks.md` covers for cloud software has device-side analogues.

### 6.1 NIST SP 800-147 and SP 800-193

- **NIST SP 800-147** (April 2011) — *BIOS Protection Guidelines*. Authenticated BIOS update mechanism; rollback protection; integrity checking. Older standard; still cited.
- **NIST SP 800-193** (May 2018) — *Platform Firmware Resiliency Guidelines*. Three principles: **Protection** (firmware integrity), **Detection** (compromise detection), **Recovery** (restoration to a known-good state). 800-193 is the more current framework for platform firmware.

### 6.2 Firmware update mechanisms

- **TUF — The Update Framework** (`theupdateframework.io`). Threshold-signed metadata; role separation (root, targets, snapshot, timestamp); designed to survive key compromise. Cross-reference `supply-chain-frameworks.md`.
- **Uptane** — TUF for automotive; adds Director / Image repository split for vehicle-specific update orchestration.
- **SUIT — Software Updates for Internet of Things** (IETF RFC 9019, April 2021). Architecture for firmware updates on constrained IoT devices; manifest format defined in RFC 9124.

Design-time positions for firmware update:

- Updates must be **signed and verified** by the device before installation. Code-signing key custody is a high-value target — store in HSM with multi-party authorisation.
- Updates must be **rollback-protected** — monotonic version counters in TPM NVRAM or equivalent. Stuxnet and BlackLotus both relied in part on installing older, vulnerable firmware.
- Updates must be **atomic** — failed updates must not leave the device unbootable (A/B partition schemes; dual-bank firmware).
- The **update channel** itself is a supply chain — apply `cicd-overview.md` and `supply-chain-frameworks.md` patterns to the build → sign → distribute path.

### 6.3 HBOM — Hardware Bill of Materials

The hardware analogue of SBOM and AIBOM (already in `supply-chain-frameworks.md`). HBOM enumerates the hardware components in a finished product: chips by part number, board revisions, third-party modules. CISA published HBOM guidance in 2023; emerging adoption in regulated sectors. HBOM is a prerequisite for credible response to hardware supply-chain compromise (counterfeit components, interdicted chips, vendor-firmware reflash).

---

## 7. MITRE EMB3D — threat-model framework for embedded devices

`emb3d.mitre.org` — *EMB3D Threat Model* by MITRE, Red Balloon Security, and Narf. **Version 2.0 released 22 April 2025**; minor bug-fix update v2.0.1 on 29 April 2025; maintenance release **v2.0.2 on 1 June 2026** (site usability, publishing workflow and documentation — no change to the threat or mitigation content). Living framework, updated regularly. <!-- Audited 2026-09-16: EMB3D v2.0.2 (2026-06-01) confirmed at emb3d.mitre.org/subtabs/version-history.html per source-verification.md, retrieved 2026-09-16; content model unchanged from v2.0. -->

<!-- Audited 2026-05-26: EMB3D v2.0 verified at emb3d.mitre.org, retrieved 2026-05-26. Four threat categories with TID numbering ranges as below. Three mitigation tiers (Foundational, Intermediate, Leading). Alignment with CWE, MITRE ATT&CK, CVE. -->

EMB3D organises threats by **device property** — pick the properties the device under analysis has, walk the threats EMB3D maps to each property. Four threat categories:

| Category | TID range | Coverage |
|---|---|---|
| Hardware | TID-101 to TID-119 | Physical-device threats — JTAG exposure, glitching, side-channel, chip-off, supply-chain interdiction |
| System Software | TID-201 to TID-226 | OS, firmware, bootloader, RTOS threats — bootkit, privilege escalation, kernel exploit, weak update mechanism |
| Application Software | TID-301 to TID-330 | Application-layer threats on the device — memory corruption, weak crypto, hardcoded credentials, undocumented services |
| Networking | TID-401 to TID-412 | Communication protocol and network-based threats on the device — Modbus / DNP3 / Zigbee / BLE / cellular weaknesses |

**Three mitigation tiers** help vendors prioritise:

- **Foundational** (≈45 mitigations) — should be implemented in any device; the floor.
- **Intermediate** (≈32 mitigations) — additional defences for moderate-threat environments.
- **Leading** (≈10 mitigations) — best-in-class; for high-threat environments.

EMB3D aligns with **Common Weakness Enumeration (CWE)**, **MITRE ATT&CK**, and **CVE**; mappings are part of the published framework. Use EMB3D the way `mitre-attack-cloud-and-containers.md` recommends using ATT&CK — as an elicitation lens: identify your device properties, walk the EMB3D threats those properties enable, decide for each whether it applies, what tier of mitigation you will deploy.

Cross-reference. For OT-side ATT&CK for ICS — the system-level adversary catalogue that runs above EMB3D — see `ot-ics-iot-threats.md` §4.

---

## 8. Regulatory frame — EU CRA, UK PSTI, AU Voluntary Code, CISA Secure by Design

### 8.1 EU Cyber Resilience Act — Regulation (EU) 2024/2847

`eur-lex.europa.eu/eli/reg/2024/2847/oj/eng`. Horizontal cybersecurity regulation for products with digital elements placed on the EU market.

<!-- Audited 2026-05-26: CRA timeline and structure verified at digital-strategy.ec.europa.eu/en/policies/cra-summary, retrieved 2026-05-26. Annex I is the essential requirements; verbatim text not reproduced here due to length and copyright — consult EUR-Lex for the legally authoritative text. -->

**Timeline:**
- **In force:** 10 December 2024.
- **11 June 2026** — conformity assessment body notification procedures activated.
- **11 September 2026** — vulnerability and incident reporting obligations (Article 14) **commenced — now in force.** ENISA's CRA Single Reporting Platform became operational the same day; manufacturers report through it. Open-source software stewards pick up the same reporting obligations from 11 December 2027. Penalties for reporting-obligation breaches: up to EUR 15 million or 2.5% of global annual turnover, whichever is higher.
- **11 December 2027** — full regulatory applicability (Annex I essential requirements, conformity assessment, CE marking).

<!-- Audited 2026-09-16: CRA reporting obligations commenced on schedule 11 September 2026 via the ENISA Single Reporting Platform — no delay; reframed from "commence" to "in force". Full application 11 December 2027 unchanged. Per digital-strategy.ec.europa.eu/en/policies/cra-reporting and eur-lex.europa.eu/eli/reg/2024/2847/oj, retrieved 2026-09-16. -->

**What "in force" means for a design review today.** A manufacturer already placing products with digital elements on the EU market is on the 24-hour early-warning clock *now*, regardless of whether the product itself must yet meet Annex I. The threat model therefore needs a *detection-to-report* path for actively exploited vulnerabilities — telemetry that can distinguish exploitation from malfunction, an owner who can make the "actively exploited" call, and a pre-registered Single Reporting Platform account — before it needs the full Annex I conformity story.

**Annex I — Essential cybersecurity requirements** (two parts; consult EUR-Lex for the legally authoritative verbatim text):

- **Part I — Product properties.** Cybersecurity-by-design and -default requirements: secure default configuration, protection against unauthorised access, confidentiality and integrity protection for stored / transmitted data, processing only of data necessary for intended use, resilience and availability under attack, design that minimises attack surfaces, exploit mitigation techniques, security update and vulnerability handling capabilities.
- **Part II — Vulnerability handling processes.** Manufacturer-side processes: identify and document vulnerabilities (incl. SBOM), address vulnerabilities without delay through security updates, apply security testing, publish information on fixed vulnerabilities, establish coordinated vulnerability disclosure policy, share information about vulnerabilities, ensure security updates are delivered securely.

**Vulnerability reporting timeline** (Article 14, in force since 11 September 2026) — manufacturers must notify the designated CSIRT and ENISA via the Single Reporting Platform:

- **24 hours** — Early-warning notification of an actively exploited vulnerability.
- **72 hours** — Primary incident notification.
- **14 days** — Final report for actively exploited vulnerabilities requiring fixes.
- **1 month** — Final report for severe incidents.

**Conformity assessment paths:**

- **Self-Assessment (Module A)** — internal control procedure; restricted for important / critical product classes.
- **Third-Party Assessment** — notified-body evaluation (Modules B+C or H).
- **European Cybersecurity Certification Schemes** — where the Commission has designated availability.

Important Class II and critical products require third-party assessment or certification — self-assessment is not permitted.

### 8.2 UK Product Security and Telecommunications Infrastructure Act 2022 (PSTI)

`legislation.gov.uk/ukpga/2022/46` and the *Product Security and Telecommunications Infrastructure (Security Requirements for Relevant Connectable Products) Regulations 2023*. **In force from 29 April 2024.** Three legally required security requirements for consumer connectable products sold in the UK:

<!-- Audited 2026-05-26: UK PSTI three requirements verified at legislation.gov.uk/ukpga/2022/46 and PSTI Regulations 2023, retrieved 2026-05-26. In force since 29 April 2024. -->

1. **No universal default passwords.** Each connectable product must have a unique password before leaving the factory; passwords must not be based on unique product identifiers (serial numbers, MAC addresses) without encryption, and must not be otherwise guessable per current good industry practice.
2. **Vulnerability disclosure point of contact.** Manufacturers must publish a clear, publicly available process by which security researchers can report vulnerabilities and must make commitments about how they will respond.
3. **Transparency on minimum security update period.** Manufacturers must publish, in language consumers without technical knowledge can understand, how long the product will receive security updates.

A *Statement of Compliance* must accompany each product placed on the market.

### 8.3 Australia — Voluntary Code of Practice for Consumer IoT

Department of Home Affairs, *Code of Practice: Securing the Internet of Things for Consumers* (September 2020). Thirteen principles aligned to the same baseline as ETSI EN 303 645 (see `ot-ics-iot-threats.md` §7 for the broader IoT-at-scale frame). The Code itself remains **voluntary**, but the legislative move to mandatory requirements has happened: **Part 2 of the *Cyber Security Act 2024* (Cth)** (Act No. 98 of 2024, Royal Assent 29 November 2024) empowers mandatory security standards for consumer *connectable products* supplied in Australia, made by rules and modelled on the UK PSTI trio in §8.2 (no universal default passwords, vulnerability disclosure policy, minimum security-update period) with a manufacturer's statement of compliance. Design to the PSTI three as the AU floor now; confirm the current rules, product scope and commencement on `homeaffairs.gov.au` before citing a date.

<!-- Audited 2026-09-16: Cyber Security Act 2024 Part 2 (security standards for smart devices) added per legislation.gov.au/C2024A00098, retrieved 2026-09-16. The Code of Practice remains voluntary; the rules' commencement date and scope were not re-verified — flagged for confirmation. -->

### 8.4 US CISA Secure by Design

`cisa.gov/resources-tools/resources/secure-by-design`. Joint guidance with international partners (Australia ASD/ACSC, Canada CCCS, UK NCSC, Germany BSI, NL NCSC-NL, NZ NCSC-NZ, Norway NCSC-NO, Korea KISA, Israel INCD, Singapore CSA, Japan JPCERT/CC, Czech NÚKIB). Three principles for software manufacturers:

<!-- Audited 2026-05-26: CISA Secure by Design three principles per cisa.gov/resources-tools/resources/secure-by-design, retrieved 2026-05-26. Updated 2024 guidance includes OT-specific addendum distinguishing embedded firmware security from application-layer controls. -->

1. **Take ownership of customer security outcomes.** Shift the security burden from customers to manufacturers; do not rely on customers to fix defects in the manufacturer's product.
2. **Embrace radical transparency and accountability.** Publish complete, accurate vulnerability advisories; publish complete CVE records; disclose what is known and unknown about defects.
3. **Lead from the top.** Executive commitment to make security a critical element of product development — not a layer added late by a security team. Build the organisational structure that makes principle 1 and principle 2 sustainable.

The 2024 updated guidance includes an OT-specific addendum distinguishing embedded-firmware security from application-layer controls. For US federal procurement, CISA-aligned secure-by-design becomes increasingly relevant.

---

## 9. Worked example — connected consumer device DFD walk

A connected smart-home camera. The team must design for EU CRA conformity (Class II — important product) and UK PSTI compliance.

**DFD elements:**

- **Physical device** (external entity from the cloud back-end's view; internal entities at device level: SoC, secure element, NAND flash, image sensor, wireless modem).
- **OTA update channel** (data flow from manufacturer cloud → device).
- **Telemetry channel** (data flow from device → manufacturer cloud).
- **Companion app** (external entity; mobile-side process).
- **User Wi-Fi network** (data store — credentials cached on device).

**Trust boundaries:**

- Around the secure element (key storage; isolated from the application SoC).
- Around the SoC firmware (verified-and-measured boot chain).
- Around the OTA update channel (signed update payloads; rollback-protected).
- IT/OT-style boundary between the user's home network and the manufacturer cloud.

**STRIDE pass (selected threats):**

- **Spoofing** — counterfeit device firmware claiming to be genuine; manufacturer impersonation in update channel. Mitigations: device-attestation key in secure element; OTA payload signature verification; CRA Annex I Part I "protection against unauthorised access".
- **Tampering** — modified firmware after factory; modified telemetry; tampered OTA payload. Mitigations: verified boot from secure element; HMAC-protected telemetry; signed OTA with rollback counter in TPM-equivalent NVRAM; CRA Part I "integrity protection".
- **Repudiation** — manufacturer cannot prove a device was running a specific firmware version. Mitigations: measured boot reports to telemetry; remote attestation; CRA Part II vulnerability-handling traceability.
- **Information Disclosure** — Wi-Fi credentials on device; video feed in transit / at rest. Mitigations: encrypted external NAND; encrypted-at-rest video; TLS 1.3 in transit; CRA Part I "confidentiality protection".
- **Denial of Service** — modem flooding; pathological OTA payload; battery-drain attack. Mitigations: rate limits at the modem-firmware level; CRA Part I "resilience and availability".
- **Elevation of Privilege** — JTAG-port abuse for shell access; bootloader unlock; companion-app-to-firmware command injection. Mitigations: JTAG disabled on production silicon; bootloader-unlock fuse blown post-factory; companion-app command validation.

**PSTI compliance check:**

- *No universal default passwords* — per-device unique credential at factory, derived from secure-element key, not from serial number.
- *Vulnerability disclosure point of contact* — published `/security` URL; coordinated disclosure SLA in the published policy.
- *Transparency on update period* — packaging and online product page state minimum support period in months; statement of compliance attached.

**EMB3D pass (selected device properties drive selected TIDs):**

- Device has JTAG → TID-101+ (Hardware) class.
- Device has external SPI flash for firmware → TID-201+ (System Software) and bus-interposition concerns.
- Device exposes RTSP for local video → TID-401+ (Networking).

Each EMB3D-mapped threat gets a foundational mitigation (PSTI / CRA floor) or higher tier where the threat model justifies.

---

## 10. Cross-references

- **For the system-level OT/ICS/IoT extension (distinct from this device-level file)** — `ot-ics-iot-threats.md`. Use both for connected industrial products: this file for the device, that file for the system.
- **For confidential computing — TEEs in server contexts** — `confidential-computing-and-tees.md`. The hardware-root-of-trust patterns overlap; this file covers consumer / embedded TEEs; that file covers server CPU and GPU TEEs.
- **For ATT&CK for ICS (the system-level adversary lens that runs above EMB3D for industrial devices)** — `ot-ics-iot-threats.md` §4 and `mitre-attack-cloud-and-containers.md`.
- **For supply-chain frameworks (SLSA, in-toto, Sigstore, SBOM) that apply to the firmware build pipeline** — `supply-chain-frameworks.md`. HBOM is the hardware analogue; combine the three for a complete bill of materials.
- **For mitigations catalogue updates (secure boot, hardware-rooted keys as Tampering and Spoofing mitigations)** — `mitigations.md` §§1 (Spoofing), 2 (Tampering).
- **For domain-cryptosystems patterns (constant-time, side-channel-aware implementations)** — `domain-cryptosystems.md`. Side-channel hardening lives there; this file says when to invest in it.
- **For accounts and identity patterns (per-device unique credentials, factory provisioning)** — `domain-accounts-identity.md`.
- **For passkeys / WebAuthn (FIDO authenticators are themselves embedded devices with hardware roots of trust)** — `domain-accounts-identity.md` §2.6.
- **For automotive (ISO/SAE 21434, UN R155, Uptane) and medical-device cybersecurity (FDA Premarket Cybersecurity Guidance, IEC 62304)** — `automotive-cybersecurity.md` and `medical-device-cybersecurity.md`. Both sit on top of this file's device-level controls (secure boot, hardware root of trust, signed OTA) and add the sector's TARA / risk-management process and regulator. *[Audit note 2026-05-26: extensions pending.]* <!-- Audited 2026-09-16: extensions now published; "issue #8 backlog" pointer replaced. -->
- **For AU regulatory context (Voluntary Code positioning relative to broader 2023–2030 Cyber Security Strategy)** — `australian-privacy-landscape.md` and the SOCI Act treatment in `ot-ics-iot-threats.md` §8.
