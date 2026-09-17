# Methodology landscape — when STRIDE is not the right choice

> Sources: UcedaVelez & Morana, *Risk Centric Threat Modeling* (Wiley, 2015); Mead, Shull, Vemuru, Villadsen, *A Hybrid Threat Modeling Method* (CMU/SEI-2018-TN-002, March 2018; `sei.cmu.edu/library/a-hybrid-threat-modeling-method/`); octotrike.org and `github.com/octotrike/trike` (retrieved 2026-05-25; repository re-checked 2026-09-16); ThreatModeler's published VAST description; FAIR Institute publications on FAIR and FAIR-CAM (`fairinstitute.org/fair-controls-analytics-model`); SEI blog *Threat Modeling: 12 Available Methods*.

<!-- Audited 2026-05-25: new reference file added per GitHub feature request #2. Closes the methodology-landscape gap identified in the 12-year-post-Shostack assessment. All canonical sources retrieved 2026-05-25. -->
<!-- Audited 2026-09-16: first full audit. Citations re-verified: SEI TN-002 page now lives at sei.cmu.edu/library/a-hybrid-threat-modeling-method/ (insights.sei.cmu.edu 301-redirects); FAIR-CAM canonical page is fairinstitute.org/fair-controls-analytics-model; github.com/octotrike/trike last commit November 2019 (not archived) — Trike status wording tightened in §3. octotrike.org returned HTTP 403 to non-browser clients on 2026-09-16 and could not be re-verified. No methodology content changed. -->

This skill's default is STRIDE because the Shostack 2014 evidence base supports it, the cognitive overhead is the lowest of the documented methodologies, and the technique generalises across system types. **The default has limits.** This file characterises five alternatives that have matured since 2014, says when each is the right choice, and is explicit about evidence base and known limitations.

**Hard rule preserved.** SKILL.md *"What you must never do"* still applies: never recommend asset-centric or attacker-centric modelling as the *starting point* for a team new to threat modelling. The alternatives below are for specific engagements, not as competitors for the default slot. Where an alternative is asset-centric (Trike) or business-impact-centric (PASTA), it is recommended only for the engagement profile where that orientation is the right one.

## Table of contents

1. PASTA — Process for Attack Simulation and Threat Analysis
2. hTMM — Hybrid Threat Modeling Method
3. Trike — actor-asset-action methodology
4. VAST — Visual, Agile, and Simple Threat modelling
5. Quantitative variants — QTMM and FAIR-CAM
6. Decision matrix — engagement characteristics to recommended methodology

---

## 1. PASTA — Process for Attack Simulation and Threat Analysis

**Source:** Tony UcedaVelez and Marco M. Morana, *Risk Centric Threat Modeling: Process for Attack Simulation and Threat Analysis* (Wiley, 2015; ISBN 978-0-470-50096-5). Method originally presented at OWASP AppSec EU 2012.

PASTA is a **risk-centric**, business-aligned, seven-stage methodology. Each stage feeds the next; the final-stage risk and impact analysis is traceable back through attack modelling, threat analysis, and the business objectives stated at the start.

### The seven stages verbatim

1. **Define the Objectives** — business objectives, security and compliance requirements, business-impact analysis. The artefact is a documented set of business objectives the model must defend.
2. **Define the Technical Scope** — boundaries, third-party software, infrastructure scope. Inventories what is in the model.
3. **Application Decomposition** — DFDs, trust boundaries, actors, use cases. Equivalent to the *what are we working on?* step of the four questions.
4. **Threat Analysis** — threat intelligence, attack scenario probability, internal versus external threat agents. Threats are sourced from threat intel feeds, not enumerated from a fixed list.
5. **Vulnerability and Weaknesses Analysis** — map identified weaknesses (existing CVEs, design weaknesses, etc.) to threats.
6. **Attack Modelling** — attack trees and attack-pattern analysis tying vulnerabilities to threats; simulate attack paths.
7. **Risk and Impact Analysis** — qualitative and quantitative risk computation; treatment recommendations. Closes the loop to Stage 1's business objectives.

<!-- Audited 2026-05-25: PASTA seven stages verbatim per UcedaVelez & Morana 2015 (Wiley) and iriusrisk.com/resources-blog/pasta-threat-modeling-methodologies, retrieved 2026-05-25. -->

### Choose PASTA when

- The engagement is in **regulated financial services or insurance** and the threat model must feed a quantified business-impact analysis the board or APRA expects to see. PASTA's Stage 1 makes the business-objective frame explicit; STRIDE leaves this implicit.
- The organisation already runs a quantitative-risk programme (FAIR, or equivalent) and needs the threat model to *produce* inputs for that programme rather than sit alongside it.
- The audit trail required is risk-centric — "we considered these threats, derived these risks, recommended these treatments, and traced everything back to the stated business objectives".
- The team has dedicated threat-modelling capacity. PASTA is heavier than STRIDE by several multiples — count on weeks-to-months of analyst effort, not hours.

### Do not choose PASTA when

- Sprint-pace delivery (PASTA is not compatible — `time-pressured-threat-modelling.md` describes the alternatives).
- The team is new to threat modelling (start with STRIDE plus EoP).
- The threat-finding effort needs to fit inside a four-hour workshop. PASTA's threat-intelligence stage alone exceeds that.

### Cross-references

For Australian-operating teams in APRA-regulated entities, PASTA's risk-centric output aligns with the CPS 234 (information security) and CPS 230 (operational risk) frames in `financial-services-regulatory-frame.md`. PASTA's Stage 4 threat-intelligence orientation pairs naturally with the modern adversary catalogues in `attackers-and-assets.md` §10.5 (Mandiant UNC, Microsoft Storm-/Sea-, MITRE ATT&CK Groups, CrowdStrike adversary naming).

---

## 2. hTMM — Hybrid Threat Modeling Method

**Source:** Nancy R. Mead, Forrest Shull, Krishnamurthy Vemuru, Ole Villadsen, *A Hybrid Threat Modeling Method* (CMU/SEI-2018-TN-002, Software Engineering Institute, Carnegie Mellon University, 27 March 2018). Available at `sei.cmu.edu/library/a-hybrid-threat-modeling-method/` (the former `insights.sei.cmu.edu` path redirects there).

hTMM is a documented synthesis pattern from the SEI rather than a standalone methodology. It composes three existing techniques into a single five-step process. The targeted characteristics were *no false positives, no overlooked threats, consistency across analysts, and cost effectiveness* — characteristics no single methodology had met.

### Components combined

- **Security Cards** (University of Washington) — a card-deck-driven creative brainstorming approach that emphasises generative thinking over checklists.
- **STRIDE** — the standard threat-finding lens for per-element / per-interaction analysis (see `stride.md`).
- **Persona non Grata (PnG)** — archetypal users who behave in unwanted or malicious ways; an attacker-persona pattern.

### The five steps verbatim

1. Identify the system you will be threat modelling.
2. Apply Security Cards according to developers' suggestions.
3. Prune PnGs that are unlikely or for which no realistic attack vectors could be identified.
4. Summarise results from the above steps, utilising tool support.
5. Continue with a formal risk assessment method.

<!-- Audited 2026-05-25: hTMM five steps and three combined components per CMU/SEI-2018-TN-002 (Mead et al. 2018), retrieved 2026-05-25 from insights.sei.cmu.edu/library/a-hybrid-threat-modeling-method/. -->

### Choose hTMM when

- The team has the SEI evidence base in its toolbox already (federal contractor, FFRDC, university), and the formal SEI technical-note citation has organisational value.
- A specific engagement needs both the generative breadth of Security Cards *and* the structural rigour of STRIDE *and* an attacker-persona lens — hTMM is the documented way to combine all three.

### Do not choose hTMM when

- This is the team's first threat-modelling engagement (composing three techniques in parallel is heavier than picking one).
- The engagement does not need a peer-reviewed synthesis source. Plain STRIDE plus EoP achieves most of what hTMM does, with less ceremony.

**Honest assessment.** hTMM is documented and credentialled, but rarely cited in industry practice. Treat it as *a worked synthesis pattern*, not *a methodology in widespread use*. Where the SEI evidence base matters (federal-sector engagements; academic settings), it is the right reach.

---

## 3. Trike — actor-asset-action methodology

**Source:** `octotrike.org` (project began 2006); `github.com/octotrike/trike` (Trike v2 in Smalltalk; the repository is not archived but its last commit is November 2019 and the README describes it as "extremely pre-alpha code" for research use only — re-checked 2026-09-16); *Trike v1 Methodology Document (Draft)*, octotrike.org/papers.

Trike is **risk-management-centric** and *asset-centric*: the methodology builds requirement models from actor-asset-action matrices and derives security objectives from the matrix cells. From the resulting requirements model it builds DFDs and identifies threats — classified by Trike as either *elevations of privilege* or *denials of service*. Each asset's residual risk must be acceptable to all stakeholders.

### Core methodology elements

- **Actor-asset-action matrix** — each cell holds the rule for whether the actor may take the action on the asset (always allowed, never allowed, allowed under specific conditions).
- **Requirements model** — derived from the matrix; states security objectives.
- **Implementation model** — DFDs and supporting structures.
- **Threat model** — threats elicited against the implementation; Trike categorises threats as elevation of privilege or denial of service.
- **Risk model** — residual risk per asset; stakeholders must accept the residual.

### Choose Trike when

- The engagement is fundamentally an **access-control / authorisation audit** dressed up as a threat-modelling exercise — the actor-asset-action matrix *is* the deliverable, and the threat enumeration is a check on completeness of the matrix rules. (See also the BOLA / BFLA dominance pattern in `api-security-overview.md` §2 — Trike's matrix structure is the natural model for that problem class.)
- The system is asset-rich and actor-bounded (an enterprise application with a fixed catalogue of users / roles and a fixed catalogue of business objects) where the per-asset risk acceptance trail is the regulatory artefact.

### Do not choose Trike when

- The system is data-flow-rich rather than asset-rich (microservices, event-driven, ML pipelines, cloud-native). STRIDE on a DFD handles those better.
- Tool support is required at sprint pace. Trike v1's spreadsheet implementation is unmaintained; Trike v2 is pre-alpha, with no repository activity since November 2019, and is not production-ready as of 2026.

**Methodology versus tool.** The Trike *tool* — both the original Smalltalk version and the spreadsheet — is essentially abandoned for production use. The *methodology* is worth knowing about even if the tool is not; the actor-asset-action matrix idea has been re-implemented many times in commercial tools without crediting Trike. See `tools-catalogue.md` §2.1 for the tool status.

---

## 4. VAST — Visual, Agile, and Simple Threat modelling

**Source:** ThreatModeler (commercial vendor). VAST is the methodological label attached to the ThreatModeler platform; there is no independent peer-reviewed canonical paper comparable to Shostack 2014, UcedaVelez & Morana 2015, or the SEI hTMM technical note.

VAST's distinguishing claims:

- **Process Flow Diagrams (PFDs) instead of DFDs** — process-oriented rather than data-oriented; intended to give an attacker-view of paths through the system.
- **Two parallel model types** — *application* threat models (development team facing) and *operational* threat models (infrastructure team facing).
- **Scale and automation** — the methodology is positioned as the only one that scales across an enterprise via tooling.

### Honest assessment

VAST is a marketing label rather than a peer-reviewed methodology. The PFD-versus-DFD claim is *a* choice, not *the* superior choice — DFDs remain the canonical notation in Shostack 2014 and across the bulk of the academic literature. The scalability claim is essentially a claim about the ThreatModeler tool, not about a methodology.

### Choose VAST when

- The organisation has already standardised on ThreatModeler as its threat-modelling platform. Use VAST because the platform requires it, not as a methodological preference.

### Do not choose VAST when

- An independent peer-reviewed methodological evidence base is required (regulated engagements; academic settings; audit defence).
- The team is methodology-shopping and considering VAST on its own merits. STRIDE, PASTA, or hTMM are stronger choices on the same axes.

**Cross-reference.** For the ThreatModeler tool itself (not the methodology), see `tools-catalogue.md`. For PFD-style continuous-TM patterns that *do not* require VAST or ThreatModeler, see `continuous-threat-modelling.md`.

---

## 5. Quantitative variants — QTMM and FAIR-CAM

### 5.1 QTMM — Quantitative Threat Modeling Method

QTMM combines **STRIDE + attack trees + CVSS**:

1. Build component attack trees for each of STRIDE's six categories. The trees show dependencies among attack categories and low-level component attributes.
2. Apply CVSS scoring to components of each tree.
3. Compute aggregate severity from the CVSS-scored components.

**When to choose:** QTMM works for systems with **specific, well-understood interdependencies between components** — typically cyber-physical systems (industrial control, embedded fleets) where CVSS scoring of components is well-supported and the per-component dependency map is tractable.

**Limitations:**
- Attack trees are time-expensive to build (see `attack-trees.md` for methodology depth).
- CVSS scores do not account for the business environment or compensating controls — the resulting numbers are *technical severity*, not *business risk*. Couple with FAIR (or FAIR-CAM) where business risk is the deliverable.
- The quantitative output is only as good as the CVSS inputs; for novel or design-stage components there are no CVSS scores yet.

### 5.2 FAIR-CAM — FAIR Controls Analytics Model

**Source:** Jack Jones, FAIR Institute, 2021 (introduced at FAIRCON21, October 2021). Companion to original FAIR (the loss-event-frequency × probable-loss-magnitude model — see `risk-and-tradeoffs.md` §4.3 FAIR).

FAIR-CAM is a **"controls physiology"** model that takes FAIR's risk-analysis frame and adds a controls-effectiveness layer. Controls are categorised into three types:

- **Loss Event Controls** — directly affect loss-event frequency or magnitude.
- **Variance Controls** — affect the consistency / variance of the loss event chain.
- **Decision Support Controls** — affect the quality of the decisions that determine which controls are deployed.

The model maps interdependencies between controls and enables root-cause analysis of control failures within the loss-event chain.

**When to choose:** FAIR-CAM augments threat modelling rather than replacing it. Use FAIR-CAM when the threat model needs to feed a quantified controls-effectiveness analysis — typically *after* a STRIDE or PASTA threat model has identified threats and proposed controls, FAIR-CAM scores the proposed controls' effectiveness.

**Cross-reference.** For the original FAIR model (the upstream of FAIR-CAM), see `risk-and-tradeoffs.md` §4.3. FAIR-CAM is not currently the canonical Australian APRA-regulated approach — APRA CPS 230 and CPS 234 require risk-acceptance documentation but do not mandate FAIR — see `financial-services-regulatory-frame.md`.

---

## 6. Decision matrix — engagement characteristics to recommended methodology

| Engagement characteristic | Recommended | Why |
|---|---|---|
| First threat-modelling engagement for the team | **STRIDE** + `eop-card-deck.md` | Lowest cognitive overhead; widely documented; introduces the four-question structure |
| Sprint-pace delivery; 60-minute to one-day window | **STRIDE** at sprint pace per `time-pressured-threat-modelling.md` | PASTA and hTMM are not compatible with sprint pace |
| Privacy-central engagement (PII, GDPR, AU APP) | **LINDDUN GO / PRO** per `privacy-techniques.md` §6 | Privacy-specific; LINDDUN GO is sprint-compatible |
| AU-regulated financial services; risk-centric audit trail required | **PASTA** | Risk-centric output aligns with APRA CPS 234 / CPS 230 |
| Existing quantitative-risk programme (FAIR); threat model feeds risk programme | **PASTA** (model) + **FAIR** / **FAIR-CAM** (quantification) | PASTA's Stage 7 produces FAIR-compatible inputs |
| Federal / SEI-credentialled engagement; documented synthesis required | **hTMM** | Peer-reviewed SEI technical note as the citation |
| Asset-rich / actor-bounded enterprise application; access-control audit | **Trike methodology** (matrix construction; not the tool) | Actor-asset-action matrix is the natural deliverable |
| Cyber-physical / industrial control / embedded fleet; CVSS-rich inventory | **STRIDE** + **QTMM** | STRIDE for elicitation; QTMM for per-component quantification |
| Continuous TM at organisation scale; tool-driven; already standardised on ThreatModeler | **VAST** (because the platform requires it) | Methodological merit is secondary; tool standardisation is the driver |
| AI / ML system | **STRIDE on the pipeline** per `ai-ml-overview.md` and downstream files | The AI extension files supersede generic methodologies here |
| Cloud-native / Kubernetes / CI/CD | **STRIDE** with the cloud-native and CI/CD extensions | The extensions encode the trust-boundary patterns these methodologies don't |
| Comparing methodologies for organisational adoption | Read this file end-to-end | Then pick by engagement profile, not by methodology preference |

## What you must always do

- **Default to STRIDE** for new threat-modelling teams. The methodologies above are *situational*, not *competitive*.
- **Cite the canonical source** (UcedaVelez & Morana 2015; CMU/SEI-2018-TN-002; octotrike.org; the FAIR Institute) when recommending a non-STRIDE methodology — the evidence base matters, especially in regulated engagements.
- **Be honest about evidence base.** VAST has no peer-reviewed canonical paper; hTMM is documented but rarely cited; Trike's tool is unmaintained. State these facts when recommending.
- **Match methodology to engagement, not engagement to methodology.** Methodology shopping is an anti-pattern.

## What you must never do

- **Never recommend asset-centric or attacker-centric modelling as the *starting point*** for a team new to threat modelling. SKILL.md *"What you must never do"* still applies. Trike and PASTA appear above for specific engagement profiles, not as competitors to STRIDE for the default slot.
- **Never present VAST as methodologically equivalent to STRIDE / PASTA / LINDDUN.** It is a vendor label; characterise it as such.

## Cross-references

- For the STRIDE default, see `stride.md` and `eop-card-deck.md`.
- For LINDDUN (the privacy-side methodology, treated alongside STRIDE rather than as an alternative), see `privacy-techniques.md` §6.
- For the maturity context — where each methodology fits in the OWASP SAMM v2 / BSIMM AM / Microsoft SDL maps — see `threat-modelling-manifesto-and-maturity.md`.
- For the FAIR upstream of FAIR-CAM, see `risk-and-tradeoffs.md` §4.3.
- For attack trees (the structural building block of QTMM), see `attack-trees.md`.
- For modern adversary catalogues (the threat-intelligence source PASTA Stage 4 consumes), see `attackers-and-assets.md` §10.5.
- For the AU-regulated financial-services frame that PASTA naturally serves, see `financial-services-regulatory-frame.md`.
- For the Trike *tool* status (as distinct from the methodology), see `tools-catalogue.md` §2.1.
