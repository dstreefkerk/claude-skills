<!-- INSTRUCTION: Pre-mortem worksheet. Standalone template — use during kickoff (component 1 of the kickoff pack) or any time you need to surface concerns about an upcoming launch. -->

# Pre-mortem — [Project name]

| Field | Value |
|---|---|
| Project | [Name] |
| Target launch | [YYYY-MM-DD] |
| Pre-mortem date | [YYYY-MM-DD] |
| Facilitator | [Name] |
| Participants | [Names] |

## The prompt

> *It is [target launch + 3 months]. We shipped [project name]. Three months later, [a bad thing] happened. What went wrong?*

<!-- HOUSE STYLE: Default time horizon is "3 months after launch". Adjust if your org's risk horizon is different (e.g. financial services often uses 6 months; AI/ML often uses 12 months). -->

## How to run

1. **Silent writing — 10 minutes.** Each participant writes their answers on sticky notes or in a shared doc. One failure mode per note.
2. **Affinity-group — 10 minutes.** Group notes into clusters of similar failures.
3. **Vote — 5 minutes.** Each participant gets three votes; vote for the failure modes most worth investigating.
4. **Capture — 5 minutes.** Write the top five in the table below, with owners.

## Top failure modes

<!-- INSTRUCTION: Be specific. "Brokers leak applicant data through screenshot-sharing" is better than "data leaks". -->

| # | Failure mode | Why it would happen | Investigation owner | Becomes a threat? |
|---|---|---|---|---|
| 1 | [Failure described in writing] | [Reasoning] | [Owner] | [yes / no — link to threat ID if yes] |
| 2 | [...] | [...] | [...] | [...] |
| 3 | [...] | [...] | [...] | [...] |
| 4 | [...] | [...] | [...] | [...] |
| 5 | [...] | [...] | [...] | [...] |

## What we will do about it

<!-- INSTRUCTION: Each failure mode either becomes a threat in the TM document, becomes an open question, or is dismissed with a written reason. Nothing falls off the list silently. -->

| Failure mode # | Disposition | Threat ID or open question # | Notes |
|---|---|---|---|
| 1 | [Threat / Open question / Dismissed] | [TM-XXX-NNN / Qn / —] | [Notes if dismissed] |
| 2 | [...] | [...] | [...] |

## Follow-up

- Pre-mortem write-up attached to TM kickoff pack.
- All failure modes that became threats appear in the TM document with the same wording.
