<!-- INSTRUCTION: Full threat model document template. Use this for engagement-level deliverables. For feature-level / internal-team work, use threat-model-document-concise.md. Replace all [bracketed placeholders]. Strip INSTRUCTION and HOUSE STYLE comments before final rendering — the render scripts handle this automatically. -->

# Threat model — [System name]

<!-- INSTRUCTION: One-line subtitle. Optional. e.g., "Partner API and broker portal, Q3 2026 launch". -->
> [Subtitle]

## 1. Document control

| Field | Value |
|---|---|
| Version | [0.1 / 1.0 / etc.] |
| Status | [Draft / Review / Approved] |
| Author | [Name, role] |
| Reviewers | [Names, roles] |
| Engagement dates | [start] – [end] |
| Last updated | [YYYY-MM-DD] |

### Change history

| Version | Date | Author | Changes |
|---|---|---|---|
| [0.1] | [YYYY-MM-DD] | [Author] | Initial draft |

## 2. Executive summary

<!-- INSTRUCTION: Three to five paragraphs in plain language. The audience is a senior reader who will not read the rest. Top risks, mitigation readiness, compliance posture, decisions needed. Derive the standalone executive-summary deliverable from this section. -->

[Paragraph 1 — what was modelled, scope, dates.]

[Paragraph 2 — top three to five risks, plain language, threat IDs in brackets.]

[Paragraph 3 — mitigation readiness.]

[Paragraph 4 — compliance posture.]

[Paragraph 5 — decisions needed from stakeholders.]

## 3. Scope and assumptions

### In scope

<!-- INSTRUCTION: Bullet list of components, surfaces, and flows included. Be specific. -->

- [Component / surface in scope]
- [...]

### Out of scope

<!-- INSTRUCTION: Bullet list of what was explicitly excluded and why. Auditors will ask. -->

- [Component / surface out of scope] — [why excluded]
- [...]

### Assumptions

<!-- INSTRUCTION: What we assumed to be true at the start of the engagement. Each assumption has an owner who can confirm it. -->

| # | Assumption | Source / owner | Verified? |
|---|---|---|---|
| A1 | [Assumption] | [Owner] | [Yes / No] |

### Prerequisites verified

<!-- INSTRUCTION: What we confirmed before the threat-modelling work started. -->

- [Prerequisite confirmed] — [confirmation source]

## 4. System overview

<!-- INSTRUCTION: Three to five paragraphs of prose describing what the system does, who uses it, what data it handles, and where it sits in the broader architecture. -->

[Prose system description.]

## 5. Data flow diagram

<!-- INSTRUCTION: Mermaid flowchart with trust boundaries as subgraph blocks. See references/dfd-with-mermaid.md for conventions. Validate with scripts/validate_mermaid.py. -->

```mermaid
flowchart TB
  subgraph public ["Public internet"]
    ext_user[External user / system]
  end

  subgraph vpc ["[Your VPC / network]"]
    proc_api(([Your service]))
    store_db[([Your data store])]
  end

  ext_user -- "[protocol / auth + data]" --> proc_api
  proc_api -- "[data]" --> store_db

  style public stroke-dasharray: 5 5,stroke:#888
  style vpc stroke-dasharray: 5 5,stroke:#0070c0
```

<!-- HOUSE STYLE: Replace with your org's preferred element-naming convention if it differs from ext_*/proc_*/store_*. -->

## 6. Trust boundaries

| # | Boundary | What crosses | Authentication | Side A controlled by | Side B controlled by |
|---|---|---|---|---|---|
| B1 | [Boundary name] | [data type] | [auth method] | [owner] | [owner] |

## 7. Threats

<!-- INSTRUCTION: One row per threat. Threat ID format TM-[component]-[number]. Group by component (most common) or by STRIDE letter. Within a group, list in threat-ID order. See references/threat-model-document.md for the field meanings and risk-scoring.md for the scoring methodology. -->

<!-- HOUSE STYLE: Default scoring is severity × likelihood per references/risk-scoring.md. Replace the matrix if your org uses FAIR, OWASP Risk Rating, or a custom scale. -->

### Threats — [Component group 1, e.g. Partner API]

#### TM-[COMP]-001 — [One-sentence threat description]

| Field | Value |
|---|---|
| STRIDE category | [S / T / R / I / D / E] |
| Component | [DFD element] |
| Attack scenario | [Two to four sentences describing how the threat is realised.] |
| Prerequisites | [What the attacker needs.] |
| Impact | [What happens if realised.] |
| Likelihood | [Low / Medium / High] |
| Severity | [Critical / High / Medium / Low] |
| Risk score | [1–5] |
| Current mitigation | [What's in place today, or "None"] |
| Proposed mitigation | [Mitigation ID(s) — references §8] |
| Residual risk | [What remains after proposed mitigation lands.] |
| Owner | [Named individual] |
| Status | [Identified / In progress / Mitigated / Accepted / Transferred / Avoided] |

<!-- INSTRUCTION: Repeat the block per threat. Use scripts/threat_id_check.py to confirm IDs are unique. -->

## 8. Mitigations summary

| Mitigation ID | Description | Threats addressed | Implementation status | Owner | Target date |
|---|---|---|---|---|---|
| M-001 | [Mitigation description] | TM-[COMP]-001, [...] | [Not started / In progress / Done] | [Owner] | [YYYY-MM-DD] |

## 9. Open questions and assumptions to verify

<!-- INSTRUCTION: Items that couldn't be resolved during the TM session. Each gets a follow-up owner and date. -->

| # | Question | Source threat / section | Owner | Follow-up by |
|---|---|---|---|---|
| Q1 | [Question] | [Threat / section ref] | [Owner] | [YYYY-MM-DD] |

## 10. References

<!-- INSTRUCTION: Architecture docs, prior threat models, regulatory frameworks, source material. -->

- [Reference]

## 11. Sign-off

<!-- HOUSE STYLE: Default roles are security architect, engineering lead, product owner. Add or substitute per your org's policy. -->

| Role | Name | Signature / approval | Date |
|---|---|---|---|
| Security architect | [Name] | | |
| Engineering lead | [Name] | | |
| Product owner | [Name] | | |
