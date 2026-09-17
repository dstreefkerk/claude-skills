# Continuous Threat Modelling

> Sources: Autodesk Continuous Threat Modeling Handbook and Secure Developer Checklist (`github.com/Autodesk/continuous-threat-modeling`), retrieved May 2026; the Threat Modeling Manifesto (`threatmodelingmanifesto.org`); OWASP pytm (`github.com/OWASP/pytm`); Threagile (`threagile.io`); IriusRisk product documentation (`iriusrisk.com`); Microsoft Threat Modeling Tool current state; Microsoft SDL Practice #3 (`microsoft.com/en-us/securityengineering/sdl/practices`); Michael Nygard *Documenting Architecture Decisions* (`adr.github.io`); Tarandach and Coles, *Threat Modeling: A Practical Guide for Development Teams* (O'Reilly, 2020); Schoenfield, *Secrets of a Cyber Security Architect* (CRC Press, 2019). Patterns labelled *experience-derived playbook* are common in working appsec practice.

Threat modelling as a one-off design-phase exercise misses the design that emerges *after* the kickoff TM has shipped. Most production systems look different at the end of sprint 6 than they did at the end of sprint 1. The threat model that ignores that drift is a stale artefact. The Manifesto value *"Continuous refinement over a single delivery"* makes this explicit.

This file is the operating model for continuous threat modelling — what runs every sprint, what runs at architecture-change time, what runs at quarter-end, and how much can be automated.

## Table of contents

1. Why continuous, not one-off
2. The Autodesk CTM pattern — questionnaire-driven story-level TM
3. Sprint-cadence activities
4. Re-modelling triggers
5. Threat modelling in pull requests
6. Architecture Decision Records as TM artefacts
7. Threat model as code — pytm, Threagile, IriusRisk, Microsoft TMT
8. Per-feature TM templates
9. The security-champion model
10. Automation — what to automate, what to keep human
11. Cross-references

---

## 1. Why continuous, not one-off

The 2014 Shostack baseline included continuous threads — `processing-and-validation.md` §1 names *as you work each feature* as one of three TM lifecycle points. The continuous-TM extension makes the cadence concrete and assigns the work.

The Manifesto principles that drive the design:

- *"Threat modeling must align with an organization's development practices and follow design changes in iterations that are each scoped to manageable portions of the system."*
- *"Continuous refinement over a single delivery."*

If a team is shipping every sprint, the threat model needs to refine every sprint. The cadence isn't an aspiration; it's the alignment with how the team works.

**The pattern that fails.** A team threat-modelled a feature in design. Implementation revealed three new external integrations. The original threat model said nothing about them. By the time the appsec team noticed (three sprints later), the integrations were live. The threats existed; the model didn't.

**The pattern that works.** Continuous TM treats the threat model as a living artefact updated *as the design changes*, not as a checkpoint that ran once. The Autodesk CTM pattern (§2) is the canonical published example.

---

## 2. The Autodesk CTM pattern — questionnaire-driven story-level TM

The Continuous Threat Modeling methodology, published by Autodesk under MIT licence at `github.com/Autodesk/continuous-threat-modeling`, is the most widely-cited working example of continuous TM. The repository is stable rather than active (last commit June 2022; not archived as at September 2026) — treat the handbook as a fixed reference text. Key features captured verbatim from the canonical sources, retrieved May 2026:

### 2.1 The core premise

The handbook frames the practice with the verbatim heading: *"The Threat Model is a Living Document — 'Threat Model Every Story'"*.

The recommendation: *"threat modeling should become part of the Definition of Done for every story with a security-notable event."* Annual refreshes are also required.

### 2.2 The Curator role

Autodesk designates a **"Curator"** role — described as *"an architect or senior developer"* — responsible for maintaining the threat model as it evolves and managing a queue of potential updates flagged by team members. The Curator is the squad-internal owner of the squad's threat model.

### 2.3 The questionnaire approach

Rather than a checklist of *threats*, CTM uses a checklist of *triggers* — events in a developer's story that should cause them to threat-model. The Secure Developer Checklist enumerates triggers including (verbatim):

- *"added functionality that changes sensitive properties or objects in the system"*
- *"created a new process or actor"*
- *"received uncontrolled input from an untrusted source"*
- *"transmitted data over the network"*
- *"added a capability that can destroy, alter or invalidate customer data and/or system resources"*

The full categories of security-notable events in the Autodesk handbook:

1. Modified functionality affecting sensitive properties or objects.
2. Introduced new processes or actors.
3. Implemented cryptographic mechanisms.
4. Integrated embedded third-party components.
5. Accepted uncontrolled input from untrusted sources.
6. Added web / REST functionality.
7. Transmitted data across networks.
8. Created computationally or storage-intensive processes.
9. Developed installation or patching capabilities.
10. Built command interpreters or system command execution.
11. Added data destruction / alteration capabilities.
12. Implemented logging functionality.

### 2.4 The developer flow

Per the handbook, when a story matches a trigger, the developer follows the flow:

1. Define scope.
2. Identify assets.
3. Create diagrams.
4. Draw dataflows.
5. Mark sensitive data locations.
6. Perform threat modeling by answering questions (from the handbook's question matrix, organised by topic — Authentication / Authorisation, Access Control, Trust Boundaries, Auditing, Cryptography, Secrets Defence, Injection Attacks, Data Encryption, Resiliency and Denial of Service).
7. Document findings with attack scenarios and severity (CVSS v3).
8. Mitigate or justify unmitigated findings.

### 2.5 Adapting the pattern

CTM as published is generic. Adapt by:

- Adopting the trigger list verbatim (most orgs find it works as-is); add domain-specific triggers (e.g. *"added an LLM prompt"* if you have AI features; *"added a new API endpoint"* if you're API-heavy; *"added a partner credential"* for B2B platforms).
- Replacing the question matrix with shorter, sharper questions specific to your stack.
- Naming the Curator per squad. In smaller orgs the Curator is the appsec engineer; in larger orgs the Curator is a security champion on each squad (§9).
- Coupling the developer flow with the bug tracker. Findings become bugs immediately; CVSS scoring is optional if your org doesn't already use it.

---

## 3. Sprint-cadence activities

The pattern below is a sprint-cadence layering. Different activities at different frequencies.

| Cadence | Activity | Time per occurrence | Owner |
|---|---|---|---|
| **Every story (CTM trigger fires)** | Story-level TM per the Autodesk flow (§2.4) | 15-30 minutes typically; longer if the trigger is significant | Story author + Curator review |
| **Every PR with security-notable change** | PR-level TM check (§5) | 5-10 minutes for the author; 10-15 for the reviewer | PR author + reviewer |
| **Every sprint** | Sprint-end TM refresh — re-read the threat model, update for the sprint's deltas, file any new bugs | 30-60 minutes | Squad Curator + appsec |
| **Every architectural change** (re-modelling trigger fires, §4) | Focused MVTM on the affected component, 60 min to 4 hr | 60 min to half a day | Squad Curator + appsec embed |
| **Every integration design** | Seam review (`multi-squad-coordination.md` §3) | 60 minutes | Security architect + both squads |
| **Every sprint planning** | Review deferred-threats register; promote triggered items | 15 minutes | Squad Curator |
| **Every quarter** | Quarterly threat-model review — full re-walk against the as-built system; assumptions log review | Half-day | Security architect + squad reps |
| **Annually** | Annual TM refresh (per Autodesk CTM recommendation) | Full day per major system | Security architect |
| **Per incident / near-miss** | Post-incident TM update — what threat did we miss; does it generalise | 60 minutes | Security architect + affected squad |

The sprint-cadence layering means most weeks the work is *small and integrated into normal sprint mechanics*. The half-day and full-day activities are scheduled events that don't surprise anyone.

---

## 4. Re-modelling triggers

When does the existing threat model need a focused re-modelling session (more than a sprint-end refresh)? The trigger list:

| Trigger | Why | Response |
|---|---|---|
| **New external integration** (vendor, partner, third-party API) | New trust boundary; new attack surface; new data-handling considerations | 60-minute MVTM on the integration; seam review with the upstream / downstream |
| **New trust boundary** (e.g. a service split into two; a new multi-tenant requirement) | Boundary-crossing threats cluster here | 60-minute MVTM on the new boundary |
| **Authentication / authorisation change** (new identity provider; new MFA scheme; new RBAC model) | Auth changes have outsized blast radius | 4-hour MVTM on the auth flow |
| **New data classification** (the system now handles PII, regulated data, secrets) | Data-handling threats are class-specific | 4-hour MVTM with privacy lens (`privacy-techniques.md`) |
| **New external surface** (the system becomes API-shaped; the API adds GraphQL; a webhook channel opens) | Each carries its own OWASP-style threat list | 4-hour MVTM with API lens (`api-security-overview.md` and siblings) |
| **New cloud or platform** (move to Kubernetes; new cloud provider; serverless adoption) | Cloud-native trust model is qualitatively different | 1-day MVTM (`cloud-native-overview.md`) |
| **New AI / ML capability** (LLM integration, agentic feature, ML model in the critical path) | AI threats are a discipline of their own | 4-hour MVTM (`ai-ml-overview.md`) |
| **Significant architecture refactor** (microservices split; database swap; queue introduction) | The DFD has changed enough that the old threat model is stale | 4-hour or 1-day MVTM on the affected scope |
| **New compliance / regulatory regime** (e.g. APRA prudential, GDPR, HIPAA, sectoral) | Compliance reshapes requirements (`requirements-cookbook.md` §6) | Half-day requirements review; threats follow |
| **Incident or near-miss** in this system or a peer system | Concrete evidence of a real threat | Post-incident MVTM focused on the threat class |

The triggers are operational. A team that schedules a re-modelling session whenever any trigger fires is *doing continuous threat modelling*. A team that schedules only on a calendar cadence is doing periodic threat modelling — better than one-off, less responsive than continuous.

**The trigger registry** (experience-derived playbook): keep a short table in the project wiki — *trigger / fired-on / model-updated / by-whom*. Audit at quarterly review: did every trigger get a response?

---

## 5. Threat modelling in pull requests

Two complementary patterns:

### 5.1 The PR checklist

The CTM trigger list (§2.3) as PR checklist. The PR template includes:

```
Security checklist (tick if applies):
[ ] This PR modifies functionality that changes sensitive
    properties or objects in the system.
[ ] This PR creates a new process or actor.
[ ] This PR implements cryptographic mechanisms.
[ ] This PR integrates an embedded third-party component.
[ ] This PR accepts uncontrolled input from an untrusted source.
[ ] This PR adds web / REST functionality.
[ ] This PR transmits data across networks.
[ ] This PR adds a capability to destroy, alter, or invalidate
    customer data or system resources.
[ ] This PR implements or modifies logging.

If any boxes are ticked: link to the threat-model update / bug,
or schedule a 30-minute review with the Curator before merge.
```

The checklist is cheap to fill in; the review is small; the protection is genuine. Worked example: a PR adds a new external API call. The author ticks *"adds web / REST functionality"* and *"transmits data across networks"*. The reviewer flags that the call needs `api-mitigations.md` §9 treatment (validate upstream response schema; certificate verification; timeout). Bug filed; mitigated in the same PR.

### 5.2 PR-level review by the appsec / security champion

For PRs where any checklist box is ticked, the PR also goes to the security champion or appsec embed for review. The review is *security-shaped*, not duplicate code review. Questions the reviewer asks:

- Does this PR cross a trust boundary not previously modelled?
- Does this PR introduce new data flows the DFD doesn't show?
- Does this PR contradict a recorded threat-model decision?
- Does this PR import a third-party that hasn't been vetted?
- Does this PR change error semantics in a way that could leak data?

The reviewer leaves a comment with one of three verdicts: *no security implications*, *update the threat model in a follow-up*, or *threat-model first; this PR doesn't merge until done*.

The third verdict is rare and reserved for genuinely architectural changes. Overuse breaks the trust that the security review is a non-blocking enabler.

---

## 6. Architecture Decision Records as TM artefacts

Michael Nygard's Architecture Decision Records (ADRs — `adr.github.io`) document significant architectural choices. The pattern: a short markdown file per decision, capturing context, decision, status, and consequences.

ADRs make excellent threat-model artefacts because:

- They are versioned alongside the code.
- They are written when the decision is made, not retrospectively.
- They name the alternatives that were rejected (the *consequences* section).
- They make security trade-offs explicit and auditable.

**ADR template extended for security:**

```
# ADR-NNNN: [Decision title]

## Status
Proposed | Accepted | Superseded by ADR-MMMM | Deprecated

## Context
[The forces at play. The problem to solve.]

## Decision
[The decision. Active voice.]

## Consequences
[The trade-offs. Including security trade-offs.]

## Threats considered
[The threats that were considered in the decision. Reference
the threat model where applicable.]

## Threats accepted
[Threats that this decision deliberately accepts. Reference
the risk-acceptance pattern from
`security-risk-negotiation.md` §5.]

## Threats deferred
[Threats that this decision defers — what would re-open them.
Reference the deferred-threats register from
`time-pressured-threat-modelling.md` §7.]
```

**Worked example.** An ADR titled *"ADR-0042: Use Auth0 as the identity provider for the customer-facing app"*. The threats-considered section lists token replay, mix-up attacks, account takeover via OIDC discovery tampering (`oauth2-and-oidc-threats.md` §4). The threats-accepted section: *"Auth0 is a single point of compromise; we accept this risk in exchange for not running our own AS. Mitigation: Auth0 enterprise contract with SLAs; key rotation; tenant isolation."*. The threats-deferred section: *"Multi-IdP fallback (Cognito) is deferred to ADR-NNNN; trigger: customer concentration risk reaches 30% of revenue or Auth0 has an SLA-breaching incident."*.

The ADR is a permanent record of *why* the security posture is what it is. New engineers read it; future re-modelling sessions reference it; auditors find it.

---

## 7. Threat model as code — pytm, Threagile, IriusRisk, Microsoft TMT

Threat-model-as-code is the next-cadence layer. The model is in version control; it is parseable; it generates outputs; it can be diffed. Several tools support the pattern.

<!-- Audited 2026-05-20: tool currency confirmed — pytm v1.3.1 (April 2024) active; Threagile v0.9.1 (July 2024) maintained; IriusRisk commercial product active; Microsoft TMT 2016 in long-term maintenance. OWASP Threat Dragon added to the choosing table (see also tools-catalogue.md §2.4). -->
<!-- Audited 2026-09-16: re-verified via GitHub releases API — pytm now v1.4.0 (6 July 2026; see §7.1); Threagile still v0.9.1 (30 July 2024; no release since, cadence stalled); IriusRisk and Threat Dragon active per source-verification.md; Autodesk continuous-threat-modeling repo not archived but last pushed 24 June 2022 — the handbook is stable, not actively maintained. -->


### 7.1 OWASP pytm

Python framework for threat modelling. Architecture defined in Python.

<!-- Audited 2026-05-20: OWASP pytm latest release v1.3.1 (25 April 2024) per github.com/OWASP/pytm, retrieved 2026-05-20. Repository active with 1.1k stars; OpenSSF Best Practices certified. -->
<!-- Audited 2026-09-16: pytm v1.4.0 released 6 July 2026 per github.com/OWASP/pytm/releases/tag/v1.4.0 (retrieved 2026-09-16 via the GitHub releases API). Adds a dedicated LLM element class with nine LLM-specific threat rules and a per-finding likelihood field; Pydantic v2 migration with Python 3.11 minimum; sqlDump()/--sqldump removed in favour of --json; Graphviz output now escapes HTML metacharacters. -->

pytm v1.4.0 (July 2026) adds an `LLM` element class with its own threat rules — use it for the LLM-proxy / RAG components in a model rather than approximating them as `Server`; pair with `llm-and-generative-ai-threats.md` for the threats the rule set does not cover. Note the breaking changes above when upgrading a pipeline pinned to v1.3.x.


```python
from pytm import TM, Actor, Server, Datastore, Dataflow, Boundary

tm = TM("Customer API")
internet = Boundary("Internet")
internal = Boundary("Internal")

customer = Actor("Customer")
customer.inBoundary = internet
api = Server("Customer API")
api.inBoundary = internal
db = Datastore("Customer DB")
db.inBoundary = internal

Dataflow(customer, api, "HTTPS request")
Dataflow(api, db, "SQL query")

tm.process()
```

Outputs: DFD via Graphviz dot; sequence diagrams via PlantUML; threat report in markdown / HTML. Threats are derived from a rules database — each rule has target element types and a condition statement. CI integration: `python tm.py --dfd | dot -Tsvg > dfd.svg` in the pipeline; the DFD is generated on every push.

**Best fit:** small to medium systems where the team is comfortable with code-as-truth.

### 7.2 Threagile

YAML-based threat modelling at `threagile.io`. Stack declared in YAML; tool produces threat list, DFD, risk-tracking spreadsheet. Stronger built-in threat library than pytm; more opinionated.

<!-- Audited 2026-05-20: Threagile latest release v0.9.1 (30 July 2024) per github.com/Threagile/threagile, retrieved 2026-05-20. Repository maintained but release cadence has slowed since 2024. -->

**Best fit:** teams that want declarative configuration rather than code.

### 7.3 IriusRisk

Commercial; web-based modelling with extensive integration to Jira, Azure DevOps, ServiceNow. Strong for organisations standardising threat modelling at scale.

**Best fit:** enterprises wanting a single UI for security architects and developers; willingness to pay for vendor support.

### 7.4 Microsoft Threat Modeling Tool

The Microsoft Threat Modeling Tool 2016 (Windows desktop application). Strength: structured per-element STRIDE; auto-generated threat lists based on element types; CSV export. Weakness: Windows-only; not natively text-based for diff / version-control.

<!-- Audited 2026-05-20: Microsoft Threat Modeling Tool 2016 remains the last major standalone desktop release and is in long-term maintenance. Current Microsoft SDL guidance (microsoft.com/en-us/securityengineering/sdl/practices, retrieved 2026-05-20) names threat modelling as SDL Practice #3 but no longer ships a successor to the 2016 desktop tool. Cross-reference: tools-catalogue.md. -->

**Best fit:** Microsoft-centric teams already using SDL; greenfield modelling sessions where a structured tool is helpful. For OWASP Threat Dragon as a free web-based alternative, see `tools-catalogue.md` §2.4.

### 7.5 Choosing

| Situation | Recommended |
|---|---|
| Small team; engineers want code | pytm |
| Small to medium team; want declarative | Threagile |
| Large org; multi-team consistency | IriusRisk |
| Microsoft-stack team comfortable with SDL | Microsoft TMT 2016 (long-term maintenance — see §7.4) |
| Free, web-based, cross-platform alternative for browser-first squads | OWASP Threat Dragon (see `tools-catalogue.md` §2.4) |
| No tool budget; whiteboard culture | Excalidraw / Miro plus a markdown table; don't force tooling that the team rejects |

The Manifesto warning *"Tools support the practice; they do not define it"* applies. A tool the team will not use produces nothing.

---

## 8. Per-feature TM templates

A short markdown template that lives in the repo and is filled in per feature. The template makes story-level TM lightweight and consistent. Example:

```
# Feature TM — [feature name]

Story: [link to story]
Author: [name]
Date: [date]
Curator review: [reviewer name; status]

## CTM triggers fired
- [ ] Modified sensitive functionality
- [ ] New process / actor
- [ ] Cryptography
- [ ] Third-party component
- [ ] Untrusted input
- [ ] Web / REST
- [ ] Network data transmission
- [ ] Destroys / alters customer data
- [ ] Logging

## DFD delta
[What changes in the DFD. Inline diagram if small; link if large.]

## Threats considered
| ID | Threat | STRIDE | Mitigation |
|---|---|---|---|

## Threats deferred
[Anything entering the deferred-threats register.]

## Bugs filed
[Links to filed bugs.]

## Tests
[Test cases derived from threats.]
```

The template fills in 10-15 minutes for a small feature; longer for a significant one. Lives in the repo at `docs/threat-models/feature-NNN.md` or similar; PRs that match CTM triggers must include or update one.

---

## 9. The security-champion model

A *security champion* (sometimes *security ambassador*, *security guild member*) is a developer on a squad whose responsibility includes being the squad's first point of contact for security work. Distinct from the appsec engineer (who often supports several squads); distinct from the Curator (who specifically maintains the squad's threat model — in many orgs the champion *is* the Curator).

**Responsibilities:**

- Maintain the squad's threat model (the Curator role from §2.2).
- Run the sprint-end TM refresh (§3).
- Triage CTM triggers in PRs.
- Escalate to appsec when the squad is past its expertise.
- Carry security context into the squad's planning, retros, design reviews.

**Pattern that works:**

- One champion per squad of 5-8 engineers.
- 10-20% of their time on security work; the rest on normal squad work.
- Quarterly training / community-of-practice across champions.
- Recognition in promotion criteria.

**Pattern that fails:**

- A volunteer with no time allocation. The work gets squeezed; the role degrades to nominal.
- The most junior person on the squad because nobody else wants it. The role needs technical authority.
- Treating the champion as the squad's *only* security responsibility. The whole squad still owns the squad's security; the champion is the focal point, not the substitute.

`organisational-adoption.md` §4 covers the broader role framing. The continuous-TM extension is where the champion's work concretely happens.

---

## 10. Automation — what to automate, what to keep human

Continuous TM scales only if some of it is automated. The automation menu:

| Layer | Automate | Keep human |
|---|---|---|
| **DFD generation** | DFDs generated from infrastructure-as-code (Terraform / Pulumi → DFD elements via parsing); from service catalogues (Backstage); from network captures | Trust-boundary annotation; intent; review |
| **Threat library** | OWASP API Top 10, OWASP LLM Top 10, OWASP K8s Top 10, MITRE ATT&CK ID lookup, threat-pattern matching against the DFD | Selecting which threats apply; prioritisation; mitigation design |
| **Scanning** | SAST, DAST, IaC scanning, dependency scanning, secrets scanning — all CI-native | Triage of findings; deciding what's a real threat vs noise |
| **Threat-model freshness** | Compare DFD to running system; flag drift (`stale_days` metric in pytm; equivalent in Threagile / IriusRisk) | Decide whether the drift matters |
| **Bug filing** | Templates that pre-fill threat-context fields | Writing the actual threat |
| **CTM trigger detection** | PR templates with checkboxes; CI hooks that flag PRs touching sensitive paths | The actual threat-model session |
| **ADR coverage** | Lint to ensure ADRs exist for changes flagged as architectural | Writing the ADR; the security trade-offs |
| **Reporting / metrics** | Dashboards showing TM coverage, bug close rates, deferred-threats register status | Interpretation; deciding what to do about the numbers |

The principle: **automate the bookkeeping; keep the judgement human.** Trust-boundary annotation, threat selection, prioritisation, mitigation design — these need the human. Generating a DFD from Terraform, detecting that a PR touches a sensitive code path, scanning for known CVEs — automate, free up human time for the judgement work.

LLM-assisted threat drafting sits between the two columns: an LLM can draft candidate threats for a PR diff or a DFD delta at the *CTM trigger detection* layer, but the candidate list is reviewed by the Curator or champion before anything is filed — never merged unread. Patterns, tooling, and the rubber-stamp failure mode are in `ai-assisted-threat-modelling.md` §§6.2, 7. <!-- Audited 2026-09-16: one-paragraph pointer added to the ai-assisted-threat-modelling.md extension (authored 2026-05-26), which covers PR-level LLM-assisted TM in depth. -->

The Manifesto pattern *"Useful Toolkit — Support your approach with tools that allow you to increase your productivity, enhance your workflows, enable repeatability and provide measurability"* applies. Automation that increases productivity and measurability is the goal; automation that replaces judgement is the failure mode.

---

## 11. Cross-references

- For the 60-minute / 4-hour / 1-day MVTM patterns the continuous cadence draws on, see `time-pressured-threat-modelling.md`.
- For multi-squad coordination at scale, see `multi-squad-coordination.md`.
- For the kickoff toolkit (what the continuous TM cadence starts from), see `kickoff-and-first-week-deliverables.md`.
- For PM / squad-lead negotiation in continuous mode, see `security-risk-negotiation.md`.
- For the Threat Modeling Manifesto, OWASP SAMM and BSIMM (the maturity context for continuous TM), see `threat-modelling-manifesto-and-maturity.md`.
- For the foundational *when to threat model* (Shostack §1), see `processing-and-validation.md` §1.
- For STRIDE applied per story, see `stride.md`.
- For domain-specific lenses (API, cloud-native, AI, CI/CD) applied at re-modelling triggers, see the relevant overview file.
- For the bug-tracker boundary-object pattern, see `architecting-for-success.md` §7 and `tools-catalogue.md`.
- For the *Filed bugs, not reports* heuristic that the continuous-TM bugs adhere to, see `processing-and-validation.md` and `experimental-approaches.md` §6.1.
- For organisational adoption (assumed in place by the time you're running continuous TM), see `organisational-adoption.md`.
- For the *four questions* baseline that every TM session anchors in, see `SKILL.md`.
- For AI-assisted TM in the continuous cadence (PR-level LLM drafting, evaluation of LLM output, the tools), see `ai-assisted-threat-modelling.md` §§6-8.
