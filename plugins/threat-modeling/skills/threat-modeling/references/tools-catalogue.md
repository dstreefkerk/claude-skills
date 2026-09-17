# Threat Modelling Tools

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 11 ("Threat Modeling Tools").

Tools help create better models, create them more fluidly, remember to engage in steps, assist performance, produce more legible documents, check for completeness, and produce actionable output. Tools also act as constraints — they can cramp your style, leave you stymied by fields you don't know how to fill out, or impose trade-offs.

The catalogue below is the snapshot Shostack provides. **Tooling has moved since 2014** — particularly Microsoft's SDL TM Tool which has been superseded and re-superseded; commercial market entrants and exits are constant. Treat the entries here as illustrating *categories*, with current vendor names verified via search when adopting.

## Table of contents

1. Generally useful tools — whiteboards, office suites, bug-tracking
2. Open-source tools — TRIKE, SeaMonster, Elevation of Privilege, OWASP Threat Dragon, pytm, Threagile
3. Commercial tools — ThreatModeler, Corporate Threat Modeller, SecurITree, Little-JIL, Microsoft SDL TM Tool, IriusRisk
4. Tools that don't exist yet — automated model creation, automated threat identification
5. AI-assisted threat-modelling tools — StrideGPT, AWS Threat Composer, Microsoft Security Copilot, IriusRisk AI

---

## 1. Generally useful tools

### 1.1 Whiteboards

> *"I can hardly imagine threat modeling without a whiteboard."* — Shostack.

No technology has the immediacy, flexibility, and group-visibility of a whiteboard while iteratively drawing system architecture. Whiteboards have the advantage of **transience** — drawing on paper isn't the same. On a whiteboard, no one tries to correct details like a line not being connected properly, so discussion focuses on how the system actually works.

For distributed teams: a webcam on a whiteboard, or virtual-whiteboarding tools.

### 1.2 Office suites

Microsoft Office contains very useful tools for threat modelling:

- **Word** — recording threats free-form.
- **Excel** — issue tracking and status.
- **Visio** — turning whiteboards into more precise documents.

(Other suites work too — LibreOffice, Google Workspace, etc.) Important capabilities to look for:

- Document tool: embedded images.
- Drawing tool: **vector** drawing with symbols you can move as symbols; automatic connector management.

### 1.3 Bug-tracking systems

**Whatever bug-tracking system you use should also be used to track threats.** This is the most important tooling decision — bugs are the boundary object between threat modelling and the rest of engineering (see `architecting-for-success.md` §7).

A good threat-derived bug can take many forms — there's no universally right way. The title might express:

- **The threat itself.** *"The front end is vulnerable to spoofing because we use reusable passwords."*
- **The mitigation.** *"The front end needs to run only over SSH."* Include the threat in the bug text.
- **The need to test a mitigation.** When someone says *"Oh, the front end isn't vulnerable to that"*, rather than absorbing meeting time, file a bug: *"Test front end vulnerability to threat"* and ensure good tests exist.
- **The need to validate an assumption.** *"Security depends on the assumption that no one would ever find the key in the fake rock that looks exactly like the rocks at our last house."*
- **Other tracking items.** Don't force everything to fit the form. If it's worth tracking, file a bug.

Useful bug fields for threat-derived bugs:
- Whether the bug is a security bug.
- Whether it's "stop ship".
- How the bug was found (threat modelling, fuzzing, code review, customer report, etc.).
- Risk-management approach: avoid / address / accept / transfer.

Questions a good field set lets you answer:
- Do we have any open security bugs?
- Do we have any open threat-modelling bugs?
- Do we have any high-severity threat-modelling bugs left to fix?
- How much risk are we transferring to end users via the security operations guide or warning dialogs?
- Which department head has signed off on the largest business risk? Which has signed off on the most risks?

---

## 2. Open-source tools

### 2.1 TRIKE

**Methodology vs tool — read this distinction first.** Trike is both a methodology and (separately) a series of tool implementations. The *methodology* — actor-asset-action matrix construction, asset-centric risk acceptance — is documented and worth knowing about; see `methodology-comparison.md` §3 for the methodology proper, when to choose it, and the engagement profiles it suits. The *tool implementations* described below have been essentially abandoned for production use. <!-- Audited 2026-05-25: Trike methodology vs tool distinction added per GitHub feature request #2. -->

**Tool status (2026):** the original Smalltalk desktop tool is no longer maintained. The spreadsheet implementation (current "OctoTrike") works best in Excel 2011 for Mac (Trike, 2013) and has not seen substantive updates. A *Trike v2* Smalltalk reimplementation is in development at `github.com/octotrike/trike` (retrieved 2026-05-25) but is not production-ready. Treat the spreadsheet as historical reference.

The spreadsheet does not fit cleanly into the four-stage framework. 19 pages grouped as: one overview; seven main threat pages (actors, data model, intended actions, connections, protocols, threats, security objectives); four record-keeping pages (use case index, use case details, document index, development team); seven reference sheets (actor types, data types, action, network layers, meaningful threats, intended response, guide words). The help spreadsheet is a reference, not an introduction.

### 2.2 SeaMonster

Eclipse-based attack-tree and misuse-case tool from students at the Norwegian University of Science and Technology. Appears abandoned since 2010 (SeaMonster, 2013). Code still available. <!-- Audited 2026-05-20: still abandoned; no updates since 2010. Listed for historical completeness only. -->

### 2.3 Elevation of Privilege (the game)

Designed to be the easy way to get started threat modelling. 74 physical playing cards in six suits named for STRIDE threats. Most suits cards 2 through Ace; two suits have fewer cards to avoid redundancy.

Game flow:
1. Diagram of a system being modelled created in advance.
2. Participants come together; organiser explains rules ("put your skepticism on hold").
3. Deck dealt; play proceeds in hands. First card played is always **3 of Tampering**.
4. Each hand starts with a player choosing a suit; players play in that suit if they can.
5. Player connects the card's threat to the diagram. If the threat is a "buggable threat", they get a point.
6. Highest card wins the hand (highest in lead suit, or any EoP card trumps).
7. Game ends when time elapses or all cards are played.
8. Winner: most points.

A **buggable threat** is one the team will file a bug for. Some teams ask *"would we add that to the backlog?"* instead. You want an understandable, shared bar.

Games are less threatening than "serious" work, provide structure and hints to beginners, and help players find a flow state (see `architecting-for-success.md` §1).

Files: Microsoft Public Licence + Creative Commons BY-3.0 — you can take, modify, make derivative works, and sell them. Includes a paper deck plus PDF. See `eop-card-deck.md` for the full per-card reference.

### 2.4 OWASP Threat Dragon

<!-- Audited 2026-05-20: added per topic-additions.md / audit-checklist.md tooling section. Threat Dragon is the current OWASP open-source threat modelling tool, actively maintained at github.com/OWASP/threat-dragon, retrieved 2026-05-20. -->

Web-based and desktop threat-modelling tool from OWASP. Free and open-source (Apache 2.0). Supports STRIDE, LINDDUN, CIA, PLOT4ai, and DIE rule sets. DFD editor with element-typed threat suggestions. Bug-tracker integration via export to JSON/CSV. Modern equivalent to the parts of Microsoft's SDL TM Tool that work in a browser-first workflow.

Strengths: vendor-neutral, browser-based, no Windows requirement, active maintenance. Limitations: heuristics simpler than Microsoft's tool; no built-in attack library beyond the threat rule set.

### 2.5 pytm

A Python framework for threat modelling **as code** — express the system model in Python; the framework generates a DFD plus a list of generated threats per element. Useful when you want the threat model to live in source control alongside the code, regenerated on every change. Treats the diagram as a build artefact rather than a hand-drawn document. See `continuous-threat-modelling.md` (sprint-pace extension) for how this fits the *threat-model-as-code* approach.

### 2.6 Threagile

Open-source threat-modelling tool that reads a YAML model and produces threat lists, attack graphs, data-flow diagrams, and risk-tracking artefacts. Like pytm, it's oriented toward continuous threat modelling and source-controlled model files. Includes a built-in library of generic technical threats keyed to component types.

---

## 3. Commercial tools

(Caveat emptor — products evolve and disappear. The descriptions below are Shostack's snapshot.)

### 3.1 ThreatModeler (MyAppSecurity)

Defence-oriented tool based on data elements, roles, and components. Uses attack libraries including MITRE CAPEC (see `attack-libraries.md`), the WASC threat classification, and others. Generates attack trees with the component as the root, requirements-that-can-be-violated as the first level of sub-node, and threats and attacks at the next layers. Intended for architects, developers, security professionals, QA, and senior executives. Requires Windows.

### 3.2 Corporate Threat Modeller (SensePost)

Designed for **consultants** specifically — one of the more interesting tools because of the explicit target user (not "everyone"). Built after analysis of strengths and weaknesses of threat trees, OCTAVE (US-CERT business threat-modelling system), Microsoft's SDL TM Tool v3, and Microsoft's *IT Infrastructure Threat Modeling Guide* (which uses STRIDE-per-Element on IT infrastructure). Approach: architectural overview, then a somewhat complex risk equation. Free download.

### 3.3 SecurITree (Amenaza Technologies)

Threat-risk software launched in 2007 with positive reviews. Constructs, manages, and interprets threat trees. Behavioural / capability indicators per node: cost to execute, noticeability, technical ability. Impact / attacker-benefit indicators: attacker gain, victim loss. Stored notes per node or sub-tree. Filtering by attacker ability. Comes with a library of threat trees. Includes screencast training. Runs on Windows, Mac, Linux.

### 3.4 Little-JIL

For threat trees at research institutions. *"A graphical language for defining processes that coordinate the activities of autonomous agents and their use of resources during the performance of a task."* Used for creating an elections process model and a set of fault trees for it (Simidchieva, 2010). Full fault trees available as a graphML model. Software freely usable at research institutions.

### 3.5 Microsoft's SDL Threat Modeling Tool

At least four Microsoft families: the EoP card game (covered above), the SDL Threat Modeling Tool v3, the Threat Analysis and Modeling Tool, and the Threat Modeling Tool v1/v2. SDL TM Tool v3 was the first designed around the four-stage framework. Four main screens: Draw Diagrams, Analyze Model, Describe Environment, Generate Reports. Free download.

#### Draw Diagrams screen

Includes:
- Diagrams control for sub-diagrams.
- Visio shapes as diagram elements.
- A *default* diagram (because human-factor testing showed less-experienced threat modellers were stymied by a blank screen — modifying an existing diagram is easier than creating one).
- Numbered Screens control.
- Diagram validation (feedback / heuristics).
- An on-screen help pane (because engineers tend to ignore help menus, basic help is on the screen).

#### Analyze Model screen

Automatically filled with threats per STRIDE-per-Element. Two panes:
- Left: list of diagram elements and threats, as a tree with one level of branches.
- Right: element name, description, STRIDE-per-Element reminder, *"some questions to ask about this threat type"* (specific to element category — process, data store, data flow, external entity), and a *"Certify that there are no threats of this type"* link (word *"certify"* chosen to convey gravity).

Each threat instance has an Impact box, a Solution box, a Finished checkbox, a File Bug command link, and a completion bar that fills out in four segments (Impact text, Solution text, Finished check, bug filed).

#### Bug filing

Intentionally abstracted into an **API**. Ships with sample code to connect to a variety of bug-tracking systems. Released under the Microsoft Public License (OSI-approved) because *"bugs are a critical part of ensuring that the threat model leads to something actionable"*.

#### Caveats Shostack notes

The diagram validation system is heuristic-only — when diagrams don't conform, the term *"validation"* causes consternation. For example, one heuristic shows where all data comes from; addressing it requires adding three extra elements (installer external entity, data flow, trust boundary) — roughly 10 steps that aren't obvious. Diagram feedback that includes advice on how to address each finding would be a good future enhancement. Boxed trust boundaries would also be an improvement.

(*Note: the SDL TM Tool has been superseded several times. The standalone Microsoft Threat Modeling Tool 2016 was the last major desktop release of the original line; Microsoft's current threat-modelling guidance lives in the Security Development Lifecycle documentation on Microsoft Learn. As of audit, the standalone TM Tool is in long-term maintenance with no active development. For modern Microsoft-aligned threat modelling, treat OWASP Threat Dragon §2.4 or pytm §2.5 as practical successors and supplement with the SDL guidance.*) <!-- Audited 2026-05-20: the standalone Microsoft Threat Modeling Tool 2016 is in long-term maintenance only; Microsoft has not shipped a major successor as a standalone download. Threat Dragon and pytm fill the open-source gap. -->

### 3.6 IriusRisk

<!-- Audited 2026-05-20: added per audit-checklist.md tooling section. IriusRisk is the largest current commercial threat-modelling platform as of retrieval. -->

Commercial threat-modelling platform with a visual modelling environment, an extensible threat library (mapped to MITRE ATT&CK, MITRE CAPEC, OWASP Top 10), integrations with JIRA / Azure DevOps / GitHub Issues, and policy-driven risk scoring. Designed for enterprise rollout where threat models need to be governed, versioned, and reported. Has a free Community Edition with restricted threat-library access.

Strengths: enterprise integrations; broad threat library; consultancy support. Limitations: vendor lock-in; not suited to teams that prefer model-as-code; pricing oriented toward larger organisations.

---

## 4. Tools that don't exist yet

Two categories of frequently requested features:

### 4.1 Automated model creation

Tools that extract a DFD (or other architectural diagram) from existing source code. Attractive; might be feasible for strongly typed languages. Marwan Abi-Antoun has done some work for Java (Abi-Antoun, 2009) — but tested on a 3,000-line system. **The risk:** if this technology is developed, teams will be tempted to defer threat modelling until *after* code is written, which limits options for addressing issues. See `processing-and-validation.md` and `organisational-adoption.md` for why early threat modelling matters.

### 4.2 Automated threat identification

Tools that take a diagram and produce threat lists. Guifré Ruiz and colleagues created a first version (Ruiz, 2012). **The risk:** automated tools focus only on known threats from an attack library; they cannot (currently) analogise from closely related threats the way an experienced person can. As such tools develop, consider the balance between human and automated analysis — new software functionality and combinations expose new threats, and a tool that finds threats against code not yet written, as comprehensively as an expert threat modeller, is hard to imagine.

---

## How to choose tools

Start simple:

1. **Whiteboard + camera** for the diagrams.
2. **Existing bug tracker** for the bugs.
3. **Word and Excel** (or equivalents) for documentation and assumption tables.
4. **The EoP card game** (free) for one or two sessions to build team familiarity.
5. **Office's diagramming tool** (Visio, Lucidchart, draw.io, etc.) for the persistent DFD.

Only adopt more specialised tooling when (a) you can articulate what's missing from the above, and (b) you've identified a specific tool that addresses it. **Tools have failure modes** — TRIKE's spreadsheet of 19 pages, the dead-since-2010 SeaMonster — that can sink your adoption.

For new tools at any point: trial it, measure (see `experimental-approaches.md` §7), keep what works.

---

## 5. AI-assisted threat-modelling tools <!-- Audited 2026-09-16: renumbered from duplicate §4 to §5 and added to the table of contents; content unchanged. -->

A newer class of tools uses LLMs to generate threat-model artefacts from architecture descriptions, DFDs or code. These have matured since 2023; **treat them as elicitation assistants, not as the deliverable**. Apply the four questions to the LLM output before accepting it. <!-- Audited 2026-05-26: AI-assisted TM tools section added per GitHub feature request #6. Tool currency anchored to retrieval date; re-verify at next audit. -->

For the discipline of using these tools well — when they help, when they do not, the meta-risk of using LLMs to threat-model LLM-integrated systems, evaluation patterns — see `ai-assisted-threat-modelling.md`.

### 4.1 Open-source / community

- **StrideGPT** (`github.com/mrwadams/stride-gpt`, Matthew Adams). LLM-driven STRIDE-elicitation assistant. Multi-provider including local hosting via Ollama and LM Studio. OWASP ASI01–ASI10 and LLM01–LLM10 categories integrated. Representative of the LLM-as-STRIDE-elicitor class.
- **AWS Threat Composer** (`github.com/awslabs/threat-composer`, AWS Labs, Apache-2.0). Notably the *core* is not generative AI — it provides a prescriptive threat-statement grammar (threat source → prerequisites → action → asset → impact) and an insights dashboard. AI-assisted CLI + MCP server added in newer versions to seed starter models from source code. Defensible position: AI for starter content, human-authored structured statements as the deliverable.

### 4.2 Commercial

- **Microsoft Security Copilot** (`learn.microsoft.com/en-us/copilot/security/`). Commercial assistant; TM-relevant skills evolve quickly. Useful where the organisation has already standardised on the Microsoft security stack.
- **IriusRisk AI features** (`iriusrisk.com`). The threat-pattern catalogue is the platform's traditional strength; recent AI features add architecture-description-to-DFD seeding and threat-list generation. Already covered as a commercial TM platform in §3 above and in `continuous-threat-modelling.md` §7.3.

### 4.3 Custom in-house LLM-assisted workflows

The common pattern. Feed architecture description, DFD, or design doc to an LLM with a deliberate system prompt; receive a candidate threat list. Apply the discipline of `ai-assisted-threat-modelling.md` §§3-7 regardless of platform.

---

## Cross-references

- For the EoP card game per-card detail, see `eop-card-deck.md`.
- For the boundary-object role of diagrams and bugs that any tool must preserve, see `architecting-for-success.md` §7.
- For the attack-library content embedded in commercial tools (CAPEC v3.9, MITRE ATT&CK v19.2, OWASP Top 10 2025), see `attack-libraries.md`. <!-- Audited 2026-05-20: noted current versions of the major attack libraries embedded in commercial tools. --> <!-- Audited 2026-09-16: ATT&CK v19 → v19.2 per attack.mitre.org/resources/versions/, retrieved 2026-09-16; CAPEC 3.9 and OWASP Top 10 2025 unchanged. -->
- For organisational adoption of any tool, see `organisational-adoption.md`.
- For tool-level cautions on bottom-up modelling (which some tools encourage), see `processing-and-validation.md` §3.
- For the human-factors cost of cognitive-load-heavy tools, see `architecting-for-success.md` §3.
- For the *threat-modelling-as-code* approach used by pytm and Threagile, see `continuous-threat-modelling.md` (sprint-pace extension).
- **For AI-assisted threat modelling discipline (the practitioner-facing question of how to use LLM-based TM assistants well) and modern AI red-teaming tooling (PyRIT, Garak, Promptfoo, NeMo Guardrails)** — `ai-assisted-threat-modelling.md`. <!-- Audited 2026-05-26: cross-reference added per GitHub feature request #6. -->
