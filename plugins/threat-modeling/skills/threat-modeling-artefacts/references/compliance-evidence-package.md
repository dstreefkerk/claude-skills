# Reference — compliance evidence package

A compliance evidence package maps threat-modelling coverage to a regulatory framework. It is what an auditor wants to see. It is what a security team produces *once* and refers back to many times.

## Purpose

The package shows that the threat model and its mitigations address the controls of one or more regulatory frameworks. It does **not** interpret whether each control is satisfied — that is the auditor's job. The skill produces the *mapping*; the org's compliance function produces the *judgement*.

## Frameworks covered

Four templates ship with the skill:

| Framework | Template | When applicable |
|---|---|---|
| **APRA CPS 234** (Information Security) | `assets/templates/apra-cps-234-mapping.md` | APRA-regulated entities in Australia — banks, insurers, superannuation funds and their service providers. |
| **OWASP ASVS** (Application Security Verification Standard) | `assets/templates/owasp-asvs-evidence.md` | Any application — used as a general AppSec benchmark, often required by enterprise procurement. |
| **ISO/IEC 27001:2022 Annex A** | `assets/templates/iso-27001-annex-a-mapping.md` | Orgs with ISO 27001 certification or pursuing it. |
| **NIST CSF 2.0** | `assets/templates/nist-csf-2-mapping.md` | Orgs using NIST CSF as their framework — common in critical infrastructure, US-facing entities, and orgs aligning with the SEC cyber disclosure rules. |

If multiple frameworks apply, produce a package per framework. Don't try to merge them — each framework has its own taxonomy and reviewers expect to see their framework's structure.

## Mapping format

Each template uses the same row format:

| Field | Required | Notes |
|---|---|---|
| Control ID | yes | The canonical ID from the framework — e.g. `CPS 234 §27(a)`, `ASVS L2 V2.1.1`, `ISO 27001:2022 A.5.7`, `NIST CSF 2.0 PR.AA-01`. |
| Control statement | yes | Verbatim from the framework. Don't paraphrase — auditors check this. |
| Threats addressed | yes | Threat IDs from the TM document, comma-separated. May be empty if the control isn't relevant to any modelled threat. |
| Mitigations implementing this | yes | Mitigation IDs or short descriptions. |
| Evidence | yes | Where the auditor can verify — link, document name, control ID in the org's ISMS. |
| Coverage status | yes | Covered / Partial / Uncovered / Not applicable. |
| Notes | optional | Why the status is what it is; planned follow-up. |

## Coverage status values

Four values, each with a precise meaning:

- **Covered** — the control is fully addressed by the threats modelled and the mitigations in place or in progress.
- **Partial** — the control is partly addressed; some aspects are not in scope of the threat model or some mitigations are pending.
- **Uncovered** — the control applies but is not addressed by this engagement. A reason must be given.
- **Not applicable** — the control does not apply to this system. A reason must be given (e.g. *"This control governs cryptographic key management for legacy systems; this system uses cloud KMS exclusively"*).

The auditor will challenge **Uncovered** and **Not applicable**. Always include the reason inline.

## Per-framework notes

### APRA CPS 234

The prudential standard covers information security for APRA-regulated entities. Key clauses for threat-model mapping:

- **§22** — board engagement with information security.
- **§23** — clear roles and responsibilities.
- **§24** — information security capability commensurate with vulnerabilities and threats.
- **§25** — information security policy framework.
- **§26** — information asset identification and classification.
- **§27** — implementation of controls.
- **§28** — incident management.
- **§29** — testing of control effectiveness.
- **§30** — internal audit.
- **§35–36** — notification to APRA (within 72 hours of a material incident; within 10 business days of identifying a material control weakness).

The threat-model maps mainly to §24 (capability), §26 (classification — what data is at risk), §27 (controls implementing mitigations), and §29 (testing — the security acceptance criteria).

Live source: `apra.gov.au/sites/default/files/cps_234_july_2019_for_public_release.pdf`. Verify the current version when producing the artefact.

### OWASP ASVS

Three verification levels — L1 (basic), L2 (standard for most applications), L3 (high-assurance). Pick the level the system targets.

The control IDs follow `Vchapter.section.subsection` — e.g. `V2.1.1` is the first sub-control under V2 (Authentication) §1.

ASVS is the most-granular framework — typical applications have 100+ relevant controls. Don't try to map every control; focus on the ones the threat model genuinely addresses. Mark the rest as out of scope of the threat-modelling engagement (not the same as **Not applicable** to the system).

Live source: `owasp.org/www-project-application-security-verification-standard/`. The current published version at the time of writing this skill is 4.0.3 (October 2023); a v5.0 release is in progress at OWASP. Check current state.

### ISO/IEC 27001:2022 Annex A

93 controls, organised under four themes:
- **A.5** — Organisational (37 controls).
- **A.6** — People (8 controls).
- **A.7** — Physical (14 controls).
- **A.8** — Technological (34 controls).

A threat model typically maps mainly to A.5 and A.8 — organisational controls (e.g. A.5.7 *threat intelligence*, A.5.8 *information security in project management*) and technological controls (e.g. A.8.2 *privileged access rights*, A.8.16 *monitoring activities*).

The 27001:2022 revision consolidated and added controls compared to the 2013 version. If the org is still using 2013, note this and produce the mapping against 2013 — but flag the upcoming change.

Live source: `iso.org/standard/27001` (the standard itself is paywalled; overview pages and Annex A summaries are public).

### NIST CSF 2.0

Six functions (the new GOVERN function was added in v2.0, alongside the original five from v1.1):
- **GOVERN** (GV) — risk management, roles, supply chain.
- **IDENTIFY** (ID) — asset management, risk assessment.
- **PROTECT** (PR) — access control, data security, platform security.
- **DETECT** (DE) — continuous monitoring, adverse event detection.
- **RESPOND** (RS) — incident response.
- **RECOVER** (RC) — recovery planning, communications.

Categories and subcategories sit underneath. Subcategory IDs follow `Function.Category-Subcategory` — e.g. `PR.AA-01`.

A threat-model maps mainly to GOVERN (where the engagement is positioned in the program) and PROTECT (mitigations). It also touches IDENTIFY (asset classification) and DETECT (logging requirements derived from threats).

Live source: `nist.gov/cyberframework` and `csrc.nist.gov/Projects/cybersecurity-framework`. NIST CSF 2.0 was published February 2024.

## Customisation points

- **Frameworks included** — pick the ones the org is obligated by. Adding more isn't free — each one requires maintenance.
- **Control set within a framework** — narrow to the controls in scope for the engagement. State the scoping rule in the package introduction.
- **Evidence column** — links to the org's GRC tool (Vanta, Drata, ServiceNow GRC, OneTrust, etc.) when one is used. Otherwise a document reference.
- **Coverage status taxonomy** — some orgs add *"Compensating control in place"* as a fifth status. Fine; document the meaning.

## What good looks like

- Control statements are verbatim from the framework.
- Every control marked **Covered** has at least one threat ID and at least one mitigation listed.
- Every control marked **Not applicable** has a written reason.
- Coverage gaps are visible — the auditor doesn't have to ask *"what didn't you cover?"*.
- Evidence links resolve to current, accessible documents.

## What bad looks like

- A mapping that claims **Covered** with no threat IDs or mitigations.
- Paraphrased control statements (auditors check).
- Every control marked **Covered** with no caveats.
- Evidence links that 404 or point to outdated documents.

## See also

- Worked examples: `assets/worked-examples/acme-lending-compliance/` (one per framework).
- Templates: `assets/templates/apra-cps-234-mapping.md`, `owasp-asvs-evidence.md`, `iso-27001-annex-a-mapping.md`, `nist-csf-2-mapping.md`.
- Framework currency: run the `update-threat-modeling-resources` skill if any framework version looks out of date.
