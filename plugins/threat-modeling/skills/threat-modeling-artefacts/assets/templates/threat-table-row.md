<!-- INSTRUCTION: Reusable per-threat row format. Copy one block per threat. Two layout options below; pick the one your template uses. -->

## Option A — block format (used in threat-model-document.md)

#### TM-[COMP]-[NNN] — [One-sentence threat description]

| Field | Value |
|---|---|
| STRIDE category | [S / T / R / I / D / E] |
| Component | [DFD element where the threat sits] |
| Attack scenario | [Two to four sentences describing how the threat is realised. Concrete, not abstract.] |
| Prerequisites | [What the attacker needs — access, knowledge, time] |
| Impact | [What happens if realised] |
| Likelihood | [Low / Medium / High] |
| Severity | [Critical / High / Medium / Low] |
| Risk score | [1–5] |
| Current mitigation | [What's in place today, or "None"] |
| Proposed mitigation | [Mitigation IDs from §8 of the TM document] |
| Residual risk | [What remains after proposed mitigation lands] |
| Owner | [Named individual — never "TBD"] |
| Status | [Identified / In progress / Mitigated / Accepted / Transferred / Avoided] |

## Option B — single-row format (used in risk register)

| Threat ID | Description | Component | STRIDE | Severity | Likelihood | Score | Owner | Status | Mitigation summary | Residual risk |
|---|---|---|---|---|---|---|---|---|---|---|
| TM-[COMP]-[NNN] | [Description] | [Component] | [letter] | [Critical/High/Medium/Low] | [Low/Medium/High] | [1–5] | [Name] | [Status] | [Mitigation IDs or summary] | [Residual risk] |

<!-- HOUSE STYLE: Default threat ID format is TM-[component]-[number] where [component] is uppercase 3-5 letters (AUTH, API, WEBHOOK, ML, BROKER, etc.) and [number] is zero-padded three digits. Override in scripts/threat_id_check.py if your org uses a different format. -->
