# Threat-modelling kickoff pack — Acme Lending partner platform

| Field | Value |
|---|---|
| Project | Acme Lending — Partner platform (Q3 2026 launch) |
| Target launch | 2026-08-15 |
| Kickoff date | 2026-02-17 |
| Security lead | Priya Mehta (Lead Security Architect) |
| Engineering lead | Daniel Kovac |
| Product lead | Sarah Lim |

> *This is the kickoff pack produced on 17 February 2026, three weeks before the v1.0 threat model document. Question marks in the first-cut DFD reflect what was known at kickoff; later artefacts show what was resolved.*

## 1. Pre-mortem

> *It is November 2026. We launched the partner platform in August. Three months later, a bad thing happened. What went wrong?*

| # | Failure mode | What it means | Owner to investigate |
|---|---|---|---|
| 1 | A broker leaked applicant data through their internal Slack | A broker employee posted screenshots of applications to a Slack channel that included external contractors. Not a system breach — a process failure. | Hannah Wu (Privacy) + Broker Operations |
| 2 | A bureau webhook was spoofed and approved a fraudulent application | An attacker discovered the webhook URL and forged a credit-bureau response. The application was approved automatically. Headline: *"Fintech approves $400k loan to fake applicant"*. | Marcus Rao (Bureau Integration) |
| 3 | The Application Assistant LLM was tricked into sending malicious applicant communications | A document uploaded by a broker contained a prompt injection that caused the Assistant to draft an email containing instructions sent to the applicant. | Tara Briggs (ML Lead) |
| 4 | A misconfigured S3 bucket leaked driver licence images | A developer made a bucket public for testing and forgot to revert. Crawlers found it. AFR front page. | Yuki Sato (Platform Lead) |
| 5 | An EKS node was compromised via SSRF in our outbound caller, IMDSv1 gave up the cluster | Capital One pattern. An application bug let an attacker hit the node metadata service and get IAM credentials. The cluster was compromised. | Yuki Sato (Platform Lead) |

All five failure modes became threats in the v1.0 threat model document (TM-AUTH-001, TM-WEBHOOK-001, TM-LLM-001, TM-DATA-001/TM-DATA-002, TM-INFRA-003 respectively).

## 2. First-cut data flow diagram

```mermaid
flowchart TB
  subgraph public ["Public internet"]
    ext_applicant[End applicant]
    ext_broker[Broker staff]
    ext_bureau[? Bureaus — 2 or 3? ?]
  end

  subgraph aws ["AWS — ap-southeast-2"]
    proc_spa([Customer SPA — React])
    proc_api([? Partner API — REST or GraphQL or both ?])
    proc_webhook((? Webhook receiver — exists yet? ?))
    proc_workflow([Application workflow])
    proc_llm((? Application Assistant ?))
    store_db[(Applications DB — RDS Postgres)]
    store_archive[(? Legacy archive in S3 ?)]
  end

  ext_applicant -- "session cookie" --> proc_spa
  proc_spa -- "? auth via Cognito or in-house ?" --> proc_api
  ext_broker -- "? OAuth 2.0 — flow not finalised ?" --> proc_api
  ext_bureau -- "? signed webhook? unauthenticated? ?" --> proc_webhook
  proc_api -- "validated request" --> proc_workflow
  proc_workflow --> store_db
  proc_workflow --> store_archive
  proc_workflow -- "? Anthropic or self-hosted ?" --> proc_llm

  style public stroke-dasharray: 5 5,stroke:#888
  style aws stroke-dasharray: 5 5,stroke:#f4a261
```

**Question marks to resolve in week 1:**

- How many credit bureaus? Confirmed in week 1: three (Equifax-equivalent, Experian-equivalent, illion).
- REST or GraphQL? Confirmed in week 1: both. REST for application submission; GraphQL for richer reads.
- Webhook signing? Confirmed in week 1: bureaus sign HMAC; receiver verification was missing on Acme side — became TM-WEBHOOK-001.
- LLM hosting? Confirmed in week 1: Anthropic private tenancy under existing MSA.
- Customer SPA auth? Confirmed in week 1: JWT signed by Customer Portal service.

## 3. Trust boundary identification

| # | Boundary | What crosses | Auth model | Side A owner | Side B owner |
|---|---|---|---|---|---|
| B1 | Public internet → Customer SPA | Application data | Session + CSRF token | Untrusted | Customer Portal squad |
| B2 | Public internet → Partner API | Application data | OAuth 2.0 (TBD: PKCE? mTLS?) | Broker firm IT | Partner Platform squad |
| B3 | Public internet → Webhook receiver | Bureau / IDV PII | TBD — HMAC sig + IP allow-list (week-1 action) | Bureau / IDV | Bureau Integration squad |
| B4 | Customer SPA → Partner API | Validated application | JWT — audience claim verification TBD | Customer Portal | Partner Platform |
| B5 | Public subnet → Private subnet | All internal traffic | TBD — service mesh decision | Platform | Platform |
| B6 | Acme → Anthropic | LLM prompts + responses | API key + private tenancy | LLM squad | Anthropic |
| B7 | Acme → Bureaus / IDV | Verification requests | mTLS + per-vendor key | Platform | Bureaus / IDV |

## 4. Irreversible decisions

| Category | Current decision | Alternatives considered | Owner | Decision date | Why this is irreversible |
|---|---|---|---|---|---|
| **Data model** | Applicant data in RDS Postgres; PII columns encrypted via column-level KMS; driver licence images in S3 with KMS at-rest encryption; per-tenant KMS keys | DynamoDB; encrypted-at-app-layer | Yuki Sato | 2026-02-21 | Schema migrations under load are expensive and lossy; key-management decisions lock in operational practice |
| **Auth model** | OAuth 2.0 client_credentials for brokers; JWT for Customer Portal → Partner API; MFA enforced for broker portal | API keys; SAML; in-house | Daniel Kovac | 2026-02-19 | Changing auth post-launch breaks every broker integration |
| **Network topology** | Single VPC in ap-southeast-2; public subnets for ingress; private subnets for workloads; Istio service mesh with mTLS | Per-environment account; multi-region active-active | Yuki Sato | 2026-02-24 | Topology changes require customer comms and downtime; multi-region deferred to post-launch |
| **Secrets architecture** | AWS Secrets Manager; 90-day automatic rotation for service credentials; IRSA for pod identity (no static keys in pods) | HashiCorp Vault; environment-variable secrets | Yuki Sato | 2026-02-22 | Re-issuing every credential is expensive; IRSA decision shapes pod-level identity going forward |
| **Identity provider for workforce** | Okta (existing corporate IdP); federated to AWS via SSO | Auth0; in-house | Yuki Sato | 2026-02-19 | Federation changes require workforce-wide re-onboarding |
| **Observability stack** | Datadog (existing); CloudTrail for AWS-level audit; S3 for application audit | New Relic; Splunk; Elastic | Yuki Sato | 2026-02-21 | Switching observability requires re-instrumentation across all services |
| **LLM provider** | Anthropic via private tenancy | OpenAI; self-hosted Llama; Bedrock | Tara Briggs | 2026-02-24 | Provider lock-in via prompts; switching requires re-tuning all prompt templates |

## 5. Engagement cadence and RACI

### Cadence

| Activity | Frequency | Channel |
|---|---|---|
| TM working session | Twice-weekly first month, then weekly | Acme Lending — Slack `#tm-partner-platform` |
| Async questions | Continuous | Slack `#tm-partner-platform` |
| Full TM document draft | Target 2026-03-12 | Confluence; v1.0 sign-off |
| Compliance evidence package | Target 2026-05-05 | Confluence; for SOC 2 readiness review |
| Executive summary | Target 2026-05-08 | For May exec-leadership review |
| Risk register | Continuous, refreshed weekly | Confluence + Jira |

### RACI — one named owner per surface

| Surface | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Ingress (Partner API + Customer SPA) | Daniel Kovac | Daniel Kovac | Priya Mehta, Sarah Lim | Mei Tanaka, Hannah Wu |
| Egress (outbound to bureaus, IDV, Anthropic) | Marcus Rao | Daniel Kovac | Priya Mehta, Tara Briggs | Hannah Wu, Mei Tanaka |
| Authn / authz | Daniel Kovac | Daniel Kovac | Priya Mehta | Yuki Sato, Mei Tanaka |
| Data plane (RDS, S3, KMS) | Yuki Sato | Yuki Sato | Priya Mehta, Hannah Wu | Mei Tanaka |
| Deployment pipeline (GitHub Actions, Terraform) | Yuki Sato | Yuki Sato | Priya Mehta | Daniel Kovac |
| Runtime infrastructure (EKS, IAM, IRSA) | Yuki Sato | Yuki Sato | Priya Mehta | Daniel Kovac |
| Observability (Datadog, CloudTrail, audit logs) | Yuki Sato | Yuki Sato | Priya Mehta | Daniel Kovac, Mei Tanaka |
| ML model (credit-risk + Application Assistant) | Tara Briggs | Tara Briggs | Priya Mehta, Hannah Wu | Daniel Kovac, Mei Tanaka |

## Kickoff workshop outputs

| Output | Where it lives |
|---|---|
| Updated DFD with `?` resolved | `acme-lending-threat-model.md` §5 |
| Pre-mortem write-up | This document §1 — all five failure modes carried into the v1.0 TM document |
| Irreversible decisions confirmed | This document §4; all eight categories decided by 2026-02-24 |
| RACI signed | This document §5; sign-offs collected via DocuSign on 2026-02-17 |
