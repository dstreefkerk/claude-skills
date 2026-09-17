# Reference — security acceptance criteria

Security acceptance criteria are per-feature security requirements that drop straight into an engineering ticket. They make security a user story rather than a footnote. They make security testable rather than aspirational.

## Purpose

A security acceptance criterion:
- Lives in the engineering team's existing workflow (Jira, Linear, GitHub Issues, whatever).
- Is testable — you can write an automated or manual test that confirms it has been met.
- Back-references the threat ID it addresses, so the audit trail from threat → mitigation → test is preserved.

It is **not** a vague *"the system should be secure"*. It is a specific, testable, owned requirement.

## Two formats

Two style variants. Pick the one the engineering team already uses.

### Gherkin

Best when:
- The team is already writing Gherkin (Cucumber, SpecFlow, behave, pytest-bdd).
- The criterion describes behaviour that maps naturally to a Given/When/Then.
- The criterion is going to be automated.

Template: `assets/templates/security-acceptance-criteria-gherkin.md`.

Example:

```gherkin
Feature: Authenticated partner API access
  As Acme Lending
  We want only authorised brokers to access the partner API
  So that applicant data is protected from impersonation

  # Addresses threat TM-API-003 (Spoofing)
  Scenario: Reject unauthenticated API requests
    Given a partner API endpoint protected by OAuth 2.0 client credentials
    When a request arrives without a valid bearer token
    Then the response is 401 Unauthorised
    And the event is logged with severity=WARN
    And the source IP is recorded
```

### User story

Best when:
- The team is writing INVEST-style user stories.
- The criterion describes a property of the system, not a behaviour.
- The criterion is going to be manually verified or covered by an existing automated test.

Template: `assets/templates/security-acceptance-criteria-user-stories.md`.

Example:

```
Title: Reject unauthenticated API requests
As a security engineer
I want unauthenticated requests to the partner API to be rejected
So that applicant data is protected from impersonation

Acceptance criteria:
- Requests without a valid bearer token return HTTP 401
- The event is logged with severity=WARN
- The source IP is recorded
- Logs are retained per data retention policy

Addresses threat: TM-API-003 (Spoofing)
```

Both formats carry the same information; pick the one your team consumes.

## Threat-ID back-references are mandatory

Every acceptance criterion **must** back-reference at least one threat ID. This is what closes the loop:

- Threat is identified in the threat model document (`TM-API-003`).
- Mitigation is recorded in the threat model document's mitigations summary.
- Acceptance criterion is generated, referencing `TM-API-003`.
- Engineering implements; the test verifies the criterion.
- `scripts/threat_id_check.py` confirms every criterion's threat ID resolves to a real threat in the TM document, and every threat in the TM document has at least one criterion.

If you cannot identify the threat a criterion addresses, the criterion does not belong in this artefact. It belongs in functional requirements, not security ones.

## How to derive criteria from threats

For each threat in the TM document:

1. **State the desired property** — what behaviour or property prevents the threat being realised.
2. **Make it observable** — what can a test check?
3. **Make it specific** — replace *"the system should be secure"* with *"requests without a valid bearer token return HTTP 401"*.
4. **Capture both happy and unhappy paths** — what should succeed, what should fail, what should be logged.
5. **Reference the threat ID** in a comment or a labelled field.

Some threats produce multiple criteria. *"TM-API-003 — Unauthenticated partner API access"* might produce criteria for:
- Reject unauthenticated requests with a 401.
- Reject expired tokens with a 401.
- Reject tokens issued for a different audience with a 401.
- Log all 401 responses with source IP and timestamp.
- Rate-limit repeated 401s from the same source.

This is fine. One threat, many criteria. The threat-ID back-reference is the same in each.

## How criteria integrate with tickets

The artefact ships as a markdown file with one or more feature/scenario blocks or user-story blocks. The engineering team copies the blocks into their tickets. If the team uses Jira, the blocks paste cleanly into the Description field.

For Gherkin teams, the same blocks become `.feature` files in the repo. The threat-ID comments survive into the source tree as searchable documentation.

For user-story teams, the same blocks become ticket descriptions; the acceptance criteria bullets become subtasks or definition-of-done items.

## Customisation points

- **Format** — Gherkin or user story; pick one and stick to it within an artefact.
- **Audience persona** — *"As a security engineer"* is the default; some orgs prefer *"As the org"* or *"As an application owner"*.
- **Logging requirements** — most orgs have a logging standard with required fields (correlation ID, source IP, user ID hash). Add these to the default scenarios.
- **Threat-ID comment style** — Gherkin uses `# Addresses threat TM-XXX`; user stories use a labelled field. Adjust per house style.

## What good looks like

- Every criterion is testable. A reader can write the test from the criterion without further information.
- Every criterion references a threat ID that resolves to the TM document.
- The happy and unhappy paths are both covered.
- Logging requirements are explicit, not implicit.

## What bad looks like

- A criterion that says *"The system shall be secure against SQL injection"* with no test condition.
- A criterion with no threat-ID back-reference. (Why is this in this artefact?)
- Five criteria for one threat where one would do, OR one criterion that bundles five unrelated checks.
- Threat IDs that don't match anything in the TM document.

## See also

- Worked example: `assets/worked-examples/acme-lending-security-acceptance-criteria.md`.
- Gherkin template: `assets/templates/security-acceptance-criteria-gherkin.md`.
- User-story template: `assets/templates/security-acceptance-criteria-user-stories.md`.
- Threat-ID validation: `scripts/threat_id_check.py`.
- Gherkin reference: `cucumber.io/docs/gherkin/reference/`.
