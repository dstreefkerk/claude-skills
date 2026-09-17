# Organisational Adoption of Threat Modelling

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 17 ("Bringing Threat Modeling to Your Organization").

This file is for the case where you want to **introduce threat modelling at an organisation that doesn't do it**, or improve and scale existing practice. Earlier chapters can be applied by an individual; this one is about influencing the practices of a team.

## Table of contents

1. How to introduce threat modelling — sales mindset
2. Convincing individual contributors
3. Convincing management
4. Who does what — project management, prerequisites, deliverables, roles, group interaction, diversity
5. TM within a development life cycle — process issues, organisational issues, customisation
6. Overcoming objections — resource, value, plan

---

## 1. How to introduce threat modelling

For the day-to-day execution playbook (kickoff toolkit, sprint cadence, multi-squad coordination, negotiation with PMs) *after* adoption is happening, see the sprint-pace extension files: `time-pressured-threat-modelling.md`, `multi-squad-coordination.md`, `kickoff-and-first-week-deliverables.md`, `continuous-threat-modelling.md`, `security-risk-negotiation.md`, `threat-modelling-manifesto-and-maturity.md`. This file focuses on the structural introduction; those files focus on the lived practice. <!-- Audited 2026-05-20: cross-references to sprint-pace extension verified; all targets exist. -->

The goal must be **clear** and **concrete**. *"Run a threat-modelling exercise that finds a security bug we fix in the next release"* is a better goal than *"introduce threat modelling"*. A first deliverable becomes a milestone on the way to a larger goal (e.g. *"stop losing sales because of security concerns"*).

Convince two audiences:
- **Individual contributors** who will do the work.
- **Managers** who reward them.

Without both, adoption fails.

### Sales lessons applicable to threat modelling

Borrow from enterprise sales (not used-car sales):

- **Identify who signs off.** Likely a VP of R&D or similar.
- **Why will they sign off?** Fewer bugs, more secure products, competitive edge, fewer late-cycle security surprises.
- **What's their personal win?** Engineers gaining new skills, less energy spent on hard late-cycle security calls.
- **Have a champion.** Someone respected inside the org who can advise on decision-makers, organisational politics, and how each player gets both an *"organisational win"* and a *"personal win"*. A test lead at Windows said: *"I can't overstate how much having Larry's support for [this tool] helped us gain credibility in the development community. You should find a Larry equivalent... and make sure he is sold on evangelising the new process/tool."*

---

## 2. Convincing individual contributors

Start with **fun**. The Elevation of Privilege card game is well-suited to this. Print colour copies; pizza and beer rarely hurt. Fun keeps people engaged and may help overcome past poor experiences.

Fun is not enough. Provide a business reason to keep showing up:

- Good diagrams help people stay aligned with what's being built.
- Good security bugs are being found and fixed.
- A competitor is falling behind because they're cleaning up after a security failure.

### YAGNI — the universal pushback

*"You Ain't Gonna Need It"* — the agile pushback against bureaucratic process. YAGNI is reasonable as a stance against red tape — but the genuinely hard challenge: *the organisation hasn't gone out of business despite not threat modelling, so how do you convince anyone to invest now?*

Address YAGNI not by arguing back, but by **demonstrating value early**. Find one piece of architecture worth threat modelling and ship a real bug fix that came from it.

---

## 3. Convincing management

Management is, at core, *bringing people together to accomplish a task*. Management's job includes saying *no* to good ideas — you and your coworkers have dozens of good ideas every month, and a manager who says yes to all of them ships nothing.

Therefore, **come with a plan with proof points**.

A plan covers:
- What to do.
- Resources required.
- Expected value.
- Aligned with management's vocabulary so they spend zero translation effort.

Specifics to decide:
- Train everyone or a particular group?
- Stop development for a month for a comprehensive threat-modelling pass?
- Require a formal documented threat model per sprint?
- Bring in a consultant or training company?
- How much time from how many people?
- What impact compared to other security or feature work?
- What evidence supports the impact estimate?

The very first proof point is usually **buy-in from a co-worker** — proof that this isn't just one person's obsession.

---

## 4. Who does what

### 4.1 Threat modelling and project management

Threat modelling fits into normal project management. The output is **bugs** in your normal bug tracker (see `processing-and-validation.md`), making it visible to the standard machinery.

### 4.2 Prerequisites

Before threat modelling can run effectively, the team needs:
- A diagram (or willingness to draw one).
- People who know the software, the data flows, and ideally TM.
- Time blocked on calendars.
- A shared definition of *done* (filed bugs + agreed diagram — see `processing-and-validation.md`).
- A bug tracker.

### 4.3 Deliverables

The deliverables vary by maturity, but typically include:
- The diagram(s) — kept up to date.
- The threats list (tracked in tables — see `processing-and-validation.md` §5).
- The bugs filed in your bug tracker.
- The non-requirements and external security notes — what the system does *not* do.
- Test cases derived from the threats (see Ch. 10 in `processing-and-validation.md`).

### 4.4 Individual roles and responsibilities

Threat modelling needs:
- A **driver / moderator** to run the session.
- **Domain experts** on the system being modelled (developer, architect, designer).
- A **scribe** to capture threats, assumptions, and bugs.
- **Tester involvement** — testing is a natural ally; see `processing-and-validation.md` §12.

### 4.5 Group interaction

Decisions in group threat-modelling sessions can be by:
- Single decision-maker.
- Consensus.
- Voting.
- Delegated to subject expert.

Different decision modes suit different TM tasks. Choose explicitly. Overloading meeting goals and mixing decision models is a common failure pattern.

### 4.6 Diversity in threat modelling teams

**Threats live in the minds of analysts as much as in systems.** Different analysts find different threats. Build diverse teams to maximise threat coverage. Diversity in role, background, technical specialism, life experience.

---

## 5. Threat modelling within a development life cycle

### 5.1 Development process issues

Threat modelling fits **waterfall** (gates and checkpoints at the design phase) and **agile** (lighter, per-sprint or per-feature):

- **Waterfall** — threat modelling is a design-phase gate. Block on having a diagram, a threat list, and a mitigation strategy before code starts.
- **Agile** — threat model at the start of an epic or significant story; light per-sprint passes for new features. Don't try to threat-model every sprint of a long-running, low-change product; that produces empty rituals.
- **DevOps** — threat-modelling pull requests is reasonable when changes are architectural. Routine code changes don't need their own model.

**Testing and TM relate reciprocally** — threat modelling produces test cases; testing finds gaps in the threat model. See `processing-and-validation.md` §12.

### 5.2 Organisational issues

- **Training** — formal training for some, exposure-by-osmosis for others (the EoP card game does some of this).
- **Career ladders** — does the org have a security-architect track? If not, threat modelling may not promote anyone.
- **Interviewing** — interview for threat-modelling skill. Hires who can't think about what goes wrong won't carry the practice.

### 5.3 Customising a process for your organisation

There is no one-true-way. Adopt patterns from this book, adapt to your context, iterate. Three forces shape the customisation:
- Your **product** (web, embedded, cloud, ICS — see the `domain-*` files).
- Your **organisation's culture** (consensus-heavy vs decisive, agile vs waterfall, regulated vs not).
- Your **risk tolerance** (consumer app vs life-safety).

---

## 6. Overcoming objections

Three families: **resource objections**, **value objections**, **objections to the plan**. Each has standard counters.

### 6.1 Resource objections — too much input

#### "Too many people"

Maybe true. Or maybe a disguised value objection ("too many for the expected value"). Or a proof objection ("not enough evidence to invest this much").

→ Constrain your proposal. Start with a pilot of two or three people; expand on results.

#### "Too much work per person"

Senior people have 8-10 working hours and many properties to manage (security, privacy, usability, reliability, programmability, accessibility, internationalisation). Adding an hour per day on TM pushes other work aside.

→ Constrain time-per-person in the proposal. If you suggest cutting other tasks, expect pushback from whoever owns them.

#### "Too much busywork / YAGNI"

Older TM approaches often included busywork (entering a project description into a tool that already had the spec; listing all assumptions with no clear consumer).

→ For every activity or artefact in your proposal, show **who uses it later and how**. If you can't show that, drop the activity.

### 6.2 Value objections — too little output

#### "I've tried threat modelling..."

Many people have tried various approaches and got incredibly low value. **Respect this objection.** Listen — let them vent if they need to. Understand exactly what they did and where it broke down. Then distinguish your proposal.

Common mistakes that have soured people:
- Not training people in what you want them to do.
- Contradictory or confusing advice.
- Threat modelling when it's too late to fix anything.
- Condescending to people when they make mistakes.
- Focusing on process rather than results.

#### "We don't fix those bugs"

If your TM approach is producing many WONTFIXes, something is wrong. Either the approach finds bugs that don't matter, or the org sets the bar high. Diagnose:
- Are bugs about entities outside some boundary? Stop analysing there.
- Class of unfixable bugs? Document once, stop filing.
- One STRIDE type that's getting punted? Lower priority on that type until the org's appetite grows.
- Is a single individual making the call? Talk to them; understand their prioritisation.

#### "No one would ever do that"

Or its close relative *"Why would anyone do that?"* — less an objection to TM than to a specific bug being fixed.

→ Use the attacker catalogue in `attackers-and-assets.md` (especially Aucsmith's personas) to find someone who plausibly might *do that*. Or find a public instance of the same attack executed elsewhere. Then ask: *"If I can find you an example, will you agree to fix it?"* If they say no, the real objection isn't "who would do that" — it's "the fix is hard" or "this is a cherished feature".

### 6.3 Objections to the plan

Even a good investment proposal with good return can fail to be approved.

#### Timing

The org may already be running two security pilots; one may have just blown up; the budget was locked yesterday; a global recession just hit. Hard objections.

→ Ask *"when would be the right time to come back?"* and respect the answer.

#### Change

Changing individuals is hard; changing orgs is harder. Change requires adjustment of people, processes, and habits. People naturally resist change that isn't positive for them. If the org just went through a major or difficult change, appetite for more may be lacking.

→ Time the proposal for a stable period; or scope it small enough that it's not perceived as change.

#### Other security activity

A good proposal with good return may lose to another security investment with better return.

→ Adjust the investment or improve the return. Emphasise that **finding bugs early is cheaper than finding them late** — partly because you avoid dependencies on the bug, partly because the cheapest bugs to fix are the ones you head off before implementing. If you can show that TM would have prevented a class of bugs that continue to cause problems, that may be sufficient.

#### Quality of evidence

Proof points insufficient.

→ Ask what would suffice. Often: gather more local experience via a pilot, or run a documented test case on a recent product.

---

## Cross-references

- For the four-question framework and the elicitation building blocks, see `stride.md`, `attack-trees.md`, `attack-libraries.md`.
- For the per-team process glue (what to track, how to file bugs), see `processing-and-validation.md`.
- For the threat-modelling-as-flow concept that empowers tester involvement, see `processing-and-validation.md` §12.
- For attacker catalogues used in the *"no one would ever do that"* counter, see `attackers-and-assets.md`.
- For experimental approaches when the standard playbook doesn't fit (ML, business, kill chains), see `experimental-approaches.md`.
- For the psychological/cognitive forces that affect adoption — flow, cognitive load, creator blindness — see `architecting-for-success.md`.
