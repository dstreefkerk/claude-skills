# Processing, Managing, and Validating Threats

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 7 ("Processing and Managing Threats") and Ch. 10 ("Validating That Threats Are Addressed").

This file is the process glue around the elicitation techniques. Ch. 7 tells you *when to start*, *where to start*, *how to dig deeper into mitigations*, and *how to track everything*. Ch. 10 tells you *how to test the mitigations*, *how to threat model acquired code*, and *when the threat model itself is done*.

## Table of contents

1. When to threat model
2. What to start and (plan to) end with
3. Where to start — top-down, then breadth-first
4. Digging deeper — order of mitigation, Playing Chess, Running from the Bear
5. Tracking with tables and lists
6. External Security Notes
7. Scenario-specific guidance — customer/vendor boundary, new technologies, API threat modelling
8. Testing threat mitigations
9. Penetration testing — where it fits and where it doesn't
10. Checking code you acquire
11. QA'ing the threat model itself
12. The reciprocal loop and the validation/transformation red flag

---

## 1. When to threat model

For the contemporary continuous-TM operating model — per-story TM (Autodesk CTM pattern), per-sprint cadence, per-PR triggers, re-modelling triggers, quarterly refresh — see `continuous-threat-modelling.md`. This section gives the foundational *when* — the continuous-TM file gives the cadence-shaped *how often*.

Three points in the lifecycle, each with different value:

- **At the start of a project.** Drawing trust boundaries early often improves the architecture. The output is a software model, a list of threats, and filed bugs.
- **As you work each feature.** Smaller, focused threat-model passes. Look deeply at threats to *this* feature and refresh your understanding of the broader model. Good time to work through second- and third-order threats (see §4).
- **Close to delivery.** Re-examine the model — does it still match what you built? Re-check the bugs — did anything slip through?

### Time management

There is no universal answer. Rules of thumb:
- **One hour** is enough to diagram and find threats against a "component" with an experienced moderator.
- **A few hours to a week** for end-to-end threat modelling of a small startup-sized system; longer if data sensitivity is high.
- **Four people working several months** has been required for diagramming the data flows of a large online service that grew to serve millions.

Familiarity with threat modelling and organisational culture both bend the curve. A meeting culture with nowhere to sit produces threat lists faster than a consensus-oriented culture exploring ideas — *which list is better is a separate and fascinating question.*

---

## 2. What to start and (plan to) end with

**Start with:** a diagram. Experienced modellers can begin without one but typically iterate into a diagram as they find threats.

**End with two testable states:**

1. You have filed bugs.
2. You have a diagram or diagrams that everyone agrees represents the system.

**How many bugs is enough?** A rough target if using DFD + STRIDE: about **five threats per diagram element**. The decomposed formula from Shostack (less practical but more precise):

```
(# of processes × 6) + (# of data flows × 3) + (# of data stores × 3.5)
+ (# of distinct external entities × 2)
```

Five-per-element gives roughly the same answer with less bookkeeping. Note this is "STRIDE", not "STRIDE-per-Element" or "STRIDE-per-Interaction" — the per-Element chart's checkmarks add up to about 5 per element on average.

---

## 3. Where to start

**Start from a diagram of the whole system, not from assets or attackers.** From there, examine trust boundaries.

### Top-down, not bottom-up

Bottom-up threat modelling — start with features, derive a system model from feature-level models — sounds reasonable but works badly. Bringing feature-level threat models together into a system view is very hard. **Always start from the highest-level view of the entire system you can construct.**

(Microsoft's mid-2000s explosion of bottom-up modelling was caused by SDL wording requiring "all new features" be threat modelled, plus a feature-team ownership model that pushed threat modelling into each team. Many of the resulting bottom-up models are now considered worthwhile; but many large product diagrams have since been built top-down and found genuinely useful — some so large they require a poster-sized sheet of paper.)

### Going breadth-first across one of three lists

Once you're in the top-down view, iterate breadth-first (not depth-first into one component). Three options for what to iterate across:

| Method | Sample question | Comment |
|---|---|---|
| **Trust boundaries** | "What can go wrong as foo comes across this trust boundary?" | Most likely to surface the highest-value threats. Start here if you have no preference — threats cluster at boundaries. |
| **Diagram elements** | "What can go wrong with this database file?" / "What can go wrong with the logs?" | Works well when many teams are collaborating. |
| **Threats** | "Where are the spoofing threats in this diagram?" / "Where are the tampering threats?" | Making the threat type the focus may help you find related threats. |

Don't let any one approach become a straitjacket. Capture threats as they emerge regardless of which list you're iterating.

---

## 4. Digging deeper into mitigations

Mitigations are not like other features — an attacker will rarely try to work around the **bold** button. Defences are different: attackers are looking for ways around your design choices.

### 4.1 The order of mitigation

Threats and mitigations come in layers. Worked example (a window in a house):

| Order | Threat | Mitigation |
|---|---|---|
| 1st | Window smashing | Reinforced glass |
| 2nd | Window smashing | Alarm |
| 3rd | Cut alarm wire | Heartbeat |
| 4th | Fake heartbeat | Cryptographic signal integrity |

**Address all first-order threats before second-order, all second-order before third-order.** Even with a perfect first-order methodology, time runs out — find threats breadth-first.

(The classic distraction: obsess over the window-smashing mitigation, forget to put a lock on the window, never notice the door key under the mat. Cover everything before going deep on anything.)

### 4.2 Playing Chess

Don't think of attacks and mitigations as static. There is a dynamic interplay. As you design each mitigation, ask **what an attacker could do once you deliver it**. How could they work around it? (Note: *what they *could* do*, not *what they will do* — *prediction is very difficult, especially about the future* — Niels Bohr.)

Attackers look for the **weakest link**. Start there. Experience and a repertoire of real attacks help; in the absence of repertoire, do a literature review (see `attack-libraries.md`).

Believing an attacker will stop because you mitigated one path is naive. The attacker can go anywhere in your system. **The attacker chooses; you must defend everywhere. This is not fair.**

### 4.3 Running from the Bear

Old joke: Alice and Bob hike, see an angry bear; Alice runs, Bob stops to put on running shoes. *"I don't need to outrun the bear, just you."* Don't fall for it as a security strategy:

- There is not exactly one bear. Active vulnerability researchers publish techniques and tools — many bears, eating Alice *and* Bob.
- Many attacks are now **automated and infinitely scalable** — *machine guns*.
- Modern behaviour-based advertising applied to malware distribution makes the next wave of social-engineering attacks worse.

If your iteration ends with *"we just have to run faster than the next target"*, your analysis is ending early.

### 4.4 Prioritising — chess vs cover everything

The advice "do the layers chess game" and "cover breadth-first" can feel contradictory. **Cover breadth-first first.** As you triage bugs and select mitigations, then consider chess and deeper variants. But cover both. Attackers with enough interest will find places where you didn't have enough time.

---

## 5. Tracking with tables and lists

Three ways to organise a threats table — pick one or experiment. All examples are excerpts from threat-modelling the Acme web/logic/database diagram (Ch. 7 Figure 7-1).

### 5.1 Indexed by diagram element

| Diagram element | Threat type | Threat | Bug ID and title |
|---|---|---|---|
| Data flow (4) web server to Biz Logic | Tampering | Add orders without payment checks | 4553 "need integrity controls on channel" |
|  | Information disclosure | Payment instruments in the clear | 4554 "need crypto" #PCI #p0 |
|  | Denial of service | Can we just accept all these inside the data centre? | 4555 "Check with Alice in IT if acceptable" |

**Validation:** if using STRIDE-per-Element, each process should have six threats, each data flow three, each external entity two, and each data store three or four (four if it's a log).

### 5.2 Indexed by threat type

| Threat | Diagram element | Threat | Bug ID and title |
|---|---|---|---|
| Tampering | Web browser (1) | Attacker modifies JavaScript order checker | 4556 "Add order-checking logic to the server" |
|  | Data flow (2) browser→server | Failure to use HTTPS | 4557 "Build unit tests..." |
|  | Web server | Someone who tampers with the web server can attack our customers | 4558 "Ensure all changes pulled from source control" |
|  | Web server | Web server can add items to orders | 4559 "Investigate moving controls to Biz Logic" |

Two entries for "web server" in the same threat is **fine** — don't let one entry in a cell stop you finding more threats against the same thing.

### 5.3 By order of discovery

The easiest to fill in, the hardest to validate (threats are jumbled).

| Threat | Diagram element | Threat | Bug ID |
|---|---|---|---|
| Tampering | Web browser (1) | Attacker modifies the JavaScript order checker | 4556 |

**Which to use?** New analysts: forms 1 or 2 for structure. Experienced analysts: form 3 because jumping around is natural.

### 5.4 Making assumptions

Track every assumption as you make it. Six columns:

| Assumption | Impact if wrong | Who to talk to | Who's following up | Follow-up by | Bug # |
|---|---|---|---|---|---|
| It's OK to ignore DoS within the data centre | Unhandled vulnerabilities | Alice | Bob | April 15 | 4555 |

The point isn't to write *all* assumptions in advance — that's pedantry. Write them *as they arise* and confirm them later. This is the documented version of the universal heuristic **assumption / impact if wrong / who can verify / who follows up / by when**.

---

## 6. External Security Notes

The Microsoft term. Two audiences, with different content:

### Notes for customers

Generally take the form *"we can't fix problem X."* The note is more acceptable if it's not a surprise — e.g. *"this product is not designed to defend against the system administrator."* These are better framed as **non-requirements** (see `requirements-cookbook.md`).

### Notes for API callers

Typically four types:

- **Our threat model is [description].** What the API author worries about.
- **Our code will only accept input that looks like [description].** The validation contract — at surface level, in tension with the Internet robustness principle *"be conservative in what you send, liberal in what you accept"* — but being liberal does not require foolishness. Ideally accompanied by unit tests.
- **Common mistakes in using our code include [description].** Two sides of the same coin:
  - We do *not* validate this property — callers must check it in their context.
  - Common mistakes our code can't address — if you see the same caller mistake repeatedly, **fix the API, not the documentation.**

If the notes to callers boil down to *"it is impossible to use this API without jumping through error-prone hoops"*, the API needs to change. Example: `strcpy` — eventual manual additions about safer use weren't enough, because the function was simply too hard to use correctly. Use `SafeStr*` on Windows, `strL*` on unix.

A defensible note: *"This API validates that the SignedDataBlob you pass in is signed by a valid root CA. You will still need to ensure the OrganizationName field matches the name in the URL, as you do not pass us the URL."*

### IETF RFC Security Considerations (an evolved example)

Modern RFCs structure security considerations as:

- What is in scope
- What is out of scope — and why
- Foreseeable threats the protocol is susceptible to
- Residual risk to users or operators
- Threats the protocol protects against
- Assumptions underlying security

(Per Rescorla, 2003.) Useful template for any "what we cover / what we don't" document.

---

## 7. Scenario-specific guidance

### 7.1 Customer/Vendor Trust Boundary

It is easy and wrong to assume that because someone runs your code they trust you, or that you can trust them. *"Acme.com isn't really an external entity..."* may be true, may be wrong. Customers may have audited your code; they may trust your org generally without wanting to expose their secrets. *You holding their secrets is a different security posture* — backups of their crypto keys put them at risk from subpoenas you can't reveal.

This applies to traditional installed software, and to the web. The other end of an HTTPS connection might not even be a browser; if it is, JavaScript may have been altered or a proxy may be modifying responses. **Pay attention to the trust boundary once your code has left your trust context.**

### 7.2 New technologies

Mobile, cloud, ICS, IoT — sometimes genuinely new threat categories, more often the same threats in new packaging. STRIDE in its mnemonic form helps skilled practitioners find threats early in new technologies.

**The single most important thing designers of new technologies can do is clearly define and communicate the trust relationships by drawing trust boundaries.** Communication, not just identification.

Worked example: the early-web trust model was browser-context | server-context, with HTTP carrying purely data (HTML, images). As JavaScript, Java, ActiveX, and Flash arrived, the model transformed — content from the server gained dramatically more access to the browser. This created two new threat categories:
- **Intra-page threats** — code from different servers attacks other information in the browser.
- **Escape threats** — code from the server influences the client computer outside the browser.

The transformation could have been more secure had boundaries been clearly drawn during the change.

### 7.3 Threat modelling an API

API threat models are mostly the same. Each API has a low-trust side. Local programs running at the same UID are not automatically equivalent (AppContainer on Windows, sandbox on macOS make this clearer). Across the Internet, each side treats the other as untrusted.

**Seven things the high-trust side of an API must do:**

1. **Perform all security checks inside the trust boundary.** The whole point of having a boundary is that the other side is untrusted. Pre-validation on the low-trust side is a usability feature, not a security feature.
2. **When reading, copy data in before validating for purpose.** The low side can change data under its control after you've checked it — this is a TOCTOU (Time Of Check, Time Of Use) failure. Copy into secured memory; validate; use without further reference to the low side's copy.
3. **Know what purpose the data will be put to, and validate that it matches.** An IPv4 address is four octets; an e-mail address... is best validated by sending mail to it (Celis, 2006). For pass-through APIs (raw socket listeners), document clearly that you're doing minimal validation.
4. **Ensure error messages enable troubleshooting without giving away secrets.** *"can't connect to server instance with username dba password dfug90845b4j"* — oops. Prefer: *"An error of type X occurred. This is instance Y in error log Z."* Better: include who to contact. *"Contact your system administrator"* alone is deeply frustrating.
5. **Document what security checks you perform, and what callers must perform.** Few APIs take unconstrained input. HTTP expects a verb, URL, version, headers. Old CGI bugs came from environment variables not always being unique.
6. **Cryptographic functions run in constant time.** Constant from the perspective of the low-trust side. Crypto keys (except public portions of asymmetric systems) must not be exposed to low.
7. **Handle the unique security demands of your API.** The previous six show up with great consistency; you're (hopefully) building this API for new value, which carries new risks. The "rogue insider" framing can help — *what could we do wrong with this?*

Look at similar/competitive APIs for security changes they've made (often undocumented as security changes).

---

## 8. Testing threat mitigations

Anything addressing a threat is subject to testing. Integrate into the existing test workflow.

### Test process integration

- For agile teams using TDD, develop **at least two tests per threat**: one that exploits the no-mitigation case, and at least one that attempts to bypass the mitigation.
- Tag bugs and tests with distinctive labels — e.g. `threatmodel` for threats, `tmtest` for the mitigation tests — so you can search later.
- High-risk threats first, especially the ones developers don't want to fix.
- Feed the threat list into test planning — it tends to generate an avalanche of tests.

### How to test a mitigation

Treat threats as bugs and apply heavy bug-testing technique. Set up a reproducer for the threat-trigger conditions; build a test that demonstrates whether the fix works. Manual or automated — manual is tempting when automation is hard, but these are bugs you really don't want to regress, so automate where you can.

**Vary what the mitigation depends on.** For an XSS bug detected by looking for `alert` in HTML, try `%61%6C%65%72%74%0A`. The XSS Cheat Sheet Calculator (Robert "RSnake" Hansen, on OWASP) generates many variants — use it to build the skill for your own.

Skills needed vary by threat: some test engineers are expert shell-coders, some are expert cryptographers, etc.

---

## 9. Penetration testing — where it fits and where it doesn't

Pen testing can supplement threat modelling. **You cannot test quality into a product.** All the testing in the world won't make a product great — it only finds defects. In the same way, **you can't test your product secure**. So **pen testing cannot replace threat modelling**.

Two flavours:

- **Black box** — testers get only the software. Explicit testing of how much effort it takes to gain understanding. Expensive.
- **Glass box** — testers get code, designs, and threat models, and use them to focus on the goals of the software and intentions of the developers. Cheaper, more productive.

If you use pen testing, **agree scope explicitly with the testers**. Ask in advance: if they come back with a list of SQL injections and XSS attacks, will you be happy? Either yes or no is fine. "I don't know" leaves you unhappy.

---

## 10. Checking code you acquire

Most products contain third-party components without explicit threat models. Apply the four-question framework to acquired code. Assume you cannot decompile or reverse engineer (if you can, you have more options).

### Constructing a software model

Even an architecture diagram from the vendor probably won't show trust boundaries. Construct what you need by enumerating:

- **Accounts and processes**
  - New accounts created
  - Running processes
  - Start-up processes
  - Invoked or spawned processes
- **Listening ports**
  - Sockets
  - RPC
  - Web
  - Local inter-process communication
- **Administrative interfaces**
  - Documented
  - Account recovery
  - Service personnel accounts
- **Web and database implementation**
- **Technical dependencies and platform information**
  - Changes to OS (for appliances / VMs)
  - Firewall rule changes
  - Permission changes
  - Auto-updater status
  - Unpatched vulnerabilities

For binaries: `ps`, `netstat`, `find -newer`, equivalent OS tools; Sysinternals' Autoruns on Windows for boot-time start paths. Recover docs for admin interfaces — and check for service/recovery backdoors (the *"forgot password"* path). For dependencies, search the U.S. National Vulnerability Database (or your local equivalent); test with nmap or Metasploit.

If you have source code: look for `setuid`, impersonation, `fork`, `exec`, `open`, `read`, especially `socket` and `listen` (and the many higher-level variants that implicitly listen). Source helps find extra login interfaces — but it requires more than just `grep`.

### Using the software model

Apply the techniques from `stride.md` / `attack-trees.md` / `attack-libraries.md`. For threats not mitigated to your satisfaction:

- Bring them to the producer (expect debate about correct requirements, fix trade-offs, and disagreements; some backwards vendors still threaten legal action, though this is less common).
- Look for an alternate package (easier earlier in the evaluation phase).
- Mitigate them yourself (operational mitigations from `mitigations.md` — most commonly "slap a firewall in front of it" and tunnel network traffic over SSL/SSH).
- If the producer is open source, expect *"we're accepting patches"*.

**Make this easier next time** by selecting components that come with operational security guides and threat-model documents.

For contemporary dependency-supply-chain depth (dependency confusion, typosquatting, hijacked maintainer accounts, ecosystem-specific patterns) see `dependency-and-registry-threats.md`. For container-image supply-chain threats (base-image trust, registry attacks, image signing with Sigstore cosign) see `container-supply-chain.md`. For frameworks that overlay this (SLSA v1.2 build provenance, NIST SSDF SP 800-218 v1.1 — v1.2 Initial Public Draft published December 2025, v1.1 remains the final standard — OpenSSF Scorecard v5.5.0, SBOM verification, in-toto attestations) see `supply-chain-frameworks.md`. <!-- Audited 2026-05-20: cross-references to CI/CD extension confirmed and expanded per topic-additions.md §8; framework versions noted. --> <!-- Audited 2026-09-16: SLSA v1.2 and Scorecard v5.5.0 confirmed current; SSDF v1.2 IPD (SP 800-218r1 ipd, 17 December 2025, comment period closed 30 January 2026) noted per csrc.nist.gov/pubs/sp/800/218/r1/ipd, retrieved 2026-09-16. -->

---

## 11. QA'ing the threat model itself

At some point you ship, deploy, or otherwise deliver. Close out the threat-model work with three checks:

- **Model/reality conformance.** Does the diagram still match what got built? If you did three major architecture revamps since the last DFD, the threat list may be irrelevant. Re-check on architectural redesign, major refactoring, and complex deployments (turning off a firewall during deployment changes the model substantially). If threat modelling drove redesign, close the loop — bring the people who made the changes into a room, have them explain the changes and the new security features. (Watch for security finding *new* threats against the new system — agree the meeting goal up front to avoid moving goalposts.)
- **Task and process completion.** For each threat: a strategy and a tactic. *Anything below a severity bar may not be worth tracking* — but state the bar. Good threat-modelling tools file a bug per threat; without one, file manually. Bugs go into the same machinery as other quality bugs so you can say *"we're done threat modelling that"*.
- **Bug checking.** As shipping approaches, review the mitigation test bugs. Use the `tmtest` tag. Unaddressed bugs get triaged with attention to gravity, either fixed or rolled to next revision.

---

## 12. The reciprocal loop and the validation/transformation red flag

**Threat modelling empowers testing; testing empowers threat modelling.** Developers naturally focus on making code *work*; thinking about what will go *wrong* is a cognitive shift many find hard. Testers think about what goes wrong by trade. If testing owns threat modelling, testers have a reason to be in architecture meetings — and to test early. If threat modelling drives early tester involvement, testers drive effective threat-modelling process.

### Red flag: "this input has been validated"

This claim should be a red flag. It is never completely true. Data is validated for a *purpose* — but for which purpose?

- `http://www.example.org/this/url/will/pwn/you` is a valid URL per RFC 1738 using a reserved-example domain.
- `adam+threat@example.org` is a valid e-mail address per RFC 822, but many web forms reject the `+` to harden against SQL injection. (And many filter out the apostrophe, annoying Irish people called O'Malley or O'Leary.)

Prefer the **filter and transform** approach: ensure input is ASCII; keep only a known-good set (A–Z, 0–9, allowed punctuation); transform bracketed strings into approved HTML strings. Filter-and-transform gives safety by design — attack code must pass through multiple bugs to succeed.

### Documenting assumptions

Do this **as you go**, not in advance. The advice to "document all assumptions" at the start leads to pedantic exercises like recording that you assume nobody discovers a polynomial-time factoring algorithm. Documenting as you go is constrained, easier, and useful to reviewers.

Test the assumptions: *"Could this ever not be true? What can I break if this is false, incomplete, or an overgeneralised?"*

---

---

## 13. Closing the loop — TM artefacts to operational defence

<!-- Audited 2026-05-26: §13 added per GitHub feature request #7 Part C. Closes the TM-to-detection-engineering bridge. -->

The skill's outputs are bugs and risk-acceptance forms. Modern DevSecOps closes the loop to **detection rules**, **validation tests**, and **runbooks** that sit in the operational defence stack. The "play chess" heuristic (§4.2 above) and the fourth question (*did we do a good job?*) imply this discipline; this section makes it explicit.

### 13.1 The discipline

For each significant threat surfaced by the TM, the artefact set should include some subset of:

- **A code change (mitigation).** The Shostack baseline. Where the threat is design-time-fixable, the TM produces a code change (or configuration change, or architecture change) that addresses it.
- **A detection rule.** Where the threat cannot be fully eliminated (residual risk; emergent behaviour; insider threat), a detection rule alerts when the threat materialises. Increasingly authored as **detection-as-code** — see §13.3.
- **An atomic test.** A test that exercises the attack so the team can confirm the mitigation works and the detection fires. See §13.4.
- **A runbook.** What an on-call engineer does when the detection fires. Reference to escalation, containment, evidence preservation, restoration.

Not every threat warrants all four. Apply risk severity (`risk-and-tradeoffs.md` §5 bug bar) and operational maturity to decide. For high-severity threats with imperfect mitigation, **all four** are the floor; the discipline that the team consistently produces them is what distinguishes a TM programme that closes the loop from one that ships shelfware.

### 13.2 Sigma — generic SIEM signature format

`github.com/SigmaHQ/sigma` and `sigmahq.io`. Sigma is the open YAML-based detection signature format for SIEMs (Splunk, Sentinel, Google Security Operations (formerly Chronicle), Elastic, Panther, Datadog, etc.). <!-- Audited 2026-09-16: light tool-name currency pass on §13 — Chronicle renamed Google Security Operations (Google SecOps) per docs.cloud.google.com/chronicle/docs; Microsoft 365 Defender renamed Microsoft Defender XDR per learn.microsoft.com/defender-xdr; Sigma, Panther, Atomic Red Team confirmed active. Retrieved 2026-09-16. --> Released by Florian Roth in 2017; the SigmaHQ rule repository contains 3,000+ community-maintained rules.

Key properties:

- **Format-agnostic.** Sigma rules are written once and converted to SIEM-native query language (KQL, SPL, ESQL, Carbon Black, Microsoft Defender XDR — formerly Microsoft 365 Defender) via tooling.
- **ATT&CK technique tags.** Sigma rules tag the ATT&CK technique they detect; this is the threading element to the TM. A threat in the TM that maps to an ATT&CK technique has a candidate Sigma rule already in the public catalogue, or the rule the team writes is taggable.
- **Severity and metadata.** Sigma rules include severity, known false positives, log source, and references — enough metadata to feed both the SIEM and the TM audit trail.

### 13.3 Detection-as-Code

The pattern: detection logic lives in a code repository, is reviewed and tested like code, deploys via CI/CD. Dominant platform-specific implementations:

- **Panther** — Python-defined rules, version-controlled, tested with unit tests.
- **Microsoft Sentinel Repositories** — Sentinel analytics rules as ARM templates / YAML in Git; deployed via GitHub Actions or Azure DevOps.
- **Splunk Content-as-Code** — ESCU and custom content delivered via Git.
- **Google Security Operations (formerly Chronicle) YARA-L 2.0** — Google's detection language; integration with Detection Engineering CI/CD patterns.
- **Snowflake / data-warehouse detection** — SQL-defined detections over native log telemetry.

The platform varies; the discipline (rules in Git; PR review; automated tests; CI/CD deploy) is the durable layer. Cross-reference `cicd-overview.md` for the pipeline pattern.

### 13.4 Atomic Red Team — validation that the detection fires

`github.com/redcanaryco/atomic-red-team`. Maintained by Red Canary. A catalogue of **atomic tests** — small, focused executions of specific ATT&CK techniques — that a team can run against their own environment to confirm:

- The detection rule fires.
- The mitigation either prevents the action (best case) or generates an alertable signal (acceptable case).
- The runbook completes within target time.

The pattern: a TM-identified threat that maps to an ATT&CK technique gets an Atomic Red Team test (or a custom test where no atomic exists); the test runs in CI / in a chaos-engineering cadence / in continuous-detection-validation pipelines.

### 13.5 The connection to "did we do a good job?"

A TM that produces bugs but no detection rules answers the second and third questions (*what can go wrong; what are we going to do about it*) but not the fourth (*did we do a good job*). Detection rules and atomic tests **close the fourth-question loop at runtime** — the team can demonstrate that the threats they identified are observable when they occur, and that their mitigations actually prevent the actions they were designed to prevent.

### 13.6 The "play chess, not solitaire" reinforcement

§4.2 above introduces the *play chess* heuristic: when you mitigate a threat, ask what the attacker does next. Detection-engineering operationalises this: the mitigation handles the initial action; the detection rule catches the attacker's *next* action (the move the chess metaphor names). The detection rule is the chess move two steps ahead — D3FEND defensive techniques (`d3fend-mitigation-mapping.md`) plus Sigma rules tagged with the corresponding ATT&CK techniques are the canonical pairing for this.

### 13.7 When this discipline applies and when it does not

- **Apply** when the engagement is a production system with an operational team, a SIEM, and an SOC capability. The bug-to-detection-to-runbook chain assumes there is a team to operate it.
- **Apply** when the engagement is at a maturity stage where detection engineering is part of the security programme (BSIMM AM activities, OWASP SAMM Threat Assessment stream 2 levels — see `threat-modelling-manifesto-and-maturity.md`).
- **Do not apply** at sprint pace where the team has not yet completed a baseline STRIDE pass. The bug bar (`risk-and-tradeoffs.md` §5) is the prerequisite layer; layering detection on top of an incomplete threat list is the wrong investment.
- **Do not apply** to systems that are pre-production or research-stage. The detection-engineering capability is a deployment-time concern.

---

## Cross-references

- For the elicitation building blocks driven by this process, see `stride.md`, `attack-trees.md`, `attack-libraries.md`.
- For the mitigations selected after threats are found, see `mitigations.md`.
- For the defensive-technique-keyed view of mitigations (D3FEND), see `d3fend-mitigation-mapping.md`. <!-- Audited 2026-05-26: D3FEND cross-reference added per GitHub feature request #7. -->
- For the risk strategies applied when no standard mitigation fits, see `risk-and-tradeoffs.md`.
- For organisation-wide adoption questions, see `organisational-adoption.md`.
- For NEAT-style user warnings around acceptance, see `domain-human-factors.md`.
- For requirements as a pre-emptive countermeasure (set requirements early to head off classes of threat), see `requirements-cookbook.md`.
- For continuous TM and TM-as-code patterns that pair with detection-as-code, see `continuous-threat-modelling.md`.
- For supply-chain frameworks (VEX, CSAF) that communicate the exploitability state of components — the input to per-CVE TM-to-detection workflows, see `supply-chain-frameworks.md` §§4a-4b.
