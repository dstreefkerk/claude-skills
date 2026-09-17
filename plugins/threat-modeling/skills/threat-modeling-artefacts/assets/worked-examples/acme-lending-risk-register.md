# Risk register — Acme Lending partner platform

| Field | Value |
|---|---|
| Source threat model | `acme-lending-threat-model.md` v1.0 |
| Last updated | 2026-05-08 |
| Maintainer | Priya Mehta |
| Update cadence | Weekly (twice-weekly until 2026-04-30) |

## Severity matrix

| Severity | Criteria |
|---|---|
| Critical | Regulated PII breach; APRA CPS 234 §35 notification triggered; >$500k expected loss; safety impact. |
| High | Material business disruption; major SLA breach; >$50k expected loss; APRA CPS 230 operational resilience impact. |
| Medium | Limited operational disruption; recoverable within hours; <$50k expected loss. |
| Low | Minor inconvenience; recoverable within minutes; no material loss. |

## Likelihood matrix

| Likelihood | Criteria |
|---|---|
| High | Known attack; low skill; no specific access. Plausible per-quarter. |
| Medium | Requires specific access, knowledge, or timing. Plausible per-year. |
| Low | Requires significant resources or insider access. Plausible over multi-year. |

## Risk score

|  | Low | Medium | High |
|---|---|---|---|
| **Critical** | 4 | 5 | 5 |
| **High** | 3 | 4 | 5 |
| **Medium** | 2 | 3 | 4 |
| **Low** | 1 | 2 | 3 |

## Register

| Threat ID | Description | Component | STRIDE | Severity | Likelihood | Score | Owner | Status | Mitigation status | Due date | Mitigation summary | Residual risk | Last updated | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| TM-API-001 | Unauthenticated partner API access | Partner API | S | Critical | High | 5 | Daniel Kovac | Mitigated | Done | 2026-03-01 | M-001: OAuth 2.0 at ingress + per-endpoint auth assertions in CI | Low | 2026-03-01 | Defence in depth via ingress + service + CI guard |
| TM-API-002 | BOLA across broker tenants | Partner API | E | Critical | Medium | 5 | Daniel Kovac | In progress | In progress | 2026-04-30 | M-002: BOLA test suite in CI; randomised cross-tenant tests | Low after rollout | 2026-05-08 | OWASP API #1 |
| TM-API-003 | GraphQL introspection in production | Partner API GraphQL | I | Medium | High | 4 | Daniel Kovac | In progress | In progress | 2026-03-31 | M-003: disable introspection in prod | Low | 2026-05-08 | Apollo config change |
| TM-API-004 | GraphQL depth / cost DoS | Partner API GraphQL | D | High | Medium | 4 | Daniel Kovac | In progress | In progress | 2026-04-15 | M-004: query depth limit + cost analysis | Low | 2026-05-08 |  |
| TM-AUTH-001 | Broker OAuth credentials leaked | Broker firm → Partner API | S, I | Critical | Medium | 5 | Yuki Sato | In progress | In progress | 2026-04-30 | M-005: Secrets Manager + rotation + secret-scanning + runbook | Medium — partial broker-side dependency | 2026-05-08 | Contractual obligations being drafted |
| TM-AUTH-002 | Broker portal session takeover | Broker portal | S | Critical | Low | 4 | Daniel Kovac | Mitigated | Done | 2026-02-15 | M-006: MFA + step-up auth for high-value actions | Low | 2026-02-15 |  |
| TM-AUTH-003 | JWT audience confusion across envs | Customer SPA → Partner API | S, E | High | Low | 3 | Daniel Kovac | In progress | In progress | 2026-04-10 | M-007: strict aud check + per-env keys + CI guard | Low | 2026-05-08 |  |
| TM-WEBHOOK-001 | Bureau webhook signature not verified | Webhook receiver | T, S | Critical | Medium | 5 | Marcus Rao | Mitigated | Done | 2026-03-05 | M-008: HMAC sig + replay window + IP allow-list | Low | 2026-03-05 | Highest-priority fix during engagement |
| TM-WEBHOOK-002 | Webhook payload routed to wrong tenant | Webhook receiver | I | High | Low | 3 | Marcus Rao | In progress | In progress | 2026-04-30 | M-009: composite-key routing; reject mismatches | Low | 2026-05-08 |  |
| TM-DATA-001 | Legacy archive unencrypted | Legacy archive (S3) | I | Critical | Low | 4 | Yuki Sato | In progress | In progress | 2026-06-30 | M-010: KMS default + one-off re-encryption job + per-tenant keys | Low after migration | 2026-05-08 | One-off job scheduled for May |
| TM-DATA-002 | Driver licence images — no retention | S3 bucket | I | High | Medium | 4 | Yuki Sato | In progress | In progress | 2026-05-31 | M-011: S3 lifecycle policy + decision_date tagging | Low | 2026-05-08 | Aligns APP 11 minimisation |
| TM-DATA-003 | Audit logs contain PII | Audit log (S3) | I | Medium | Medium | 3 | Yuki Sato | In progress | In progress | 2026-05-31 | M-012: structured logging + PII scrubber | Low after rollout | 2026-05-08 |  |
| TM-ML-001 | Credit-risk model retraining poisoning | Credit-risk model | T | High | Low | 3 | Tara Briggs | Identified | Not started | 2026-09-30 | M-013: DVC provenance + integrity hashes + drift detection | Low | 2026-05-08 | Design-time only — follow-up engagement Q3 |
| TM-ML-002 | Model inversion exposing training PII | Credit-risk inference | I | Medium | Low | 2 | Tara Briggs | Mitigated (partial) | Done (partial) | 2026-03-01 | M-014: output rounding (done) + query-pattern monitoring; DP deferred | Low | 2026-05-08 |  |
| TM-LLM-001 | Application Assistant prompt injection | Application Assistant LLM | T, E | High | High | 5 | Tara Briggs | In progress | In progress | 2026-05-15 | M-015: structural separation + sanitisation + mandatory broker review | Medium — broker review is load-bearing | 2026-05-08 | Document prominently for broker staff |
| TM-LLM-002 | LLM exfiltration of applicant data | Application Assistant LLM | I | Critical | Medium | 5 | Tara Briggs | In progress | In progress | 2026-05-15 | M-015 + M-016: tenant-scoped retrieval + PII pattern filter + test suite | Low after rollout | 2026-05-08 |  |
| TM-INFRA-001 | EKS RBAC cluster-admin assignment | EKS cluster | E | High | Medium | 4 | Yuki Sato | In progress | In progress | 2026-04-30 | M-017: per-namespace Roles + OPA Gatekeeper policy | Low after rollout | 2026-05-08 |  |
| TM-INFRA-002 | Terraform state contains secrets | Terraform state | I | High | Low | 3 | Yuki Sato | In progress | In progress | 2026-04-30 | M-018: restrict state-bucket read; sensitive outputs; IRSA | Low after rollout | 2026-05-08 |  |
| TM-INFRA-003 | IMDSv1 enabled — SSRF risk | EKS nodes | I, E | Critical | Medium | 5 | Yuki Sato | In progress | In progress | 2026-04-15 | M-019: IMDSv2 enforcement + node IAM least privilege + IRSA | Low after rollout | 2026-05-08 | Capital One pattern |
| TM-CI-001 | Third-party GitHub Action not pinned | GitHub Actions | T | High | Medium | 4 | Yuki Sato | In progress | In progress | 2026-04-15 | M-020: pin to SHA + reviewed-actions list + CI guard | Low after rollout | 2026-05-08 | tj-actions/changed-files 2025 pattern |
| TM-BROKER-001 | Broker laptop compromise | Broker firm IT | S, I | High | Medium | 4 | Daniel Kovac + Broker Ops | Identified | Not started | 2026-05-31 | M-021: managed-device requirement (decision pending); phishing-resistant MFA roadmap | Medium — outside Acme direct control | 2026-05-08 | Exec decision required |
| TM-BROKER-002 | Bulk export by malicious broker | Partner API + portal | I | Critical | Low | 4 | Daniel Kovac | In progress | In progress | 2026-05-15 | M-022: anomaly detection + 3× baseline alerting + step-up auth >500 records | Low after rollout | 2026-05-08 |  |

## Status summary as of 2026-05-08

| Status | Count |
|---|---|
| Mitigated | 4 |
| In progress | 16 |
| Identified | 2 |
| Accepted | 0 |
| Transferred | 0 |
| Avoided | 0 |
| **Total tracked threats** | **22** |
