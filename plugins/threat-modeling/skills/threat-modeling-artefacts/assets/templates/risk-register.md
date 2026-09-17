<!-- INSTRUCTION: Risk register, markdown table. For CSV variant, use risk-register.csv. For XLSX, run through the xlsx agent skill or scripts/render_to_xlsx.py. See references/risk-register.md for column meanings. -->

# Risk register — [System / engagement]

| Field | Value |
|---|---|
| Source threat model | [Link or file ref] |
| Last updated | [YYYY-MM-DD] |
| Maintainer | [Name] |
| Update cadence | [Weekly / Monthly] |

## Severity matrix

<!-- HOUSE STYLE: Replace with your org's severity criteria. Default below. -->

| Severity | Criteria |
|---|---|
| Critical | Regulated data breach; regulatory notification triggered; >$500k expected loss; safety impact. |
| High | Material business disruption; major SLA breach; >$50k expected loss. |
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
| TM-[COMP]-001 | [Description] | [Component] | [S/T/R/I/D/E] | [Critical/High/Medium/Low] | [Low/Medium/High] | [1–5] | [Name] | [Identified/In progress/Mitigated/Accepted/Transferred/Avoided] | [Not started/In progress/Done/N/A] | [YYYY-MM-DD] | [Mitigation IDs or short desc] | [Risk after mitigation] | [YYYY-MM-DD] | [Notes] |

<!-- INSTRUCTION: Add one row per threat. Keep IDs in sync with the threat model document. Run scripts/threat_id_check.py to validate. -->
