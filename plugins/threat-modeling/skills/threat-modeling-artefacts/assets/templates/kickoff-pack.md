<!-- INSTRUCTION: Kickoff pack — wraps five one-pagers. Use at week zero of an engagement. See references/kickoff-pack.md. -->

# Threat-modelling kickoff pack — [Project name]

| Field | Value |
|---|---|
| Project | [Name] |
| Target launch | [YYYY-MM-DD] |
| Kickoff date | [YYYY-MM-DD] |
| Security lead | [Name] |
| Engineering lead | [Name] |
| Product lead | [Name] |

## 1. Pre-mortem

<!-- INSTRUCTION: Run as a 30-minute group exercise. Capture the top five responses in writing. Use the standalone pre-mortem.md template for the worksheet format. -->

> *It is [target launch + 3 months]. We shipped [project name]. Three months later, [a bad thing] happened. What went wrong?*

| # | Failure mode | What it means | Owner to investigate |
|---|---|---|---|
| 1 | [Failure described in writing] | [Impact in plain terms] | [Owner] |
| 2 | [...] | [...] | [...] |

## 2. First-cut data flow diagram

<!-- INSTRUCTION: Mermaid flowchart with question marks where information is missing. The goal is to make unknowns visible. -->

```mermaid
flowchart TB
  subgraph public ["Public internet"]
    ext_user[? user type ?]
  end

  subgraph trust_zone ["[Your trust zone]"]
    proc_unknown((? component ?))
  end

  ext_user -- "? auth ?" --> proc_unknown

  style public stroke-dasharray: 5 5,stroke:#888
```

## 3. Trust boundary identification

| # | Boundary | What crosses | Auth model | Side A owner | Side B owner |
|---|---|---|---|---|---|
| B1 | [Boundary name] | [data type] | [TBD / known] | [Owner] | [Owner] |

## 4. Irreversible decisions

<!-- HOUSE STYLE: The four default categories cover most systems. Extend with org-specific categories (data residency, billing, identity provider, etc.). -->

| Category | Current decision | Alternatives considered | Owner | Decision date | Why this is irreversible |
|---|---|---|---|---|---|
| **Data model** | [Current state or "Not yet decided"] | [Alternatives] | [Owner] | [YYYY-MM-DD] | Once production data exists, schema migrations are expensive and lossy. |
| **Auth model** | [Current state] | [...] | [...] | [...] | Changing post-launch breaks every integration. |
| **Network topology** | [Current state] | [...] | [...] | [...] | Topology changes require customer comms and downtime. |
| **Secrets architecture** | [Current state] | [...] | [...] | [...] | Re-issuing every credential is expensive. |

## 5. Engagement cadence and RACI

### Cadence

| Activity | Frequency | Channel |
|---|---|---|
| TM working session | Weekly (twice-weekly first month) | [Channel] |
| Async questions | Continuous | [Slack / Teams channel] |
| Full TM document draft | Target [YYYY-MM-DD] | — |
| Compliance evidence package | Target [YYYY-MM-DD] | — |

### RACI — one named owner per surface

<!-- INSTRUCTION: "TBD" is not a valid owner. If a surface has no owner at kickoff, escalate to the engineering lead. -->

| Surface | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Ingress (public API / UI) | [Name] | [Name] | [Names] | [Names] |
| Egress (outbound integrations) | [Name] | [Name] | [Names] | [Names] |
| Authn / authz | [Name] | [Name] | [Names] | [Names] |
| Data plane | [Name] | [Name] | [Names] | [Names] |
| Deployment pipeline | [Name] | [Name] | [Names] | [Names] |
| Runtime infrastructure | [Name] | [Name] | [Names] | [Names] |
| Observability | [Name] | [Name] | [Names] | [Names] |

## Kickoff workshop outputs

<!-- INSTRUCTION: Filled in during or immediately after the kickoff workshop. -->

| Output | Where it lives |
|---|---|
| Updated DFD with `?` resolved | [Link] |
| Pre-mortem write-up | [Link] |
| Irreversible decisions confirmed | [Link] |
| RACI signed | [Link] |
