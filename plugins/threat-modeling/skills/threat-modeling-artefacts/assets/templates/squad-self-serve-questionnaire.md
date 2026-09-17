<!-- INSTRUCTION: Squad self-serve questionnaire. Walks a squad through Shostack's four questions in plain language. Squad fills in answers; result is the input to the first-cut TM. See references/squad-self-serve-kickstart.md. -->

# Threat-modelling questionnaire — [Component / feature]

| Field | Value |
|---|---|
| Squad | [Name] |
| Component | [Name] |
| Date | [YYYY-MM-DD] |
| Filled in by | [Names] |

> Answer these questions about your component. Be specific — vague answers don't surface threats. Time required: half a day with the squad in a room.

## What are we working on?

**Q1. What does this component do, in one sentence?**

*Why we ask: a one-sentence definition forces clarity. If you can't write one, the scope is unclear.*

> [Answer]

**Q2. What data does this component handle? Whose data is it? Where does it come from? Where does it go?**

*Why we ask: data is what attackers want. Knowing what data crosses your component tells us what threats matter.*

> [Answer]

**Q3. Who uses this component — humans, services, both? How are they identified?**

*Why we ask: every caller is a trust decision. Untrusted callers need authentication; trusted callers need authorisation.*

> [Answer]

**Q4. Where does this component sit — public internet, internal network, both?**

*Why we ask: public-internet exposure raises every threat's likelihood. Internal-only narrows the threat surface.*

> [Answer]

## What can go wrong?

**Q5. What's the worst thing an external attacker could do?**

*Why we ask: external attackers are the most-modelled threat. Naming the worst case anchors the rest.*

> [Answer]

**Q6. What's the worst thing a malicious insider could do?**

*Why we ask: insiders have access by default. Most controls assume the caller is trustworthy.*

> [Answer]

**Q7. What's the worst thing an honest user could accidentally do?**

*Why we ask: most incidents are accidents, not attacks. UX-driven mistakes need design-level mitigation.*

> [Answer]

**Q8. If this component went down for a day, what would break?**

*Why we ask: availability matters. Knowing the downstream impact informs the SLO and the redundancy investment.*

> [Answer]

## What are we going to do about it?

**Q9. What authentication and authorisation are in place at every entry point?**

*Why we ask: authn/authz is the load-bearing control for most threats. Deviations from sanctioned patterns are escalation triggers.*

> [Answer]

**Q10. What logging is in place? What can you reconstruct from the logs?**

*Why we ask: logs are how repudiation threats are mitigated and how incidents are investigated. "We have logs" isn't enough — we want to know what's in them.*

> [Answer]

**Q11. How are secrets stored and rotated?**

*Why we ask: leaked secrets are the most-common path to compromise. The sanctioned pattern should always be used.*

> [Answer]

**Q12. How is sensitive data protected at rest and in transit?**

*Why we ask: encryption-at-rest and encryption-in-transit are baseline controls. Deviations are escalation triggers.*

> [Answer]

## Did we do a good job?

**Q13. Who else has reviewed this design?**

*Why we ask: a single reviewer misses things; two or three catch most issues. Naming the reviewers tells us whether the design has been pressure-tested.*

> [Answer]

**Q14. What tests cover the security properties you care about?**

*Why we ask: a security property without a test is an aspiration, not a guarantee.*

> [Answer]

**Q15. What would you change if you had another sprint?**

*Why we ask: the squad knows where the weaknesses are. Surfacing them honestly is more useful than pretending the design is finished.*

> [Answer]

## Sanctioned patterns

<!-- HOUSE STYLE: Replace these with links to your org's sanctioned patterns. The defaults below are placeholders. -->

- **Authentication:** [Link to org's auth pattern]
- **Logging:** [Link to org's logging standard]
- **Secrets:** [Link to org's secrets manager and rotation policy]
- **Data classification:** [Link to data classification policy]

## Next steps

1. Run the escalation decision tree (`squad-escalation-decision-tree.md`) with the answers above.
2. If escalation is needed, book a security review with this questionnaire as input.
3. If not, fill in the concise threat-model template (`threat-model-document-concise.md`) and file it with the design docs.
