# Threat model — executive summary

**System:** Acme Lending — Partner platform (Q3 2026 launch)
**Engagement dates:** 2026-02-17 — 2026-03-12
**Audience:** CISO and Executive Leadership Team
**Prepared by:** Priya Mehta, Lead Security Architect
**Version:** v1.0 — for May exec-leadership review (8 May 2026)

---

We threat-modelled the partner platform that launches in Q3 2026 — the public Partner API for accredited brokers, the broker portal, the customer SPA, the credit-bureau and identity-verification webhook receivers, the data plane on AWS EKS, the credit-risk ML model, and the Application Assistant LLM tool. The engagement ran for three weeks from 17 February to 12 March and was reviewed by engineering, product, privacy, and compliance.

The highest-rated risks fall into three groups. The Application Assistant LLM tool faces both prompt injection through documents uploaded by brokers (TM-LLM-001) and cross-tenant data exposure if context retrieval misfires (TM-LLM-002) — both are mitigated by structural separation of instructions from data, mandatory broker review before any communication is sent, and per-session tenant scoping; this is on track for 15 May delivery. The public Partner API faces broken object-level authorisation between broker tenants (TM-API-002) — the dominant cause of recent fintech API breaches, mitigated by a per-tenant authorisation middleware and a BOLA test suite landing in CI by 30 April. The infrastructure faces an SSRF-to-IAM-credentials path on EKS nodes via the older instance metadata service (TM-INFRA-003), the Capital One 2019 pattern, being closed by enforcing IMDSv2 across all node groups by 15 April. A fifth top-rated risk — spoofed credit-bureau webhooks (TM-WEBHOOK-001) — was the highest-priority fix during the engagement and was closed on 5 March.

Mitigations for the top five risks are in progress and on track for the August launch. Of 22 tracked threats, four are fully mitigated, sixteen are in progress with target dates before launch, and two remain at "Identified" status. The two unstarted items are the credit-risk model retraining-pipeline threats (TM-ML-001, TM-ML-002), which sit outside the current engagement scope and are scheduled for a follow-up review in Q3.

The mitigation set aligns with APRA Prudential Standard CPS 234 §27 (implementation of controls) and §29 (testing of control effectiveness), with Australian Privacy Principle 11 (security of personal information), and with Australia's Voluntary AI Safety Standard Guardrails 4, 5, and 7 for the AI components. A separate compliance evidence package documents the control-by-control mapping for APRA CPS 234, OWASP ASVS L2, ISO 27001:2022 Annex A, and NIST CSF 2.0, and is ready for the SOC 2 Type II readiness review on 12 May.

Two decisions are needed from the Executive Leadership Team. First, whether to fund a follow-up engagement covering the credit-risk ML retraining pipeline, which is currently out of scope and which carries the residual risk on TM-ML-001 — the budget is estimated at 6 weeks of security architect time and 2 weeks of ML team time. Second, whether to extend the Broker Operations programme to enforce managed-device requirements for broker firms above a volume threshold, which would close the residual risk on TM-BROKER-001 (broker laptop compromise) — Broker Operations and Engineering have prepared a commercial-impact analysis for the May review.

---

**Full threat model document:** `acme-lending-threat-model.md` v1.0
**Compliance evidence package:** `acme-lending-compliance/` (four files)
**Risk register:** `acme-lending-risk-register.md` (updated weekly)
