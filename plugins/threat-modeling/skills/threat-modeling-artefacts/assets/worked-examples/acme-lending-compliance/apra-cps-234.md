# APRA CPS 234 — control mapping — Acme Lending partner platform

| Field | Value |
|---|---|
| System | Acme Lending — Partner platform |
| Source threat model | `acme-lending-threat-model.md` v1.0 |
| Framework | APRA Prudential Standard CPS 234 *Information Security* |
| Framework version / date | July 2019, current at `apra.gov.au` as of 2026-05-05 |
| Prepared by | Mei Tanaka (Compliance Lead) with Priya Mehta (Security Architect) |
| Date | 2026-05-05 |

## Scoping

This mapping covers CPS 234 clauses §22–§30. Notification obligations (§35 — 72-hour notification of material incidents; §36 — 10-business-day notification of material control weaknesses) sit in the incident response programme and are referenced under §28. The mapping is at the partner-platform level; some clauses (e.g. §22 board engagement) reference Acme's broader ISMS rather than this engagement specifically.

## Mapping

### §22 — Board oversight

| Field | Value |
|---|---|
| Control statement | "The Board of an APRA-regulated entity is ultimately responsible for ensuring that the entity maintains its information security." |
| Threats addressed | N/A — governance control, not a system threat |
| Mitigations | Board IT and Security Committee receives quarterly threat-modelling updates; the partner-platform threat model is on the agenda for the May 2026 committee meeting. |
| Evidence | Acme Lending ISMS-GOV-001; minutes of the Board IT and Security Committee 2026-02-12 |
| Coverage status | Covered |
| Notes | Inherits from Acme's broader governance programme. |

### §23 — Roles and responsibilities

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity must clearly define the information security-related roles and responsibilities of the Board, senior management, governing bodies and individuals." |
| Threats addressed | N/A — governance control. RACI for the partner platform (in `acme-lending-kickoff-pack.md` §5) demonstrates clear ownership per surface. |
| Mitigations | Documented RACI; named owners per surface; named owners per threat in the TM document. |
| Evidence | `acme-lending-kickoff-pack.md` §5; `acme-lending-threat-model.md` §7 (every threat has a named owner). |
| Coverage status | Covered |
| Notes | |

### §24 — Information security capability

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity must maintain an information security capability commensurate with the size and extent of threats to its information assets, and which enables the continued sound operation of the entity." |
| Threats addressed | All — the threat model itself is the evidence of the capability. |
| Mitigations | Dedicated security architect engaged for three weeks on this platform; squad self-serve programme extending capability into engineering; documented design-time threat modelling per Shostack methodology. |
| Evidence | `acme-lending-threat-model.md` v1.0; `acme-lending-squad-kickstart-completed.md` (squad self-serve demonstrates capability extension). |
| Coverage status | Covered |
| Notes | |

### §25 — Policy framework

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity must maintain an information security policy framework commensurate with its exposures to vulnerabilities and threats." |
| Threats addressed | N/A — references the broader policy framework. The TM enforces specific policies (data classification, secrets, encryption). |
| Mitigations | Acme Lending ISMS policy framework v3.2; data classification policy applied to applicant data; secrets management standard applied via AWS Secrets Manager. |
| Evidence | ISMS-POL-* documents; assumptions A3 and A4 in `acme-lending-threat-model.md` §3. |
| Coverage status | Covered |
| Notes | |

### §26 — Information asset identification and classification

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity must classify its information assets, including those managed by related parties and third parties, by criticality and sensitivity." |
| Threats addressed | TM-DATA-001, TM-DATA-002, TM-DATA-003 (each rests on the classification of applicant data as Highly Sensitive PII). |
| Mitigations | Applicant data classified as Highly Sensitive PII per ISMS classification policy v3.2; classification applied in DFD and trust-boundary analysis. |
| Evidence | `acme-lending-threat-model.md` §3 assumption A3; ISMS-CLS-001. |
| Coverage status | Covered |
| Notes | |

### §27 — Implementation of controls

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity must have information security controls to protect its information assets, including those managed by related parties and third parties, that are implemented in a timely manner and that are commensurate with: (a) vulnerabilities and threats to the information assets; (b) the criticality and sensitivity of the information assets; (c) the stage at which the information assets are within their life-cycle; and (d) the potential consequences of an information security incident." |
| Threats addressed | All 22 threats in the TM document. |
| Mitigations | M-001 through M-022. Detailed in `acme-lending-threat-model.md` §8. |
| Evidence | TM document §7 (threats) and §8 (mitigations summary); CI pipeline test artefacts; Terraform module commits. |
| Coverage status | Partial — 4 of 22 threats fully mitigated as of 2026-05-08; 16 in progress with target dates before August launch; 2 identified pending further engagement. |
| Notes | Coverage progresses weekly; risk register tracks mitigation status. Partial status is acceptable per §27(c) (life-cycle stage) — system is pre-launch. |

### §28 — Incident management

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity must have robust mechanisms in place to detect and respond to information security incidents in a timely manner." |
| Threats addressed | All — every threat has logging requirements (see security acceptance criteria) that feed the incident response programme. |
| Mitigations | Audit logging requirements applied per-threat (M-012 structured logging); logs ship to S3 with 7-year retention; alerting integrated with the existing SOC programme. |
| Evidence | `acme-lending-security-acceptance-criteria.md` (logging requirements per scenario); SOC playbook integration ticket SOC-2026-045. |
| Coverage status | Covered |
| Notes | Inherits incident response programme; partner-platform specific runbooks added (notably for TM-AUTH-001 broker credential leak detection and TM-LLM-001 prompt injection containment). |

### §29 — Testing of control effectiveness

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity must test the effectiveness of its information security controls through a systematic testing program. The nature and frequency of the systematic testing must be commensurate with: (a) the rate at which the vulnerabilities and threats change; (b) the criticality and sensitivity of the information asset; (c) the consequences of an information security incident; (d) the risks associated with exposure to environments where the APRA-regulated entity is unable to enforce its information security policies; and (e) the materiality and frequency of change to information assets." |
| Threats addressed | All — the security acceptance criteria provide testable conditions per threat. |
| Mitigations | Security acceptance criteria in Gherkin / user-story format with traceability to threat IDs; CI-integrated tests (BOLA suite, IMDSv2 enforcement, GitHub Actions pin guard); annual penetration test scheduled August 2026 ahead of launch. |
| Evidence | `acme-lending-security-acceptance-criteria.md`; CI test definitions in repo `acme-partner-platform-tests`; PT engagement scope PT-2026-Q3. |
| Coverage status | Partial — acceptance criteria written for 14 of 22 threats; CI tests landing through 30 April. |
| Notes | Coverage gaps (TM-AUTH-001, TM-ML-001 etc.) are operational controls tested through other means (process audit, retraining audit), not by acceptance criteria. |

### §30 — Internal audit

| Field | Value |
|---|---|
| Control statement | "An APRA-regulated entity's internal audit activities must include a review of the design and operating effectiveness of information security controls, including those maintained by related parties and third parties." |
| Threats addressed | N/A — audit framework, not system threats. |
| Mitigations | Internal Audit scheduled to review the partner-platform threat model and mitigations in Q4 2026, post-launch; scope includes broker third-party arrangements. |
| Evidence | Internal Audit plan 2026-IA-014 (line item: Partner Platform). |
| Coverage status | Covered |
| Notes | |

## Coverage summary

| Clause | Coverage status |
|---|---|
| §22 Board oversight | Covered |
| §23 Roles and responsibilities | Covered |
| §24 Information security capability | Covered |
| §25 Policy framework | Covered |
| §26 Asset identification and classification | Covered |
| §27 Implementation of controls | Partial (in-progress, on track for August launch) |
| §28 Incident management | Covered |
| §29 Testing of control effectiveness | Partial (in-progress) |
| §30 Internal audit | Covered |

## Open items

| Clause | Status | Action | Owner | Target date |
|---|---|---|---|---|
| §27 | Partial | Complete remaining mitigations per `acme-lending-risk-register.md` | Engineering leads | 2026-08-15 (launch date) |
| §29 | Partial | Complete acceptance-criteria-driven tests in CI | Daniel Kovac | 2026-04-30 |
| §29 | Partial | Penetration test engagement PT-2026-Q3 | Mei Tanaka | 2026-08-08 |
| §27 / §29 | Pending | Decision on follow-up engagement covering credit-risk ML retraining pipeline | Executive Leadership | 2026-05-31 |
