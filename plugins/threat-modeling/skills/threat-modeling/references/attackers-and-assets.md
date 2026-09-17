# Attackers and Assets

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Appendix A ("Helpful Tools") and Appendix C ("Attacker Lists").

This file is a catalogue. **Read Ch. 2 ("Strategies for Threat Modeling") and `architecting-for-success.md` §5 first** — Shostack's central position is that **software-centric** approaches (STRIDE on a DFD) beat asset-centric and attacker-centric approaches for most teams. Asset and attacker lists are useful as **supporting** lenses, not as starting points.

Use the lists here:
- To answer *"who would do that?"* when someone objects to a threat (see `organisational-adoption.md` §6.2).
- To check whether your assumptions about attacker capability are sound.
- As reviewing lenses *after* threat modelling — does our analysis hold against this catalogue?

## Table of contents

1. Common answers to "What's your threat model?"
2. Network attackers
3. Physical attackers
4. Attacks against people
5. Supply chain attackers
6. Privacy attackers
7. Non-sentient "attackers"
8. The Internet Threat Model (RFC 3552)
9. Assets — computers, people, processes, intangible, stepping-stone
10. Attacker lists — Barnard, Verizon, OWASP, Intel TARA, modern named-adversary catalogues
11. Personas and archetypes
12. **Aucsmith's threat personas** (eight, with motivation × skill axes)

---

## 1. Common answers to "What's your threat model?"

- Someone with user-level access to the machine.
- Someone with admin-level access to the machine.
- Someone with physical access to a machine or site.

## 2. Network attackers

- **Eve or Mallory** (cryptographer's actors; see `domain-cryptosystems.md`)
  - Using available software
  - Creating new software
- Your ISP
- Your cloud provider, or someone who has compromised them
- The coffee shop or hotel network
- The Mukhbarat or the NSA
- A compromised switch or router
- The node at the other end of a connection
- A trusted node that's been compromised

## 3. Physical attackers

(Attackers against the *system*, not against the *people* — see §4 for that.)

- Possession of a machine for unlimited time
  - A thief who has stolen the machine
  - Police or border agents who seize the machine
- Time-limited but physically unconstrained access
  - For five minutes
  - For an hour
  - The janitor *(can be a techie in a uniform)*
  - Hotel maids *(can be a techie in a uniform)*
- Physically constrained access to a machine
  - Can insert a USB key (*"Can I just plug my phone in to recharge?"*)
  - Physical, in-line keyloggers
  - Access via Bluetooth or other radio protocols
- Ninjas
- Pirates (the kind with guns)

Equivalent threats to integrity and confidentiality of a **network**:
- Access to the network for an (effectively) unlimited time — easiest with wireless networks (WiFi, microwave, satellite links).
- Time-limited access that allows plugging in of a "leave behind" box (Pwnie Express devices).
- Physically and temporally constrained access — guest plugging into a conference-room network.

## 4. Attacks against people

Cryptographers talk about **rubber-hose cryptanalysis** (beating someone until they talk). Considering what happens if each person — or class (sysadmins, executives) — goes bad can be illuminating, but defending against people-attacks can be tremendously expensive.

The classic spy-recruitment model uses four levers (Shane, 2008):
- **Money**
- **Ideology**
- **Coercion** (rubber-hose; kidnapping a family member)
- **Ego** (including sex as bait)

*Focus on the threats you can mitigate.*

## 5. Supply chain attackers

Commonly worried about; hard to protect against. Can attack hardware, software, firmware, documentation. In the era of search-engine-driven problem-solving, attackers can augment supply-chain compromise with well-crafted untrustworthy advice on random websites to influence behaviour.

- System designers
  - For your system
  - For components on which you depend
- System builders
  - The factory in China building your widgets
  - A supplier to that factory who delivers parts
  - A supplier to that factory who delivers machines
- The delivery chain

## 6. Privacy attackers

For the Australian regulatory frame layered over privacy threats (Privacy Act 1988; 13 APPs; NDB scheme; OAIC), see `australian-privacy-landscape.md`. The regulator's posture (the OAIC's civil-penalty proceedings against Optus, Medibank, Latitude) is a real consequence for systems exposing the attacker classes below to AU personal information.

- Marketers
  - Systems designers who rely on advertising models
  - Component libraries who sell to marketers
- Data brokers
- Stalkers
- Identity thieves
- The NSA or other national intelligence agencies
- Police
  - Constrained by laws in the way democracies expect
  - Not/less constrained by law
- Those linking databases

## 7. Non-sentient "attackers"

Generally don't attack confidentiality or integrity — but they can absolutely impact availability:

- Natural disasters (as appropriate for your region)
- Public health disasters

## 8. The Internet Threat Model (RFC 3552)

The IETF's standard threat model for new Internet protocols. Verbatim from Rescorla and Korver, *Security Considerations Guidelines* (RFC 3552):

> *"The Internet environment has a fairly well understood threat model. In general, we assume that the end-systems engaging in a protocol exchange have not themselves been compromised. Protecting against an attack when one of the end-systems has been compromised is extraordinarily difficult. It is, however, possible to design protocols which minimise the extent of the damage done under these circumstances.*
>
> *By contrast, we assume that the attacker has nearly complete control of the communications channel over which the end-systems communicate. This means that the attacker can read any PDU (Protocol Data Unit) on the network and undetectably remove, change, or inject forged packets onto the wire. This includes being able to generate packets that appear to be from a trusted machine. Thus, even if the end-system with which you wish to communicate is itself secure, the Internet environment provides no assurance that packets which claim to be from that system in fact are."*

Two limited variants:
- **Passive attackers** — read from the network but do not write.
- **Active attackers** — can write, and possibly read.

(Note: Snowden's 2013 revelations may further change this model.)

---

## 9. Assets

**Use this section only after considering the risks and difficulties of asset-centric modelling** (see Ch. 2 and `architecting-for-success.md` §5).

### 9.1 Computers as assets

- Computers used by individuals
  - This computer
  - A laptop
  - A mobile phone
  - iPad / Kindle / Nook / e-reader
  - etc.
- Servers
  - Web server
  - E-mail server
  - Database server
  - etc.
- Security systems
  - Firewall
  - VPN concentrator
  - Log server
- Functional groups
  - Development systems
  - Financial systems
  - Manufacturing systems

### 9.2 People as assets

(More accurately *resources* than *assets*, but they can come under attack):

- Executives
  - Executive assistants
- Sysadmins
- Sales people
- Janitorial staff
- Food-processing staff
- Contractors of various stripes
- Any employee
- Citizens
- Immigrants
- Minorities
- People living with disabilities

### 9.3 Processes as assets

- Issuing a check / money transfer (including refunds)
- Shipping product (or product keys)
- Software or product development
  - Deployment
- Manufacturing
  - Integrity of product
  - Safety of workers
- Hiring

### 9.4 Intangible assets

The reasoning for including these is that they appear on the balance sheet. But there's a chasm between intangibles and threats you can actually mitigate:

- Reputation or goodwill
- Intellectual property
- Stock price
- Executive attention
- Operational staff attention
- Employee morale

### 9.5 Stepping-stone assets

Assets only in a limited sense — but sometimes useful as targets:

- Authentication data
  - Username / password
  - Physical access tokens
  - Mobile phones pretending to be access tokens
- Network access
- Access to a particular computer

---

## 10. Attacker lists

### 10.1 Barnard's list

From Robert Barnard's *Intrusion Detection Systems* (1988), also covered in Anderson's *Security Engineering* (2nd ed., 2008). Four attackers:

- **Derek** — 19-year-old addict looking to steal to pay for drugs.
- **Charlie** — cat burglar, convicted seven times.
- **Bruno** — "gentleman criminal", steals art or other high-value items.
- **Abdurrahman** — heads a cell of militants with military weapons training and technical support from a small government.

### 10.2 Verizon's lists

From the Verizon Data Breach Investigations Report (DBIR), derived from breach observation. Current edition: **DBIR 2026** (19 May 2026). Three regularly appearing actor types: <!-- Audited 2026-05-20: DBIR 2026 published 19 May 2026 per verizon.com/business/resources/reports/dbir/, retrieved 2026-05-20. -->


- Organised crime
- State affiliated
- Activists

Each characterised by industry of victims, region of operation, common actions, and assets pursued. (Verizon uses *"asset"* to mean either a machine type, like "mail server", or the data the attackers want, or both — yet another example of *"asset"* reducing clarity.)

Suited for **operational** threat modelling. Securosis variant adds "competitor" and replaces "activists" with "unsophisticated".

Verizon's RISK team also has the **A4 Threat Model**: Actors, Actions, Assets, Attributes. Better for categorising incidents than predicting them.

### 10.3 OWASP threat agents

Verbatim from OWASP (2012):

- **Non-Target Specific** — viruses, worms, Trojans, logic bombs.
- **Employees** — staff, contractors, operational / maintenance personnel, or security guards who are annoyed with the company.
- **Organized Crime and Criminals** — target information of value to them (bank accounts, credit cards, IP that can be converted to money). Often use insiders.
- **Corporations** — engaged in offensive information warfare or competitive intelligence. Partners and competitors.
- **Human, Unintentional** — accidents, carelessness.
- **Human, Intentional** — insider, outsider.
- **Natural** — flood, fire, lightning, meteor, earthquakes.

### 10.4 Intel TARA — Threat Agent Risk Assessment

Intel's *Threat Agent Library (TAL)* has 22 threat agents; a 16-agent derivative appears in the U.S. DHS *IT Sector Baseline Risk Assessment*. Full libraries confidential; the published TARA paper (Rosenquist, 2009) lists profile names:

- Competitor
- Data miner
- Radical activist
- Cyber vandal
- Sensationalist
- Civil activist
- Terrorist
- Anarchist
- Irrational individual
- Government cyber warrior
- Organized criminal
- Corrupt government official
- Legal adversary
- Internal spy
- Government spy
- Thief
- Vendor
- Reckless employee
- Untrained employee
- Information partner
- Disgruntled employee

---

## 10.5 Modern adversary catalogues

Aucsmith's eight personas (§12 below) are pedagogically useful but date from 1999. Contemporary practice supplements them with **continuously-updated, named-adversary catalogues** maintained by vendors and MITRE. These give analysts concrete, recent reference points when answering *"who would do this?"*. The catalogues complement Aucsmith — they do not replace it.

<!-- Audited 2026-05-20: section added per topic-additions.md §4 (medium-priority). Aucsmith personas (§12) preserved as pedagogical baseline; modern catalogues added as complementary references. -->

- **MITRE ATT&CK Groups** (`attack.mitre.org/groups/`) — public catalogue of named adversary groups (G####), with mapped tactics, techniques, software, and campaign references. Updates ship with each ATT&CK release; current Enterprise matrix is **v19.2** (28 April 2026). <!-- Audited 2026-09-16: ATT&CK v19.2 (agile release updating Groups and Software) confirmed current per attack.mitre.org/resources/versions/, retrieved 2026-09-16; no v20 yet. -->
- **Mandiant UNC numbering** (Uncategorised Cluster) — Mandiant's pre-attribution working identifier for intrusion clusters (e.g. UNC5537 for the 2024 Snowflake credential-theft campaign). Once attribution stabilises, clusters may be renamed to APT## groups.
- **CrowdStrike adversary naming** — animal-themed naming by nation-state alignment (Bear = Russia, Panda = China, Kitten = Iran, Chollima = North Korea), with criminal actors named Spider. Published in the annual *Global Threat Report* (current: 2026 edition, 24 February 2026).
- **Microsoft Storm- and Sea- naming** — Microsoft's adversary-naming taxonomy. *Storm-####* denotes emerging or unattributed groups; weather-family names (e.g. *Midnight Blizzard*, *Forest Blizzard*) denote attributed groups by nation-state or motive family. Documented in the *Microsoft Digital Defense Report* (current: 2025 edition).
- **Cross-vendor alias mapping** — because the same group carries several names (Midnight Blizzard = Cozy Bear = APT29 = UNC2452), Microsoft and CrowdStrike announced a joint threat-actor naming alignment on 2 June 2025, with Google/Mandiant and Palo Alto Unit 42 contributing. The mapping is published at `learn.microsoft.com/en-us/unified-secops-platform/microsoft-threat-actor-naming`. It aligns aliases across taxonomies; it does not create a single universal name. Use it when reconciling vendor reports before citing a group in a threat model. <!-- Audited 2026-09-16: added per batch pointer on vendor naming-scheme changes; announcement verified at microsoft.com/en-us/security/blog/2025/06/02/announcing-a-new-strategic-collaboration-to-bring-clarity-to-threat-actor-naming/, retrieved 2026-09-16. -->
- **Verizon DBIR actor categories** (organised crime, state-affiliated, internal, partner, hacktivist) — updated annually; see Verizon DBIR 2026 (19 May 2026) for the current categorisation and incidence statistics.
- **ICS / OT adversary groups** (added per GitHub feature request #3, 2026-05-25). For systems within scope of `ot-ics-iot-threats.md`, the named adversary catalogue most teams cite includes: **Sandworm Team** (G0034 / FROZENBARENTS / Voodoo Bear) — attributed to GRU Unit 74455; responsible for Industroyer (2016), NotPetya (2017), Industroyer2 (2022); **XENOTIME** (TEMP.Veles) — attributed to Triton/Trisis (2017) Saudi petrochemical SIS attack; **VOLTZITE / Volt Typhoon** — China-attributed; pre-positioning across US critical-infrastructure OT environments; **ELECTRUM**, **CHRYSENE**, **DYMALLOY**, **MAGNALLIUM** in Dragos's threat-group catalogue. Dragos's annual *Year in Review* is the canonical industry source for OT-active named-group counts (currently 23+ active groups). Cross-reference `ot-ics-iot-threats.md` §9 for incident-by-incident attribution.

---

## 11. Personas and archetypes

Alan Cooper developed the **persona** concept in *The Inmates are Running the Asylum* (1998) and refined it in *About Face 3* (Wiley, 2012). Personas in user-interface design are based on **research** — Cooper defines a seven-step process:

1. Identify behavioural variables.
2. Map interview subjects to behavioural variables.
3. Identify significant behaviour patterns.
4. Synthesise characteristics and relevant goals.
5. Check for completeness and redundancy.
6. Expand descriptions of attributes and behaviours.
7. Designate persona types.

The reason for personas in UX is that **people use a product to accomplish goals** — personas ensure features get built in support of those goals. Threat-modelling personas have a paradox: unless your software has a *"give me administrator access"* button, attackers will *not* use the features you create in the way you intend, to accomplish their goals. Persona-driven threat modelling works only when you commit to the same level of research-driven rigour Cooper demands.

---

## 12. Aucsmith's Attacker Personas

From "Threat Personas" by Aucsmith, Dixon, and Martin-Emerson (Microsoft, 1999-2003). A well-worked-through empirical model. Anti-users — those breaking into, controlling, or misusing systems — cluster on two axes:

**Motivation:**
- **Curiosity** — *"because it was there"*; experimentation; some vandalism along the way; not motivated by fame or gain. Physical analogy: kids vandalising local parks.
- **Personal fame** — like to see their name in lights, build reputation among comrades. Financial gain not the goal. Physical analogy: street-blocking WTO protesters.
- **Personal gain** — spammers, financial-fraud actors. Bank-robber analogy.
- **National interests** — political ends. Legitimate (NSA, GCHQ) and illegitimate (Al-Qaeda, others).

**Skill:**
- **Script kiddie** — uses tools others write; no real system knowledge; just follows instructions.
- **Undergraduate** — bits of experience plus some undergrad CS; can tailor an attack slightly but mostly uses others' tools.
- **Expert** — writes the worms, the worm generators, the snooping applications. Comfortable in kernel code and protocol traces. *"Experts of the underground."*
- **Specialist** — extensive specialised training (PhD level), access to critical resources (funds, source listings), highly methodical. Snooping is their job, not their pastime.

Applied to FBI data, eight distinct personas emerge:

### 12.1 David "Ne0phyate" Bradley — Vandal

- **Motivation:** Curiosity. Experimentation. Quintessential script kiddie.
- **Skill/education:** Freshman in computer science.
- **Span of influence:** None. Depends on publicly available tools.
- **Collaboration:** Does not contribute; is a *"lurker"*.
- **IT experience:** None.

Most common type of attacker. Frequently participates in DDoS attacks. Computer "expert" for family and friends. Frequently plays computer games. Very little programming experience, restricted to scripting websites. *"No clue"* about details of attacks; persistent, has time; will try anything regardless of consequences (e.g. runs Windows attacks against Linux). Never attacks early morning (sleeping); attacks late evening / weekends.

Previous accomplishments: 3-day TCP/IP SYN-flood DoS against a nonprofit; failed ICMP ping-of-death; DoS-script kick of friends from IRC; failed root attempt on his department's lab; participation in two large DDoS attacks against well-known sites.

Scope: popular websites, his school's network, friends' computers, neighbours' computers on his cable modem segment.

### 12.2 JoLynn "NightLily" Dobney — Trespasser

- **Motivation:** Personal fame; bragging rights. Experimentation. Basic programming and network knowledge.
- **Skill/education:** Self-taught. Heavily reads news groups.
- **Span of influence:** None. Depends on publicly available tools.
- **Collaboration:** Does not contribute; is a *"lurker"*.
- **IT experience:** Limited; typical low-level system jockey.

Computer "expert" for family and friends. Plays games. A little more knowledge than script kiddies but not much; likes experimenting. Some programming; system scripts and standard component configuration. Mostly self-taught; possibly a computer-tech degree.

Employer: computer technician in a medium-sized manufacturing plant.

Previous accomplishments: periodic library-website DDoS via IRC; nightly cable-modem network scans for open computers; Sub7 Trojan plants on open computers; persistent DoS against her library over a 25-cent late fee; unintentional destruction of data on a medium-sized website when her Trojan crashed the web server.

### 12.3 Sean "Keech" Purcell — Defacer

- **Motivation:** Seeks to change public opinion; vent personal anger. Conscience; morally-motivated political goals. Personal fame.
- **Skill/education:** Enrolled in an MS in computer science. Attends Black Hat.

Moderate programming/network experience, mostly applications. Completed undergrad in CS. Enrolled in MS in CS. Reasonably skilled; doesn't write original exploits but cobbles together new combinations and modifies existing ones. Active member of the Animal Liberation Front (released 10,000 minks from a local farm). *Differs from a terrorist only by a matter of degree*; same essential motivation, similar (less sophisticated) methods.

Employer: full-time student.

Previous accomplishments: changed FRAMESET URLs of a wood-products company's home page leaving the company name intact while replacing content with a political diatribe; redirected the same company's home page to an environmental advocacy group via an IIS vulnerability; DDoS against the same company.

### 12.4 Bryan "CrossFyre" Walton — Author

- **Motivation:** Personal fame among his small circle of *"authors"*.
- **Skill/education:** Holds an MS in computer science.
- **Tools/technologies:** Contributes public tools for others to use.

Computer "expert" for family and friends. Extensive programming and network experience in applications and systems. MS in CS. Reads and contributes to news groups; one of the *"experts"*. Hard to track down; what's known is by rumour and innuendo. Writes the exploit (perhaps just the kernel) and lets others (using toolkits) build and launch the actual worm or virus. **Often learns about holes by examining the patches and fixes the vendor ships** (comparing pre- and post-patch code).

Employer: a medium-sized network management company.

Previous accomplishments: wrote and launched Slammer (a very sophisticated worm — unusual that he launched it himself); wrote the core of MSBlaster (others packaged and launched it); less successful exploits against IIS and Apache; time-limited propagation-test worms; recently contributed a new worm tool that makes it easy to launch the same worm against different operating systems.

Span of influence: highly influential.

### 12.5 Lorrin Smith-Bates — Insider

- **Motivation:** Personal gain. Intense dislike for her employer.
- **Skill/education:** BS in computer science. Three years' experience as a database administrator.
- **Span of influence:** Very limited. Does not actively participate in the underground community.

Regular but not avid user (not a frequent gamer). Some programming, mostly application-level, some systems-level. Held internships as a phone-support technician and as a network jockey. Three years as a DB admin for the accounting database; highly trusted by the organisation; usually has access to bookkeeping functions and/or systems.

Employer: medium-size retail firm.

Previous accomplishments: modified the access permissions on the purchasing database; set herself up as a vendor and billed the company for consumables — was caught when an in-depth audit detected the discrepancy. In a previous job with a large NY bank she initiated a false interbank (SWIFT) transfer into an accomplice's London account.

Scope: limited to her current employer.

### 12.6 Douglas Hite — Thief

- **Motivation:** Personal gain. The thrill of succeeding.
- **Skill/education:** BS in computer science. Eight or more years of system-level programming experience.

Computer "expert" for family and friends. Plays games. Substantial programming experience in both applications and especially systems. Eight or more years writing drivers for remote-control devices. **Effectively a member of organised crime moving into the computer world** — the fastest-growing segment of computer crime (e.g. the Russian Mafia is getting very good at this).

Employer: crime-based organisation. May hold a day job.

Previous accomplishments: obtained credit-card numbers from CDNow via a 24-byte SQL injection; offered goods on eBay and bought them with stolen numbers (pocketing the auction price, leaving the victim with hot goods). Attacked a medium-sized doctor's office just before payday, redirecting all direct-deposit info to his account, then redirected back after payday, covering tracks. Modified DNS entries for a ticket agency, redirecting form-POST ticket purchases to a false clearinghouse, collecting and cashing the real tickets at different airports.

### 12.7 Mr. Smith — Terrorist

- **Motivation:** National interests. Highly motivated by ideology.
- **Skill/education:** MS in computer science. Seven or more years of systems-level programming.
- **Span of influence:** Limited to his ideological organisation. Quiet; does not seek to influence outsiders.
- **Collaboration:** Member of an ideological organisation. Works with assigned team members.
- **IT experience:** Several years as a systems-level programmer.

Trained in weapons and explosives. Deeply committed to the ideological principles of his organisation.

Previous accomplishments: hacked into a Kuwaiti airline reservation system, found flights carrying Kuwaiti royal family members, relayed information to a compatriot who blew up the plane in flight. Stole information on aerosol physics for chemical-weapons manufacture. Located a truck shipment of organophosphates (nerve-gas precursor) in England and assisted with hijacking it.

Scope: worldwide.

### 12.8 Mr. Jones — Spy

- **Motivation:** National interests.
- **Skill/education:** PhD in computer science (thesis: *"Fault Injection into Cryptographic Protocols"*). Continuous and ongoing education and training.

Has access to most source code (legally or illegally obtained).

Employer: government agency.

Previous accomplishments: by bridging through a dual-homed laptop, simultaneously connected to both the Internet and a VPN, "echoed" every packet sent or received via modified network drivers to a secure collection point. Modified the random-number generator in an OEM software image by reducing the complexity of the LFSR and then encrypting the output with a public key.

Scope: worldwide.

---

## How to use this catalogue

1. **For *"who would do that"* objections** — `organisational-adoption.md` §6.2. Find a persona above who plausibly would do *exactly* that, or a public attack-instance fitting the persona.
2. **For *"think like an attacker"* support** — `experimental-approaches.md` §6.2. Hand a participant a persona to anchor the thinking.
3. **As a reviewing lens** — once your threat model is drafted, walk each of these (or each Verizon actor, OWASP agent, Aucsmith persona) against your DFD and ask *"does this person have a way in?"*.

---

## Cross-references

- For the software-centric alternative to attacker-centric and asset-centric modelling, see `stride.md` and `attack-trees.md`.
- For why asset-centric stymies flow, see `architecting-for-success.md` §5.
- For "think like an attacker" critique, see `experimental-approaches.md` §6.2.
- For ceremony-level human analysis (very different scope from this attacker catalogue), see `domain-human-factors.md`.
- For threat-actor categories specific to crypto (Eve, Mallory, Trent, Victor), see `domain-cryptosystems.md` §2.
- **For contemporary named adversary groups (APT29 / Midnight Blizzard, Storm-0558, Scattered Spider / Octo Tempest / UNC3944, UNC5537, TeamTNT, Kinsing, Lapsus$, APT41) — the modern parallel to Aucsmith's personas — see `mitre-attack-cloud-and-containers.md` §5** and the live ATT&CK Groups database (`attack.mitre.org/groups/`).
