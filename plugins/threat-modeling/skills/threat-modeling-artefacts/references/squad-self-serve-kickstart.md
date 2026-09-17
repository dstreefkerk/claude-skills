# Reference — squad self-serve kickstart

This is the force-multiplier deliverable. The premise: engineering squads should be able to produce a first-cut threat model on their own component, on their own time, without security in the room. Security is on the hook for the ambiguous 20%, not for re-running the obvious 80%.

## Purpose

The kickstart is a pack handed to a squad. It contains:
- A guided questionnaire that walks them through Shostack's four questions in plain language.
- A decision tree for *"do I need to escalate this to security?"*.
- A first-cut threat-model template appropriate for a feature- or component-level scope.
- Pointers to sanctioned patterns (auth, logging, secrets, data handling) so the squad can pick from approved options rather than invent.

Output of using the kickstart: a completed first-cut TM that the security team reviews — they don't redo it.

## Audience

A squad of three to ten engineers building one component or feature. Senior enough to reason about their architecture; not necessarily security-specialised.

## The three artefacts in the kickstart

### 1. Guided questionnaire

Ten to fifteen questions organised by the four questions:

**What are we working on?**
1. What does this component do, in one sentence?
2. What data does it handle? Whose data? Where does it come from? Where does it go?
3. Who uses it — humans, services, both? How are they identified?
4. Where does it sit — public internet, internal network, both?

**What can go wrong?**
5. What's the worst thing an external attacker could do?
6. What's the worst thing a malicious insider could do?
7. What's the worst thing an honest user could accidentally do?
8. If this component went down for a day, what would break?

**What are we going to do about it?**
9. What authentication and authorisation are in place at every entry point?
10. What logging is in place? What can you reconstruct from the logs?
11. How are secrets stored and rotated?
12. How is sensitive data protected at rest and in transit?

**Did we do a good job?**
13. Who else has reviewed this design?
14. What tests cover the security properties you care about?
15. What would you change if you had another sprint?

Each question is paired with a *why* — *"We ask this because..."* — so the squad understands the intent. Plain language; no STRIDE jargon. The reference content for each question lives in the analytical-fallback or the `threat-modeling` skill.

Template: `assets/templates/squad-self-serve-questionnaire.md`.

### 2. Escalation decision tree

A Mermaid flowchart that branches on the questions that matter:

```
Are you handling regulated data (PII, PCI, PHI)?
  yes → escalate
  no  → continue
Are you exposing a new external surface?
  yes → escalate
  no  → continue
Are you changing identity or authentication?
  yes → escalate
  no  → continue
Are you moving money or making automated decisions about money?
  yes → escalate
  no  → continue
Are you integrating a new third party?
  yes → escalate
  no  → continue
Does this involve AI/ML decisioning?
  yes → escalate
  no  → continue
Is this a sanctioned pattern (auth, logging, etc.) with no deviations?
  yes → self-serve sufficient
  no  → escalate
```

If any branch leads to *escalate*, the squad's first-cut TM goes to a security review meeting. Otherwise, the squad ships with the first-cut TM as the design-of-record.

Template: `assets/templates/squad-escalation-decision-tree.md`.

### 3. First-cut TM template

A simplified threat-model document — typically one to two pages. Sections:
- Component description (one paragraph).
- Component DFD (Mermaid; can be a single diagram).
- Trust boundaries (table with two or three rows).
- Threats (three to five, identified using the questionnaire).
- Mitigations (one per threat).
- Open questions for security.

The first-cut TM is intentionally smaller than the full TM document. The audience is the squad themselves; the review is by security; the goal is to surface threats early enough to influence design, not to produce a 30-page deliverable.

Use the **concise** threat-model template (`assets/templates/threat-model-document-concise.md`) as the base.

## Sanctioned-pattern references

The kickstart should reference the org's sanctioned patterns. The skill ships generic placeholders; customise per house style:

- **Authentication pattern** — *"Use the standard OAuth 2.0 client credentials helper at `[link]`"*.
- **Logging pattern** — *"Send security events to `[log destination]` with these required fields..."*.
- **Secrets pattern** — *"Store secrets in `[secrets manager]`; never in env vars; never in code"*.
- **Data classification** — *"Use the org data classification at `[link]` to determine handling requirements"*.

When a squad picks a sanctioned pattern, the threat is automatically de-risked. When they deviate, the deviation goes in the open-questions section and triggers an escalation.

## Customisation points

- **Questions** — the default fifteen cover most cases. Add domain-specific ones (e.g. *"Does this component process credit data?"* for a lender).
- **Escalation triggers** — the default seven branches catch most escalations. Add or remove based on the org's risk appetite.
- **Sanctioned patterns** — must be populated by the org. The defaults are placeholders.
- **Concise TM template** — the default is one to two pages. Some orgs use a structured form (Google Form, internal tool); the markdown template is a starting point.

## Workflow for the squad

1. Squad reads the questionnaire and the decision tree at the start of a feature.
2. Squad fills in the questionnaire — typically in a half-day workshop.
3. Squad runs the escalation decision tree.
4. If escalation is needed: squad books a security review with the first-cut TM as input. Security adds threats, mitigations, and signs off.
5. If escalation is not needed: squad completes the first-cut TM, files it with the design docs, and ships.

The expectation: 80% of features are self-serve, 20% escalate. Security reviews the 20%, not the 80%.

## What good looks like

- The questionnaire surfaces information the security team wouldn't otherwise have heard about until production.
- The decision tree catches the right escalations — not too many, not too few. Tune over time.
- The first-cut TM is signed by the squad lead, dated, and filed with the design docs.
- Sanctioned patterns are used by default; deviations are visible and discussed.

## What bad looks like

- Squads doing first-cut TMs and security ignoring them. (Then the squads stop doing them.)
- An escalation tree that flags everything (security drowns) or nothing (security misses things).
- A questionnaire so long that squads don't fill it in.
- Sanctioned patterns that are wrong, outdated, or don't exist — squads can't pick them, so they deviate, so everything escalates.

## See also

- Worked example: `assets/worked-examples/acme-lending-squad-kickstart-completed.md`.
- Questionnaire template: `assets/templates/squad-self-serve-questionnaire.md`.
- Decision tree template: `assets/templates/squad-escalation-decision-tree.md`.
- Concise TM template: `assets/templates/threat-model-document-concise.md`.
- Analytical fallback for the *why* in each question: `analytical-fallback.md` §STRIDE.
