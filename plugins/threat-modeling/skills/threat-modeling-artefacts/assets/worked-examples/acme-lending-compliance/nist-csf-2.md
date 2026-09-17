# NIST Cybersecurity Framework 2.0 — mapping — Acme Lending partner platform

| Field | Value |
|---|---|
| System | Acme Lending — Partner platform |
| Source threat model | `acme-lending-threat-model.md` v1.0 |
| Framework | NIST Cybersecurity Framework 2.0 |
| Framework version | 2.0 (published February 2024, current at `nist.gov/cyberframework`) |
| Prepared by | Mei Tanaka with Priya Mehta |
| Date | 2026-05-05 |

## Scoping

This mapping covers GOVERN, IDENTIFY, and PROTECT functions in detail. DETECT, RESPOND, and RECOVER are addressed at the programme level by Acme's SOC and Incident Response programmes; this mapping references them where the threat model implies logging or monitoring requirements.

NIST CSF 2.0 is used at Acme as a supplementary framework alongside ISO 27001:2022 — ISO 27001 is the certification baseline; CSF 2.0 provides the function-categorisation used in enterprise-facing security posture summaries (notably for SOC 2 Type II auditors who often map to CSF subcategories).

## GOVERN (GV)

| Subcategory | Statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| GV.OC-01 | "The organizational mission is understood and informs cybersecurity risk management." | N/A — programme-level | Acme mission and risk appetite documented in Board IT and Security Committee charter | ISMS-GOV-001 | Covered | |
| GV.OC-03 | "Legal, regulatory, and contractual requirements regarding cybersecurity—including privacy and civil liberties obligations—are understood and managed." | TM-DATA-001 through TM-DATA-003, TM-LLM-001, TM-LLM-002 | APP 11; APRA CPS 234; APRA CPS 230; Australia's Voluntary AI Safety Standard | `apra-cps-234.md`; APP 11 review ISMS-LEG-014 | Covered | |
| GV.RM-01 | "Risk management objectives are established and agreed to by organizational stakeholders." | All | Risk register with severity matrix aligned to APRA CPS 234 thresholds; agreed by ELT | `acme-lending-risk-register.md`; severity matrix sign-off ELT-2026-002 | Covered | |
| GV.RM-02 | "Risk appetite and risk tolerance statements are established, communicated, and maintained." | All | Acme risk appetite statement; partner-platform deviation from baseline appetite recorded for TM-LLM-001 medium residual | Risk appetite statement RAS-v2; TM document §7 TM-LLM-001 | Covered | |
| GV.RR-01 | "Organizational leadership is responsible and accountable for cybersecurity risk and fosters a culture that is risk-aware, ethical, and continually improving." | N/A | Board IT and Security Committee; CISO reports to CFO | Org chart; committee charter | Covered | |
| GV.RR-02 | "Roles, responsibilities, and authorities related to cybersecurity risk management are established, communicated, understood, and enforced." | All | RACI per surface; named owners per threat | `acme-lending-kickoff-pack.md` §5; TM document §7 | Covered | |
| GV.SC-01 | "A cybersecurity supply chain risk management program, strategy, objectives, policies, and processes are established and agreed to by organizational stakeholders." | TM-CI-001, TM-INFRA-001 (image supply chain), TM-AUTH-001 (broker as third party) | M-020; broker MSA security clauses; container image signing on roadmap | Supply chain risk management programme SCRM-001; broker MSA template v2.1 | Partial | Container image signing post-launch |
| GV.SC-03 | "Cybersecurity supply chain risk management is integrated into cybersecurity and enterprise risk management, risk assessment, and improvement processes." | TM-CI-001, TM-AUTH-001 | Threat-modelling explicitly considers third-party supply chain (M-020, M-005); brokers treated as a regulated third-party class | TM document; broker onboarding security checklist | Covered | |
| GV.SC-08 | "Relevant suppliers, customers, and partners are included in incident planning, response, and recovery activities." | TM-WEBHOOK-001, TM-AUTH-001 | Bureau incident-comms protocol; broker breach-notification clauses in MSA | Bureau MSA appendices; broker MSA template §11 | Covered | |

## IDENTIFY (ID)

| Subcategory | Statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| ID.AM-01 | "Inventories of hardware managed by the organization are maintained." | N/A — cloud-based; inventory is the AWS account state | AWS Config inventory | AWS Config aggregator | Covered | |
| ID.AM-02 | "Inventories of software, services, and systems managed by the organization are maintained." | N/A | SBOM for each service via syft; inventoried in repo `acme-sbom-aggregator` | SBOM CI artefacts | Covered | |
| ID.AM-03 | "Representations of the organization's authorized network communication and internal and external network data flows are maintained." | All | DFD in `acme-lending-threat-model.md` §5; trust-boundary table §6 | TM document §5 §6 | Covered | |
| ID.AM-05 | "Assets are prioritized based on classification, criticality, resources, and impact on the mission." | TM-DATA-001 through TM-DATA-003 | Applicant data classified Highly Sensitive PII; classification flows into severity matrix | ISMS-CLS-001; TM document assumption A3 | Covered | |
| ID.AM-07 | "Inventories of data and corresponding metadata for designated data types are maintained." | TM-DATA-001 through TM-DATA-003 | Applicant data inventory; data-flow mapping in TM document §5 | TM document; data inventory DCAT-001 | Covered | |
| ID.RA-01 | "Vulnerabilities in assets are identified, validated, and recorded." | All | Threat-modelling identifies design-time vulnerabilities; vulnerability scanning in CI for known CVEs | TM document; CI pipeline scanning logs | Covered | |
| ID.RA-03 | "Internal and external threats to the organization are identified and recorded." | All | TM document threats §7 | TM document | Covered | |
| ID.RA-04 | "Potential impacts and likelihoods of threats exploiting vulnerabilities are identified and recorded." | All | Severity × likelihood scoring per threat; risk score in TM document §7 | TM document; risk register | Covered | |
| ID.RA-05 | "Threats, vulnerabilities, likelihoods, and impacts are used to understand inherent risk and inform risk response prioritization." | All | Risk score drives mitigation prioritisation; due dates aligned with risk score | TM document; risk register due dates | Covered | |
| ID.RA-06 | "Risk responses are chosen, prioritized, planned, tracked, and communicated." | All | Mitigations summary in TM §8; status tracked weekly in risk register | TM document §8; risk register | Covered | |
| ID.IM-01 | "Improvements are identified from evaluations." | N/A | Post-incident reviews feed into TM updates; squad self-serve programme improving capability | Squad self-serve report; PIR template | Covered | |
| ID.IM-02 | "Improvements are identified from security tests and exercises, including those done in coordination with suppliers and relevant third parties." | All | CI tests; planned PT; bureau integration testing | CI pipeline; PT-2026-Q3 | Partial | PT not yet executed |

## PROTECT (PR)

| Subcategory | Statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| PR.AA-01 | "Identities and credentials for authorized users, services, and hardware are managed by the organization." | TM-API-001, TM-AUTH-001, TM-AUTH-002, TM-AUTH-003 | M-001, M-005, M-006, M-007 | OAuth client credential lifecycle; broker portal MFA; JWT audience verification | Partial | M-007 landing 2026-04-10 |
| PR.AA-02 | "Identities are proofed and bound to credentials based on the context of interactions." | TM-AUTH-001 | Broker onboarding identity verification process | Broker onboarding SOP; MSA appendices | Covered | |
| PR.AA-03 | "Users, services, and hardware are authenticated." | TM-API-001 | OAuth 2.0 at ingress; per-endpoint auth assertions | TM document §7 TM-API-001; acceptance criteria | Mitigated | |
| PR.AA-04 | "Identity assertions are protected, conveyed, and verified." | TM-AUTH-003 | JWT signed by per-environment keys; aud claim verified | TM document §7 TM-AUTH-003; M-007 | Partial | |
| PR.AA-05 | "Access permissions, entitlements, and authorizations are defined in a policy, managed, enforced, and reviewed, and incorporate the principles of least privilege and separation of duties." | TM-API-002, TM-INFRA-001 | M-002, M-017 | Per-tenant authz middleware; per-namespace EKS Roles | Partial | |
| PR.AA-06 | "Physical access to assets is managed, monitored, and enforced commensurate with risk." | N/A — AWS shared responsibility | AWS data centre controls | AWS SOC 2 reports | Covered | |
| PR.AT-01 | "Personnel are provided with awareness and training so that they possess the knowledge and skills to perform general tasks with cybersecurity risks in mind." | N/A — programme-level | Annual security awareness; squad self-serve TM training | Training programme TRN-001 | Covered | |
| PR.DS-01 | "The confidentiality, integrity, and availability of data-at-rest are protected." | TM-DATA-001, TM-DATA-002, TM-DATA-003, TM-INFRA-002 | M-010, M-011, M-012, M-018 | KMS encryption; lifecycle policies; structured logging | Partial | |
| PR.DS-02 | "The confidentiality, integrity, and availability of data-in-transit are protected." | TM-API-001, TM-WEBHOOK-001 | M-001 (TLS), M-008 (HMAC signing) | TLS 1.2+ enforced; mTLS service mesh; webhook HMAC | Covered | |
| PR.DS-10 | "The confidentiality, integrity, and availability of data-in-use are protected." | TM-LLM-001, TM-LLM-002, TM-ML-002 | M-015, M-016, M-014 | LLM input/output controls; ML output rounding | Partial | |
| PR.DS-11 | "Backups of data are created, protected, maintained, and tested." | N/A — programme-level | RDS automated backups encrypted; tested via quarterly restore drill | BCP / DR plan v4.0 | Covered | |
| PR.PS-01 | "Configuration management practices are established and applied." | TM-INFRA-001, TM-INFRA-002, TM-INFRA-003 | M-017, M-018, M-019 | Terraform IaC; OPA Gatekeeper policy | Partial | |
| PR.PS-02 | "Software is maintained, replaced, and removed commensurate with risk." | TM-CI-001 | M-020 | GitHub Actions pinning + dependency scanning | Partial | |
| PR.PS-03 | "Hardware is maintained, replaced, and removed commensurate with risk." | N/A — cloud only | AWS managed | — | Covered | |
| PR.PS-05 | "Installation and execution of unauthorized software are prevented." | TM-INFRA-001 | OPA Gatekeeper; ECR image scanning | OPA policies; ECR config | Covered | |
| PR.PS-06 | "Secure software development practices are integrated and their performance is monitored throughout the software development life cycle." | All | Threat-modelling embedded; acceptance criteria in tickets; security tests in CI | TM document; security acceptance criteria | Covered | |
| PR.IR-01 | "Networks and environments are protected from unauthorized logical access and usage." | TM-API-001, TM-INFRA-001 | M-001, M-017 | API gateway + service mesh + EKS RBAC | Partial | |
| PR.IR-03 | "Mechanisms are implemented to achieve resilience requirements in normal and adverse situations." | TM-API-004 | M-004; multi-AZ deployment; auto-scaling | EKS deployment manifests | Covered | |

## DETECT, RESPOND, RECOVER

The DETECT (DE), RESPOND (RS), and RECOVER (RC) functions are implemented by Acme's SOC programme (24×5 monitoring; Datadog SIEM; PagerDuty rotation) and Incident Response programme (defined runbooks, exercise cadence). The partner platform contributes logging requirements (see security acceptance criteria) and the bureau / broker incident-comms paths (see GV.SC-08). Threat-specific detections — anomaly detection on broker exports (TM-BROKER-002), prompt-injection detection on LLM inputs (TM-LLM-001) — are integrated into the SOC programme.

## Coverage summary

| Function | Subcategories in scope | Covered | Partial | Not applicable | Out of engagement |
|---|---|---|---|---|---|
| GOVERN | 9 | 8 | 1 | 0 | 0 |
| IDENTIFY | 12 | 11 | 1 | 0 | 0 |
| PROTECT | 18 | 9 | 8 | 1 | 0 |
| DETECT / RESPOND / RECOVER | — | — | — | — | Programme-level inheritance |

## Open items

| Subcategory | Status | Action | Owner | Target date |
|---|---|---|---|---|
| GV.SC-01 | Partial | Container image signing programme | Yuki Sato | 2026-Q4 (post-launch) |
| ID.IM-02 | Partial | Penetration test PT-2026-Q3 | Mei Tanaka | 2026-08-08 |
| PR.AA-01 / PR.AA-04 / PR.AA-05 | Partial | Complete M-002, M-007, M-017 | Daniel Kovac / Yuki Sato | 2026-04-30 |
| PR.DS-01 / PR.DS-10 | Partial | Complete M-010, M-011, M-012, M-015, M-016 | Yuki Sato / Tara Briggs | 2026-05-31 |
| PR.PS-01 / PR.PS-02 / PR.IR-01 | Partial | Complete M-017, M-018, M-019, M-020 | Yuki Sato | 2026-04-30 |
