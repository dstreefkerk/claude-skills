<!-- INSTRUCTION: OWASP ASVS evidence template. Pick a level (L1, L2, L3) at the top. ASVS is granular — focus on controls the threat model genuinely addresses; mark the rest "out of scope of this engagement". Current published version as of skill authoring: v4.0.3 (October 2023). Check current state at owasp.org. -->

# OWASP ASVS — verification evidence

| Field | Value |
|---|---|
| System | [Name] |
| Source threat model | [Link or file ref] |
| Framework | OWASP Application Security Verification Standard |
| Framework version | [v4.0.3 — verify current at owasp.org] |
| Targeted level | <!-- HOUSE STYLE: pick L1 / L2 / L3 --> [L1 / L2 / L3] |
| Prepared by | [Name, role] |
| Date | [YYYY-MM-DD] |

## Scoping

<!-- INSTRUCTION: ASVS contains 200+ controls across 14 chapters. State which chapters are in scope of the threat-modelling engagement. Out-of-scope chapters are not the same as "Not applicable" — they're "we didn't model this surface". -->

This mapping covers ASVS chapters [list — e.g. V2 Authentication, V3 Session, V4 Access Control, V5 Validation, V7 Error Handling, V8 Data Protection, V9 Communication, V10 Malicious Code, V11 Business Logic, V12 Files, V13 API].

## Mapping

<!-- INSTRUCTION: One row per control. Use canonical IDs like V2.1.1. Don't try to map every control — focus on ones the threat model addresses. -->

| Control ID | Control statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| V[chapter].[section].[sub] | [Verbatim] | [Threat IDs] | [Mitigation IDs] | [Link] | [Covered / Partial / Uncovered / N/A / Out of scope of engagement] | [Notes] |

## Coverage summary by chapter

| Chapter | Controls in scope | Covered | Partial | Uncovered | N/A | Out of scope of engagement |
|---|---|---|---|---|---|---|
| V2 Authentication | [n] | [n] | [n] | [n] | [n] | [n] |
| V3 Session | [n] | [n] | [n] | [n] | [n] | [n] |
| V4 Access Control | [n] | [n] | [n] | [n] | [n] | [n] |
| ... | | | | | | |

## Open items

| Control ID | Status | Action | Owner | Target date |
|---|---|---|---|---|

<!-- HOUSE STYLE: Some orgs add a "test verification" column linking to the test that confirms the control. Drop it in if it's useful. -->
