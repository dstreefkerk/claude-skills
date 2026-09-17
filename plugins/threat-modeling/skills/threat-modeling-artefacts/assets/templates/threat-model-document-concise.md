<!-- INSTRUCTION: Concise threat model template. Use for feature-level TMs and squad self-serve work. For engagement-level deliverables, use threat-model-document.md. Target length: two to five pages rendered. -->

# Threat model — [Feature / component name]

| Field | Value |
|---|---|
| Author | [Name] |
| Date | [YYYY-MM-DD] |
| Status | [Draft / Approved] |
| Reviewer | [Name] |

## Summary

<!-- INSTRUCTION: Two paragraphs. Paragraph 1: what was modelled and why. Paragraph 2: top risks and what we're doing about them. -->

[Summary paragraphs.]

## Scope

<!-- INSTRUCTION: One sentence each. -->

**In scope:** [What's included.]
**Out of scope:** [What's excluded and why.]
**Assumptions:** [Key assumptions.]

## Data flow diagram

```mermaid
flowchart TB
  subgraph zone ["[Trust zone]"]
    proc_component(([Component]))
  end
  ext_user[Caller] -- "[auth + data]" --> proc_component
```

## Trust boundaries

| Boundary | What crosses | Auth |
|---|---|---|
| [Boundary] | [data] | [auth] |

## Threats

<!-- INSTRUCTION: Three to five threats for a concise TM. Use the per-row format from threat-table-row.md if you prefer one row per threat. -->

### TM-[COMP]-001 — [Threat description]

- **STRIDE:** [letter]
- **Attack:** [scenario, 2 sentences]
- **Impact:** [impact]
- **Likelihood / severity / score:** [L/M/H] / [Critical/High/Medium/Low] / [1–5]
- **Mitigation:** [what we're doing]
- **Residual risk:** [what remains]
- **Owner:** [name]

<!-- INSTRUCTION: Repeat per threat. -->

## Open questions

- [Question for the broader review]

## Sign-off

| Role | Name | Date |
|---|---|---|
| Squad lead | [Name] | [Date] |
| Security partner (if escalated) | [Name] | [Date] |
