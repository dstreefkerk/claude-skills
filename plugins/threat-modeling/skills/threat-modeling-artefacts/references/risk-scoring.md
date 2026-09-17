# Reference — risk scoring

The default risk-scoring methodology in this skill is **severity × likelihood**, mapped to a four-tier severity (Critical/High/Medium/Low) and three-tier likelihood (Low/Medium/High), with a 1–5 numeric score derived from the matrix.

This is opinionated; alternatives are documented below.

## Why not CVSS

CVSS (Common Vulnerability Scoring System) is designed for *vulnerabilities* — specifically, CVEs published against software products. It assumes:
- A specific exploit exists or could exist.
- The exploit's mechanics (attack vector, complexity, privileges required) can be characterised.
- The impact (confidentiality, integrity, availability) of successful exploitation is known.

Threat-model threats are different. They are statements about the design — *"an attacker can do X if Y"*. The exploit mechanics often don't exist yet; the impact depends on what data flows through the system; the context is design-time, not deployment-time.

Using CVSS for threat-model threats produces misleadingly precise numbers — a CVSS score implies a level of measurement that the inputs don't support. It also confuses readers who expect CVSS to refer to a known vulnerability.

Use CVSS for vulnerability scoring (pentest findings, vuln scanner output, CVE references). Use severity × likelihood for threat-model threats.

## Default severity matrix

| Severity | Impact criteria |
|---|---|
| **Critical** | Regulated data breach (PII, payment data, health data, credit data); regulatory notification triggered; safety impact; >$500k expected loss. |
| **High** | Material business disruption; major SLA breach; loss of trust from a major customer; reputational damage that would be reported publicly; >$50k expected loss. |
| **Medium** | Limited operational disruption; recoverable within hours; minor reputational damage; <$50k expected loss. |
| **Low** | Minor inconvenience; recoverable within minutes; no material loss; no reputational damage. |

The criteria are illustrative, not absolute. Calibrate to the org's existing risk framework — most orgs have a definition of *material* in their ERM policy.

## Default likelihood matrix

| Likelihood | Criteria |
|---|---|
| **High** | Known attack pattern; low attacker skill required; no specific access needed. Threat is likely to be attempted in any given quarter. |
| **Medium** | Requires specific access, knowledge, or timing. Threat is plausible within a year. |
| **Low** | Requires significant resources, insider access, or chained exploitation. Threat is plausible but unlikely within the planning horizon. |

Likelihood is harder to estimate than severity. Use this approach:
- Start with the attacker capability needed (skill, time, access).
- Adjust for the *current visibility* of the system (public-internet-facing pulls likelihood up; internal-only pulls it down).
- Adjust for the *known attack patterns* in the wild (a documented pattern against your stack pulls likelihood up).
- Sanity-check against incident history — *"have we or peers been hit by this?"*.

## Risk score matrix

| | Likelihood: Low | Likelihood: Medium | Likelihood: High |
|---|---|---|---|
| **Severity: Critical** | 4 | 5 | 5 |
| **Severity: High** | 3 | 4 | 5 |
| **Severity: Medium** | 2 | 3 | 4 |
| **Severity: Low** | 1 | 2 | 3 |

Score interpretation:
- **5 (Critical)** — block the release. Fix before launch.
- **4 (High)** — fix this quarter. Accepted only with senior sign-off and documented business reason.
- **3 (Medium)** — fix when convenient. Tracked in the register; reviewed at every cadence.
- **2 (Low)** — accept with monitoring. Tracked, but not actively worked.
- **1 (Informational)** — accept. Logged for completeness.

## FAIR as alternative

FAIR (Factor Analysis of Information Risk) is the most-common alternative to severity × likelihood for orgs with the discipline to estimate loss magnitudes in dollars.

FAIR decomposes risk into:
- **Loss Event Frequency** (LEF) = Threat Event Frequency × Vulnerability.
- **Loss Magnitude** (LM) = Primary Loss + Secondary Loss.
- **Risk** = LEF × LM.

Strengths:
- Produces dollar values, which executives understand.
- Forces explicit assumptions about frequency and impact.

Trade-offs:
- Estimates are still estimates. The dollar precision is misleading if the inputs aren't well-calibrated.
- Requires more discipline than severity × likelihood. Don't adopt FAIR if you can't sustain the inputs.

Adopt FAIR when:
- The org's ERM function uses FAIR or another quantitative method.
- The threat-modelling team has access to claim data, incident data, and impact data to calibrate inputs.
- Stakeholders expect dollar-denominated risk.

Reference: *Measuring and Managing Information Risk*, Jack Freund and Jack Jones, 2014.

## DREAD — historical, not recommended

DREAD (Damage, Reproducibility, Exploitability, Affected users, Discoverability) was Microsoft's threat-model scoring system in the early 2000s. **Microsoft deprecated DREAD in 2010** because the scoring was subjective and didn't replicate across teams.

You may encounter DREAD in legacy threat models. Don't adopt it for new work. If updating an old TM that used DREAD, convert the scores to severity × likelihood using a documented mapping (e.g. average DREAD ≥ 8 → Critical, 6–7 → High, etc.) and capture the mapping in the change history.

Shostack's *Threat Modeling: Designing for Security* discusses DREAD in chapter 9 and recommends against it for the same reasons. See the `risk-and-tradeoffs.md` reference in the `threat-modeling` skill for the longer treatment.

## OWASP Risk Rating Methodology

A middle ground between severity × likelihood and FAIR. Two axes — Likelihood and Impact — each scored 0–9 against multiple sub-factors, then averaged. Pre-built for AppSec use. Reference: `owasp.org/www-community/OWASP_Risk_Rating_Methodology`.

Use when the team wants more granularity than severity × likelihood but isn't ready for FAIR.

## Choosing a methodology

| Situation | Recommended |
|---|---|
| Default starting point | Severity × likelihood (this skill's default) |
| Org's ERM uses dollar-quantified risk | FAIR |
| Team wants more granularity than 4×3 | OWASP Risk Rating |
| Working with a legacy DREAD TM | Convert to severity × likelihood |
| Stakeholders expect a single qualitative label | Severity × likelihood with no numeric score |

Whichever method, **document the methodology in the threat model document**. A reader 12 months later should be able to reproduce the scoring decision from the documented rules.

## Customisation points

The severity matrix is the most-often customised piece. Common alignments:
- **APRA-regulated entities** — map Severity to APRA CPS 234 incident-notification thresholds (Severity Critical aligns with material incidents requiring 72-hour notification).
- **ISO 31000-aligned orgs** — map to the ISMS risk-rating scheme.
- **NIST 800-30-aligned orgs** — use the NIST 800-30 Appendix H impact scale.

Replace the criteria text in the templates; the matrix shape stays the same.

## See also

- Default scoring used in templates: `assets/templates/risk-register.md` header.
- House-style customisation: `house-style-customisation.md`.
- Five risk strategies (avoid / address / accept / transfer / ignore) — analytical content in `threat-modeling/references/risk-and-tradeoffs.md` or `analytical-fallback.md` §Risk strategies.
