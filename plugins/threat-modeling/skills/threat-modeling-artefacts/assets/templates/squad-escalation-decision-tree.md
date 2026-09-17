<!-- INSTRUCTION: Squad escalation decision tree. Mermaid flowchart. Squad answers each question in order; first "yes" leads to escalate. See references/squad-self-serve-kickstart.md. -->

# Escalation decision tree

> Use this after filling in the questionnaire. If any branch reaches **Escalate**, book a security review. Otherwise, the squad is self-serve.

```mermaid
flowchart TB
  q1{Are you handling<br/>regulated data?<br/>PII, PCI, PHI, credit data}
  q2{Are you exposing a<br/>new external surface?}
  q3{Are you changing<br/>identity or authentication?}
  q4{Are you moving money,<br/>or making automated<br/>decisions about money?}
  q5{Are you integrating<br/>a new third party?}
  q6{Does this involve<br/>AI/ML decisioning?}
  q7{Are you deviating from<br/>a sanctioned pattern<br/>(auth, logging, secrets, data)?}
  self[Self-serve<br/>Squad ships with first-cut TM filed]
  esc[Escalate<br/>Book a security review]

  q1 -- yes --> esc
  q1 -- no --> q2
  q2 -- yes --> esc
  q2 -- no --> q3
  q3 -- yes --> esc
  q3 -- no --> q4
  q4 -- yes --> esc
  q4 -- no --> q5
  q5 -- yes --> esc
  q5 -- no --> q6
  q6 -- yes --> esc
  q6 -- no --> q7
  q7 -- yes --> esc
  q7 -- no --> self

  style esc fill:#ffe4e1,stroke:#c62828
  style self fill:#e1f5e1,stroke:#2e7d32
```

## Decision capture

| # | Question | Answer | Notes |
|---|---|---|---|
| 1 | Regulated data? | [yes / no] | [If yes, which kind] |
| 2 | New external surface? | [yes / no] | [Surface description] |
| 3 | Changing identity or auth? | [yes / no] | [What's changing] |
| 4 | Money flow or automated money decisions? | [yes / no] | [Detail] |
| 5 | New third party? | [yes / no] | [Vendor name] |
| 6 | AI/ML decisioning? | [yes / no] | [Model use case] |
| 7 | Deviation from sanctioned pattern? | [yes / no] | [What deviation, why] |

**Outcome:** [Self-serve / Escalate to security]

**If escalating, link to security review ticket:** [Link]

<!-- HOUSE STYLE: Add or remove escalation triggers based on your org's risk appetite. Review the tree quarterly — too many escalations means security drowns; too few means security misses things. -->
