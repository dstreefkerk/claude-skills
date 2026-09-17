# Experimental Approaches

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 18 ("Experimental Approaches").

The current four-question framework with STRIDE and DFDs is sufficient for many practitioners to find real threats. It is **not** the pinnacle. New approaches are emerging — some plug into the four-question framework like Lego blocks, others use different metaphors entirely. This file is a quick reference for the experimental approaches in Ch. 18, plus a warning catalogue of *threats to threat modelling itself*.

## Table of contents

1. Looking in the seams — intersystem review
2. Operational threat models — FlipIT, Kill chains, Threat Genomics
3. The "Broad Street" taxonomy
4. Adversarial machine learning
5. Threat modelling a business (non-software)
6. Threats to threat-modelling approaches — dangerous deliverables, assumption-enumeration, dangerous approaches
7. How to experiment

---

## 1. Looking in the seams

Find threats by bringing teams together to discuss their software's design and using their *disagreements* as the basis for investigation. The premise: if two teams have different perspectives on how their software works, the software has seams an attacker can use.

Microsoft's **intersystem review** methodology builds on DFDs and STRIDE. Generalisable steps (adapted from Marshall, 2013):

1. **Product group documents data received from other products:**
   - For what purpose(s) is data validated?
   - What use cases are known not to be supported?
   - Is there an assumption that the receiver will perform specific validation? Documented?
   - Storage, security, validation concerns for inbound data?
   - Edge cases developers and testers are concerned about?
2. **Product group documents data sent to other products:**
   - What promises does the product make about content / format / integrity / trustworthiness?
   - What purposes is the data suitable for?
   - What validation is the recipient expected to perform? Where documented?
   - Privacy / data-protection expectations?
   - Edge cases?
3. **Create a system model** including each system and the trust boundaries. Imperfect is fine — imperfection provokes discussion.
4. **Cross-system group meets in person.** Agenda:
   - Explain goals if participants are new.
   - Walk through diagrams and per-component scenarios.
   - Document design, coding, testing assumptions on inbound data — check them outside the meeting.
   - Deep-dive on edge cases, especially error handling and recovery.
   - Review prior security bugs specific to services / interfaces at trust boundaries.

Pre-define a **decision model** for bugs identified during the meeting — especially important if participants might demand bugs be filed in others' code (or if seams cross organisational lines). Assign a note-taker or record the meeting.

---

## 2. Operational threat models

### 2.1 FlipIT

Two-player game (Juels, Rivest, et al.). Each player wants to control an IT system as long as possible. At any time, at some cost, a player can check whether they control the system; if not, take control. Whoever controls the system earns points (score hidden until end). More Prisoner's Dilemma than Monopoly.

A model of an IT system and an intruder, each trying to control at minimum cost. The authors used FlipIT to show how password changes can be made more secure at lower cost. Listed as experimental because so far only the authors have used it to find new insights. Integration with other approaches is not yet clear.

Online demo (Bowers, 2012) — try it for the intuition.

### 2.2 Kill chains

From the U.S. Air Force. Most attacks are not a single take-over; there's a **chain of events**. Understanding the chain gives defenders multiple interference points.

**LM kill chain** (Hutchins et al. at Lockheed Martin, 2011) — seven attacker phases:

1. **Reconnaissance** — research, identification, selection of targets.
2. **Weaponisation** — combining an exploit and remote-access tool into a deliverable package.
3. **Delivery** — getting the package to the target. Most common observed channels: e-mail, websites, USB media.
4. **Exploitation** — triggering intruder code, often via OS or application vulnerability.
5. **Installation** — installing the remote-access tool on the targeted system.
6. **Command and Control (C2)** — establishing a communications channel.
7. **Actions on Objectives** — the actual work motivating the attack.

LM also offers a **Courses of Action matrix** — for each phase, what defenders can do across the six U.S. military information-operations actions: **detect / deny / disrupt / degrade / deceive / destroy**. Examples per phase:

| Phase | Detect | Deny | Disrupt | Degrade | Deceive | Destroy |
|---|---|---|---|---|---|---|
| Recon | Web analytics | Firewall ACL | | | | |
| Weaponise | NIDS | NIPS | | | | |
| Deliver | Vigilant user | Proxy filter | In-line AV | Queuing | | |
| Exploit | HIDS | Patch | DEP | | | |
| Install | HIDS | chroot jail | AV | | | |
| C2 | NIDS | Firewall ACL | NIPS | Tarpit | DNS redirect | |
| Actions on Objectives | Audit log | | | Quality of service | Honeypot | |

The kill-chain frame supports **indicator-driven defence** — atomic, computed, and behavioural indicators that can lead defenders earlier and later in the chain, and that may show multiple intrusions came from the same attacker.

### 2.3 Threat Genomics

Espenschied & Gunn (Microsoft, 2012). Models the **detectable changes** that attackers introduce, rather than the operational steps of the LM model. A **threat sequence** is a set of state transitions over time:

- Reconnaissance
- Commencement
- Entry
- Foothold
- Lateral movement
- Acquired control
- Acquired target
- Implement / execute
- Conceal and maintain
- Withdraw

States are **not strictly sequential** and not all required (in contrast to LM). An attack that installs a RAT may collapse entry and foothold. Reconnaissance or lateral movement may not happen at all.

**Sits above** OpenIOC, STIX, etc. — its goal is moving analysts away from interpreting individual indicators toward interpreting correlations *between* sequences. Different attackers can be distinguished by the shape of their sequence graphs.

Useful as a data-source coverage analysis: graph rows = data sources, columns = transitions, mark where each row helps detect each transition. Missing columns prompt: *"should we detect this transition? what data source would tell us?"*. Rows that match no column prompt: *"what is this defensive technology for?"*.

---

## 3. The "Broad Street" Taxonomy

Named after Dr John Snow's 1854 identification of the Broad Street pump as the source of London cholera. Shostack's taxonomy of how computers are actually compromised for malware installations.

**What Broad Street is:** a model focused on malware install paths, with proven impact on incident root-cause analysis. Drove an update to AutoPlay shipped via Windows Update.

**What it is *not*:**
- Not a complete model of compromise (excludes credential-theft starts).
- Not a complete model of malware-arrival (excludes malware installed by other malware).
- Not for software-development threat modelling — too coarse to be useful to most developers.

Conceptual frame (the taxonomy is a flowchart of categorising questions — see Ch. 18 Figure 18-3):
1. **User interaction?** If no one is logged in, can the attack work?
2. **Deception?** Was the user fooled?
3. **User intent to run?** Did they think they were running the program?
4. **'Sploit used?** Was a software exploit involved?
5. **Configuration available?** Could the attack be prevented by a configuration choice?
6. **Software installed?** Was an external software install required?
7. **Bespoke or off-the-shelf?** Was the vulnerable software custom or COTS / FOSS?

Each path through the flowchart yields a label — *socially-engineered vulnerability*, *user-interaction vulnerability*, *classic vulnerability*, *zero-day*, *update available*, *update long available*, *autorun (USB/removable)*, *autorun (network/mapped drive)*, *file infecting*, *password brute force*, *Office macros*, *opt-in botnet*, *misuse of authZ access*, etc.

---

## 4. Adversarial machine learning

ML systems can be attacked in ways unique to ML:

- **Evasion** — input crafted to be misclassified at inference time.
- **Poisoning** — training data altered to corrupt the model.
- **Model inversion** — recovering training data from a deployed model.
- **Membership inference** — determining whether a specific record was in the training set.
- **Model extraction** — querying the deployed model enough to reconstruct it.

The discipline has grown significantly since Ch. 18 was written. Relevance to threat modelling: standard STRIDE on the ML pipeline (training data store, training process, inference process, model store, prediction flow) plus these ML-specific threats.

**Limits:** evasion against ML is an arms race; poisoning detection is hard; differential privacy on training mitigates membership inference but at accuracy cost.

<!-- Audited 2026-05-20: cross-reference added to AI/ML extension. Adversarial ML, LLM-specific threats, MITRE ATLAS v5.6.0, OWASP LLM Top 10 2025, and current guidance now have a dedicated treatment in the extension. -->

**For modern depth**, see the AI/ML extension: `ai-ml-overview.md` (routing), `adversarial-ml-attacks.md` (the five attack classes above in detail, with current research and case studies), `llm-and-generative-ai-threats.md` (LLM-specific threats including prompt injection, jailbreaking, system-prompt leakage), `mitre-atlas.md` (MITRE ATLAS v2026.09 — 16 tactics, AI-specific extensions to ATT&CK; ATLAS now uses calendar versioning and releases monthly), `agentic-ai-threats.md` (tool-use, computer-use, agentic escapes), `ai-pipeline-threats.md` (the pipeline view extended with current MLOps surface), `ai-mitigations.md`, and `ai-case-studies.md`. The OWASP Top 10 for LLM Applications 2026 (released 3 August 2026) categorises the current consensus on LLM application risks. <!-- Audited 2026-09-16: ATLAS v5.6.0 → v2026.09 (released 2026-09-15; versioning scheme changed to YYYY.MM) per github.com/mitre-atlas/atlas-data; OWASP LLM Top 10 2025 → 2026 edition per genai.owasp.org/resource/owasp-genai-llm-top-10-2026/, retrieved 2026-09-16. -->

---

## 5. Threat modelling a business

Threat modelling beyond software — applies to businesses, processes, supply chains, organisational designs, regulatory regimes. Treat the business as the "system":

- **Diagram the business** — actors, money flows, information flows, regulatory dependencies.
- **Find threats** — STRIDE adapts (e.g. spoofing a vendor invoice; tampering with the books; repudiating a transaction; information disclosure of customer lists; DoS via supply chain disruption; EoP via shadow-IT).
- **Address** — controls, audits, separation of duties, insurance.
- **Validate** — internal audit, external audit, tabletop exercises.

The Ch. 4 fraud attack tree (`attack-trees.md` §4) is a worked example of business threat modelling.

---

## 6. Threats *to* threat modelling approaches

### 6.1 Dangerous deliverables

Two outputs that tend to lead to failure:

**Enumerate all assumptions.** Common advice; full of fail. Reasons:
- *Impossible.* "I assume readers of this book speak English" — within that are assumptions about reading vs listening, translation, what English even is. You can't enumerate all of them.
- *Unbounded and unscoped.* If everything is an assumption, where do you stop?
- *Highly stymieing.* Asking analysts to start by enumerating assumptions stops them from getting started at all.

What *does* work: track assumptions **as you discover them**, in the natural flow of work (see `processing-and-validation.md` §5.4). Assumptions falling between the cracks of teams' models are responsible for many real bugs.

**Threat-model reports.** Threat modelling done by consultants produces reports (because consultants deliver reports). Customers turn reports into bugs — or, more commonly, into shelfware. A report is not in itself bad — a good analysis can inform requirements, help engineers think, feed test plans. A good analysis turns threats into *stories* (attacker on one side, you on the other) so they stay close to mind while code is being written.

### 6.2 Dangerous approaches

Approaches with a track record of failure:

- **Cargo culting** (Feynman) — going through the motions, completing steps by rote. People build runways and wait for planes. If you don't understand why a step is present, **eliminate it** and see if what remains still gives value.
- **The kitchen sink** — combining approaches because no one wants to leave out their favourite bit or no one is empowered to make decisions stick. Effort is wasted; momentum toward fixing real problems is lost.
- **"Think like an attacker"** — common advice, easy to repeat without thinking. Telling most people to think like an attacker is like telling them to think like a professional chef — most have no idea how. If you ask people to do this, *provide supports* (lists of attacker goals, techniques, the personas in `attackers-and-assets.md`). Useful as an exhortation to get into the right mood; not useful as a method.
- **"You're never done threat modelling"** — security people love saying this. Few better ways to ensure threat modelling is never included in a project plan. If you can't schedule the work, can't describe a deliverable that fits a delivery checklist, threat modelling is unlikely to be an essential part of delivery.
- **"This is the way to threat model"** — the belief that there's one right way. One outgrowth is the "stew" model — throw in whatever appeals. Good advice on threat modelling includes the context in which an approach is meant to be used, prerequisites, skills, deliverables, and how those deliverables are expected to be used.
- **"The way *I* threat model is..."** — every approach has advocates who have used it successfully; that doesn't mean it scales beyond its inventor. The book's goal is approaches that scale.
- **"Security has to be about protecting assets"** — true at one level; if you have no assets, don't invest in threat modelling. But asset-centric modelling is hard for boxed software (the deployment context isn't known) and the asset question isn't always answerable at the time TM should happen. *"What gives meaning to your life?"* is an important question, but starting every project with it would mean shipping nothing.

---

## 7. How to experiment

If you understand what you want to make better and what has failed before, you can experiment toward improvement.

The discipline:

1. **Define a problem.** Specific, scoped. *"Threat modelling is too hard"* is not a problem. *"Threat modelling sessions for our microservices team produce diagrams nobody updates"* is.
2. **Find aspects to measure.** Diagrams committed to source control? Bugs filed per session? Bugs fixed per session? Time per session? Participant survey responses?
3. **Measure those things** — baseline.
4. **Introduce a change.** Just one. Multiple changes confound attribution.
5. **Measure again.**
6. **Study your results.**

Iterate. Publish what worked.

---

## Cross-references

- For the standard elicitation framework Broad Street and Kill Chains sit alongside, see `stride.md`.
- For the four-question framework that experimental approaches plug into, see the SKILL.md router.
- For the perspective on cognitive load, creator blindness, and flow that informs experimental work, see `architecting-for-success.md`.
- For attacker catalogues (used to support "think like an attacker"), see `attackers-and-assets.md`.
- For business-level fraud analysis as a model of non-software TM, see `attack-trees.md` (the ACFE fraud tree).
- **For Kill Chain and Broad Street methodology applied to contemporary cloud-native incidents (SolarWinds 2020, Storm-0558 2023, Snowflake 2024, XZ Utils 2024, tj-actions/changed-files 2025) — read alongside `cloud-incident-case-studies.md`**, which presents incidents in kill-chain-narrative form (initial access → execution → persistence → impact) explicitly aligned to MITRE ATT&CK for Cloud and Containers (`mitre-attack-cloud-and-containers.md`). <!-- Audited 2026-05-20: MITRE ATT&CK v19 (28 April 2026) split "Defense Evasion" into "Stealth" and "Defense Impairment"; current Enterprise matrix has 15 tactics. -->
