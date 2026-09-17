<!-- INSTRUCTION: Security acceptance criteria in user-story format. For Gherkin, use security-acceptance-criteria-gherkin.md. Every story must back-reference at least one threat ID from the threat model document. -->

# Security acceptance criteria — [Feature / system]

| Field | Value |
|---|---|
| Source threat model | [Link or file ref] |
| Author | [Name] |
| Date | [YYYY-MM-DD] |
| Format | User story |

<!-- HOUSE STYLE: Persona defaults to "security engineer". Some orgs use "application owner" or "the organisation" — adjust below. -->

## Story 1 — [Short title]

**Title:** [Title]

**As a** security engineer
**I want** [the desired property]
**So that** [the reason]

**Acceptance criteria:**

- [Testable criterion 1]
- [Testable criterion 2]
- [Testable criterion 3 — typically a logging or monitoring requirement]

**Addresses threat:** [TM-XXX-NNN] ([STRIDE category])

<!-- INSTRUCTION: Repeat the block per story. One threat may produce multiple stories. -->

---

## Story 2 — [Title]

**As a** [persona]
**I want** [...]
**So that** [...]

**Acceptance criteria:**

- [...]

**Addresses threat:** [TM-XXX-NNN]

## Traceability

| Threat ID | Story title(s) |
|---|---|
| TM-[COMP]-001 | [Story title(s)] |
