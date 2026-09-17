# Worked examples — Acme Lending

This directory contains complete, production-grade examples of every deliverable type in the skill, all built around a single fictional system: **Acme Lending**. The examples demonstrate the deliverable shape and the quality bar. They are *illustrative* — not for use by real organisations.

> **Acme Lending is fictional.** Do not attribute any content in this directory to a real organisation. Threats, mitigations, dates, and people are invented to make the examples internally coherent.

## The fictional scenario

Acme Lending is an Australian non-bank lender launching a partner API for accredited mortgage brokers in Q3 2026. The system is regulated under APRA CPS 234 (information security) and APP 11 (security of personal information), and is preparing for SOC 2 Type II certification under enterprise pressure.

### Components in scope

| Component | Description |
|---|---|
| **Customer portal (SPA)** | A React single-page application where end-applicants (consumers) submit loan applications directly. |
| **Partner API** | A public REST + GraphQL API consumed by ~50 broker firms. OAuth 2.0 client credentials, with mTLS optional for larger brokers. |
| **Application workflow service** | A microservices backend on AWS EKS, provisioned via Terraform. Handles application intake, validation, decisioning orchestration, and lifecycle. |
| **Credit-bureau webhooks** | Inbound webhook receivers for three external credit bureaus and two identity-verification providers. Receive PII payloads (full name, DOB, driver's licence, partial credit data). |
| **Credit-risk ML model** | An internal credit-risk scoring model in the decision pipeline. Trained quarterly. Inputs include applicant features and bureau data. |
| **Application Assistant LLM** | An internal LLM-powered tool that helps broker staff draft applicant communications. Retrieves application context from the workflow service. |

### Why this scenario

Acme Lending exercises the threat surfaces this skill needs to demonstrate:

- Public API authorisation (OAuth 2.0, OWASP API Top 10 territory).
- Webhook signature handling and tenant isolation.
- PII storage and APP 11 obligations.
- APRA CPS 234 regulated AI decisioning under CPS 230 operational resilience.
- Australia's Voluntary AI Safety Standard (DISR, 2024) for the ML and LLM components.
- Multi-tenant partner ecosystem with insider-risk implications.
- AWS / EKS / Terraform / GitHub Actions cloud-native stack with the associated supply-chain surfaces.

### Threat-ID convention

All threats use `TM-[component]-[number]` format. Components:

| Prefix | Component |
|---|---|
| `TM-API` | Partner API |
| `TM-AUTH` | OAuth + identity |
| `TM-WEBHOOK` | Inbound bureau webhooks |
| `TM-DATA` | Data at rest, retention, audit logs |
| `TM-ML` | Credit-risk ML model |
| `TM-LLM` | Application Assistant LLM |
| `TM-INFRA` | AWS / EKS / Terraform infrastructure |
| `TM-CI` | CI/CD pipeline (GitHub Actions) |
| `TM-BROKER` | Broker-side insider and device threats |

Threat IDs are reused consistently across the worked examples — `TM-API-002` in the threat model document is the same `TM-API-002` referenced in the risk register, the acceptance criteria, and the compliance mappings.

## File index

| File | Demonstrates |
|---|---|
| `acme-lending-threat-model.md` | Full threat model document (§§1–11). |
| `acme-lending-kickoff-pack.md` | Five-component kickoff pack (pre-mortem, first-cut DFD, trust boundaries, irreversible decisions, RACI). |
| `acme-lending-risk-register.md` | Risk register in markdown table form. |
| `acme-lending-risk-register.csv` | Same content as CSV, Jira-importable. |
| `acme-lending-security-acceptance-criteria.md` | Mixed Gherkin + user-story criteria. |
| `acme-lending-squad-kickstart-completed.md` | Completed squad self-serve TM by the Application Assistant squad. |
| `acme-lending-executive-summary.md` | One-page summary, CISO audience. |
| `acme-lending-compliance/apra-cps-234.md` | APRA CPS 234 control mapping. |
| `acme-lending-compliance/owasp-asvs.md` | OWASP ASVS L2 evidence. |
| `acme-lending-compliance/iso-27001.md` | ISO 27001:2022 Annex A mapping. |
| `acme-lending-compliance/nist-csf-2.md` | NIST CSF 2.0 mapping. |

## How the examples relate to each other in time

The artefacts are presented as if they were produced in sequence over a real engagement:

| Timeline | Artefact |
|---|---|
| Week 0 | Kickoff pack |
| Weeks 1–3 | Threat model document (first complete draft) |
| Week 3 onwards | Risk register (lives between TM updates) |
| Week 4 | Security acceptance criteria (in time for sprint planning) |
| Week 5 | Compliance evidence package (for the SOC 2 readiness review) |
| Week 6 | Executive summary (for the May exec-leadership review) |
| Parallel | Squad self-serve kickstart (handed to the Application Assistant squad in Week 2) |

The dates in the examples reflect this — the kickoff pack is dated 17 February 2026; the threat model document is v1.0 dated 12 March 2026; the executive summary is dated 8 May 2026; the compliance evidence package is dated 5 May 2026.
