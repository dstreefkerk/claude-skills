# Kickoff and First-Week Deliverables

> Sources: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014); the Threat Modeling Manifesto (`threatmodelingmanifesto.org`); Tarandach and Coles, *Threat Modeling: A Practical Guide for Development Teams* (O'Reilly, 2020); Schoenfield, *Secrets of a Cyber Security Architect* (CRC Press, 2019); Gary Klein, *Sources of Power* (MIT Press, 1998) and *Streetlights and Shadows* (MIT Press, 2009) on pre-mortems; Atul Gawande, *The Checklist Manifesto* (Metropolitan Books, 2009); Michael Nygard's *Architecture Decision Records* (`adr.github.io`); Microsoft SDL Practice #3. Patterns labelled *experience-derived playbook* are common patterns in working appsec practice.

The kickoff is the single best opportunity to set the security posture for a project. Decisions made in the first week — about scope, integrations, authentication patterns, data handling — drive 80% of the threat model. Get into the room with the right artefacts, ask the right questions, ship a credible plan, and the project's security posture is shaped from day one. Show up empty-handed and you spend the next six weeks catching up.

This file is the toolkit. Open it the night before the kickoff.

## Table of contents

1. Pre-kickoff preparation — the 18-hour version
2. The first-cut DFD
3. The pre-mortem artefact
4. The architectural risk-register starter
5. The open-questions list
6. The engagement-model proposal
7. The 1-page security one-pager
8. Kickoff meeting — the 5 questions you ask in the room
9. First-week checklist — what's stood up by Friday
10. Cross-references

---

## 1. Pre-kickoff preparation — the 18-hour version

You have an evening and a morning. Allocate roughly:

| Hours | Activity |
|---|---|
| 1-2 hours | Read everything you can find about the project — design docs, slides, e-mails, Slack threads, the PRD if it exists. Note unknowns. |
| 2-3 hours | Draft the first-cut DFD (§2). |
| 1 hour | Draft the pre-mortem artefact (§3). |
| 1 hour | Draft the architectural risk-register starter (§4). |
| 1 hour | Draft the open-questions list (§5). |
| 1 hour | Draft the engagement-model proposal (§6). |
| 1 hour | Draft the 1-page security one-pager (§7). |
| 1 hour | Prepare the 5 questions you'll ask in the kickoff (§8). |
| 1 hour | Send the security one-pager to your manager / the security architect ahead of time so leadership sees it before the room does. |
| Buffer | The rest is buffer; you will need it. |

If you have less time — six hours, say — the priority order is: DFD, open-questions list, security one-pager, kickoff questions. Skip the others; they catch up in week 1.

---

## 2. The first-cut DFD

The most important artefact you bring. Even if it's wrong in places, it gives the room something to react to. A wrong diagram that prompts correction is more valuable than no diagram.

**Steps to draft in 2 hours from project material:**

1. **List external entities** — users, partners, vendors, other internal systems the project touches.
2. **List the major processes** — the services / components named in the design.
3. **List the data stores** — databases, queues, blob stores, caches, third-party stores.
4. **Draw the data flows** — arrows showing what flows where.
5. **Mark trust boundaries** — the dotted lines crossing every place principals interact.

Tools that work for this: Excalidraw, Miro, Lucid, draw.io, PowerPoint, paper-and-phone-camera. Aesthetic doesn't matter; legibility does.

**The first-cut DFD is intentionally incomplete.** It will be wrong about at least one component, missing at least one flow, and over-trusting in at least one place. That's the point — the room corrects it. Bringing the partly-wrong diagram is *the* most reliable way to get the right diagram by end of week 1.

**Worked example.** A multi-squad project to build a lending platform with partner integrations and an LLM-assisted advisor. The 2-hour DFD:

```
External entities:
- Customer (browser, mobile)
- Partner organisations (originators)
- Vendor A (credit-decision API)
- Vendor B (KYC API)
- Vendor C (OpenAI API for the LLM assistant)
- Internal back-office staff

Processes:
- Customer-facing API
- Partner ingest (REST + webhooks)
- Credit-decision orchestrator
- KYC orchestrator
- LLM assistant service
- Back-office admin app

Data stores:
- Customer DB (PII, financial)
- Application records DB
- Document store (uploaded IDs, statements)
- Audit log store
- LLM conversation store

Trust boundaries:
- Internet boundary at the customer-facing API
- Internet boundary at the partner ingest
- Vendor boundary at each of A, B, C
- Internal-vs-customer-data boundary at the back-office app
- LLM-prompt boundary (anything fed to an external model is potentially exfiltrated)
```

That's the first cut. The kickoff fills the gaps.

---

## 3. The pre-mortem artefact

The pre-mortem (Klein 2007) is a technique for surfacing risks before they happen: *"Assume it is six months from now. The project failed. What went wrong?"* The pre-mortem artefact is a one-page document with the top 5-10 plausible failure modes, written before the project starts.

**Structure:**

```
Pre-mortem — Project Hydra
Date: [kickoff date]
Author: [you]

Assumption: It is six months from now. The project has failed in
a way that is publicly visible. The following are the 8 most
plausible failure modes, ranked roughly by impact × probability.

1. [Failure mode] — [one sentence on how it happened]
2. ...
```

**Worked example (continuing the lending platform):**

```
1. A partner credential was leaked or compromised; the attacker
   used it to extract customer applications across all partners
   because credentials were not per-partner scoped.

2. A customer-facing endpoint enumerated PII by sequential customer
   ID; an attacker scraped the database via the API.

3. The LLM assistant exfiltrated customer PII to OpenAI because
   prompt content included unredacted application records.

4. The credit-decision integration had no fallback when Vendor A
   was down; customers couldn't apply; manual workarounds bypassed
   logging and a fraud ring exploited the workaround.

5. A back-office user fell to a phishing attack; the back-office app
   had no MFA, no audit, no anomaly detection; the attacker pulled
   the audit-log database to identify high-value targets.

6. The webhook signature validation was disabled in staging and
   never re-enabled in production; partners' webhooks were trivially
   spoofable.

7. The customer DB had no per-tenant filter; a developer's query
   in the back-office app returned all customers' data; back-office
   staff routinely saw data they shouldn't.

8. An ML model in the credit-decision orchestrator was retrained on
   data poisoned by a partner; rejection rates spiked silently;
   complaint volume grew but the cause wasn't identified for weeks.
```

**Why the pre-mortem helps at kickoff.** It's a structured way to surface security concerns without sounding alarmist. The room engages with concrete failure modes rather than abstract risk talk. Several pre-mortem items will become entries in the architectural risk register (§4); the rest become bugs in week 1 or non-requirements.

**Worked-example connection.** Items 1, 4, and 7 above are the seeds for `multi-tenant-and-partner-api-threats.md` §§3-4 work. Item 2 is BOLA per `rest-api-design-threats.md` §1. Item 3 is `llm-and-generative-ai-threats.md` content. Item 6 is `webhook-security.md` §2. Item 8 is `ai-pipeline-threats.md` material. The pre-mortem maps directly to the reference files that drive the deeper work.

---

## 4. The architectural risk-register starter

A short table of the top 10-20 risks you can identify from the project documents alone, before talking to anyone. Each row:

| Field | Content |
|---|---|
| ID | R-001, R-002, ... |
| Risk | One-line description |
| Trust boundary affected | Which boundary from the DFD |
| Probability | Low / Med / High (initial estimate) |
| Impact | Low / Med / High |
| Mitigation candidate | The standard mitigation if one exists |
| Status | Open / Under review / Accepted / Mitigated |
| Owner | Named (after kickoff) |
| Notes | Context, references to other files |

The starter is intentionally incomplete — *most rows have empty owners*. The kickoff fills them. Filing the register at the start commits to *we will track risks*; the right answer to most rows will emerge in the next two weeks.

**A risk register is not a bug tracker.** Risks describe a potential problem (often without a known mitigation yet); bugs describe a specific problem with an owner and a fix. Risks promote to bugs when the mitigation is known and a fix is in scope. Risks may also close as accepted (see `security-risk-negotiation.md`) or as non-requirements.

---

## 5. The open-questions list

Every reading of project material produces questions. Write them down. They are the single most useful artefact you bring to the kickoff.

**Structure:**

```
Open questions — Project Hydra
Date: [kickoff date]

Architecture:
1. [Question]
2. ...

Data:
1. ...

Authentication and authorisation:
1. ...

Integrations:
1. ...

Operations:
1. ...

Compliance:
1. ...
```

**Worked example (lending platform):**

```
Architecture:
1. Is the customer-facing API and the partner ingest the same
   deployment or separate? If same, what protects partner endpoints
   from customers and vice versa?
2. What's the failure mode when Vendor A is down? Is there a
   queue-and-retry? Is there a manual override? Who sees the
   override?

Data:
1. What customer PII enters the LLM assistant's prompts? Is it
   redacted? What's OpenAI's data-handling commitment for this
   contract?
2. What's the data-retention policy on application records,
   audit logs, LLM conversations? Per regulation, per business
   requirement?
3. Where does the document-store data live? Encryption at rest?
   Encryption keys' lifecycle?

Authentication and authorisation:
4. Authentication for customers — passwords, passkeys, MFA?
   Account recovery flow?
5. Authentication for partners — API key, OAuth, mTLS? Per partner
   or shared?
6. Authentication for back-office staff — SSO, MFA, just-in-time
   elevation?
7. Authorisation model — RBAC, ABAC? Per-tenant filtering at the
   data layer?

Integrations:
8. Webhook signature scheme — HMAC-SHA256, JWS, or custom? Replay
   protection?
9. Vendor B (KYC) — what triggers KYC? What's stored from the
   response? How long?
10. Vendor C (OpenAI) — is content sent over an enterprise contract
    (no training data use) or default API (data may be used)?

Operations:
11. What's the SOC / incident-response operating model?
12. What's the regulator notification SLA if there's a breach?

Compliance:
13. Australian Privacy Act / APP 11 — what's the privacy impact
    assessment plan?
14. Is the lending product regulated under ASIC's Credit Act?
    What does that constrain?
```

**Bring the list to the kickoff.** Ask the top 5 in the room (see §8). Schedule follow-ups for the rest. By end of week 1, every question has an answer or a named owner who will produce the answer.

---

## 6. The engagement-model proposal

A one-page proposal for how appsec engages with the squads during the project. The kickoff is the moment to set expectations; without an engagement model, you become reactive and the squads stop engaging.

**Proposal structure (example):**

```
Engagement model — Project Hydra appsec

Cadence:
- Weekly: security stand-up (30 min) — appsec engineer + one
  rep per squad.
- Per sprint: threat-model refresh on the sprint's significant
  changes (60-minute MVTM per affected squad, per
  `time-pressured-threat-modelling.md`).
- Per integration point: seam review (60 min) before the
  integration is built (per `multi-squad-coordination.md` §3).
- Quarterly: system-level threat model review.

Channels:
- #project-hydra-security Slack channel for async questions.
- Bug tracker: every security finding is a bug with squad and
  severity tags.
- ADR repo: architectural decisions with security implications
  get an ADR (per `continuous-threat-modelling.md` §6).

Roles:
- Appsec engineer: maintains system-level threat model; chairs
  seam reviews; advises squads.
- Squad tech leads: own their squad's bugs; consume the
  threat-model output.
- Security champion (one per squad): runs the per-sprint MVTMs;
  escalates to appsec when needed.

Definition of done for security work:
- Filed bug in the tracker, owned by a named engineer.
- Fix or accept-and-document decision per `security-risk-
  negotiation.md`.
- Test case covers the regression.

What appsec does not do:
- Sign off on each individual story (the squad owns its
  Definition of Done).
- Block ships on its own authority (`security-risk-negotiation.md`
  §6 covers escalation when a block is warranted).
- Do the squads' threat modelling for them (Manifesto anti-pattern
  Hero Threat Modeler).
```

The proposal is a draft; the kickoff agrees or amends it. Once agreed, it's the operating contract for the project's security work.

---

## 7. The 1-page security one-pager

A one-page document for the PM, the engineering manager, and (often) leadership. The one-pager is the *boundary object* (per `architecting-for-success.md` §7) between appsec and the rest of the program.

**Structure (one page; concrete):**

```
Project Hydra — Security one-pager
Author: [you]    Date: [kickoff date]    Version: 0.1

What we're building (1 paragraph):
[Short description of the product.]

Sensitive things (bullet list, 3-7 items):
- Customer PII (names, addresses, financial info)
- Lending application records
- Partner credentials
- Audit logs (forensics value)
- LLM conversations
- Back-office user actions

Top risks (5-7 items):
[The top entries from the architectural risk register, §4.]

What we're doing about them (1-2 sentences each):
[For each risk above, one sentence on the planned approach.]

Open questions (3-5 items):
[The top items from the open-questions list, §5.]

Cadence:
[The engagement model from §6, compressed to a few lines.]

Security definition of done:
[The DoD from §6.]

Non-requirements (what we won't do, and why):
- [E.g. "We won't defend against a compromised back-office
   admin; admin actions are audited but a malicious admin can
   exfiltrate within their authorisation."]
- [E.g. "We won't run the LLM assistant on a self-hosted model
   for this release; the vendor (OpenAI) is in scope of the
   data-handling agreement."]

Escalation:
- Squad-internal: squad tech lead.
- Cross-squad: security architect.
- Program-level: [named program manager].
- Org-level: [named CISO / security director].
```

The one-pager is a living document; update it weekly. The version number matters (it tells the reader whether to re-read).

**Why one page.** The PM, the engineering manager, and leadership are reading three projects' worth of material; one page survives the inbox triage. A multi-page document doesn't.

---

## 8. Kickoff meeting — the 5 questions you ask in the room

The kickoff is shared time with the whole program. You get a small budget for security-specific discussion. Spend it on questions that *cannot* be answered later in writing — questions that need the room.

**The 5 questions (adapt to the project):**

1. **"What's the single most sensitive thing we're handling, and what's the worst outcome if it leaks?"** Forces the room to converge on the highest-stakes asset. Answers shape every other priority.
2. **"Who do we trust on the other side of every integration? What's the assumption — and what happens when it's wrong?"** Surfaces the trust-boundary problem. Often: "we trust the vendor"; follow-up: "what happens when the vendor is compromised?".
3. **"What's the regulatory overlay — Privacy Act, APP, industry-specific, jurisdictional?"** Especially in Australian contexts: APP 11 (security of personal information), ASIC obligations if financial, Notifiable Data Breaches scheme. Compliance shapes design.
4. **"What's the timeline for the first piece reaching production? Who's the first customer / partner that sees it?"** Tells you when *real* risk begins. A 6-week project that ships internally for 5 weeks before any external traffic has a different threat model from one that's externally reachable on day 1.
5. **"What's the escalation path when security and delivery conflict?"** Forces the room to name the person who decides when a security concern and a delivery date conflict. Without a named escalation, the conflict gets dropped on the floor.

A sixth question, time permitting: **"What threat-model artefacts do you want to see by end of week 1? End of week 2?"** Confirms the engagement model from §6.

**Don't ask in the room:**

- Long-tail technical detail (use the open-questions list and async channels).
- Implementation specifics that the squad lead can answer 1:1 (waste of the room).
- Anything you'll answer yourself (don't pretend to ask).
- *"Are we doing threat modelling?"* (the question signals you haven't read the room — they're doing it because you're there).

---

## 9. First-week checklist — what's stood up by Friday

By end of week 1, the following exist and are accessible to the program:

| Item | Status by Friday |
|---|---|
| First-cut system-level DFD | Updated after kickoff; published in the project wiki |
| Per-squad first-cut DFDs | At least one drafted per squad |
| Seam catalogue | Initial list of cross-squad seams published |
| Open-questions list | Every question has an owner; high-priority ones have answers |
| Architectural risk register | Started; top-10 entries have initial probability / impact / mitigation candidate |
| Pre-mortem artefact | Published; reviewed by the PM and engineering manager |
| Security one-pager | Published; reviewed by leadership |
| Engagement model | Agreed; #project-X-security Slack channel created; weekly security stand-up scheduled |
| Bug tracker | Project / component set up with security tag; first 3-5 bugs filed from pre-mortem items |
| ADR repo | Created if not present; the first ADR explains the engagement model |
| Security champion per squad | Identified; expectation set |
| Vendor / regulatory list | Captured: list of vendors with data-handling implications; list of regulations that apply |
| Critical-path 1-day or 4-hour TMs scheduled | At least one per squad scheduled for week 2 |

Friday afternoon retro: review the checklist. Anything red? Document why; replan the next week.

The first-week checklist is the proof — to yourself, to the program, to leadership — that *we have a security operating model now*. From here, the cadence in `continuous-threat-modelling.md` takes over.

---

## 10. Cross-references

- For the techniques every TM session uses, see `stride.md`, `attack-libraries.md`, and where applicable the domain files (`domain-*.md`, AI/ML, cloud-native, API).
- For the 60-minute / 4-hour / 1-day MVTM patterns (scheduled during week 1 and run in week 2), see `time-pressured-threat-modelling.md`.
- For the system-level threat-model-of-threat-models pattern and seam reviews (week 1 product), see `multi-squad-coordination.md`.
- For continuous TM in delivery (the cadence the engagement model implements from week 2 onwards), see `continuous-threat-modelling.md`.
- For PM / squad-lead negotiation (especially around non-requirements, accept-and-document), see `security-risk-negotiation.md`.
- For the Manifesto framing, SAMM and BSIMM context (what mature programmes look like in the longer term), see `threat-modelling-manifesto-and-maturity.md`.
- For DFD construction, see `stride.md` §3.
- For privacy-impact-assessment artefact patterns (a typical first-week deliverable when PII is in scope), see `privacy-techniques.md`.
- For Australian regulatory frame (APP, Privacy Act, NDB scheme), see `requirements-cookbook.md` §7; for the full AU privacy landscape and the OAIC PIA process (kickoff question 3 and the threshold assessment that belongs in week 1 when PII is in scope), see `australian-privacy-landscape.md` and `oaic-pia-process.md` §5. <!-- Audited 2026-09-16: cross-references added to the AU regulated-industry extension files, which post-date this file's original cross-reference list. -->
- For AI-assisted parallel coverage in the kickoff workshop (an LLM drafting candidate threats from the architecture description while the room draws the DFD), see `ai-assisted-threat-modelling.md` §6.1. <!-- Audited 2026-09-16: reciprocal cross-reference added to the ai-assisted-threat-modelling.md extension (authored 2026-05-26). -->
- For the four-questions framework that anchors every TM deliverable, see `SKILL.md` and `processing-and-validation.md`.
- For why the first-cut DFD even when wrong is the right move (boundary objects), see `architecting-for-success.md` §7.
- For organisational adoption foundations — assumed in place by the time you're at kickoff — see `organisational-adoption.md`.
