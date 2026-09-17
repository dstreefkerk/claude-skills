# Reference — risk register

The risk register is the operational tracking artefact. It is the artefact that lives between threat models. It is how engineering and security agree on what is being worked, what is accepted, what is overdue.

## Purpose

A risk register turns the threats identified in a threat model document into a working list:
- Each row is a tracked risk.
- Each has an owner, a status, a due date, and a residual-risk statement.
- The register is reviewed on a cadence (weekly, monthly, quarterly) and updated as mitigations land or risks change.

It is **not** a vulnerability list. Vulnerabilities are observations on a running system. Risks are statements about the design or operation of the system.

## Formats

Three rendering options, in order of richness:

1. **XLSX** — preferred when stakeholders want filtering, sorting, pivot tables, and a familiar UI. Produced via the `xlsx` agent skill or `scripts/render_to_xlsx.py`.
2. **CSV** — preferred for tool import (Jira, ServiceNow, ASPM platforms). Also a clean handover format.
3. **Markdown table** — preferred for living-in-docs use cases (Notion, Confluence, GitHub Wiki, the project's docs site).

The skill produces markdown and CSV by default. XLSX is added when the environment supports it.

## Columns

The default schema:

| Column | Required | Notes |
|---|---|---|
| Threat ID | yes | Format `TM-[component]-[number]`. Must match the threat model document. |
| Description | yes | One-sentence threat statement. Same as the threat model document. |
| Component | yes | DFD element where the threat sits. |
| STRIDE category | yes | S/T/R/I/D/E. |
| Severity | yes | Critical / High / Medium / Low. |
| Likelihood | yes | Low / Medium / High. |
| Risk score | yes | Derived from severity × likelihood per `risk-scoring.md`. |
| Owner | yes | Named individual. |
| Status | yes | Identified / In progress / Mitigated / Accepted / Transferred / Avoided. |
| Mitigation status | yes | Not started / In progress / Done / N/A. |
| Due date | required if status is *In progress* | YYYY-MM-DD. |
| Mitigation summary | yes | Reference to mitigation ID(s) or short description. |
| Residual risk | yes | Risk that remains after the planned mitigation lands. |
| Last updated | yes | YYYY-MM-DD. Auto-populated on regeneration. |
| Notes | optional | Free text. Linked tickets, related risks, dependencies. |

## Status values

Six statuses, each meaning something distinct:

- **Identified** — the threat is logged, mitigation not yet planned. Default for newly added rows.
- **In progress** — mitigation is being implemented. Must have a due date.
- **Mitigated** — mitigation has landed. Residual risk is what we said it would be.
- **Accepted** — risk is acknowledged; we are not mitigating. Must have a documented business reason and an accepting owner senior enough to accept it. See `threat-modeling/references/risk-and-tradeoffs.md` for the five risk strategies.
- **Transferred** — risk moved to a third party (insurance, contract terms, vendor accountability). Reference the contract or policy.
- **Avoided** — the threat surface has been removed from the design.

A risk in **Accepted** state should be reviewed at every register update — acceptance can become inappropriate over time as the business or threat landscape changes.

## Severity matrix (default)

Severity is set per threat based on impact if realised. The default matrix:

| Severity | Impact criteria |
|---|---|
| **Critical** | Regulated data breach (PII, payment data, health data); regulatory notification triggered; >$500k expected loss; safety impact. |
| **High** | Material business disruption; major SLA breach; loss of trust from a major customer; >$50k expected loss. |
| **Medium** | Limited operational disruption; recoverable within hours; <$50k expected loss. |
| **Low** | Minor inconvenience; recoverable within minutes; no material loss. |

Customise this per `risk-scoring.md`. Many APRA-regulated entities map severity directly to APRA CPS 234 incident-notification thresholds.

## Likelihood matrix (default)

| Likelihood | Criteria |
|---|---|
| **High** | Known attack pattern, low attacker skill required, no specific access needed. Threat is likely to be attempted in any given quarter. |
| **Medium** | Requires specific access, knowledge, or timing. Threat is likely to be attempted within a year. |
| **Low** | Requires significant resources, insider access, or chained exploitation. Threat is plausible but unlikely within the planning horizon. |

## Risk score

Risk score is severity × likelihood, mapped to a 1–5 scale:

| | Low | Medium | High |
|---|---|---|---|
| **Critical** | 4 | 5 | 5 |
| **High** | 3 | 4 | 5 |
| **Medium** | 2 | 3 | 4 |
| **Low** | 1 | 2 | 3 |

Risk score 5 is *block the release*; 4 is *fix this quarter*; 3 is *fix when convenient*; 2 is *accept with monitoring*; 1 is *accept*.

This is opinionated. Override per `risk-scoring.md`. FAIR is the most-common alternative when the org has the discipline to estimate loss magnitudes in dollars.

## Jira import flow

The CSV variant is designed to import into Jira with minimal mapping:
- Threat ID → Summary prefix (e.g. *"[TM-API-003] Unauthenticated partner API access"*).
- Description → Description.
- Severity → Priority (Critical → Highest, High → High, Medium → Medium, Low → Low).
- Owner → Assignee.
- Due date → Due Date.
- Status → Status (mapped to your Jira workflow; default mapping in `scripts/risk_register_to_jira_csv.py`).

Run `scripts/risk_register_to_jira_csv.py` to convert the skill's CSV into a Jira-compatible CSV with the right header names. The script handles the field rename and the priority mapping.

If you are not using Jira, the raw CSV imports cleanly into ServiceNow, Asana, Linear, Monday, and most ASPM platforms.

## Update cadence

- **Weekly** during active engagement.
- **Monthly** after the engagement closes, as part of routine security operations.
- **At every threat-model update** — any new or changed threat in the TM document is reflected in the register within the same week.

The `Last updated` column makes stale entries visible. Anything not updated in 90 days is automatically flagged for review.

## Customisation points

- **Status values** — some orgs add "Deferred" or split "Accepted" into "Accepted with monitoring" / "Accepted with controls". Fine.
- **Severity matrix** — most often customised. Align with the org's existing risk framework (APRA, ISO 31000, NIST 800-30).
- **Risk score scale** — 1–5 is the default; some orgs use 1–10 or qualitative-only (no numeric score).
- **Columns** — common additions: control reference, evidence link, business unit, regulatory tag.

## What good looks like

- Every row has a named owner, not "TBD".
- Due dates exist where status is "In progress".
- Residual risk is specific — not just "Low" but *"Low; an unauthenticated request returns 401 and is logged with source IP for analysis."*
- The register is regenerated from the threat model document, not maintained as a separate truth.

## What bad looks like

- Threat IDs that don't appear in the threat model document (orphan rows).
- Threats from the threat model document that aren't in the register (orphan threats).
- Every row marked "Accepted" with no documented business reason.
- A register that hasn't been updated since the engagement closed.

## See also

- Worked example: `assets/worked-examples/acme-lending-risk-register.md`, `.csv`.
- Template (markdown): `assets/templates/risk-register.md`.
- Template (CSV): `assets/templates/risk-register.csv`.
- Risk scoring methodology: `risk-scoring.md`.
- Jira CSV converter: `scripts/risk_register_to_jira_csv.py`.
- Threat-ID validation: `scripts/threat_id_check.py`.
