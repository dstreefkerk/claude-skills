# Reference — house-style customisation

Templates in this skill default to common patterns. They are not meant to be opinionated — different organisations have different house styles. This reference lists the common customisation points and where to make them.

## Marker convention

Every template uses two comment markers:

- `<!-- INSTRUCTION: ... -->` — guidance to the agent or author about what goes in this section. Strip before rendering (the renderer scripts handle this).
- `<!-- HOUSE STYLE: ... -->` — a customisation point. Tells the org's appsec team that this is where their house style overrides the default.

Both are HTML comments and so survive markdown source but disappear in DOCX / PDF / HTML rendering.

## The 12 most-common customisations

### 1. Risk scoring methodology

Default: severity × likelihood, 1–5 score (see `risk-scoring.md`).

Where to customise: 
- `assets/templates/threat-model-document.md` — section 7 (Threats) header.
- `assets/templates/risk-register.md` — table header.
- `assets/templates/risk-register.csv` — header row.

Replace the severity criteria, likelihood criteria, and risk-score matrix with the org's.

### 2. Threat ID format

Default: `TM-[component]-[number]`.

Where to customise:
- All templates that reference threat IDs.
- `scripts/threat_id_check.py` — the regex at the top.

Common alternatives: `THR-[number]`, `[project]-TM-[number]`, `[ticket-id]`.

### 3. Sign-off roles

Default: security architect, engineering lead, product owner.

Where to customise: `assets/templates/threat-model-document.md` — section 11 (Sign-off).

Common additions: privacy officer (under APP), compliance lead (under APRA), data custodian (under classification policies), DPO (under GDPR/UK GDPR).

### 4. Status values (risk register)

Default: Identified / In progress / Mitigated / Accepted / Transferred / Avoided.

Where to customise: `assets/templates/risk-register.md`, `risk-register.csv`.

Common additions: *"Deferred"*, *"Accepted with monitoring"*, *"Accepted with compensating control"*.

### 5. Severity criteria

Default: business-impact based (regulatory, financial, reputational).

Where to customise: `assets/templates/risk-register.md` (severity matrix block).

Most orgs align severity to their existing ERM scale. APRA-regulated entities map to CPS 234 incident-notification thresholds; NIST CSF 2.0 users align to the SP 800-30 impact scale.

### 6. Mermaid DFD style

Default: subgraph blocks for trust boundaries, dashed stroke, `ext_*` / `proc_*` / `store_*` prefixes.

Where to customise: `assets/templates/dfd-mermaid.md`.

Some orgs prefer fills over strokes for boundaries; some use unprefixed IDs; some use colour-coded edges for data sensitivity.

### 7. Acceptance criteria format

Default: Gherkin and user-story variants both provided.

Where to customise: pick one and stick to it within an artefact. Edit `assets/templates/security-acceptance-criteria-*.md` to align with the team's existing format (e.g. some teams use Gherkin with extra tag metadata for test runners).

### 8. Compliance frameworks referenced

Default: APRA CPS 234, OWASP ASVS, ISO 27001:2022, NIST CSF 2.0.

Where to customise: produce only the frameworks the org is obligated by. Adding more isn't free — each one needs maintenance.

Common alternatives: PCI DSS 4.0 (payment processing), HIPAA Security Rule (US healthcare), GDPR Article 32 (EU privacy), Australian Government ISM (federal entities), SOC 2 (US enterprise procurement).

### 9. Executive summary length

Default: single page, 400–600 words.

Where to customise: `assets/templates/executive-summary.md`.

Some orgs use a fixed structured form (board pack format); the template's prose is a starting point.

### 10. Sanctioned patterns (squad kickstart)

Default: placeholders for auth, logging, secrets, data classification.

Where to customise: `assets/templates/squad-self-serve-questionnaire.md`.

The defaults are placeholders. The org must populate them with links to the actual sanctioned patterns — usually a wiki page or a code repo.

### 11. Escalation triggers (squad kickstart)

Default: seven branches (PII, external surface, identity, money, third-party, AI/ML, deviation from sanctioned pattern).

Where to customise: `assets/templates/squad-escalation-decision-tree.md`.

Tune by observation: too many escalations means security drowns; too few means security misses things. Review the tree quarterly.

### 12. Logging requirements in acceptance criteria

Default: each acceptance criterion includes a "log with source IP" requirement.

Where to customise: `assets/templates/security-acceptance-criteria-*.md`.

Most orgs have a logging standard with required fields (correlation ID, source IP, user ID hash, event type, severity). Update the default scenarios to reference the org's standard.

## How to apply customisations

Two approaches:

### Fork the templates

For orgs that customise a lot — fork the `assets/templates/` directory into the org's own repo. Maintain there. Periodically diff against this skill's templates to pick up improvements.

This is the right approach when the org has more than three or four customisations and a security team large enough to maintain them.

### Override at generation time

For lighter customisation — keep the skill's templates as-is and override specific sections when generating an artefact. Document the overrides in the team's playbook.

This is the right approach when customisations are small or vary by engagement (e.g. *"this engagement uses FAIR scoring because the customer requires it"*).

## What good looks like

- The customised template is internally consistent. Risk-score values in the register match the matrix in the TM document.
- Customisations have a documented owner. *"Who maintains the org's TM templates?"* has an answer.
- The customised templates are reviewed annually against this skill's templates to pick up improvements (new frameworks, new patterns, new compliance updates).

## What bad looks like

- Customisations applied inconsistently — risk register uses FAIR; TM document uses severity × likelihood; no documented mapping.
- Customisations that drift from the org's actual practice — *"We say we use FAIR but no-one estimates loss magnitudes"*.
- Forking the templates and never re-syncing — over time the skill improves and the fork stagnates.

## See also

- Default risk scoring: `risk-scoring.md`.
- Skill update mechanism: run `update-threat-modeling-resources` to refresh framework versions in the defaults.
