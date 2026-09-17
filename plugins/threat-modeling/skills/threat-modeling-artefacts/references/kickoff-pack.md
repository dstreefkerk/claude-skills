# Reference — kickoff pack

The kickoff pack is what an appsec engineer brings to week zero of an engagement. It is what makes the difference between an engagement that converges on threats by week three and an engagement that is still arguing about scope at week six.

## Purpose

The kickoff pack:
- Surfaces the irreversible decisions early — the ones that are cheap to change in week zero and crippling to change in month six.
- Gives the engineering team a clear, named owner per surface.
- Forces a pre-mortem — *"it's six months from now and we shipped this. What went wrong?"*.
- Gets a first-cut DFD on the wall before anyone writes code.

If you only produce one threat-modelling artefact for a new project, produce this one.

## Audience

Engineering lead, product owner, security architect, plus any third parties (cloud provider account team, infosec consultant, compliance lead) involved at kickoff. Read in a 60-minute kickoff workshop.

## The five components

The kickoff pack template (`assets/templates/kickoff-pack.md`) is a wrapper that ties together five one-pagers. The pre-mortem has its own template (`assets/templates/pre-mortem.md`) because it is the most-asked-for component standalone.

### 1. Pre-mortem one-pager

Format: *"It is [target ship date]. We shipped. Three months later, [bad thing] happened. What went wrong?"*

Run as a group exercise in the kickoff workshop. Capture the top five answers in writing. Each becomes a threat or assumption to test in the threat model.

The pre-mortem is structurally different from STRIDE. STRIDE asks *what threats apply*; the pre-mortem asks *what worries the people who are about to build the thing*. Both surface threats; the pre-mortem surfaces the threats engineers won't say out loud in a brainstorm — they will write them on a sticky note.

Worked example: see `acme-lending-kickoff-pack.md` section 1.

### 2. First-cut DFD

A Mermaid flowchart with the major components, data flows, and trust boundaries. Question marks (`?`) appear where information is needed — *"`UNKNOWN_AUTH_PROVIDER -- ? --> API`"*. The first-cut DFD's job is to make missing information visible, not to be accurate.

Use the DFD template (`assets/templates/dfd-mermaid.md`) as the scaffold. Fill in what you know; mark the unknowns.

Reviewed in the kickoff workshop. Every `?` becomes a question to answer in the first week.

### 3. Trust boundary identification

Table format. Each boundary: name, what crosses it, what authentication applies, who controls each side, who owns the boundary.

Trust boundaries are the most important element of a DFD because threats cluster where they cross. Identifying them at kickoff means you can refuse to deploy anything until each boundary has a named owner and a documented auth model.

### 4. Irreversible decisions list

Four categories that are cheap to change at kickoff and expensive to change later. The template pre-populates these. The team's job at kickoff is to write down *the current decision* (or *"not yet decided"*) for each.

| Category | Why irreversible |
|---|---|
| **Data model** | Once production data exists, schema migrations are expensive and lossy. Decisions about PII storage, encryption-at-rest scope, retention, and audit logs lock in here. |
| **Auth model** | Changing the auth model post-launch breaks every integration. OAuth flow, token format (JWT vs opaque), session-vs-stateless, MFA enforcement, federation — decide at kickoff. |
| **Network topology** | Public vs private endpoints, ingress/egress paths, segmentation, multi-tenancy isolation. Changing these post-launch requires customer comms and downtime. |
| **Secrets architecture** | How secrets are stored (KMS, Vault, environment variables), how they're rotated, who has access, how break-glass works. Changing post-launch means re-issuing every credential and updating every consumer. |

The list is extensible. Common additions: identity providers (federate or own), payments processor, primary log sink, observability stack.

Each entry: current decision, alternatives considered, who decided, when, why this is irreversible if not decided now. The kickoff pack delivers these in writing so the team has a record.

### 5. Engagement cadence and RACI

Proposes:
- Weekly TM sync (or twice-weekly in the first month).
- A working channel (Slack / Teams) for asynchronous TM questions.
- A target date for the full threat model document deliverable.
- A target date for first compliance evidence package draft.

And a RACI starter — *one named owner per surface*. Surfaces typically include: ingress (the public API or UI), egress (outbound integrations), authn/authz, data plane, deployment pipeline, runtime infrastructure, observability.

"TBD" is not a valid owner. If a surface has no owner at kickoff, that goes in the open questions and is escalated to the engineering lead in the workshop.

## Customisation points

- **Pre-mortem prompt** — defaults to *"three months after launch"*. Some orgs use *"six months"* or *"two years"*. Adjust based on the system's risk horizon.
- **Irreversible decisions list** — extend with org-specific categories (e.g. data residency, billing, support model).
- **RACI surfaces** — the default seven cover most systems. Add or remove based on the engagement.
- **Cadence** — default weekly. High-risk engagements (financial services, healthcare, AI/ML) often start twice-weekly for the first month.

## What good looks like

- The DFD has `?` marks where information is missing — the team can see what they don't know.
- The irreversible-decisions list is filled in (even if some entries are "not yet decided" — that's still useful).
- Every surface in the RACI has a named individual, not a team.
- The pre-mortem captures specific worries, not platitudes. *"Brokers leak applicant data through screenshot-sharing"* is better than *"Data leaks"*.

## What bad looks like

- A pre-mortem that just lists *"the system gets hacked"*. Push for specifics.
- A DFD with no question marks — either everything is known (rare at kickoff) or the team isn't being honest about what they don't know.
- An irreversible-decisions list with all entries marked "TBD" and no follow-up date.
- RACI with team names where individual names should go.

## See also

- Worked example: `assets/worked-examples/acme-lending-kickoff-pack.md`.
- Kickoff pack template: `assets/templates/kickoff-pack.md`.
- Pre-mortem template: `assets/templates/pre-mortem.md`.
- DFD template: `assets/templates/dfd-mermaid.md`.
- Trust boundary content (analytical): `threat-modeling/references/stride.md` §3, or `analytical-fallback.md` §DFD.
