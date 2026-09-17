# STRIDE — Threat Elicitation

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 3 ("STRIDE"), Ch. 8 ("Defensive Tactics and Technologies"), and App D ("Elevation of Privilege: The Cards").

STRIDE is a mnemonic for finding threats during design-time analysis. Invented by Loren Kohnfelder and Praerit Garg at Microsoft (Kohnfelder, 1999). The acronym stands for **S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**enial of Service, and **E**levation of Privilege.

**STRIDE is an elicitation technique, not a categorisation system.** If a threat is hard to classify (e.g. tampering with the auth database then spoofing), it does not matter — what matters is that the threat is on the list and will get addressed. Do not waste time arguing about which letter a threat belongs to.

## Table of contents

1. The six STRIDE threats — properties violated, applicable DFD elements, sub-types, mitigation pointers
2. The Acme-DB worked example
3. STRIDE variants — STRIDE-per-Element, STRIDE-per-Interaction, DESIST
4. Exit criteria
5. Standard mitigations (Ch. 8 — by STRIDE letter)
6. Tactic and technology traps

---

## 1. The six STRIDE threats

The STRIDE threats violate properties summarised by the acronym **AINCAA**: Authentication, Integrity, Non-repudiation, Confidentiality, Availability, Authorisation.

| Threat | Property violated | Definition | Typical victims (DFD elements) |
|---|---|---|---|
| **S**poofing | Authentication | Pretending to be something or someone other than yourself | Processes, external entities, people |
| **T**ampering | Integrity | Modifying something on disk, on a network, or in memory | Data stores, data flows, processes |
| **R**epudiation | Non-repudiation | Claiming you didn't do something, or were not responsible | Process (often crosses to business layer) |
| **I**nformation Disclosure | Confidentiality | Providing information to someone not authorised to see it | Processes, data stores, data flows |
| **D**enial of Service | Availability | Absorbing resources needed to provide service | Processes, data stores, data flows |
| **E**levation of Privilege | Authorisation | Allowing someone to do something they're not authorised to do | Process |

### 1.1 Spoofing — Authentication

Spoofing breaks down into three named sub-types in Ch. 3:

| Sub-type | What the attacker does |
|---|---|
| **Spoofing a process or file on the same machine** | Creates a file before the real process; renaming/linking (Trojan `su` and altered path); creates a file in the local directory (library, executable, or config); creates link and changes it (TOCTOU); creates many files in the expected directory; renaming a process to `sshd` |
| **Spoofing a machine** | ARP spoofing; IP spoofing; DNS spoofing (forward or reverse); DNS compromise (TLD, registrar, or DNS operator); IP redirection at switch or router level |
| **Spoofing a person** | Sets e-mail display name; takes over a real account; creates a parallel account on LinkedIn, Twitter, Facebook to impersonate |
| **Spoofing a role** | Declares themselves to be that role; opens a special account with a relevant name |

Spoofing higher up the stack: phishing combines spoofing of e-mail "from your bank", spoofing of that bank's website, and a final spoof of the victim against the bank.

### 1.2 Tampering — Integrity

Three named sub-types in Ch. 3:

| Sub-type | What the attacker does |
|---|---|
| **Tampering with a file** | Modifies a file they own and on which you rely; modifies files you own (via poor privileges, spoofing, or EoP); modifies links or redirects; cache poisoning |
| **Tampering with memory** | Modifies your code if running at the same privilege; modifies data passed by reference after security checks |
| **Tampering with a network** | Modifies data flowing over the network; especially easy on wireless (Wi-Fi, 3G); enhances spoofing attacks; software-defined radio (SDR) has eliminated the "special hardware" defence for many wireless protocols |

### 1.3 Repudiation — Non-repudiation

Repudiation crosses into the business layer. People can repudiate honestly (technology failed them) or deceptively. Two named sub-types:

| Sub-type | What the attacker does |
|---|---|
| **Repudiating an action** | Claims to have not clicked; claims to have not received (was the e-mail downloaded? did a proxy pre-fetch? was the package left on the porch?); claims to have been a fraud victim; uses someone else's account; uses someone else's payment instrument without authorisation |
| **Attacking the logs** | Notices you have no logs; puts attack content in the logs to confuse logs, log-reading code, or human analysts (e.g. embedded `</tr>` or `</html>` breaking HTML log displays) |

**Note:** repudiation is sometimes a feature (Off-the-Record messaging) — secure-and-deniable can be a deliberate design goal.

### 1.4 Information Disclosure — Confidentiality

Three named sub-types in Ch. 3:

| Sub-type | What the attacker does |
|---|---|
| **From a process** | Extracts secrets from error messages (usernames, passwords, entire DB tables); extracts machine secrets from error cases (can defeat ASLR); extracts business/personal secrets from error cases (e.g. anti-fraud rules like "your account is too new to order a diamond ring") |
| **From a data store** | Inappropriate or missing ACLs; bad database permissions; files protected only by obscurity; crypto keys on disk or in memory; interesting filenames (e.g. `Termination Letter for Alice.docx` in a `May 2013 layoffs/` directory); reads files as they traverse the network; data in logs or temp files; data in swap; extracts data by obtaining the device and changing OS |
| **From a data flow** | Reads data on the network; redirects traffic to enable reading; learns secrets by analysing encrypted traffic; learns who's talking to whom by watching DNS, or by mining LinkedIn / social network metadata |

Side channels and covert channels are real but lower-priority — mitigate the threats above first.

### 1.5 Denial of Service — Availability

Three target categories per Ch. 3 Table 3-6:

| Target | What the attacker does |
|---|---|
| **Process** | Absorbs memory (RAM or disk); absorbs CPU; uses the process as an amplifier |
| **Data store** | Fills the data store; makes enough requests to slow the system |
| **Data flow** | Consumes network resources |

Two orthogonal axes:
- **While-attacking vs. persistent** — bandwidth flood ends when the attack ends; `while(1){fork();}` persists until reboot; a filled disk persists past reboot.
- **Amplified vs. unamplified** — amplified attacks (e.g. abusing the old unix `chargen` service via a spoofed packet) get large impact from small attacker effort.

### 1.6 Elevation of Privilege — Authorisation

Two named sub-types in Ch. 3:

| Sub-type | What the attacker does |
|---|---|
| **Corrupting a process** | Sends inputs the code doesn't handle properly (stack smashing, heap exploitation); gains access to read or write memory inappropriately. Note: not limited to the attack surface — trace data flows further to find other corruption points. Programs that execute code from shared memory are a trivial elevation path if anything in that shared memory runs at a different privilege level. |
| **Authorisation failures** | Missed authorisation checks (the simplest failure); buggy authorisation checks; relying on other programs, config files, or datasets being trustworthy when permissions don't enforce that; data tampering that changes what an authorised user is authorised to do |

---

## 2. Worked example — STRIDE threats against Acme-DB

From Ch. 3 §"Extended Example". The Acme/SQL database has a web client and a SQL client communicating with a front end, which writes to a data store and to a logs store; a log analysis program reads the logs. Use this as a teaching scaffold for new analysts.

**Spoofing**
- A web client could log in with random or stolen credentials, as could a SQL client.
- If you trust the SQL client to make security decisions, a spoofed or tampered client bypasses checks.
- The web client could connect to a false front end and disclose credentials.
- A program could pretend to be the database or log analysis program and read data from the stores.

**Tampering**
- Someone could tamper with data they send, or with any of the programs or data files.
- Someone could tamper with the web or SQL clients (nominally out of scope — you shouldn't be trusting external entities anyway).

**Repudiation**
- Customers using either client could claim not to have done things. Logging must be on, the *right things* must be logged (successful and failed auth, access attempts), and the server must track client attempts to access or change logs.

**Information Disclosure**
- Confidential DB content exposed to the wrong client (either data — the salaries table — or metadata — the *existence* of the "termination plans" table).
- May be accidental (failed ACL) or malicious (eavesdropping).
- Front-end error messages like `Can't connect to database foo with password bar!`.
- DB files / partitions / SAN storage need protection by the OS and by intra-file ACLs.
- Logs often store confidential information and need protection.

**Denial of Service**
- Front ends overwhelmed by random or crafted requests, especially via anonymous/free accounts.
- Network connections overwhelmed with data.
- Database or logs filled up.
- Shared network between processes and DB becomes congested.

**Elevation of Privilege**
- Clients run queries they're not authorised to run.
- If the client enforces security, anyone tampering with the client or its network stream runs arbitrary queries.
- If the DB can run arbitrary commands, that capability is exposed to clients.
- The log analysis program (or something pretending to be it) runs arbitrary commands.
- If the DB cluster is connected to a corporate directory with no login restrictions, anyone in that directory (employees, contractors, build labs, partners) can change things.

---

## 3. STRIDE variants

### 3.1 STRIDE-per-Element

STRIDE-per-Element observes that certain threats are more prevalent on certain DFD element types. Microsoft uses this chart as the core of its SDL training:

| Element | S | T | R | I | D | E |
|---|---|---|---|---|---|---|
| External Entity | ✓ |  | ✓ |  |  |  |
| Process | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| Data Flow |  | ✓ |  | ✓ | ✓ |  |
| Data Store |  | ✓ | ? | ✓ | ✓ |  |

**Rules of reading the table:**
- The threat is to the listed element; the element is the *victim*, not the perpetrator.
- The "?" under Data Store + Repudiation indicates that logging data stores are special — sometimes attacked precisely to enable repudiation.
- The chart is *Microsoft-specific*. Notably, "information disclosure by external entity" (a privacy concern) is missing because Microsoft handles privacy separately. Build your own variant if your concerns differ.

**Exit criteria:** one threat per checkbox in the table, plus consideration of threats against your mitigations (and ways to bypass them).

**Strengths:** prescriptive without being a flat checklist; usable by beginners; reveals new weaknesses in expert hands.
**Weaknesses:** similar issues tend to recur; the chart may not match your problem space; adding more `x`'s converges on "consider STRIDE for every element", which loses focus.

### 3.2 STRIDE-per-Interaction

Considers tuples of (origin, destination, interaction) and enumerates threats against each tuple. Same total number of threats as STRIDE-per-Element, but framed in terms of *interactions* — often easier for analysts to understand. Developed by Larry Osterman and Douglas MacIver. The approach is too complex to run without a reference chart (in contrast to STRIDE-per-Element, which fits on a wallet card).

The Ch. 3 reference table (Table 3-10) enumerates 12 interaction patterns:

| # | Element | Interaction | S | T | R | I | D | E |
|---|---|---|---|---|---|---|---|---|
| 1 | Process | Outbound data flow to data store | ✓ |  |  | ✓ |  |  |
| 2 | Process | Sends output to another process | ✓ |  | ✓ | ✓ | ✓ | ✓ |
| 3 | Process | Sends output to external interactor (code) | ✓ |  | ✓ | ✓ | ✓ |  |
| 4 | Process | Sends output to external interactor (human) |  |  | ✓ |  |  |  |
| 5 | Process | Inbound data flow from data store | ✓ | ✓ |  |  | ✓ | ✓ |
| 6 | Process | Inbound data flow from a process | ✓ |  | ✓ |  | ✓ | ✓ |
| 7 | Process | Inbound data flow from external interactor | ✓ |  |  |  | ✓ | ✓ |
| 8 | Data Flow | Crosses machine boundary |  | ✓ |  | ✓ | ✓ |  |
| 9 | Data Store | Process outbound flow to data store |  | ✓ | ✓ | ✓ | ✓ |  |
| 10 | Data Store | Process inbound flow from data store |  |  | ✓ | ✓ | ✓ |  |
| 11 | External Interactor | Passes input to process | ✓ |  | ✓ | ✓ |  |  |
| 12 | External Interactor | Gets input from process | ✓ |  |  |  |  |  |

**Exit criteria:** one threat per checkbox in the interaction table, plus consideration of threats against your mitigations.

### 3.3 DESIST

DESIST is Gunnar Peterson's variant: **D**ispute (replaces Repudiation), **E**levation of privilege, **S**poofing, **I**nformation disclosure, **S**ervice denial (replaces Denial of Service), **T**ampering. Same coverage as STRIDE with plainer English. If starting from scratch, DESIST might be preferable; in an organisation that already runs STRIDE, the cost of swapping is high.

---

## 4. Exit criteria

Three increasingly rigorous criteria for "done":

1. **Easiest:** one threat for each letter of STRIDE.
2. **Better:** one threat per element of the diagram.
3. **Best:** STRIDE-per-Element with one threat per `x` in the chart (or per-Interaction with one threat per `x` in that chart).

Failing these criteria tells you you're *not* done. Meeting them does *not* guarantee completeness — they bound the floor, not the ceiling.

---

## 5. Standard mitigations by STRIDE letter (Ch. 8)

Use this as the second step after STRIDE elicitation — match each identified threat to a standard mitigation before reaching for risk acceptance. Detailed mitigation guidance lives in `mitigations.md`; this is the at-a-glance summary.

### Authentication — mitigating Spoofing

**Authenticating computers/accounts:** IPSec; DNSSEC; SSH host keys; Kerberos; HTTP Digest or Basic authentication; Windows authentication (NTLM); PKI systems such as SSL/TLS with certificates.

**Authenticating bits (files, messages):** Digital signatures; hashes.

**Authenticating people** (four classic factors): something you know (password); something you have (access card); something you are (biometric, including photograph); someone you know who can authenticate you.

**Maintaining auth across connections:** Cookies (flawed, but better than re-authenticating with passwords).

### Integrity — mitigating Tampering

**Protecting files:** ACLs/permissions; digital signatures; hashes; Windows Mandatory Integrity Control (MIC); unix immutable bits.

**Protecting network traffic:** SSL; SSH; IPSec; digital signatures.

**Implementation rule:** use a single reference monitor (permissions kernel) — bugs centralised, no synchronisation failures.

### Non-Repudiation — mitigating Repudiation

Logging; log analysis tools; secured log storage; digital signatures; secure timestamps; trusted third parties; hash trees. Plus the fraud-prevention tooling: validation services (CVV/AVS, telephone verification, public records, credit checks), proprietary data (customer history, in-house negative/positive lists, order velocity monitoring), multi-merchant data (shared negative lists, velocity), purchase device tracing (device fingerprinting, IP geolocation).

### Confidentiality — mitigating Information Disclosure

**Protecting files:** ACLs/permissions; encryption with appropriate key management.

**Protecting network data:** encryption with appropriate key management.

**Protecting communication headers or the fact of communication:** mix networks; onion routing; steganography.

### Availability — mitigating Denial of Service

ACLs; filters; quotas (rate limiting, thresholding, throttling); high-availability design; extra bandwidth; cloud services.

Two attack categories: brute force (more resources or per-user quotas mitigate) and clever (proof-of-work-style protocol design — but note Laurie & Clayton's "Proof-of-Work Proves Not to Work" against botnet attackers).

### Authorization — mitigating Elevation of Privilege

ACLs; group or role membership; role-based access control (RBAC); claims-based access control; Windows privileges (`runas`); unix `sudo`; chroot, AppArmor, or other unix sandboxes; the "MOICE" Windows sandbox pattern; input validation for a defined purpose.

**Implementation rules:** limit the attack surface (fewer setuid binaries; each program does few things); each program runs as its own limited user (not "nobody", not root); validate inputs against an allow-list, reject non-matches rather than trying to clean them up; layer defences so one bug can't take an anonymous user to admin.

---

## 6. Tactic and technology traps

Two places where teams waste time when applying Ch. 8:

1. **Premature risk management.** The tactics and technologies above are the best place to start. If you can address a threat by changing a network endpoint to a local endpoint, do that — don't engage in cost estimation or risk acceptance theatre.
2. **Categorisation theatre.** If you found a threat by brainstorming, don't let Ch. 8's STRIDE-organised structure tempt you into arguing about which letter the threat belongs to. Focus on the *fix*. Teams can spend longer arguing categories than implementing the change.

---

## When to use which STRIDE flavour

- **Plain STRIDE** when training someone new, or as a quick first pass.
- **STRIDE-per-Element** when running a structured workshop or when you want the wallet-card-sized prescriptive guide.
- **STRIDE-per-Interaction** when interactions in the system are the dominant complexity (microservices, message buses, multi-party protocols) — the interaction framing usually clicks better than the element framing.
- **DESIST** when introducing the framework to a fresh organisation, or to non-native English speakers who find "repudiation" awkward.

---

*Cross-references:*
- For the full Ch. 8 mitigation details (every named tactic, every technology trap), see `mitigations.md`.
- For ready-to-use prompts during STRIDE elicitation sessions, see `eop-card-deck.md` (Appendix D).
- For deep dives on specific threat trees (e.g. "what are all the ways to spoof a data flow?"), see `attack-trees.md` (Appendix B has 15 STRIDE trees plus 3 others).
- For pre-built requirements that head off STRIDE classes wholesale, see `requirements-cookbook.md` (Ch. 12 §"The STRIDE Requirements").
