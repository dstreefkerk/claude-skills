# Risk Strategies and Trade-Offs

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 9 ("Trade-Offs When Addressing Threats").

For each identified threat the analyst makes one or more decisions: **what's the level of risk?**, **what do we want to do about it?**, **how are we going to do it?**. When a standard mitigation from `mitigations.md` will work, skip strategising and just apply it. Strategising is expensive — only invoke it when the easy path is closed.

## Table of contents

1. The five classic risk strategies (avoid / address / accept / transfer / ignore)
2. Selecting mitigations for risk management — change the design / standard tech / custom
3. Fuzzing is not a mitigation
4. Threat-specific prioritisation approaches — simple approaches (4.1), Bug Bar (4.2), cost estimation incl. Probability/Impact and FAIR (4.3)
5. Three forms of acceptance — risk / business / user
6. Arms races <!-- Audited 2026-09-16: table of contents realigned to the actual section headings (previously listed eight items against six sections); content unchanged. -->

---

## 1. The five classic risk strategies

There are **five** risk strategies, not four. The fifth is honest-to-goodness *ignore* — historically the de facto practice in information security.

### 1.1 Avoid the risk

Don't build the feature, or change the design so the risk disappears. *"A ship in the harbour is safe, but that is not what ships are for"* — taken to its logical conclusion, avoidance yields software that does nothing. Use sparingly, but use it when the reward genuinely doesn't justify the risk.

### 1.2 Address the risk

Make a design change (e.g. add cryptography) or apply an operational process. This is the bread-and-butter of `mitigations.md`.

### 1.3 Accept the risk

Decide to bear all the costs of the threat materialising. **Easier when you operate a service than when you ship a product.** You cannot accept risk on behalf of your customers — if a risk affects them, accepting it for them really means *transferring* it (1.4).

Acceptance is appropriate when probability is genuinely low or impact is minor. Before accepting:
- Reassess probability and impact — what would change them? ("do not use Panexa while pregnant or when you might become pregnant"). Reassessing is illuminating; not always *useful*.
- Ask: would you accept this risk for yourself if you couldn't hand it to someone else?
- Document the decision and the rationale. Microsoft, for instance, treats threats requiring unconstrained access to hardware as non-threats and publishes the rationale (Culp, 2013).

### 1.4 Transfer the risk

Push it onto customers or end users. Many products bundle some risk via terms of service, licensing agreements, or UI. **Disclose clearly** — undisclosed transfer is closer to deception than risk management.

### 1.5 Ignore the risk

For a long time the de facto strategy in information security, because measurement was hard and outcomes were secret. Becoming less viable: breach disclosure laws (multiple U.S. states, EU GDPR, Australian Notifiable Data Breaches scheme), general information security laws, sectoral laws, and public-company obligations all raise the cost of having ignored. Plus: any list of "problems we decided not to fix" is a magnet for plaintiff's attorneys, whistleblowers, accidental sharing, and discovery in legal action. **Don't write a list of ignored issues — write a list of *accepted* issues, with rationale.**

---

## 2. Selecting mitigations for risk management

The mitigation spectrum, ordered by increasing risk:

```
Change the design  →  Apply standard tech  →  Design a custom mitigation
( lowest risk )                                ( highest risk )
```

### 2.1 Change the design

Two patterns: **eliminate features to eliminate risk** (the limit case yields software that does nothing — usually not what's wanted), and **add features that reduce risk** (e.g. add authentication and authorisation).

Two strategies for change:
- **Iterative** — small changes, each shaving threats. Lower up-front cost, but can grow many iterations.
- **Comparative** — produce 2+ designs and pick. Higher up-front cost, often more cost-effective in practice (especially early), because it avoids exploration-by-iteration of obviously inferior branches.

**Worked example from Ch. 9** — sending one-time tokens (OTTs) to phones. Many places the token can leak: roaming systems, femtocells, Google Voice, iMessage. Three design variants address the IDs:
- `m1 = e_phone(nonce_n); m2 = nonce_n` — server encrypts a nonce to the phone's key; phone decrypts and returns the plaintext nonce.
- `m1 = nonce_phone; m2 = sign_phone(nonce_phone)` — server sends a nonce; phone signs it; server validates signature.
- `m1 = nonce_phone; m2 = hash_phone(nonce_phone)` — server sends a nonce; phone hashes it with a shared secret; server validates the hash.

(All are simplified; production systems also need timestamps, message addressing, etc. — see `case-studies.md`.)

**Second worked example** — adding a "lawful intercept" module to an e-mail system. By STRIDE-per-Element, two new data flows and a new process generate 12 additional threats (S/T/R/I/D/E on the process + T/I/D on each of the two new flows). By attacker-centred analysis, each authorised law-enforcement agency adds its employees and IT systems as threat vectors; and attackers are likely to attack the back-door feature specifically (the "Aurora" 2010 attacks on Google allegedly did). The back-door's confidentiality requirements may also exclude it from normal review and testing, reducing its quality. **Adding security features adds threats; comparative analysis makes the trade-off legible.**

### 2.2 Apply standard mitigation technologies

Three sub-categories:

- **Platform-provided** — running at a higher trust level than anything you can build; designed and scrutinised by the platform vendor; tested more intensively than you can justify; usually free or included in platform price. Default to these.
- **Developer-implemented** — almost all of these are feature development work (implement a crypto scheme; implement better logging; etc.). Where same org builds and operates, attack-detection-and-response also becomes available as a class — but information disclosure attacks rise in importance (they may give attackers your source or binary, enabling reliable exploit without triggering detection).
- **Operational** — administrators choosing among policy, procedural, and software defences. Software defences scale better and are more reliable than process controls; process controls cover a broader range of issues (effective change control catches many things). Firewalls are easier to manage at the edge; at the machine level there's less doubt about what a packet means.

**Standard mitigation is preferable because:** new approaches are easy to invent but very hard to verify. Phil Zimmerman tells of bringing his hand-rolled cipher (first PGP) to a cryptographers' lunch — "months of his painstaking work" were demolished over the meal. PGP switched to standard ciphers thereafter.

### 2.3 Design a custom mitigation

A fallback when standard approaches don't fit (e.g. 8-bit MCU that can't run RSA-2048 at acceptable speed). General guidelines:

- Write down the goal and the constraints clearly.
- Consider what will happen when it breaks, and especially what you will do to update it.
- Custom mitigations differ from non-security code in a critical way: **it's hard to see they're ineffective**. Database design mistakes show up in performance; crypto design mistakes are silent.
- Share your motivation and design *publicly*. NDA-locked review gets less useful feedback than open review. Pay for hostile review — hire experts to break it, or run a bounty.
- **Explain *what* you did separately from *why* you think it works.** Interleaving the two inhibits the free flow of attack ideas, the same way criticism shuts down a brainstorm.

---

## 3. Fuzzing is not a mitigation

Fuzzing — generating random input — is stunningly effective at finding bugs, especially in parsers that have never been fuzzed. **But fuzzing is not a way of mitigating threats; it is a way of testing mitigations.** Fuzzing will not make code secure. It helps you find bugs. As bugs get fixed, the *random-input* time-to-next-bug climbs; the *clever-human* time-to-next-bug doesn't change. So fuzzing's marginal value declines over a codebase's life.

Fuzzing belongs in the test plan, not the design.

### Design-time alternatives for safer parsing

1. **Design the format for safe parsing.** Avoid Turing-complete formats; avoid macros, loops, multiple encodings, or layered encapsulation. Simpler grammar = simpler parser = safer parser (Sassaman, 2013).
2. **Use a safer language than C.** Type safety and safer string handling matter.
3. **Use a state machine** when the format is fixed and you can't redefine it. *You may laugh at the idea of a state machine for HTML — but if you can't describe the grammar, good luck writing a safe parser for it.*
4. **Canonicalise early** — and run the input through canonicalisation until output matches input.

---

## 4. Threat-specific prioritisation approaches

### 4.1 Simple approaches

#### Wait and See

Sometimes works, often fails catastrophically. Differs from "ignore it" when the system is an internal network or a service that can be monitored. Bad for a gas tank; defensible for a website. Don't fall for **"the cheeseburger case"** (Wendy Nather, 2013): *"Doc, I'm gonna keep eating cheeseburgers until I have a heart attack. Then we'll deal with it."* That's not acceptance, it's denial.

For monitoring to support "wait and see", plan it. Four monitoring families:

- **Change detection** — anything outside the change-management process is a problem (Kim, 2006).
- **Signature attack detection** — useful before polymorphism became routine; less so now. The arms race against signature evaders is well-established.
- **Anomaly attack detection** — assumes "normal" is stable. Business change keeps reshaping "normal", and even "normal" has normal abnormalities (Friday audit run, end-of-quarter close). Per-anomaly human investigation grows expensive fast.
- **Impact detection** — when shipped product count doesn't match accounts receivable. *Example: a pen-tester ordered −3 copies of a book; the system credited his card for three books minus shipping, and a week later he received three copies. The shipping clerk had seen "−3", figured it was a bug, and sent the three books anyway.* Mature ops combine all four.

**Wait-and-see is not valid** when (1) there's a risk of injury or death, (2) you're shipping a product (especially physical), or (3) you don't have a response planned.

There's a related cousin to "wait and see" — the **ostrich**: "no one would ever do that". Best response: *"if I can give you an example where someone did exactly that, will you agree to fix it?"* That repertoire of known examples is one of the things experts have that beginners don't.

#### Easy Fixes First

For organisations new to threat modelling. **Pros**: any security fix is good; demonstrating actionable bug output helps the threat-modelling programme survive. **Cons**: the easy bugs may not be the *right* bugs; team members elsewhere may view the work as wasted. If you go this route, consult with the people doing the fixes, ensure they don't see it as busywork, and *plan to move to a more mature approach soon*.

### 4.2 Threat-ranking with a Bug Bar

The most effective simple prioritisation technique. A **bug bar** is a table of severity ratings tied to a shared understanding of impact (with examples). The "bar" — the severity above which bugs *must* be fixed — adjusts over the product lifecycle:

- Six months before shipping: medium-impact bugs get fixed.
- Day of shipping: only ship-stoppers; medium goes to a hotfix.

A version of the Microsoft SDL bug bar is available under a Creative Commons licence for use inside your organisation (Microsoft, 2012). Verify current URL.

**Side-note on DREAD (Discoverability, Reproducibility, Exploitability, Affected users, Damage):** an early Microsoft technique. *As of 2010, DREAD is no longer recommended by the Microsoft SDL team* — too subjective, produces odd results in many circumstances. Don't use DREAD; use a bug bar.

### 4.3 Cost estimation approaches

#### Probability / Impact assessments

Obvious idea, rare to implement effectively. The sticking point: information-security events are often caused by malice, not statistics. But insurance companies write theft insurance and stay solvent — over time, breach disclosure laws are growing the data needed to make probability estimates useful. You'll still need to estimate the *cost of mitigation* (Gordon, 2006), and almost no approaches help you do that.

Probability assessments are notoriously hard:
- Kryptonite bike locks: vulnerable to a Bic pen (Kahney, 2004).
- Facial recognition: defeated by a photograph of an authorised person (Nguyen, 2009).
- Fingerprint readers: defeated by gummy candy and laser printers (Matsumoto, 2002).
- Expensive equipment: graduate students often have access to million-dollar lab kit.
- Cost-benefit: a billion people live on under USD 1/day; stealing a few dollars is meaningful where Western cost models say it isn't.

#### FAIR — Factor Analysis of Information Risk

Jack Jones, developed when he was CSO of a large bank. Defines threat as *"anything (e.g. object, substance, human) that is capable of acting against an asset in a manner that can result in harm."* Defines risk as **loss-event frequency × probable loss magnitude**.

**Ten steps in four stages:**

**Stage 1: Identify scenario components**
1. Identify the asset at risk.
2. Identify the threat community under consideration.

**Stage 2: Evaluate loss event frequency**
3. Estimate the probable threat event frequency.
4. Estimate the threat capability.
5. Estimate control strength.
6. Derive vulnerability.
7. Derive loss event frequency.

**Stage 3: Estimate probable loss magnitude**
8. Estimate worst-case loss.
9. Estimate probable loss.

**Stage 4: Derive and articulate risk**
10. Derive and articulate risk.

The introductory whitepaper (Jones, 2006) is philosophical at the front; jump to page 64 for the concrete presentation.

**FAIR caveats:** without incident data, FAIR is a *repeatable* way to get the same results — but those results are hard to compare across systems. The opening steps are asset-centric and attacker-centric, implying a lot of per-asset work. FAIR provides example threat communities but doesn't address effort to analyse behaviours or risks of getting that wrong. **FAIR is probably the best of the quantification approaches. Use it where the organisation already relies on quantified risk assessment; otherwise a bug bar is often a better return on investment.**

**FAIR-CAM (2021).** Jack Jones's FAIR Controls Analytics Model extends FAIR with a "controls physiology" layer — three control categories (Loss Event Controls, Variance Controls, Decision Support Controls) and a map of control interdependencies for root-cause analysis of control failures. Use FAIR-CAM *after* a threat model has identified threats and proposed controls; FAIR-CAM scores the proposed controls' effectiveness against the loss-event chain. See `methodology-comparison.md` §5.2. <!-- Audited 2026-05-25: FAIR-CAM cross-reference added per GitHub feature request #2. -->

**Other quantitative variants** — for QTMM (STRIDE + attack trees + CVSS for cyber-physical systems) and the broader methodology-comparison context (PASTA, hTMM, Trike, VAST), see `methodology-comparison.md`.

---

## 5. Three forms of acceptance

For the sprint-pace negotiation playbook applying these forms under delivery pressure (non-negotiables list, risk-acceptance form pattern, escalation, disagree-and-commit), see `security-risk-negotiation.md`.

### 5.1 Risk acceptance

Plain acceptance: take the cost if the threat materialises. Best for low probability or low impact. Cannot be applied on behalf of users.

### 5.2 Business acceptance

When the organisation builds software for its own use. *Caveat:* personal data triggers a thicket of laws (Australia's Privacy Act 1988; EU's GDPR; CCPA; sectoral rules) that constrain acceptance. Even outside legal duty, losing customer data may enable competitors to market to your customers, upset your customers, and damage your reputation.

**Fitness for purpose** — a legal term meaning "good enough to do the job it's intended to serve". If you sell software with the expectation it connects to the Internet, there's a reasonable expectation it's secure enough for that. Medical use, critical infrastructure, and similar add substantial extra expectations. *Silent risk acceptance is not available in those contexts* — communicate the decision to customers.

### 5.3 User acceptance

When the developer or systems administrator can't decide for the user. Example: there might be a business reason to visit a site normally off-limits (an investment bank's analyst meeting Playboy's CEO to discuss her stock — she demos the new digital line of business). There may be a reason to keep a virus on a system. Or the user wants to accept a risk that's "obviously" a security error.

If you warn the user, follow **NEAT**: **N**ecessary, **E**xplanatory, **A**ctionable, **T**ested. Covered in detail in `domain-human-factors.md` (Ch. 15).

Two-way authentication: when the system authenticates the user, also surface what's *different* since last time the user authenticated, walking them through evaluating it.

---

## 6. Arms races

An arms race describes the predictable cycle in which attackers and defenders take alternating steps that leave both poorer and approximately where they started. Classic example: signature-driven anti-virus — only as good as its latest update; always a window where new viruses aren't covered.

**Why arms races happen:** some factor makes a *perfect* defence hard. Bolting on defences that block only what viruses do is nearly impossible — commercial OSes support a wide variety of legitimate behaviour that overlaps with malicious behaviour. Heuristic AV modules have high false-positive rates. Allow-listing programmes works as a defence but is highly inhibitory to normal use.

**If you must play:** it is an economic game. Minimise your cost; maximise your profit; maximise your opponent's cost; minimise their profit. Two related strategies:

- **Last-mover advantage** (Paul Kocher, 2006): design moves to flummox the other side. Obfuscation and anti-debugging here pay dividends. Build for forward-roll to a new configuration when attackers break the current one.
- **Bag of tricks**: pre-coded, pre-tested alternative configurations ready to deploy. When the attacker breaks your current scheme, deploy something from the bag. DRM is the canonical example.

---

## Cross-references

- For the standard mitigations (preferred over custom), see `mitigations.md`.
- For the testing of mitigations and how validation feeds back into the model, see `processing-and-validation.md` (Ch. 10).
- For NEAT and user-acceptance warnings, see `domain-human-factors.md`.
- For business-acceptance constraints (regulatory frames, Australian Privacy Act, GDPR, sectoral), see `requirements-cookbook.md` and `privacy-techniques.md`.
- For the worked OTT case study, see `case-studies.md`.
