# Reference — executive summary

The executive summary is the one-page rendering of a threat model for someone who will not read the full document. CISO, product owner, board, regulator-facing exec. They need: what was modelled, what's the top risk, what we're doing about it, what they need to decide.

## Purpose

A single page (printed) or three to five paragraphs (digital). Plain language. No STRIDE letters, no DFDs, no jargon.

The exec summary is **derived from** the threat model document's executive summary section (§2 of the full TM doc). It is shipped as a standalone deliverable when a stakeholder asks for *"the summary"* without wanting to read 20 pages.

## Audience

Three audience types, each with slightly different needs:

| Audience | What they need |
|---|---|
| **CISO** | Top risks, mitigation readiness, what blocks shipping. Already speaks the language; can be more technical. |
| **Product owner / engineering exec** | Top risks, mitigation effort, scheduling impact. Less risk-language; more delivery-language. |
| **Board / non-technical exec** | Posture (red / amber / green), top three risks in business terms, what decisions are needed from them. |

Pick the audience when starting. The template (`assets/templates/executive-summary.md`) has variants for each, all on a single page.

## Required structure

Five paragraphs, in this order:

### 1. What was modelled

Two sentences. The system, the scope of the threat-modelling engagement, the date completed.

> *"We threat-modelled the partner API and broker portal that launches in Q3. Scope was the public-facing surfaces, the authentication path, and the connections to the credit bureaus. The threat model was completed 12 March 2026 and reviewed by engineering and security."*

### 2. Top three to five risks

Each risk in one sentence, plain language. Reference the threat ID in brackets so the reader can find detail in the full TM. Order by risk score.

> *"The highest-rated risk is the loss of broker credentials, which would allow impersonation and bulk access to applicant data [TM-AUTH-002]. The second is misconfiguration of the credit-bureau webhook handlers, which could expose verification responses to the wrong tenant [TM-WEBHOOK-014]. The third is..."*

### 3. Mitigation readiness

What's done, what's in progress, what's planned. Avoid percentages unless they're meaningful. Be specific about high-rated risks.

> *"Mitigations for the top three risks are in progress and on track for the Q3 launch. Two of the five top risks have controls in place today; three are being implemented by engineering with target dates in May and June."*

### 4. Compliance posture

How this engagement maps to the org's regulatory obligations. APRA CPS 234 for Australian financial services. APP for PII handling. ISO 27001 if certified. NIST CSF if used as the org framework.

> *"The mitigation set aligns with APRA CPS 234 §27(a) (information security capabilities) and §28 (testing). Australian Privacy Principle 11 (security of personal information) is addressed by the data-handling controls in the design. A separate compliance evidence package documents the mapping."*

### 5. Decisions needed from stakeholders

This is the most-skipped paragraph and the most-valuable. Make it explicit.

> *"Two decisions are needed before launch. First, whether to extend the engagement to cover the credit-decisioning ML model — currently out of scope. Second, whether to accept the residual risk of broker laptop compromise (TM-BROKER-005) without enforcing managed-device requirements; the business case for enforcement is being prepared."*

## Length and tone

- Single page when rendered. About 400–600 words.
- Plain language. If you find yourself writing *"STRIDE"* or *"OAuth"* or *"DFD"* without translation, rewrite.
- Active voice. *"We mitigated"*, *"Engineering committed"*, not *"Mitigation was applied"*.
- No bullet points. Prose throughout. The reader is a senior exec; bullets in a one-pager read as filler.

## Rendering

Markdown source, rendered to DOCX or PDF for distribution. Boards typically want PDF; engineering execs are fine with markdown; CISOs sometimes want PowerPoint (use the `pptx` agent skill if available, or produce a Word-style version that converts cleanly).

Most-common renderings:
- **DOCX** for distribution within the org (Outlook, SharePoint, internal portals).
- **PDF** for distribution to external parties (regulators, auditors, board materials).
- **Markdown** for living in the engineering docs.

## Customisation points

- **Audience variant** — CISO, product, or board. Picked at generation time.
- **Compliance frameworks referenced** — depends on the org's obligations. Default mentions APRA, APP (Australian privacy), ISO 27001, NIST CSF.
- **Decisions-needed paragraph** — can be expanded into a small table if there are more than three. Keep the one-page constraint.

## What good looks like

- A board member can read it in under 90 seconds and tell you the three top risks.
- The decisions-needed paragraph is specific. *"Approve the budget for an HSM"* is good; *"Approve security investment"* is not.
- The mitigation-readiness paragraph is honest. If something is not on track, say so.
- The compliance posture paragraph names specific clauses, not just framework names.

## What bad looks like

- A bulleted summary that reads like a slide deck handout.
- *"All risks have been identified and are being managed"* with no specifics.
- A one-page summary that runs to three pages.
- Engineering jargon that excludes the exec audience.

## See also

- Worked example: `assets/worked-examples/acme-lending-executive-summary.md`.
- Template: `assets/templates/executive-summary.md`.
- Full TM document (the source): `references/threat-model-document.md`.
