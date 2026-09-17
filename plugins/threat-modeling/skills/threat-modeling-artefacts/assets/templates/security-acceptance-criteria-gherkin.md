<!-- INSTRUCTION: Security acceptance criteria in Gherkin format. For user-story format, use security-acceptance-criteria-user-stories.md. Every scenario must back-reference at least one threat ID from the threat model document. -->

# Security acceptance criteria — [Feature / system]

| Field | Value |
|---|---|
| Source threat model | [Link or file ref] |
| Author | [Name] |
| Date | [YYYY-MM-DD] |
| Format | Gherkin |

<!-- HOUSE STYLE: If your test runner expects extra Gherkin tags (e.g. @security, @critical), add them above each Feature. -->

## Feature: [Feature name]

```gherkin
Feature: [Feature name in noun-form, e.g. "Authenticated partner API access"]
  As [persona, e.g. "Acme Lending"]
  We want [goal]
  So that [reason]

  # Addresses threat [TM-XXX-NNN] ([STRIDE category])
  Scenario: [Scenario name describing the property being tested]
    Given [precondition]
    When [action]
    Then [observable outcome]
    And [additional outcome, often a logging requirement]
    # Example: And the event is logged with severity=WARN
    # Example: And the source IP is recorded
```

<!-- INSTRUCTION: Repeat the Scenario block per testable condition. One threat may produce multiple scenarios. -->

## Feature: [Second feature, if applicable]

```gherkin
Feature: [...]
```

## Traceability

<!-- INSTRUCTION: Confirm every threat in the TM document has at least one scenario, and every scenario references a real threat ID. -->

| Threat ID | Scenario(s) |
|---|---|
| TM-[COMP]-001 | [Scenario name(s)] |
