# MITRE D3FEND — defensive technique mapping

> Sources (all retrieved 2026-05-26; re-verified 2026-09-16): MITRE D3FEND (`d3fend.mitre.org`) — defensive countermeasure knowledge graph, sibling of MITRE ATT&CK; D3FEND ontology v1.6.0 (31 August 2026); D3FEND Common Knowledge Graph (D3FEND-CKG); ATT&CK-D3FEND mapping at `d3fend.mitre.org/resources/d3fend-tactics-techniques.json`.

<!-- Audited 2026-05-26: new reference file added per GitHub feature request #7 Part A. D3FEND verified at d3fend.mitre.org, retrieved 2026-05-26. Current public version retrieved as 1.4.0; D3FEND's "Add ATT&CK Mapping" capability is the integration this file documents. Note: SKILL.md "framework state" currency anchor matches. -->
<!-- Audited 2026-09-16: D3FEND ontology version updated from 1.4.0 to 1.6.0 (released 2026-08-31; frontend v0.26.0) per d3fend.mitre.org/version/, retrieved 2026-09-16. Seven tactics re-verified verbatim against the matrix header at d3fend.mitre.org — unchanged. D3FEND for Operational Technology extension (announced 2025-12-16) noted in §1. -->

D3FEND is the defensive counterpart to MITRE ATT&CK (`mitre-attack-cloud-and-containers.md` for the Cloud / Containers matrices; `ot-ics-iot-threats.md` §4 for ATT&CK for ICS; `mitre-atlas.md` for ATLAS). Where ATT&CK catalogues *what attackers do*, D3FEND catalogues *what defenders do about it* — and bridges the two via a published mapping.

This file routes practitioners to D3FEND where STRIDE-keyed mitigations in `mitigations.md` are insufficient or where the team prefers an attack-technique-keyed defensive view.

## Table of contents

1. D3FEND structure — seven tactics, knowledge-graph defensive techniques
2. The ATT&CK-to-D3FEND mapping
3. STRIDE-to-D3FEND crosswalk
4. When to reach for D3FEND (and when not)
5. Cross-references

---

## 1. D3FEND structure — seven tactics, knowledge-graph defensive techniques

D3FEND organises defensive techniques under **seven top-level tactics** (verbatim per `d3fend.mitre.org`):

1. **Model** — Apply security engineering practices to characterise the system and the threat surface before defences are designed. Inventorying assets, mapping data flows, baselining behaviour. *Threat-modelling work itself lives here — this skill is a Model-tactic activity in D3FEND terms.*
2. **Harden** — Reduce the attack surface and remove preconditions for attack: application hardening, credential hardening, message hardening, platform hardening.
3. **Detect** — Identify adversary activity in progress: file analysis, identifier analysis, message analysis, network traffic analysis, platform monitoring, process analysis, user-behaviour analysis.
4. **Isolate** — Constrain compromise: execution isolation, network isolation.
5. **Deceive** — Mislead the adversary: decoy environment, decoy object.
6. **Evict** — Remove the adversary: credential eviction, process eviction.
7. **Restore** — Return to known-good state: restore access, restore object.

<!-- Audited 2026-05-26: seven top-level tactics per d3fend.mitre.org, retrieved 2026-05-26. Note Model is one of the seven — this includes threat modelling itself. -->

Under each tactic, D3FEND defines a tree of **defensive techniques** (e.g. under *Harden* → Application Hardening → Process Segment Execution Prevention). Each technique has digital artefacts (the data structures, events, and assets it consumes or modifies), implementations (concrete products and capabilities that realise the technique), and references to the academic literature behind it. The resulting **D3FEND Common Knowledge Graph (D3FEND-CKG)** is queryable; D3FEND publishes the graph and the JSON exports.

**D3FEND for Operational Technology.** Since the OT extension (announced 16 December 2025 as the most significant expansion since initial release, now integrated into the main knowledge graph) D3FEND also carries OT-specific digital artefacts and defensive techniques — *OT Control Command*, *OT Sensor*, *OT Network Traffic* and their associated hardening / detection techniques. When the system under review includes ICS / SCADA / building-automation components, pair the ATT&CK for ICS adversary lens in `ot-ics-iot-threats.md` §4 with these OT artefacts rather than forcing OT defences through the enterprise-IT technique tree. <!-- Audited 2026-09-16: D3FEND OT extension noted per d3fend.mitre.org (OT artefacts visible in the v1.6.0 knowledge graph), retrieved 2026-09-16. -->

---

## 2. The ATT&CK-to-D3FEND mapping

D3FEND publishes a bidirectional mapping between ATT&CK techniques (T-IDs) and D3FEND defensive techniques (D3-IDs). The mapping is the threading element — for every ATT&CK technique the adversary uses, query the mapping for defensive techniques that the academic literature and field practice show as effective.

Workflow:

1. The TM identifies threats (STRIDE / ATT&CK / ATLAS).
2. For each ATT&CK technique surfaced, query the D3FEND mapping.
3. The mapping returns one or more D3FEND defensive techniques (e.g. T1055 *Process Injection* maps to Process Code Segment Verification, Process Spawn Analysis, and others).
4. For each D3FEND technique, the implementations field cites concrete tools and capabilities; the team chooses based on existing stack and risk-acceptance budget.

The mapping is also useful in reverse — *"if we deploy this defensive technique, which ATT&CK techniques does it address?"* — for prioritising investment.

---

## 3. STRIDE-to-D3FEND crosswalk

A practitioner crosswalk from STRIDE letters to D3FEND tactics for common threats. Not exhaustive; use as the elicitation lens, not the checklist.

| STRIDE | Common D3FEND tactics | Example defensive techniques |
|---|---|---|
| **S**poofing | Harden (Credential Hardening); Detect (Identifier Analysis) | Multi-factor Authentication; Authentication Cache Invalidation; Credential Rotation; Identifier Reputation Analysis |
| **T**ampering | Harden (Application Hardening, Platform Hardening); Detect (File Analysis, Process Analysis); Restore (Restore Object) | Integrity Monitoring; Process Code Segment Verification; Binary Signature Validation; Restore from Backup |
| **R**epudiation | Detect (User Behaviour Analysis); Harden (Message Hardening) | Authorisation Event Thresholding; Session Duration Analysis; Cryptographic Signing of Logs |
| **I**nformation Disclosure | Harden (Application Hardening); Isolate (Network Isolation); Detect (Network Traffic Analysis) | Memory Boundary Tracking; Encrypted Tunnels (mTLS / IPsec); Egress Filtering; Outbound Data Loss Prevention |
| **D**enial of Service | Harden (Platform Hardening); Isolate (Execution Isolation); Detect (Platform Monitoring) | Rate Limiting; Per-User Quotas; Inbound Traffic Filtering; Resource Quota; Process Eviction |
| **E**levation of Privilege | Isolate (Execution Isolation); Detect (Process Analysis); Evict (Process Eviction, Credential Eviction) | Mandatory Access Control; Process Spawn Analysis; Privilege Reduction; Credential Revocation |

For the corresponding STRIDE-keyed *mitigations* (the design-time control set Shostack catalogued), see `mitigations.md`. D3FEND adds the operational-defence-technique-keyed lens; both lenses point to controls — D3FEND with the academic / field-practice citation chain attached.

---

## 4. When to reach for D3FEND (and when not)

### Reach for D3FEND when

- The engagement requires a defensible **academic-and-field-practice citation chain** for chosen defences — regulated programmes, certification submissions, audit defence.
- The team's downstream operational stack (SOC, IR, threat hunting) is ATT&CK-keyed and a D3FEND lens harmonises design-time TM with operational tooling.
- Mapping defences to ATT&CK techniques is required — e.g. for SLSA / SSDF / OpenSSF Scorecard work where the mapping is a procurement artefact (see `supply-chain-frameworks.md`).
- The threat model is detection-and-response heavy (`processing-and-validation.md` §13 — TM-to-detection bridge); D3FEND's Detect tactic is the canonical control taxonomy.

### Do not reach for D3FEND when

- The engagement is sprint-pace and the team has not yet completed a baseline STRIDE pass. The Shostack mitigations catalogue in `mitigations.md` is faster to apply and most teams' first iteration ends with bug fixes, not detection rules.
- The system is novel enough that ATT&CK technique mapping does not yet apply (greenfield design where the threat surface is not yet operationally characterised).
- The deliverable is a board-level threat model where defensive-technique granularity is the wrong level.

---

## 5. Cross-references

- **For STRIDE-keyed mitigations (the Shostack catalogue)** — `mitigations.md`. Same controls; STRIDE-letter lens.
- **For ATT&CK Cloud / Containers (the adversary lens D3FEND maps to)** — `mitre-attack-cloud-and-containers.md`.
- **For ATT&CK for ICS (the OT-side adversary lens)** — `ot-ics-iot-threats.md` §4.
- **For ATLAS (the AI-side adversary lens)** — `mitre-atlas.md`.
- **For TM-to-detection-engineering bridge (where D3FEND's Detect tactic is most useful)** — `processing-and-validation.md` §13.
- **For supply-chain frameworks that consume the ATT&CK-D3FEND mapping** — `supply-chain-frameworks.md` (SLSA, SSDF, OpenSSF Scorecard).
- **For the "play chess" heuristic — when you mitigate a threat, ask what the attacker does next; D3FEND techniques pair with this discipline** — `processing-and-validation.md` §4.2.
