# Reference — threat model document

The threat model document is the canonical engagement deliverable. It is what gets handed to engineering, signed off by security and product, attached to a change-record, and re-read six months later when something changes.

## Purpose

A threat model document captures the system as it was understood at a point in time, the threats identified against it, the mitigations agreed, and the residual risk accepted. It is **not** a checklist. It is **not** a vulnerability report. It is the answer to Shostack's four questions for one specific scope.

## Length and audience

Two variants:

- **Full** — for engagement-level deliverables (a new product, a major redesign, an external review). Reader: engineering leads, security architects, product owners, occasionally auditors. Typical length 10–30 pages rendered.
- **Concise** — for feature-level TMs and internal-team work. Reader: the squad shipping the feature plus their security partner. Typical length 2–5 pages rendered.

Pick the variant when you start. Use the full template (`assets/templates/threat-model-document.md`) for full TMs; use the concise template (`assets/templates/threat-model-document-concise.md`) for feature-level work.

## Required sections (full variant)

In order:

1. **Document control** — version, author, reviewers, status (Draft / Review / Approved), dates, change history.
2. **Executive summary** — three to five paragraphs. Plain language. What was modelled, top risks, mitigation readiness. The exec-summary deliverable (#6) can be derived from this section.
3. **Scope and assumptions** — what's in scope, what's out of scope, dependencies and assumptions made about other systems, prerequisites that were verified before the TM started.
4. **System overview** — prose description. What the system does, who uses it, what data it handles, where it sits in the broader architecture.
5. **Data flow diagram (DFD)** — Mermaid by default. Trust boundaries shown as subgraph blocks. See `dfd-with-mermaid.md`.
6. **Trust boundaries** — table. Each boundary: what crosses it, what authentication applies, who controls each side.
7. **Threats** — the substantive section. One row per threat. See *threat row format* below.
8. **Mitigations summary** — per-mitigation table. Each mitigation: ID, description, threats addressed, implementation status, owner.
9. **Open questions and assumptions to verify** — items that couldn't be resolved during the TM session.
10. **References** — to architectural docs, prior threat models, regulatory frameworks, source material.
11. **Sign-off** — security architect, engineering lead, product owner, with dates and version.

The concise variant collapses sections 1+2, 3+4, 8+9 and drops sign-off. Otherwise the structure is identical.

## Threat row format

Every threat is captured with these fields. Use the reusable row format at `assets/templates/threat-table-row.md`.

| Field | Required | Notes |
|---|---|---|
| Threat ID | yes | Format `TM-[component]-[number]`. Unique across the document. |
| STRIDE category | yes | One of S, T, R, I, D, E. Use multiple letters if the threat genuinely spans categories. |
| Component | yes | The DFD element where the threat sits — process, data store, data flow, external entity, or trust boundary. |
| Description | yes | One sentence stating the threat in plain language. |
| Attack scenario | yes | Two to four sentences describing how the threat is realised. Concrete, not abstract. |
| Prerequisites | optional | What the attacker needs (access, knowledge, time). Used for likelihood scoring. |
| Impact | yes | What happens if the threat is realised. Tie to data sensitivity, regulatory exposure, business impact. |
| Likelihood | yes | Low / Medium / High. See `risk-scoring.md`. |
| Severity | yes | Critical / High / Medium / Low. See `risk-scoring.md`. |
| Risk score | yes | Derived from severity × likelihood. See `risk-scoring.md`. |
| Current mitigation | yes | What is in place today. "None" is a valid answer. |
| Proposed mitigation | yes | What we are going to do about it. Reference mitigation ID(s) from the mitigations summary. |
| Residual risk | yes | What risk remains *after* the proposed mitigation lands. |
| Owner | yes | Named individual or team. Not "TBD". If you cannot name an owner, the threat goes into open questions. |
| Status | yes | Identified / Accepted / Mitigated / Transferred / Avoided. See `risk-and-tradeoffs.md` in the `threat-modeling` skill for the five risk strategies. |

Group threats by component (most common) or by STRIDE letter (occasional, when the system is small enough). Whichever grouping, list threats in threat-ID order within the group.

## How analytical content flows in

The TM document is a presentation layer. The threats themselves come from analysis — STRIDE-per-element walks, attack trees, attack libraries, OWASP API Top 10, OWASP LLM Top 10, etc.

Route to the `threat-modeling` skill for the analysis. Specifically:
- For STRIDE letters and the elicitation table: `threat-modeling/references/stride.md`.
- For attack trees on specific goals: `threat-modeling/references/attack-trees.md`.
- For web/API/cloud threats: `threat-modeling/references/attack-libraries.md`, `domain-web-cloud.md`.
- For OAuth / identity threats: `threat-modeling/references/domain-accounts-identity.md`.
- For LLM / agent threats: `threat-modeling/references/llm-and-generative-ai-threats.md`, `agentic-ai-threats.md`.
- For privacy and PII: `threat-modeling/references/privacy-techniques.md`.

If the `threat-modeling` skill is not installed, use `analytical-fallback.md` for a minimal substitute.

## Rendering

Markdown is the source of truth. The full and concise templates render cleanly to:

- **Markdown** — always available.
- **DOCX** — via the `docx` agent skill or `scripts/render_to_docx.py`. Used when the deliverable goes to a non-technical reviewer or needs to be attached to a formal change record.
- **PDF** — via the `pdf` agent skill or `scripts/render_to_pdf.py`. Used when the deliverable is going to an external party (regulator, auditor, third-party reviewer).

Mermaid blocks render inline in DOCX/PDF only if the renderer supports them. Pandoc with `--filter mermaid-filter` or with `mermaid` filter installed handles this. If the renderer doesn't support Mermaid, the script falls back to embedding the raw block and the reader will see the text; document this in your output note.

## Customisation points

Templates have `<!-- HOUSE STYLE: ... -->` markers at common customisation points. The most-customised sections in practice:

- **Risk scoring methodology** — many orgs have their own severity matrix, FAIR model, or ISMS-aligned scoring. Default is severity × likelihood; customisable per `risk-scoring.md`.
- **Sign-off roles** — vary by org. Default is security architect, engineering lead, product owner. Some add a privacy officer (under APP) or a compliance lead (under APRA CPS 234).
- **Section ordering** — some orgs put executive summary first (default), some put scope first.
- **Naming convention for threat IDs** — default is `TM-[component]-[number]`. Some orgs use `THR-[id]` or include a project prefix. Either is fine; what matters is uniqueness and stable references.

See `house-style-customisation.md` for the full list.

## What good looks like

- Every threat has a named owner and a defensible residual-risk statement.
- The DFD matches the system overview prose. Trust boundaries are drawn explicitly.
- Threats are concrete and scenario-driven, not abstract STRIDE invocations. *"TM-API-003: Spoofing — an unauthenticated request returns applicant data"* is better than *"STRIDE-S: Authentication is important"*.
- The mitigations summary cross-references the threats. There are no orphan mitigations or orphan threats.
- Open questions and assumptions are explicit. The auditor's first question — *"what didn't you cover?"* — has a written answer.
- The document is **signed**. Unsigned threat models are drafts. A signed TM is the artefact of record.

## What bad looks like

- A 30-page document with STRIDE listed once and no threats.
- Threats listed without owners or due dates.
- A DFD that doesn't match the prose.
- Residual risk recorded as "Low" for every threat regardless of mitigation strength.
- No mention of the threats that were considered and dismissed — those should appear in the open-questions section so a reviewer can challenge the decision.

## See also

- Worked example: `assets/worked-examples/acme-lending-threat-model.md`.
- Full template: `assets/templates/threat-model-document.md`.
- Concise template: `assets/templates/threat-model-document-concise.md`.
- DFD authoring: `dfd-with-mermaid.md`.
- Risk scoring: `risk-scoring.md`.
- Threat-ID validation: `scripts/threat_id_check.py`.
