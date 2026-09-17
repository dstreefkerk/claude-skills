# Domain — Human Factors and Usability

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 15 ("Human Factors and Usability").

When threats involve people in the loop, security analysis must include the people. This file covers the three models of people, the **ceremony** framework that treats people as protocol nodes, the heuristics for finding human-factor threats, and the design patterns for kind-rather-than-wicked environments.

## Table of contents

1. Three models of people — behaviourist, cognitive science, heuristic
2. Models of software scenarios and diagramming
3. Electronic social engineering attacks
4. Threat elicitation — brainstorming, ceremonies, Ceremony Analysis Heuristics
5. Integrating usability into the four-stage framework
6. Myths that inhibit human factors work
7. Design patterns for good decisions
8. Design patterns for a kind learning environment — scamicry, good security advice, dark patterns and consent fatigue
9. UI tools — configuration, explicit warnings (NEAT / SPRUCE / Gold Bar)
10. Patterns that grab attention
11. Testing for human factors

---

## 1. Three models of people

Pick the model that fits the question. Each can produce useful threat-elicitation heuristics.

### 1.1 Behaviourist model

Pavlov's dogs. All observable behaviours are learned responses to stimuli. Useful for understanding **conditioning** in security ceremonies: if people are conditioned to dismiss a warning, your warning has been *trained out* of its effectiveness regardless of how cleverly worded it is.

Simple heuristic: *is this design wicked or kind?* What can you do to provide better feedback, more timely, more actionable?

### 1.2 Cognitive science model

Empirical, model-building approach. Two key models from cognitive science:

- **System 1 and System 2** (Kahneman). System 1 is fast and intuitive; System 2 is slow and deliberate. Security questions that demand careful reasoning need to invoke System 2 — and most UI choices fail to do so.
- **Reason's mistakes vs slips.** Mistakes are wrong decisions; slips are right decisions executed wrongly. Designing against slips is different from designing against mistakes.

### 1.3 Heuristic model

When you're not a trained cognitive scientist, and the others don't quite fit, heuristic models help. The most useful for threat modelling:

#### The Stajano–Wilson scam principles

From work with the BBC's *Real Hustle* (Stajano, 2011). Seven principles that can be inverted into elicitation prompts:

1. **Distraction Principle** — while we're distracted by what grabs our interest, hustlers can do anything to us and we won't notice.
2. **Social Compliance Principle** — society trains people not to question authority. Hustlers exploit this suspension of suspiciousness.
3. **Herd Principle** — even suspicious marks let their guard down when everyone around them appears to share the same risks. Safety in numbers? Not if they're all conspiring.
4. **Dishonesty Principle** — our own inner larceny hooks us. Once we've done something illegal, fraudsters can use it against us.
5. **Kindness Principle** — people are fundamentally nice and willing to help. Hustlers shamelessly take advantage.
6. **Need and Greed Principle** — our needs and desires make us vulnerable. Once hustlers know what we want, they manipulate.
7. **Time Principle** — under time pressure we use a different decision strategy involving less reasoning.

---

## 2. Models of software scenarios and diagramming

For ceremony analysis, augment normal data-flow diagrams with **swim lanes** — one lane per participant, including each human participant. The diagram now shows messages flowing between (human + machine) nodes, not just machine nodes. This makes it possible to see where information needed for a decision is available to the right node — and where it isn't.

Carl Ellison's HTTPS ceremony diagram (Ch. 15 Figure 15-3) is the canonical example.

---

## 3. Electronic social engineering attacks

Electronic versions of confidence tricks. Combined with computer access, they let attackers cause damage at scale. Key categories from Ch. 15:

- **Phishing** — spoofing identity to harvest credentials.
- **Pretexting** — fabricated scenario to manipulate a target.
- **Watering hole** — compromise a site the target visits.
- **Spear phishing** — targeted phishing using personal info.
- **Vishing** — voice phishing.
- **Baiting** — physical or digital lures (USB drops, "free" downloads).

The Stajano–Wilson principles apply directly to each of these.

---

## 4. Threat elicitation techniques

### 4.1 Brainstorming

The general models (§1) and scam catalogues feed brainstorming on people-in-the-loop scenarios. Useful but unstructured.

### 4.2 The Ceremony Approach

Created by Carl Ellison. A **ceremony** is *"an extension of the concept of network protocol, with human nodes alongside computer nodes."* Analyse the ceremony as you would analyse a network protocol — including the human nodes — and find threats at the human–machine boundary.

Three core observations:

- A ceremony is more than a UI — it includes everything from setup through use through termination (e.g. Alice sells Bob a computer is a ceremony in the trust-transfer sense).
- Human nodes are **not** equivalent to computer nodes. Pretending otherwise breaks the system.
- Automated analysis of human ceremony participants is unlikely; analysis depends on expert consideration.

### 4.3 Ceremony Analysis Heuristics

From Ellison's "Ceremony Design and Analysis" (2007), plus two additions:

**Missing information.** Does each node have the information it needs to act? In HTTPS the user is expected to know the server name (S) doesn't match the URL (A1) — but the warning message contains only the server name, not the URL. The designer asked the human to make a decision and didn't supply the information.

→ Be explicit about decisions humans must make, what information is needed, and display it early enough that the human won't anchor on something else, close enough to where it's needed that other information won't distract.

**Distracting information.** Each extra piece of info acts as a distractor and feeds confirmation bias. The "Signed by" address for a cryptographically signed e-mail appears as the fifth visible element below window title, From, To, CC, Subject — humans rarely look at element five.

**Unrealistic expectations.** Don't ask the human to perform a task they can't actually perform — e.g. comparing a 128-bit fingerprint.

**Unmotivated decisions.** Even if a human *can* perform the decision, they may not have the motivation. *"Click OK to continue working"* is universally clicked.

**Stajano-Wilson model.** Use as a review list — apply each of the seven principles to your ceremony and ask "how could this apply?".

**Kahneman, Reason, Behaviourism.** Apply the §1 models as elicitation lenses — "is this conditioned?", "does this require System 2?", "is this a mistake or a slip we're designing against?".

---

## 5. Integrating usability into the four-stage framework

Two integration points (developed by Brian Lounsberry, Eric Douglas, Rob Reeder, and Shostack):

- **Mitigation.** Extend "change the design / standard mitigation / custom mitigation / accept risk" with **transfer risk by asking the person**. This is the jumping-off point to Ch. 15's design-pattern toolkit.
- **Validation.** When a UI asks the person to make a security or privacy decision, validate it using ceremony-analysis heuristics and user testing.

This makes human-factors analysis a flow:

```
Model → Find threats → Address (with "Transfer risk?" branch to UI design) → Validate (with "User interface?" branch to user testing)
```

---

## 6. Myths that inhibit human factors work

All of these are wrong:

- *"Given a choice between security and dancing pigs, people will choose dancing pigs every time."* — So why are you making it a choice? Better framing: *given a choice between ignoring a warning they've clicked through a thousand times without ill effect and without entertainment, people will bypass the warning every time.*
- *"People don't care about security"* or *"People don't want to think about security."* Either may be true. People do care about **consequences** — cleaning out a virus, dealing with fraudulent charges.
- *"People just don't listen."* People do listen. They don't act on security advice because it's often bizarre, time-consuming, and ends with *"and you'll still be at risk."* Craft advice that works.
- *"My mum couldn't understand that."* Your mum is very smart — she raised you, you're reading this book, QED. Design systems your customers will understand.

The weakest link is **almost always a vulnerability in Internet-facing code**, not a user. Society trusts adults to drink alcohol, drive cars, and raise children. Is using a computer safely so much harder? If so, whose fault is that?

---

## 7. Design patterns for good decisions

Four high-level patterns:

### 7.1 Minimise what you ask of people

People aren't good at being state machines running programmes. The less asked of them, the fewer insecurities a ceremony creates. Default-secure; defer decisions; only escalate to the user when there is no safer fallback.

### 7.2 Conditioned-safe ceremonies

If users will be conditioned by repetition (and they will), make the conditioned response the **safe** one. Design so that the easy default action does the right thing.

### 7.3 Avoid urgency

Time pressure (Stajano–Wilson Time Principle) shifts users into System 1. If your ceremony creates artificial urgency ("you must respond in 4 hours!"), you're handing the attacker a tool.

### 7.4 Ensure a path to safety

When something goes wrong, the user must have a clear, easy route to safety — restore a bookmark, re-authenticate, undo. *"Restore your bookmark"* lumped together with a wall of confusing security advice teaches users to dismiss the wall.

---

## 8. Design patterns for a kind learning environment

A **kind** learning environment lets users learn correct security behaviour by ordinary experience. A **wicked** one trains them into vulnerability. Attackers want wicked environments; legitimate organisations should pursue kind ones.

### 8.1 Avoid scamicry

**Scamicry** — Shostack's coinage. An action by a legitimate organisation that's hard for a typical person to distinguish from an attacker's action. Example: a bank phoning a customer and demanding authentication info without giving the customer an easy way to call back to a verified number.

Common scamicry patterns to avoid:
- Marketing campaigns using third-party tracking domains (`example.com/bank/?campaign=123`) — users trained to trust the bank's domain can't apply that rule.
- Cold-call requests for authentication.
- Urgent ("call back in 4 hours") requests with no verifiable basis.
- E-mails containing only links and no useful identifying detail.

When your legitimate ceremony violates common security advice, **question the advice or change the ceremony**. From Stajano & Wilson: if users are expected to perform sanity checks rather than blindly follow orders, social protocols must allow *"challenging the authority"*; if users are expected to obey authority unquestioningly, those with authority must relieve them of liability when they obey a fraudster.

### 8.2 Properties of good security advice

Advice must be:

- **Realistic** — enables typical people to accomplish goals without inconvenience.
- **Durable** — remains true and relevant; not easily turned by attackers against your users.
- **Memorable** — sticks; easy to recall when needed.
- **Proven effective** — tested and shown to actually help.
- **Concise and consistent** — minimal, simple, consistent across contexts.

### 8.3 Dark patterns and consent fatigue

<!-- Audited 2026-05-20: section added per topic-additions.md §5. Regulatory and behavioural-economics literature has matured since 2014; ACCC, FTC, EDPB and the EU Digital Services Act all now provide canonical citations. -->

A **dark pattern** is a UI design that manipulates the user into a choice they would not otherwise make — pre-ticked consent boxes, "reject all" buttons hidden behind extra clicks, cancellation flows that take more steps than sign-up, urgency banners showing fake scarcity, confirmshaming ("No thanks, I don't want to save money"). Shostack's §8.1 scamicry sits next to this — the difference is that scamicry imitates an attacker's posture, while a dark pattern *is* an attacker's posture practised by a legitimate organisation against its own users.

Regulatory context (jurisdiction-specific — verify current status when designing):

- **EU Digital Services Act** (Regulation (EU) 2022/2065) prohibits dark patterns on online platforms.
- **EU GDPR Article 7** requires consent to be freely given, specific, informed, and unambiguous — implicitly ruling out pre-ticked boxes and bundled consent.
- **EDPB Guidelines 03/2022** on deceptive design patterns in social media interfaces.
- **ACCC** (Australia) has pursued enforcement against subscription-trap and pre-selected-add-on patterns. [Audit note 2026-09-16: the Australian Government's proposed general prohibition on unfair trading practices under the Australian Consumer Law (targeting subscription traps, drip pricing and manipulative design) could not be verified against Treasury/ACCC canonical pages at this audit; existing enforcement-based wording retained. Re-verify legislative status at next audit.]
- **FTC** (United States) has issued multiple enforcement actions and published a 2022 report on dark patterns.

**Consent fatigue** is the closely related phenomenon: users facing dozens of consent dialogs per day click through them without reading. The threat-modelling implication is that *consent obtained through fatigue is not meaningful consent*. If your system relies on consent as a control (privacy, data sharing, dangerous-action confirmation), and the consent dialog appears in a flow where the user has already dismissed a dozen similar ones, the control is failing in the field even when it appears to work in the lab.

Threat-modelling stance: when an organisation's own product employs a dark pattern, the **organisation is acting as an attacker against its user base**, with the additional disadvantage that users have no way to distinguish the organisation's manipulation from a third-party attack using the same techniques. Apply STRIDE to your own product's interaction design as part of the privacy and human-factors review.

For the privacy-side framing — Contextual Integrity, notice and consent design, data minimisation — see `privacy-techniques.md`. For Australian regulatory specifics see `australian-privacy-landscape.md`.

---

## 9. User interface tools and techniques

Ideal: address threats in a way that doesn't require the person to do anything. More reliable than even the most reliable person, and doesn't condition people to click through warnings. When that's not possible:

### 9.1 Configuration

Configuration includes all the ways a person makes a security decision about their system. Frame each configuration decision through **who / what / where / when / why / how**:

- **Who** can perform the configuration? Anyone? Admin? Specific roles?
- **What** is being configured? Defaults vs explicit allow/deny.
- **Where** is the configuration set? Per-app, per-machine, per-org.
- **When** is it set? Proactively or reactively?
- **Why** is the decision being made — is the user actually informed?
- **How** is the configuration set — UI, CLI, policy file?

Also consider: how can users see the **configuration of the system as a whole**? Without a holistic view, users get surprised by interactions between settings.

### 9.2 Explicit warnings — NEAT and SPRUCE

NEAT and SPRUCE are wallet-card mnemonics from Rob Reeder (Microsoft).

**NEAT** — ask yourself: is your security/privacy UX:

- **N**ecessary? Can you change the architecture to eliminate or defer this user decision?
- **E**xplained? Does your UX present all the information the user needs to make this decision? Have you followed SPRUCE?
- **A**ctionable? Have you determined a realistic set of steps the user can take to decide correctly?
- **T**ested? Have you checked your UX is effective for benign and malicious scenarios?

**SPRUCE** — what makes an effective warning:

- **S**ource — state who or what is asking the user to make a decision.
- **P**rocess — give the user actionable steps for a good decision.
- **R**isk — explain what bad result could happen.
- **U**nique knowledge user has — tell the user what information they bring to the decision.
- **C**hoices — list available options and clearly recommend one.
- **E**vidence — highlight information the user should factor in or exclude.

Cards are available as a free PDF from Microsoft (SDL Team, 2012). Why a wallet card? Usability. Reeder's review of warning research produced a 24-page document with 68 elements of advice — way too long for real programmers. NEAT + SPRUCE fits on a card.

### 9.3 The "Gold Bar" Pattern

A non-modal dialog bar across the top or bottom of a window combining warning, configuration, and sometimes other safety features. Common in Microsoft Office (Protected View) and browsers (Firefox notification bar, Chrome infobar).

**Advantages:**
- May eliminate the need for the user to decide at all (the doc renders read-only by default; no decision needed unless they want to edit).
- Delays decision-making to a point with more information.
- Replaces dialogs like *"While files from the Internet can be useful, this file type can potentially harm your computer — would you like to get your job done?"*

**Limits:**
- Subtle bars can be overlooked.
- Limited space for text.
- Mental-model mismatch — *"why is e-mail from my boss treated as untrusted?"* (because boss's computer might be infected; not obvious from the UI).
- Being subtle, fails to invoke System 2.

---

## 10. Patterns that grab attention

When you genuinely need the user in System 2:

- **Modal dialogs** — force the user to acknowledge before continuing. Overuse trains dismissal.
- **Speed bumps** — short forced delay before action proceeds.
- **Type confirmation** — require the user to type a phrase (e.g. "DELETE") rather than click a button.
- **Off-pattern colours and icons** — break visual habits.
- **Sequential exposure** — show information in a specific order, eliminating distractors.

Use sparingly. Every attention-grab teaches users to ignore the next one.

---

## 11. Testing for human factors

Test against **both benign and malicious** scenarios:

- **Benign scenarios** — real users completing real tasks. Do they understand? Do they make the safe choice when they intend to?
- **Malicious scenarios** — simulated attacker walks the user through an attack. Do they get fooled? At what point does the deception break down? If it doesn't break down, your UI failed.

### Ecological validity

Lab studies fail to reproduce real-world conditions. Real users are distracted, under time pressure, multitasking, and have stake in the outcome. Test in conditions as close to the field as ethics permit. Recruit users matching the actual user population, not the convenient population.

If lab studies show your warning is read 100% of the time but field deployments show it dismissed 99% of the time, the field result is the real result.

---

## Cross-references

- For ceremony-as-protocol formalism, see `stride.md` (which treats the same threats at the technical layer).
- For mitigations including NEAT-style warnings in the broader mitigation framework, see `mitigations.md`.
- For the user-acceptance mitigation pattern, see `risk-and-tradeoffs.md` §5.3.
- For the privacy-side analysis of human-facing decisions, see `privacy-techniques.md` (especially Contextual Integrity).
- For account-flow human factors (login failure messages, recovery), see `domain-accounts-identity.md`.
