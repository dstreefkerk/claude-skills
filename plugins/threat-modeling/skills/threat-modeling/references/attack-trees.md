# Attack Trees

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 4 ("Attack Trees") and Appendix B ("Threat Trees").

Attack trees are an alternative or complement to STRIDE. They are a building block, not a complete threat-modelling approach. They originated with Bruce Schneier (1999): *"attack trees provide a formal, methodical way of describing the security of systems, based on varying attacks. Basically, you represent attacks against a system in a tree structure, with the goal as the root node and different ways of achieving that goal as leaf nodes."*

## Table of contents

1. When to use attack trees
2. Building an attack tree
3. Representing a tree (graphical, outline, structured)
4. Known real-world trees (Fraud, EAC Election Operations, SSL)
5. Perspective — completeness, scoping, meaning
6. **The 18 catalogued trees in Appendix B** — for each: goal, named child nodes, named mitigations

---

## 1. When to use attack trees

Three patterns of use:

- **Use an existing tree** against your system — iterate over each node, asking whether that issue (or a variant) impacts you. Trees in this file (Ch. 4 building example, fraud, election, SSL) and especially Appendix B's 18 catalogued trees are designed for this.
- **Create a project-specific tree** to organise your team's thinking about threats in your particular system.
- **Create a general tree** for others to use. Hard even for security experts — be cautious.

Attack trees complement STRIDE: use STRIDE for broad coverage; reach for a specific tree when a high-stakes node deserves deeper enumeration (e.g. "we depend on this auth — what are *all* the ways to spoof a client?").

---

## 2. Building an attack tree

Six steps in Ch. 4:

1. **Decide on a representation** — AND tree (all child nodes must be true) or OR tree (any child suffices). Most are OR. Decide graphical vs outline form.
2. **Create a root node** — either an attacker goal or a system component. Goals work better in practice. Make the goal high-impact.
3. **Create subnodes** — by brainstorming or via a structured framework. Three useful first-level structures from Ch. 4:
   - Attacking a system: physical access / subvert software / subvert a person
   - Attacking a system via: people / process / technology
   - Attacking a product during: design / production / distribution / usage / discard
4. **Consider completeness** — iterate over nodes asking "is there another way?". Use STRIDE, an attack library, or a literature review to cross-check.
5. **Prune the tree** — mark prevented or duplicative nodes (test case ID, "I" for impossible, slash, or shading); keep them in the tree so reviewers can see they were considered.
6. **Check the presentation** — each subtree on no more than a page; same form of node label (active terms — "modify file" beats "attack via modifying file"; "weak cryptography" contrasts nicely with "no cryptography"); draw on a grid so the eye can track linearly.

---

## 3. Representing a tree

**Graphical** — boxes alone don't show hierarchy (Ch. 4 Figure 4-1). Tree-shaped layouts with explicit OR/AND gates communicate better. Lay out on a grid so peer subnodes appear on a single line. Howard & LeBlanc (*Writing Secure Code 2*, 2003) suggest dotted lines for unlikely threats, solid for likely, circles for mitigations — though embedding mitigations risks clutter.

**Outline** — easier to write but ambiguous about AND/OR. Three forms appear in Ch. 4:

The bad form:
```
1. Attack voting equipment
   1.1 Gather knowledge
       1.1.1 From insider
       1.1.2 From components
```
(Should 1.1 and 1.2 be ANDed or ORed? Unclear.)

The better form:
```
1. Attack voting equipment
   1.1 Gather knowledge (and)
       1.1.1 From insider (or)
       1.1.2 From components
```

The clearest form uses a marker per line:
```
1. Attack voting equipment
   O 1.1 Gather knowledge
     T 1.1.1 From insider
     O 1.1.2 From components
```

If you adopt or share an outline tree, *state the convention explicitly*.

**Structured** — XML/JSON tree data structures enable programmatic analysis (e.g. costing each node and asking what an attacker with budget X can do). For complex trees, use one of the tools in `tools-catalogue.md` (SecurITree, TRIKE).

---

## 4. Known real-world trees

**Fraud Attack Tree** (Association of Certified Fraud Examiners). Derived from real fraud-detection experience; mitigations documented in Wells, *Corporate Fraud Handbook* (Wiley, 2011). Top-level OR branches: **Corruption** (Conflicts of Interest, Bribery, Illegal Gratuities, Economic Extortion); **Asset Misappropriation** (Cash — Larceny / Skimming / Fraudulent Disbursements; and Inventory & Other Assets — Misuse / Larceny); **Fraudulent Statements** (Financial — Asset/Revenue Overstatements / Asset/Revenue Understatements; Non-Financial — Employment Credentials, Internal Documents, External Documents). Use directly if your system handles money or accounting.

**EAC Election Operations Assessment Threat Trees** (University of Southern Alabama, for the U.S. Election Assistance Commission). Largest publicly accessible tree set. Six high-level trees: (1) Attack voting equipment; (2) Perform an insider attack; (3) Subvert the voting process; (4) Experience technical failure; (5) Attack audit; (6) Disrupt operations. *Process lesson:* the team broke threats from literature review, brainstorming, and original research into high-level sets, then had **individuals** organise each into a tree. Facilitated group tree-building failed (Yanisac, 2012). **Be cautious about consensus trees — assign one person or a tight team.**

**Ristic's SSL Mind Map** (Ristić, 2009). Illustrates risks of mind-map style: distinction between "Protocols/Implementation bugs" and "End points/Client side/secure implementation" is unclear; some nodes have unexplained asterisks; eye is drawn in conflicting directions. Useful as a cautionary example.

**Building access (Ch. 4 worked example)** — Goal: Access to the building.
1. Go through a door (when unlocked: get lucky / obstruct the latch plate ("Watergate Classic") / distract the night-locker; drill the lock; pick the lock; use the key (find, steal, photograph and reproduce, social engineer — borrow, or convince someone to post a photo of their key ring); social engineer your way in (act authorised and follow someone, befriend an authorised person, carry a box or two coffees)).
2. Go through a window (break, lift).
3. Go through a wall (sledgehammer/axe, truck).
4. Other means (fire escape, roof from a black helicopter or adjacent building, another tenant's access).

Derived from Convery's "An Attack Tree for the Border Gateway Protocol" (2004).

---

## 5. Perspective — known limits

- **Completeness** — without the right root nodes you miss whole attack groupings. The canonical example: a safe threat model that doesn't include "pour liquid nitrogen on the metal, then hit with a hammer". There's no way to know how many nodes a branch should have, so you may never reach a critical attack. Knowing when you're done is genuinely hard.
- **Scoping** — many discovered threats fall under "there's no way for us to fix that" because the threat is in a different layer (OS for an app vendor, hardware for an OS vendor).
- **Meaning** — no consistency in how AND/OR or sequence are represented, so reading a new tree takes longer than it should.

The four-question loop still applies. Trees help with question 2 (*what can go wrong?*) and feed question 3 (*what are we going to do about it?*) — they do not replace the loop.

---

## 6. The 18 catalogued trees in Appendix B

Appendix B contains **15 STRIDE-per-Element trees**, **3 "running code" trees** (server, client, mobile), the **attack via a social program** tree (e-mail/IM threat model), and the **tricky filenames** discussion. The original index table (Table B-0):

| Threat | Mitigation property | External Entity | Process | Data Flow | Data Store |
|---|---|---|---|---|---|
| S — Spoofing | Authentication | B-1 | B-2 | B-3 |  |
| T — Tampering | Integrity |  | B-4 | B-5 | B-6 |
| R — Repudiation | Non-repudiation | B-7 | B-7 |  | B-8 |
| I — Information Disclosure | Confidentiality |  | B-9 | B-10 | B-11 |
| D — Denial of Service | Availability |  | B-12 | B-13 | B-14 |
| E — Elevation of Privilege | Authorisation |  | B-15 |  |  |

Notes on the table:
- B-1 spoofing-of-external-entity is shown as "spoofing a client" in the per-tree tables.
- B-3 spoofing-of-data-flow is at odds with how STRIDE-per-Element has been taught — its threats overlap with spoofing a client and tampering a data flow.
- B-8 repudiation-from-data-store matters when the data stored is logs.

Each tree ends with an "other" node — completeness implicit. Each focuses on first-order threats; once an attacker has elevated to root, the resulting tampering paths are not enumerated (that way lies "a maze of twisty little trees, all alike").

For full mitigation detail per node, see Shostack App B pp. 432-476.

### B-1. Spoofing an external entity (client / person / account) — p. 432

**Goal: Spoof client**
- Obtain existing credentials
  - Transit
  - Federation issues
  - Change management
  - Storage (at server / at client / at KDC / at 3rd party)
- Backup authentication
  - Knowledge-based authentication (KBA)
  - Information disclosure (e-mail)
  - Chained authentication
- Authentication UI
  - Local login Trojan ("CAD" — Ctrl-Alt-Del attestation in Windows)
  - Privileged access Trojan ("./sudo")
  - Remote spoof ("phishing")
- Insufficient authentication
  - Null credentials
  - Guest/anonymous credentials
  - Predictable credentials
  - Factory default credentials
  - Downgrade authentication
- No authentication
- Other authentication attack

Named mitigations: standard authentication protocols (don't roll your own); strong encryption + authentication options; SSL/IPsec/SSH tunnelling for weak transit; OS tools for secure key storage; hardware security modules; multi-factor when KBA is in play.

### B-2. Spoofing a process — p. 438

**Goal: Spoof process**
- Name squatting
- Load path
- Remote system spoofing

If an attacker must already be root or modify the kernel to spoof a local process, mitigation is essentially impossible at the application layer — those requirements should be pushed to the OS.

### B-3. Spoofing of a data flow — p. 439

**Goal: Spoof a data flow**
- Spoof endpoint
  - Steal keys
  - Forge keys
    - Weak key generation
    - Via PKI
  - Weak authentication
    - Spoof endnode
    - MITM
  - Take over endpoint
- Spoof packets
  - Blind injection
  - On-path injection
- Other spoofing data flow

### B-4. Tampering with a process — p. 442

**Goal: Tamper with a process**
- Corrupt state
  - Input validation failure
  - Access to memory
    - Local user / program
    - Local admin
- Call chain
  - Caller
  - Callee
  - Spoof an external entity
- Subprocess or dependency
- Other tampering with the process

Also consider whether the threats apply to subprocesses, and what happens if callers or callees are spoofed.

Named mitigations: carefully validate all input for the appropriate purpose; create new accounts; review shared-memory permissions; memory protection / anti-debugging (generally used by DRM and malware); separate machines for sensitive workloads.

### B-5. Tampering with a data flow — p. 444

**Goal: Tamper with a data flow**
- Message
  - No message integrity
  - Weak message integrity
  - Weak key management
- Channel
  - No channel integrity
  - Weak channel integrity
  - Weak key management
- Other

### B-6. Tampering with a data store — p. 446

**Goal: Tamper with a data store**
- Not protected
- Confuse request
- Bypass protection rules
  - Weak rules
  - No protection
- Bypass protection system
  - Bypass monitor
  - Bypass integrity checker
  - Use another program to write
  - Physical access
- Capacity failures
  - Discard
  - Wraparound
- Other

Capacity failures sit at the boundary of tampering and DoS but can produce tampering effects of value to an attacker (e.g. wrapping a counter to overwrite valid records).

### B-7. Repudiation against a process (or by an external entity) — p. 450

**Goal: Repudiation**
- Account takeover
  - Real (actually compromised)
  - Fake (someone *claims* the account was compromised)
- Message
  - Deny sending
  - Deny receipt
  - Assert tampering
  - Assert not proper account
- Replay
- Other

Named mitigations: stronger authentication; strong logging (with penalties for fraudulent claims where business model permits); message-level signatures; replay-prevention nonces.

### B-8. Repudiation, data store — p. 452

**Goal: Repudiation (data-store focus)** — applies when the data store *is* the logs.
- Transaction
  - No logs
  - Insufficient logs
  - Logs scattered
  - Logs not synchronised
  - Logs not capturing authentication
- Tamper with logs
- DoS logs
- Attack through logs
- Other

Named mitigations: log (it's better than bad, it's good); scenario analysis to decide what to log; logging proxy; log consolidation; set all systems to UTC and use a local time server; log more authentication detail.

### B-9. Information disclosure from a process — p. 454

**Goal: Information disclosure from a process**
- Side channels
  - Timing
  - Power draw
  - Filesystem effects
  - Emissions (sound / other radiation)
- Protocol
  - Banners
  - Behavior
- Logs
- Corrupt process
- Swap / virtual memory
- Other

Side channels are unintentional side-effects of computation; design cryptography to take constant time; use cryptographic blinding to defeat power-draw analysis. [See Shostack App B p. 454.]

### B-10. Information disclosure from a data flow — p. 456

**Goal: Information disclosure from a data flow**
- Observe message
  - No confidentiality
  - Weak confidentiality
- Observe channel
  - No confidentiality
  - Weak confidentiality
  - Man-in-the-middle (cross-ref B-3 spoofing data flow)
- Side channels
- Effects
- Other and spoofing (cross-ref B-3 and B-5 — many of those produce information-disclosure side effects)

Named mitigations: cryptographic confidentiality (or permissions for on-system flows); add-on tools (PGP for messages, tunnelling for channels).

### B-11. Information disclosure from a data store — p. 459

**Goal: Read from a data store**
- Bypass protection
  - Canonicalisation failures
  - No protection
  - Bypass monitor
  - Weak permissions
  - Use other consumers
- Metadata
  - Name
  - Size
  - Timestamps
  - Other
- Surprise
  - Occluded data
- Side channels
- Storage attacks
  - Physical access
  - Non-cleaned storage
  - Reused memory
  - Backup
- Other

Named mitigations: check permissions on the *resolved* object (after name canonicalisation); strong ACLs; eliminate occluded data (e.g. PDF whitespace-redaction is not redaction); secure deletion; encrypt backups.

### B-12. Denial of service against a process — p. 462

**Goal: Denial of service against a process**
- Consume application resource (connections, buffers, business-logic structures)
- Consume fundamental resource (disk, memory, bandwidth)
- Input validation failures
- Hold locks
- Other

Named mitigations: dynamically allocated resources; OS quotas; careful input validation; process restarting (but watch that DoS-via-restart doesn't gift attackers iterated chances at EoP); VMs or load balancing.

### B-13. Denial of service against a data flow — p. 463

**Goal: Denial of service against a data flow**
- Preplay (attacker initiates connection/action before you, absorbing cycles)
- Corrupt messages
  - No integrity
  - Weak integrity
- Incapacitate channel
  - Consume fundamental resource
  - Consume application resource
  - Incapacitate endpoints
    - Squatting
    - DoS against process (cross-ref B-12)
- Other

Named mitigations: add integrity checks; drop connections that seem slow; capacity; tunnelling where feasible. Note: "Proof of work doesn't work" against botnet attackers (Laurie & Clayton).

### B-14. Denial of service against a data store — p. 466

**Goal: Denial of service against a data store**
- Squatting (show up before the real application to claim a port, named pipe, etc.)
- Corrupt data (cross-ref B-6 tamper with data store)
- Incapacitate container
  - Deny access to store
  - Exceed capacity
    - Fundamental
    - App-specific
    - Quotas
    - Bandwidth (I/O operations per second; sustained pressure causes knock-on queueing)
- Other

Named mitigations: assign permissions to the object in question (port, pipe, file) at the right time; per-user quotas; bandwidth provisioning; capacity headroom for queueing.

### B-15. Elevation of privilege against a process — p. 468

**Goal: Elevation of privilege against a process**
- Dynamic corruption
  - Input validation failure
  - Access to memory
- Static corruption (cross-ref B-6 tamper with data store)
- Insufficient authorisation
  - Cross-domain issues
  - Call chain issues
  - Design issues
    - Usability
- Other

Named mitigations: input validation for the defined purpose; ASLR / DEP / stack cookies; sandbox the process; single reference monitor; tight cross-domain checks; usability testing on permission UIs.

### B-16. Run code on a server — p. 471

**Goal: Run code on a server** (not strictly a STRIDE tree — Appendix B includes it because running code is a common attacker goal.)
- Exploit a code vulnerability
  - Injection vulnerabilities
    - Script injection
    - Code injection (including SQL and others)
  - Other code vulnerabilities
- Abuse a feature
- Exploit authentication
- Physical access
- Supply chain
  - Tamper with hardware
  - Tamper with software
    - As shipped
    - Tamper with an update
- Administrator action
  - Intentional
  - Accident / mislead

Injection vulnerabilities are a broad class — code/data confusion lets an attacker insert their code or scripts. Tamper-with-update can be either targeted or broad.

### B-17. Run code on a client — p. 472

**Goal: Run code on a client**
- As server (every server attack also works against a client, with possibly less network surface)
- Convince a person to run code
  - Extra functionality
  - From a website
  - Tricked into running
- Convince person to open an exploiting document (via document, image, or URL)
- Watering hole attacks
  - Website
  - Filesharing
  - Other
- "What's this?" (something the person doesn't recognise — they click anyway)

### B-18. Run code on a mobile device — p. (continues from p. 473)

**Goal: Run code on a mobile device**
- As client (cross-ref B-17)
- Convince to run code (may be modified by app stores)
- Physical access has greater prominence

App-store mandates can change the convince-to-run-code surface but create interesting jailbreak risks (jailbreaks themselves carry extra functionality).

### Attack via a "social" program — p. 474

**Goal: Attack via a "social" program** — usable both as an operational threat model for any client that connects people (e-mail, IM, chat), and as a design-time model to confirm defences exist against each branch.
- Run code
  - Unattended exploit
  - Exploit vulnerability via document
  - Reason to act + belief in safety (cross-ref Table 15-1 in Ch. 15 for reasons-to-act)
  - Belief in safety
- Human action
  - Visit a website
    - Phishing
    - Exploit vulnerability
    - Ad revenue
    - Other
  - Drive other action

This tree intentionally treats attacks by administrators or by the logged-in account as out of scope — once code runs inside that trust boundary, it can be managed only by code running at a higher privilege level.

### Attack with tricky filenames — p. 476

A simple model for convincing a person to act: **reason to act + belief that the act is safe**. Belief in safety often comes from believing they're opening a document rather than running a program. Three vectors:

- Extension hiding (Mac OS, Windows, others) — `resume.doc.exe` displayed as `resume.doc`.
- Bidirectional text rendering — Arabic / Hebrew right-to-left mixed with Latin text can make the `.exe` appear in the wrong visual position.
- UI rendering quirks — Microsoft Word once re-rendered Arabic Abdul + "Resume" into "R-e-s-u-m-e-Lām-Abdul" with the question mark relocated mid-string.

There is no clearly right answer for mixed-direction extensions; what matters is that **designers and analysts are aware of the class**.

---

## Cross-references

- For Ch. 8 standard mitigation patterns matched to each tree's threats, see `mitigations.md`.
- For Ch. 3 STRIDE-per-Element / -per-Interaction (the elicitation cousin of these trees), see `stride.md`.
- For tool support, see `tools-catalogue.md` (especially SecurITree, TRIKE).
- For the perspective on threat modelling itself, see Ch. 19 in `architecting-for-success.md`.
