# Architecting for Success — Flow, Cognitive Load, and Artistry

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 19 ("Architecting for Success").

The other reference files focus on *what* to do. This one is about *how to make any of it work* — the human and structural factors that determine whether a threat-modelling session generates real value or becomes a chore people abandon. Read this when a session is dragging, when an organisation has tried threat modelling and given up, or when designing a process you want others to actually use.

## Table of contents

1. Flow and threat modelling
2. Stymieing people
3. Cognitive load
4. Creator blindness
5. Assets and attackers — revisited under flow
6. Knowing the participants
7. Boundary objects
8. The best is the enemy of the good
9. Closing perspectives — "the threat model has changed", on artistry

---

## 1. Flow and threat modelling

For the time-pressured restatement of flow concerns (60-minute / 4-hour / 1-day time-boxes; signals you're too fast / over-engineered), see `time-pressured-threat-modelling.md` §§2, 5-6. <!-- Audited 2026-05-20: sprint-pace extension cross-references verified; all targets exist. File content is structurally timeless (flow, cognitive load, creator blindness, boundary objects) and required no citation updates. -->

**Flow** (Mihaly Csíkszentmihályi, *Finding Flow*): the state of full immersion and energised participation in an activity. *"The person is fully immersed in what he or she is doing, characterised by a feeling of energised focus, full involvement, and success."*

Documented elements of flow:

1. The activity is intrinsically rewarding.
2. People become absorbed in the activity. ★
3. A loss of the feeling of self-consciousness. ★
4. Distorted sense of time.
5. A sense of personal control over the situation or activity. ★
6. Clear goals. ★
7. Concentrating and focusing.
8. Direct and immediate feedback. ★
9. Balance between ability level and challenge. ★

★ = elements Shostack has personally watched threat-modelling systems fail at, regularly or systematically.

**Flow is the most important test of a threat-modelling approach.** Without flow, threat modelling becomes a chore — and the activity drops out of engineering practice.

### The flow channel

Csíkszentmihályi's mental model:

```
            Anxiety
              A3        A4
                         (FLOW)
Challenges          (channel)
              A1
                         A2
                           Boredom

         Low  ─── Skills ───  High
```

A participant begins at **A1** with unfamiliar tasks. If challenge is too high relative to skill, they slip to **A3** (anxiety). Too low, **A2** (boredom). Balanced, **A4** (flow), where they learn and the boundary moves outward.

### Three aspects to align threat modelling with flow

- **Clear goals** — many approaches focus on a report or have no clear internal steps. Every system in this book provides explicit goals, exit criteria, and self-checks. (See `processing-and-validation.md` §2 — "filed bugs + agreed diagram".)
- **Direct and immediate feedback** — *is this a good threat? have we examined this sufficiently?* Tools like Microsoft's SDL TM Tool give instant feedback on diagrams. Demand the same of any tool you adopt.
- **Balance between ability and challenge** — match the technique to the audience. EoP card game is for beginners; STRIDE-per-Interaction is for experts. Selecting a technique above your skill is frustrating; below is dull.

### Deliberate practice and flow

Even expert threat modellers can find flow by setting **personal challenges** within each session: *the most elegant threat? the most impactful? the one that crystallises a requirement or non-requirement? the most ways one STRIDE letter can manifest? coaching a beginner?* This is the threat-modelling form of **deliberate practice** (Ericsson, 1993) — a focused task with a defined area to improve, recognised across many fields as the route to expertise.

---

## 2. Stymieing people

The opposite of flow. People stop because:
- The problem at hand is hard.
- They don't know where to start.
- The problem is too big.
- They don't know what success looks like.

When no one knows what success looks like, break the problem into smaller chunks; find a tractable starting point. *"Crawl before you walk"* applies.

### The "we didn't find anything interesting" variant

Sometimes threat modelling walks through many possibilities and surfaces few interesting threats. This doesn't feel good — but if skilled practitioners conduct it and still find little, you have **assurance** that the designers probably did a good job, explicitly or implicitly. Quiet sessions are not always failures.

---

## 3. Cognitive load

Cognitive load = information you're asking someone to hold in working memory at one time. When it's too high, people fall back to cheat sheets, slow drastically, or quietly switch to e-mail. **Cognitive load is a major inhibitor of flow.**

### Diagram-type cognitive load

- **Whiteboard sketches** — familiar to almost every software person. Smallest load.
- **Data-flow diagrams (DFDs) and swim-lane diagrams** — almost as familiar. Small load.
- **UML and formal notations** — more complex, less familiar (for most teams). Larger load.

Prefer DFDs and swim-lane diagrams *unless every team member is deeply familiar with UML*. UML is more expressive — but expressiveness only helps if the cognitive cost is being paid for value.

### Formal-system cognitive load

Notation systems demand that participants remember what `∩` means (hint: set union or intersection), or how to pronounce `φ`. Energy spent on this subtask distracts from the goal. There is no universal "good notation" — there is a notation that fits **these participants** working on **this problem**. Choose accordingly.

---

## 4. Creator blindness

The cognitive factors that make it hard to proofread your own writing or judge your own work-in-progress.

Building a non-trivial system fills available cognitive space with *making it work*. There is no room left for *how to attack it*. This is part of why Eric Raymond's *"all bugs are shallow with enough eyes"* applies — others see your bugs faster than you do, and security experts faster than non-experts.

Apply this to two artefacts:

- **Your software** — use structured techniques to draw yourself into looking at it from outside.
- **Your threat-modelling approach** — designers of new TM approaches are emotionally invested in their creation. Use structured experiments (see `experimental-approaches.md` §7) to compensate.

---

## 5. Assets and attackers — revisited

Both asset-centric and attacker-centric approaches stymie flow more than software-centric approaches do.

**Asset-centric** approaches require developers to focus on something other than the software they're building — taking them into unfamiliar space. The jargon *"everything in the diagram is an asset"* adds cognitive load just from the unfamiliar vocabulary.

**Attacker-centric** approaches require building a set of attackers as a sub-deliverable before threat-modelling can start. Appendix C catalogues (in `attackers-and-assets.md`) can reduce that work, but they don't eliminate it. The demand to *"think like an attacker"* (or "think like *this* attacker") is, as Ch. 18 puts it, like asking someone to think like a professional chef — stymieing for most.

Software-centric modelling using DFDs and STRIDE keeps developers in their comfortable cognitive territory and lets them find threats from there.

---

## 6. Knowing the participants

Match the technique to the people. Two major groups:

- **Those who want to develop deep threat-modelling expertise.**
- **Experts in other things** (Shostack used to say "non-experts" until he realised how dismissive that sounds) — people deeply skilled in something else who need basic familiarity with threat modelling.

Both are reasonable choices. *"Experts in other things"* should be expected to develop the same basic familiarity with threat modelling that a skilled software engineer has with version control — enough to participate competently in a design meeting and recognise the *"obvious"* threats themselves.

This frees deep TM experts to focus on the trickier, deeper threats — but it can be scary for security professionals because it threatens their self-identification ("I'm the magic guy who knows about security"). Those who lead the change become more valuable to their organisations.

Beyond the two groups, understand:
- **Domain familiarity** — Windows examples for a Windows team, unix examples for a unix team. Mismatched examples lose the audience.
- **Hierarchy** — designing for the technical leaders shapes how a process spreads.
- **Organisation culture** — consensus-heavy vs decisive; agile vs waterfall; regulated vs not.

---

## 7. Boundary objects

Originating example (Star, 1989): a museum exhibit about birds. Different expert groups (bird-watchers, evolutionary biologists, learning-design specialists) each had their own jargon, perspective, and sense of what made a bird interesting. The exhibit wasn't coming together. What helped was **having the actual bird in the room**. The bird became a *boundary object* — something every group could point at, around which their separate framings met.

In threat modelling, two by-design boundary objects:

- **Diagrams.** Developers and security people can both point at a line and ask *"right here, what data goes from foo to bar?"*. That data flow is the boundary object.
- **Bugs.** Developers and TM experts can both point at a bug in the tracker. The Microsoft SDL TM Tool has buttons that file bugs with one click and portrays threats as less complete if a bug hasn't been filed — encoding the boundary-object pattern in the workflow.

When designing any system passed between people with different skill sets, look for boundary objects at the start *and* end of the workflow.

---

## 8. The best is the enemy of the good

The sprint-pace restatement of this principle — the minimum-viable threat model that ships beats the perfect threat model that doesn't — is in `time-pressured-threat-modelling.md` §§1, 8 (heuristic 1).

Aspirations of perfect security lead to either not shipping or shipping without security.

Three patterns of failure:

- **Effort on a strong adversary distracts from weaker ones.** Memory-corruption mitigations are technically fascinating; social-engineering defences may be more impactful but less interesting. Don't trade the addressable for the deeply technical.
- **Security can be different against different adversaries.** Adversaries aren't always nested as a strict superset hierarchy. A technically weaker criminal may have higher risk tolerance than a technically stronger intelligence agency — so the criminal can do things the agency won't.
- **Threats can anchor in defender minds.** Privacy threats from smart meters dominate attention because they're complex and easily understood — while easier-to-execute, easier-to-defend privacy threats get less attention (Danezis, 2011).

### Worked example: the Predator drone

From Shachtman (*Wired*, 2012): the original Predator drone made the conscious decision to leave off cryptography for video downlinks. The Air Force was aware: *"the link characteristics of the baseline Predator system could be vulnerable to corruption of downlink data or hostile data insertions."* But: NSA-approved encryption was heavy; NSA required shielding and self-destruct mechanisms as a package. Application-compatibility concerns kept crypto off the platform for years afterward.

The threats are obvious via STRIDE — signal intercept (info disclosure), active jamming (DoS), corruption of downlinks (T and I), hostile data insertions (EoP). Standard mitigation is cryptography. The mistake was **requiring NSA-grade as a "package deal"** when publicly available cryptographic systems would have addressed the most critical threats in version 1, with stronger protection layered on later.

The lesson: ship the good. Layer the best.

---

## 9. Closing perspectives

### 9.1 "The threat model has changed"

Common claim. Worth unpacking. *"The threat model"* often means either *some set of threats everyone needs to worry about* or *the threats that matter enough to influence requirements*.

In the last 50 years, the first sense has been revolutionised at least twice (rise of personal computers; rise of the Internet) and arguably three times (extension of cheap computers and Internet to poor regions, shattering assumptions about attacker economics). Smaller, recent changes:

- **Criminal markets** — exploit-dev, phishing, account-draining sold as services. Attacker collaboration and efficiency rises.
- **Internet as a battlefield** — governments invest in sustained, persistent attacks. Some label it war, others espionage; it's probably something new.
- **Hacktivism** — coined 1996; the eagerness of people worldwide to pick up attack tools is new and different.

The other sense — *what valid requirements have changed* — is how many people use the phrase after major revelations. We knew in general terms that the Internet was monitored; the knowledge wasn't enough to motivate action. After Snowden, many *"the threat model has changed"* claims were really *"the valid requirements have changed"*.

Two complementary perspectives: *"all this has happened before, and all this will happen again"* (threats vary slowly, new threats are often slight variations) and *"attacks always get better"* (specific techniques compound). Both are right.

**When someone tells you the threat model has changed, understand the ways it has — and what that requires of you.**

### 9.2 On artistry

> *"If you have to ask what jazz is, you'll never know."* — Louis Armstrong

Many security experts learned threat modelling the way blues or jazz musicians learn — apprenticed to a master. The downside: it's hard to tell which parts of the master's style are essential and which are accidental.

The early parts of this book turn threat modelling into a mechanical exercise. **That is correct, intentional, and essential.** Truly excellent threat modelling is not achievable by anyone — anyone can pick up a camera and produce a JPEG; with technique, practice, and critique anyone can produce a decent picture; with all that *and talent*, a great picture.

The mechanical aspects of threat modelling are **necessary but not sufficient** for artistry. Dali had incredible technique behind his talent — he made the clock melt on canvas. Anyone can put a urinal in a room and call it art. Deep understanding of what makes a threat model good is part of greatness, and **technique is the needed foundation for artistry**.

**Should an organisation aim for process or artistry?** Hall and Johnson ("When Should a Process Be Art?", *Harvard Business Review*) — when a process has variable inputs and customers value distinctive outputs, an artistic process might be a good answer. Steinway pianos: each made with wood whose variation impacts the instrument. Threat modelling has varied inputs (requirements + software) and outputs that vary in what's most helpful — so it's a reasonable candidate for an artistic process **if your organisation can support one**.

The pattern: figure out where artistry is appropriate; build processes to support and judge the artistic work; periodically re-evaluate the balance.

---

## Universal heuristics this chapter supplies

- **Match technique to participant skill.** Match the audience; mismatched difficulty kills flow.
- **Cognitive load is a flow killer.** Prefer simple notation; introduce formalism only when you've earned the load.
- **Creator blindness is real.** Use structure to look at your own work afresh.
- **Boundary objects bridge disciplines.** Diagrams and bugs. Always look for boundary objects when designing cross-disciplinary work.
- **Best ≠ good.** Don't let perfect security be the enemy of shipping with reasonable security.
- **"The threat model has changed"** is sometimes a statement about threats, sometimes a statement about requirements. Distinguish them.
- **Technique is the foundation for artistry.** Don't try to skip to art.

---

## Cross-references

- For the elicitation techniques that fit flow well (STRIDE, EoP), see `stride.md` and `eop-card-deck.md`.
- For the process glue (filed bugs + agreed diagrams = done), see `processing-and-validation.md`.
- For *"think like an attacker"* and its limits — see `experimental-approaches.md` §6.2 and `attackers-and-assets.md`.
- For introducing threat modelling without overwhelming participants, see `organisational-adoption.md`.
- For the boundary-object role of the bug tracker, see `tools-catalogue.md`.
