<!-- INSTRUCTION: NIST CSF 2.0 mapping. Six functions: GOVERN, IDENTIFY, PROTECT, DETECT, RESPOND, RECOVER. Subcategory IDs follow Function.Category-Subcategory (e.g. PR.AA-01). NIST CSF 2.0 was published February 2024. See references/compliance-evidence-package.md. -->

# NIST Cybersecurity Framework 2.0 — mapping

| Field | Value |
|---|---|
| System | [Name] |
| Source threat model | [Link or file ref] |
| Framework | NIST Cybersecurity Framework 2.0 |
| Framework version | [2.0, published February 2024 — verify current at nist.gov/cyberframework] |
| Prepared by | [Name, role] |
| Date | [YYYY-MM-DD] |

## Scoping

<!-- INSTRUCTION: NIST CSF 2.0 has six functions. A TM engagement maps mainly to GOVERN (programme positioning), PROTECT (mitigations), and IDENTIFY (asset classification, risk assessment). DETECT, RESPOND, and RECOVER sit primarily in the operational programme. -->

This mapping covers the GOVERN, IDENTIFY, and PROTECT functions in detail. DETECT, RESPOND, and RECOVER are addressed at a programme level by the org's broader security operations; this mapping references them where the threat model implies logging or monitoring requirements.

## GOVERN (GV)

| Subcategory | Statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| GV.OC-01 | [Verbatim] | [Threat IDs] | [Mitigation IDs] | [Link] | [Status] | [Notes] |
| GV.RM-01 | [Verbatim] | [...] | [...] | [...] | [...] | [...] |
| GV.SC-01 | [Verbatim — supply chain] | [...] | [...] | [...] | [...] | [...] |

## IDENTIFY (ID)

| Subcategory | Statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| ID.AM-01 | [Verbatim — asset management] | [Threat IDs] | [Mitigation IDs] | [Link] | [Status] | [Notes] |
| ID.RA-01 | [Verbatim — risk assessment] | [...] | [...] | [...] | [...] | [...] |

## PROTECT (PR)

| Subcategory | Statement (verbatim) | Threats addressed | Mitigations | Evidence | Coverage status | Notes |
|---|---|---|---|---|---|---|
| PR.AA-01 | [Verbatim — identity authentication] | [Threat IDs] | [Mitigation IDs] | [Link] | [Status] | [Notes] |
| PR.AA-05 | [Verbatim — authorisation] | [...] | [...] | [...] | [...] | [...] |
| PR.DS-01 | [Verbatim — data at rest] | [...] | [...] | [...] | [...] | [...] |
| PR.DS-02 | [Verbatim — data in transit] | [...] | [...] | [...] | [...] | [...] |

## DETECT, RESPOND, RECOVER

<!-- INSTRUCTION: Reference the org's operational programme. Don't duplicate it here. -->

The detection, response, and recovery capabilities for [system] are inherited from the org's [SOC / incident response / BCP] programme. This threat model contributes logging requirements (see TM document §7 and the security acceptance criteria) but does not replicate the programme controls.

## Coverage summary

| Function | Subcategories in scope | Covered | Partial | Uncovered | N/A |
|---|---|---|---|---|---|
| GOVERN | [n] | [n] | [n] | [n] | [n] |
| IDENTIFY | [n] | [n] | [n] | [n] | [n] |
| PROTECT | [n] | [n] | [n] | [n] | [n] |
| DETECT | [n] | [n] | [n] | [n] | [n] |
| RESPOND | [n] | [n] | [n] | [n] | [n] |
| RECOVER | [n] | [n] | [n] | [n] | [n] |

## Open items

| Subcategory | Status | Action | Owner | Target date |
|---|---|---|---|---|

<!-- HOUSE STYLE: Some US-facing orgs cross-map CSF 2.0 to SP 800-53 controls. If yours does, add an extra column linking each subcategory to the corresponding 800-53 control(s). -->
