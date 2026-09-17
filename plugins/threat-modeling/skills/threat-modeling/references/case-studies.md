# Case Studies

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Appendix E ("Case Studies").

Four worked examples illustrating how the techniques in the rest of the book come together. Each is intentionally hypothetical to keep readers focused on the *method* rather than debating the "real" threat model. Each is structured differently — *there's more than one way to do it*:

- **The Acme Database** — software product. Organised by **element** (good when the audience is per-component owners).
- **Acme Operational Network** — IT operations of the same company. Organised by **threat** (good when the audience is sysadmins managing threats across the business).
- **Phones and One-Time Token Authenticators** — focused threat model on a single requirement.
- **iNTegrity** — classroom exercise. Provided **without an answer key** so you can practise.

## Table of contents

1. The Acme Database — by element
2. Acme Operational Network — by threat
3. Phones and One-Time Token Authenticators — by requirement
4. iNTegrity classroom exercise

---

## 1. The Acme Database

### 1.1 Scenario

Acme database is a software product running on-premises for organisations of all sizes. Currently shipping version 3.1. This is the team's first threat-model exercise. They chose to model what they have, then determine how each new feature interacts with this model as part of the same process they use for performance and reliability analysis. The motivation: a series of recent design flaws affected company revenue. Output: a clear bug and action-item list.

### 1.2 Security requirements

Formalised for the first time:

- The product is no less secure than the typical competitor. (Acme's software is currently very insecure; stronger goals deferred to a later release.)
- The product can be certified for sales to the U.S. government.
- The product will ship with a security operations manual. A security configuration analysis tool is planned but will ship after the next revision.
- **Non-requirement:** protect against the DBA.
- The product will hold arbitrary data; the team will not actively look for privacy issues but won't be wilfully blind.
- Additional requirements will be applied to specific components.

### 1.3 Software model

After a week of design meetings (Paul/PM lead; Debbie/architecture; Mike/docs; Tina/test), the team agreed on a DFD with:

- **External entities:** Web Clients, SQL Clients, DBA (human), DB Users (human).
- **Processes:** Front End(s), Database, DB Admin, Log analysis.
- **Data stores:** Data, Management, Logs.
- **Trust boundaries:** around the DB Cluster (running as "Acme SQL Account"); the human DBA and DB Users are outside it.
- **Data flows** between every pair, including DBA → DB Admin, DB Users → Front Ends, Front Ends → Database, Database → Data, Database → Management, Database → Logs, Log analysis → Logs.

### 1.4 Threats and mitigations (organised by element)

Threats identified three ways:
- Walking through the threat trees in `attack-trees.md`.
- Walking through the requirements in `requirements-cookbook.md`.
- Applying STRIDE-per-Element to the DFD.

Finding the threats took roughly **two weeks** — one-hour threat-identification meeting per day examining one component, plus follow-up checks. Time chosen long to avoid blocking other work and to let new skills percolate. Could have been compressed to one "do little but threat model" week.

#### Front Ends (interface between database and clients)

Additional requirements taken from the cookbook:
- Only authenticated users will have C/R/U/D permissions per policies set by database designers and administrators (combining authorisation and confidentiality requirements).
- Single-factor authentication sufficient for front-end users.
- Accounts created by customer-designed processes.
- Data modified only by enumerated authorised users; actions logged per customer configuration.

**Spoofing.** Authentication from web and SQL clients weaker than the team would like; the requirement to support web browsers and third-party SQL clients imposes limits. PM has been asked to determine what current customers have in place; security ops guide will include a discussion.

**Tampering.** A number of modules included for authentication were poorly vetted. At least one has an auto-update feature whose security properties require analysis.

**Repudiation.** Front-end logging is nearly non-existent. Existing logs are stored on the front end and will need to be sent to the back end.

**Information Disclosure.** Both debugging interfaces and error messages reveal information about database connection parameters.

**Denial of Service.** Reliability engineering has already removed most application-specific static limits; configuration for the rest will be added to the ops guide.

**Elevation of Privilege.** Separate security-engineering pass for input-validation testing. Front-end team will document the limited validation it performs and review against assumptions the core database makes.

#### Connections to Front Ends

Web front end always runs over SSL → addresses tampering and information disclosure. SQL client and libraries upgraded so that connecting without SSL requires special options on both server and client.

(The case study continues per element in similar style — Acme client library, Database, Management interface, Logs, etc. See Ch. App E for the full per-element walk-through.)

### 1.5 Lessons from the Acme Database case

- **Time investment is real.** Two weeks for the first round.
- **The deliverable is bugs, not a report.** *"The bug list is not provided as a list"* — what matters is the *approach* that finds them.
- **Three feeders into the threat list:** threat trees, requirements cookbook, STRIDE-per-Element. Use all three.
- **Don't block on the bug bar.** Acme would rank with a bug bar but neither bar nor result is critical to the example. Rank later if needed.
- **STRIDE per element keeps the structure simple.** Some threats are listed by STRIDE letter; others are addressed in less structured text where one mitigation addresses several threats.

---

## 2. Acme Operational Network

### 2.1 Scenario

Acme's IT environment: desktop and mobile machines for staff; e-mail and intranet servers; development servers (source control + test); production manufacturing servers; directory server (single point of failure for spoofing); HR management system; sales / CRM system; payroll (outsourced).

### 2.2 Structure — organised by threat (sysadmin-oriented)

#### Spoofing

- **Desktop and mobile.** Several developers installed their own remote-access software, believing *"no one would ever find it"* is sufficient security. Rather than debate, the team adds this as justification for accelerating the VPN project.
- **E-mail and intranet services.** Exposed to the Internet. Password protection spotty — some servers deployed assuming they're behind the firewall; some with shared username/password; some needing Internet exposure for mobile workers. VPN (planned, not yet deployed) addresses the mobile case.
- **Development servers.** Spoofing here is largely a tampering threat against source or development documents.
- **Production.** Spoofing could drive creation of extra products, stacking in the warehouse or delivered to fake customers; more subtly, a rascally attacker might be able to deliver fake product plans, resulting in product malfunctions, unhappy customers, and bad press.
- **Directory.** Biggest issue: spoofing of HR management. If someone can pretend to be HR, they end up with a lot of power.
- **HR Management.** Digital data flows are almost exclusively outbound. Inbound processes still involve face-to-face discussion and paper forms.
- **Sales / CRM.** Direct connection to production where orders are sent. Server in production takes entries authenticated only by IP address — anyone with that address can enter orders.
- **Payroll.** Looms large. HR e-mails payroll data every week. Payroll provider supports only username + password — no MFA. After raucous debate, team files a bug (also noting info-disclosure and tampering threats associated with e-mail) and moves on.
- **Other spoofing.** Single directory server is a SPOF for spoofing security. Adding a second doesn't help — most spoofing attacks then have two potential targets.

#### Tampering

Heavy reliance on firewalls. Few internal data flows are integrity-protected. Threats can be implemented either against the endpoint or against network data flows.

- **Desktop and mobile.** Little control over what software runs. Developers run high-privilege accounts on both e-mail and development machines. No integrity checking or whitelisting.
- **E-mail and intranet.** E-mail servers reasonably protected. Intranet a mixed bag — one wiki runs off a common account known to most developers.
- **Development servers.** Source-control server fairly locked down with logged changes. Test servers a mess — anyone can change; tracking is manual.
- **Production.** Equipment varies; some devices talk to each other without humans involved. Tampering threats abound — raw materials, computer-controlled output, delivery instructions.
- **Directory.** Fairly locked down with limited admin accounts. But anyone who breaks in here can likely obtain full credentials elsewhere.
- **HR management.** Changes detected mainly by humans. Salary changes caught by employees (not paying) and accounting (over-paying). Changes to job titles, dates of hire (affecting pension, vacation) likely undetected.
- **Sales / CRM.** Altering data alters prices (subtly or aggressively). Altering customer records changes anti-fraud treatment.
- **Payroll.** Adding employees, changing salaries (obviously bad); changing tax withholding or deductions at the same time (*"We're sorry, Mr Smith, but we have not received insurance premiums from you..."*).

#### Repudiation

Team focuses repudiation attention on **sales-order repudiation** — log review on the sales server planned. Other repudiation issues (check-ins to dev servers, HR changes, production changes) are deferred for a first pass.

#### Information Disclosure

Acme is protective of trade secrets in product creation; customer-support database also sensitive.

- **Desktop and mobile.** Data encryption software may protect against device theft. Applied across most systems and not repeated per section.
- **E-mail servers.** Pilot project for e-mail encryption considered.
- **Intranet servers.** Challenging to add app-level encryption such that only certain readers have keys. More considered permissions might help. Adding SSL to most servers possible.
- **Development servers.** App-level encryption similarly challenging.
- **Production servers.** Locked down primarily for reliability — nice side-effect for security.
- **HR management.** Salaries, performance reviews, sufficient personal data for identity theft, prospective candidate info.
- **Sales / CRM.** Upcoming sales, coupon codes, customer names and addresses, and — *probably accidentally* — credit card numbers. Data flow from sales to production needs encryption.

#### Denial of Service

Like repudiation, deferred. Production depends on a non-scalable set of machines and skilled operators, so *"a leap in sales would be a denial of vacation"*.

#### Elevation of Privilege

Outsiders can elevate to insider privileges via desktop (e-mail, IM, web browsing) and via Sales/CRM or payroll (both Internet-exposed). Address desktop EoP with vulnerability management and sandboxing. Web apps for sales/CRM are exposed to SQL injection, command injection, XSS, CSRF, other web attacks — QA team will manage with additional security training. Ask payroll vendor about patching and secure development practices. Insider threats deferred.

### 2.3 Lessons from the operational network case

- **By-threat organisation works for sysadmins** who manage threats across the business.
- **Deferral is a legitimate response** — repudiation, DoS, insider threats deferred for a first pass.
- **STRIDE works on IT operations** as well as on software design.
- **Single firewall reliance is a recurring pattern.** Tampering analysis exposed how much was being protected by the firewall alone.

---

## 3. Phones and One-Time Token Authenticators — focused threat model

### 3.1 Scenario

A widely deployed pattern: at login, the service sends an auxiliary password — a one-time token (OTT) — over the phone network to a number previously associated with the account.

Five-step flow:

1. Login attempt → message to a telco interface containing phone number and OTT.
2. Telco interface does number routing — modelled as a "number routing" process in a separate trust domain. (Mobile phones associate with carriers via roaming, femtocells, etc.; with U.S. number portability, simple area-code routing fails even for landlines.) Returns a pointer to a "Customer effective telco".
3. Telco interface sends phone number and OTT to customer's effective telco.
4. OTT then sent to one or more delivery systems — the phone itself, or an interface like Google Voice or iMessage.
5. Person enters OTT at the login page; compared to the expected value.

### 3.2 Security requirement

**The OTT is not disclosed to an attacker.** Two other obvious requirements (integrity in transit; availability) apply to any variant of the system and don't help comparison. A third — **privacy** (don't disclose mobile numbers for abuse via sales calls) — weighs in favour of applications running directly on the mobile device.

### 3.3 The threats

Model focused on confidentiality of the OTT. Some are direct; others are impacts of first-order spoofing or tampering:

1. Login system ↔ telco interface — communicate inside a trust boundary; ignore for this model.
2. Phone number sent to routing service outside the trust boundary — multiple threats. Inaccurate reply means step 3 exposes the OTT. Causes of inaccuracy:
   - Lies (inaccurate or misleading, whether accidental, intentional, or compromise) from the roaming database.
   - Lies from the femtocell database.
   - Attacks against the routing service (EoP, tampering, spoofing).
   - Attacks against the return data flow (tampering, spoofing).
3. The customer-effective telco can see the OTT.
4. Systems that improve text-message processing (Google Voice, iMessage) can see the OTT.

### 3.4 Possible redesigns

Confidentiality threats addressed by adding cryptographic functions. Three simplified variants:

- **Encrypt-nonce-decrypt.** Send `e_phone(nonce_n)` to the phone; phone sends back `nonce_n` decrypted. Server checks the returned nonce matches the one encrypted.
- **Sign-nonce.** Send `nonce_phone` to the phone; phone returns `sign_key(phone)(nonce_phone)`. Server validates the signature against the expected phone's key.
- **Keyed hash.** Send a nonce to the phone; phone hashes nonce with a secret value it holds and sends back the hash.

For each: key management matters; timestamps, message addressing, and other elements are needed for full security. Redesigns assuming the phone is a processor preclude old-fashioned telephones and feature phones — *threats just enumerated may be considered acceptable risk, or even an improvement over traditional passwords*.

### 3.5 Lessons from the OTT case

- **A focused model is fast.** Ignore mechanisms outside the focus area. Acknowledge what was ignored.
- **Trust boundaries identify the threats almost immediately.** Five steps; boundaries between steps 1→2 and 2→3 contain the threats.
- **Requirements drive the comparison.** Confidentiality of the OTT is the requirement; alternatives are evaluated on that.
- **Some "fixes" remove use cases.** Phone-as-processor redesigns exclude old phones. Trade-off lives in requirements, not in the threat model itself.

---

## 4. The iNTegrity classroom exercise

### 4.1 Scenario (no answer key — exercise for you)

**iNTegrity** is a simple file-integrity checking tool that reads resources — files in the filesystem and registry keys — to determine whether anything has changed since the last check. The comparison is on:

- File or key names.
- File size or registry data.
- Last updated time and date.
- Data checksum (MD5 and/or SHA1 hash).

Architecturally split into two parts: a **host component** and an **administrative console**. One client can communicate with multiple servers, so the tool doesn't need to run locally on each computer.

**Alternative operational environment:** the machine is known compromised; server and client run off a bootable CD or USB drive. Integrity-checking code runs under a trusted, read-only Windows environment; host and admin components both read from the compromised machine but not using the potentially compromised OS. Host process is then a stand-alone console application, not a Windows service.

#### Host component

Written in C++ as a service on a Windows server. Takes requests from the admin console and responds. Valid requests include host-component version, recursive and non-recursive file properties. **The host performs no analysis** — it sends raw integrity data (filenames, sizes, hashes, ACLs) to the admin console.

#### Admin console

Stores and analyses resource (file, registry) version information from one or more host processes. The user instructs it to connect to a host, get resource information, then compare with a local trusted data store of past resource information to detect changes.

### 4.2 The iNTegrity DFDs

Two diagrams:

**Context diagram (Figure E-5):**
- External entity: *iNTegrity Application*.
- Process: *Admin Console*.
- Data flow from Admin Console: *Analyse infrastructure*.
- Data flow to Admin Console: *Resource integrity information*.

**Level 1 / Main DFD (Figure E-6):**
- External entities: *administrator*, *Admin*, *domain admin*.
- Processes: *Integrity host software*, *iNTegrity Admin Console*.
- Data stores: *registry*, *filesystem*, *Config data*, *Integrity files*.
- Data flows: Registry data → host; Raw FS data → host; commands → host; Resource integrity data → admin console; instructions ← Admin; Integrity change information → domain admin; Read settings ↔ Config data; read/update ↔ Integrity files.

### 4.3 Exercises (verbatim)

1. **Identify all the DFD elements.** People often miss the data flows.
2. **Identify all threat types to each element.**
3. **Identify three or more threats: one for a data flow, one for a data store, and one for a process.**
4. **Identify first-order mitigations for each threat.**
5. **Extra credit:** the level 1 diagram is not perfect. What would you change, add, or remove?

Use the Acme Database (§1) and Acme Operational Network (§2) as worked answer keys for technique. Don't feel limited by them — there are other example threats.

---

## How to use the case studies

- **First exposure to threat modelling?** Read §1 carefully. Notice how STRIDE letter-by-letter generates the structure; notice the cross-reference back to attack trees and the requirements cookbook.
- **Introducing operational threat modelling?** §2 is the model. Organise by threat type, not by element. Allow deferral of low-impact threat types.
- **Comparing alternative designs?** §3 shows how a focused single-requirement model can drive a redesign decision quickly.
- **Teaching others?** §4 is a ready-made class exercise. Don't give them the answer key.

### Modern worked examples

<!-- Audited 2026-05-20: pointer added per audit instructions. Shostack's hypothetical case studies remain pedagogically excellent; the extension case studies cover contemporary incidents and architectures alongside them. -->

The Acme / Phones+OTT / iNTegrity studies above are intentionally **hypothetical** so that the *method* stays in focus. For **real-world worked examples** organised by domain, the skill extensions provide:

- `ai-case-studies.md` — AI/ML incidents and threat-modelling walk-throughs (LLM applications, ML pipelines, agentic systems).
- `cloud-incident-case-studies.md` — cloud-native incidents in kill-chain narrative form (SolarWinds 2020, Storm-0558 2023, Snowflake 2024, XZ Utils 2024, tj-actions/changed-files 2025) aligned to MITRE ATT&CK for Cloud and Containers.
- `cicd-case-studies.md` — CI/CD pipeline compromises (Codecov 2021, SolarWinds, tj-actions/changed-files, GitHub Actions runner abuse).
- `api-case-studies.md` — API breaches as worked threat models (T-Mobile, Optus, Latitude Financial, Coinbase SMS-recovery, Twitter API).
- `au-regulated-industry-case-studies.md` — Australian regulated-industry incidents and OAIC determinations (Optus 2022, Medibank 2022, Latitude Financial 2023, MediSecure 2024).

Read Shostack's case studies for the **method**; read the extension case studies for the **method applied to contemporary architectures and incidents**.

---

## Cross-references

- For the trees referenced in Acme's threat-identification, see `attack-trees.md`.
- For the requirements walk-through used to feed Acme's threat list, see `requirements-cookbook.md`.
- For STRIDE-per-Element technique applied across the Acme DB and iNTegrity diagrams, see `stride.md` §3.
- For the EoP card game which would also have generated many of Acme's threats, see `eop-card-deck.md`.
- For the process glue (filed bugs + agreed diagrams = done), see `processing-and-validation.md`.
