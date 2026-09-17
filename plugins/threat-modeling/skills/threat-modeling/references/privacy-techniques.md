# Privacy Threat Modelling Techniques

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 6 ("Privacy Tools"), and Ch. 8 §"Mitigating Privacy Threats".

For the Australian regulatory layer (Privacy Act 1988; 13 APPs verbatim with threat-modelling implications; NDB scheme; 2024 amendments including ADM transparency; CDR; IVS Act 2023), see `australian-privacy-landscape.md`. The techniques below are jurisdiction-neutral; the AU file is the regulatory frame Australian-operating teams layer on top.

Privacy threat modelling is an emergent area, less prescriptive than security threat modelling. Unlike security threats (a property is violated), privacy threats are *required privacy properties* being violated — and **defining what those properties should be is itself contested**. Most people are *privacy pragmatists*: they make trade-offs. Treating privacy as a waste of engineering is wrong (people pay for curtains, mailboxes, prepaid phones); treating it as universally non-negotiable is also wrong (most people accept some collection in exchange for service).

These techniques are easier to execute on **operational systems** (you control deployment) than on **boxed software** (where deployment context is unknown). IETF-style protocol analysis is the exception — it works on protocols regardless of operator.

Because the field is young, **none of these techniques carries crisp exit criteria** in Ch. 6.

## Table of contents

1. Solove's Taxonomy of Privacy
2. IETF Privacy Considerations for Internet Protocols (RFC 6973)
3. Privacy Impact Assessments (PIAs)
4. The Nymity Slider and the Privacy Ratchet
5. Contextual Integrity — basic and augmented decision heuristics
6. LINDDUN — STRIDE's privacy mirror (2010 original, GO 2020/2024, PRO process-centric, MAESTRO 2025)
7. Mitigating privacy threats (Ch. 8) — Minimisation, Cryptography for privacy, Compliance and Policy

---

## 1. Solove's Taxonomy of Privacy

Daniel Solove (*Understanding Privacy*, Harvard, 2008) catalogues **privacy harms** — closer to *threats with impact* than to threats alone. Shostack's adaptation (with two amendments: he adds "identifier creation" at the top; he brackets "exposure" because other security techniques cover it):

- **(Identifier creation)** — Shostack's addition, because creating a stable identifier enables most of what follows. (Solove disagrees this is a discrete harm.)
- **Information collection** — surveillance, interrogation
- **Information processing** — aggregation, identification, insecurity, secondary use, exclusion
- **Information dissemination** — breach of confidentiality, disclosure, increased accessibility, blackmail, appropriation, distortion, [exposure]
- **Invasion** — intrusion, decisional interference

**Terms that may not be self-evident:**
- *Surveillance* harm is twofold: the uncomfortable feeling of being watched, and behavioural change.
- *Identification* = associating data with a flesh-and-blood person.
- *Insecurity* = the psychological state of a person made to feel insecure (not a technical state).
- *Secondary use* harm = erosion of societal trust.
- *Exclusion* = using collected information to exclude the provider (or others) from a benefit.

### Where to look on a DFD for each harm

| Harm | DFD location |
|---|---|
| Identifier creation | Reasonably easy for a developer to spot |
| Surveillance | Where data is collected about a broad swath of people, or collected in ways a person won't notice |
| Interrogation | Data collection points, e.g. `* required` web form fields. The tendency to lie on forms is a response to the interrogation harm. |
| Aggregation | Inbound data flows from external entities |
| Identification | Together with aggregation, or where the system has in-person interaction |
| Insecurity | Where data is brought together for a decision |
| Secondary use | Crossing trust boundaries — including boundaries customers *expect* but you haven't drawn |
| Exclusion | Decision points, especially fraud-management decisions |
| Information dissemination (all flavours) | Outbound data flows, especially across trust boundaries |
| Intrusion | In-person intrusion — skip if your system has no in-person features |
| Decisional interference | A *requirements* discussion more than a threat-modelling one |

Solove's taxonomy is **most usable by privacy experts** — analogous to how STRIDE is most usable by security experts. Pair it with a DFD that explicitly traces personal data.

---

## 2. IETF Privacy Considerations for Internet Protocols (RFC 6973)

Informational RFC by Cooper et al. (2013). The IETF requires consideration of security threats; since 2013 they sometimes require privacy consideration too. Useful even outside the IETF when designing network protocols.

### Combined security-privacy threats

- Surveillance
- Stored data compromise
- Mis-attribution or intrusion (here "intrusion" = unsolicited messages and DoS, not break-ins)

### Privacy-specific threats

- Correlation
- Identification
- Secondary use
- Disclosure
- Exclusion (users unaware of what others may be collecting)

### Mitigations (per the RFC)

- Data minimisation
- Anonymity
- Pseudonymity
- Identity confidentiality
- User participation
- Security

Tied closely to protocol design but the abstraction is clear, free, and useful for any networked threat-modelling exercise.

---

## 3. Privacy Impact Assessments (PIAs)

Per Australian privacy expert Roger Clarke, a PIA is *"a systematic process that identifies and evaluates, from the perspectives of all stakeholders, the potential effects on privacy of a project, initiative, or proposed system or scheme, and includes a search for ways to avoid or mitigate negative privacy impacts."*

A PIA is the privacy analog of security threat modelling but **integrates its steps more tightly** than the four-question framework does. PIAs also typically:

- Sit in social context, not just technical context.
- Care about responsible-person identification, oversight roles, document status — all of which are normally out of scope for security threat modelling.

### Sample PIA structure (Office of the Victorian Privacy Commissioner)

A PIA Report table of contents:
1. Description of the project
2. Description of the data flows
3. Analysis against "the" Information Privacy Principles
4. Analysis against the other dimensions to privacy
5. Analysis of the privacy control environment
6. Findings and recommendations

Step 2 is just a DFD. Steps 3 and 4 are very similar to threat-finding building blocks. **A PIA can plug into the four-question loop** as the privacy companion to STRIDE.

The right privacy principles to test against vary by jurisdiction. Some PIA guidance documents (Victorian, NIST, Canadian OPC) include extensive threat lists usable as guided brainstorming prompts even when the PIA itself is not legally required.

---

## 4. The Nymity Slider and the Privacy Ratchet

Ian Goldberg (University of Waterloo, 2000): **nymity** = *"the amount of information about the identity of the participants that is revealed [in a transaction]"*. From the Latin for *name* (giving *anonymous* "without a name" and *pseudonym* "like a name").

```
Verinymity ────► Persistent Pseudonym ────► Linkable anonymity ────► Unlinkable anonymity
Government ID         Pen name              Prepaid phone cards          Cash payments
Credit card #
Address
                LESS PRIVACY ─────────────────────────────────►  MORE PRIVACY
```

**The Privacy Ratchet:** it's easy to move *toward* more nymity, extremely hard to move away from it. E-cash protocols deliver near-cash privacy properties — but transmitting them over TCP loses most of those properties.

Linkability sits next to nymity: it is the ability to combine two records into a single record (or virtual record). Identifiers with strong linkability (e-mail addresses, phone numbers, government IDs) escalate threats. Latanya Sweeney (2002) showed that **date of birth + gender + ZIP code uniquely identifies 87% of the U.S. population**, even without strong identifiers. Re-identification of "anonymous" datasets is a real, well-documented threat (AOL, Netflix, others).

**How to use in threat modelling:** measure how much identity information a protocol/system reveals, and *compare* designs against each other. The slider is an *adjunct* to other techniques, not a replacement.

---

## 5. Contextual Integrity

Helen Nissenbaum (*Privacy in Context*, Stanford, 2009). Insight: most privacy issues happen when information is taken from one **context** and brought into another.

### Defining context

A context has associated **roles, activities, norms, and values**. Examples: a hospital (roles include doctor, patient, nurse, family member, administrator); a school; a workplace; a church. Contexts nest and overlap — Catholic Boston, Baptist Mississippi, and Unitarian San Francisco are subcontexts within "U.S. church". An event can be "in a work context" without being in the office.

**Norms** (in Nissenbaum's sense) are characterised by four parameters: **context, actors, attributes, and transmission principles**.
- *Actors* = senders, recipients, and information subjects.
- *Attributes* = the nature of the information (e.g. the particulars of a disease).
- *Transmission principle* = a constraint on how information flows from party to party.

Contextual integrity is **violated** when the informational norms of a context are breached.

### 5.1 Contextual Integrity Decision Heuristic (basic)

Post-incident analytic tool. Five steps:

1. Establish the prevailing context.
2. Establish key actors.
3. Ascertain what attributes are affected.
4. Establish changes in principles of transmission.
5. **Red flag** — if the new practice generates changes in actors, attributes, or transmission principles, the practice is flagged as violating entrenched informational norms and constitutes a *prima facie* violation of contextual integrity.

**Application to threat modelling:** actors overlap strongly with Cooper's *personas* (you don't need persona definitions for bad actors — any data flow outside the intended participants is already a violation). Information transmissions and attributes are visible on data-flow or swim-lane diagrams produced for normal security threat modelling. The trigger for re-running the heuristic on a new version of a model is **introduction of new human entities or new data flows**.

### 5.2 Augmented Contextual Integrity Heuristic

Longer, more prescriptive. Predicts privacy issues rather than just diagnosing them:

1. Describe the new practice in terms of information flows.
2. Identify the prevailing context.
3. Identify information subjects, senders, and recipients.
4. Identify transmission principles.
5. Locate applicable norms; identify significant changes.
6. *Prima facie* assessment.
7. **Evaluation 1:**
   - a. Consider moral and political factors.
   - b. Identify threats to autonomy and freedom.
   - c. Identify effects on power structures.
   - d. Identify implications for justice, fairness, equality, social hierarchy, democracy, etc.
8. **Evaluation 2:**
   - a. Ask how the system directly impinges on the values, goals, and ends of the context.
   - b. Consider moral and ethical factors in light of the context.
9. Decide.

This is not an afternoon's work. Steps 1, 3, 4 map to DFD work; steps 7 and 8 produce reusable evaluations of organisational context.

### 5.3 Perspective on Contextual Integrity (per Shostack)

Provides deep insight into many privacy problems. Strong predictive potential. But:

- Spelling out all aspects of a context can be tedious (Nissenbaum's own word) — and skipping the spelling-out causes you to miss the threats it would have surfaced.
- Fixing a context in software-engineering taxonomies risks deviation as social norms evolve.
- The act of categorisation itself, which software engineers do as a matter of course, can ossify a definition that should remain fluid.

---

## 6. LINDDUN — STRIDE's privacy mirror

Mina Deng et al. (Katholieke Universiteit Leuven, 2010). Explicit mirroring of STRIDE-per-Element for privacy. LINDDUN has evolved into a family of methodologies maintained by the DistriNet research group at KU Leuven: the original full method (2010), the lightweight workshop variant **LINDDUN GO** (2020; card deck redesigned 2024), and the systematic process-centric variant **LINDDUN PRO**.

<!-- Audited 2026-05-25: substantially rewritten to cover LINDDUN GO (2020 / 2024 redesign) and LINDDUN PRO; threat-category names updated to current canonical form per linddun.org/threat-types/, retrieved 2026-05-25. Closes GitHub feature request #1. -->

### 6.1 The seven threat categories — current canonical form

Per `linddun.org/threat-types/` (retrieved 2026-05-25), the seven categories are stated verbatim as:

1. **Linking** — associating data items or user actions to learn more about an individual or group.
2. **Identifying** — learning the identity of an individual, through leaks, deduction, or inference.
3. **Non-repudiation** — being able to attribute a claim to an individual. (A privacy *threat*; the dual security *property* is desirable — the duality is intentional and is LINDDUN's most thought-provoking pedagogical hook.)
4. **Detecting** — deducing the involvement of an individual through observation.
5. **Data disclosure** — excessively collecting, storing, processing or sharing personal data.
6. **Unawareness & Unintervenability** — insufficiently informing, involving or empowering individuals in the processing of their personal data.
7. **Non-compliance** — deviating from security and data management best practices, standards and legislation.

**Change from Shostack 2014's rendering.** Shostack's Ch. 6 list — based on Deng 2010 — labels the U as *Content Unawareness* (user-side awareness only) and the final category as *Policy and consent Noncompliance*. The current KU Leuven canonical rendering combines *unawareness* with *unintervenability* (the data subject's ability to intervene in processing — access, erasure, portability, restriction) into one category, and shortens the final category to *Non-compliance*. If you encounter older LINDDUN material that splits these or labels the U as "Content Unawareness", it is the 2010 rendering — the categories have since been unified.

### 6.2 LINDDUN (2010, original) — historical context

The original methodology (Deng, Wuyts, Scandariato, Preneel, Joosen 2010) is the version Shostack 2014 Ch. 6 cites. It comprises a STRIDE-per-Element-style mapping table from DFD element types to LINDDUN threat categories, a catalogue of threat trees walking out each property violation, and a requirements-discovery method. It remains useful as background. New engagements should use GO or PRO.

### 6.3 LINDDUN GO (2020; card deck redesigned 2024) — workshop pattern

Wuyts, Sion, Joosen and colleagues (IWPE 2020). A lightweight, card-deck-driven variant designed to remove the start-up friction of full LINDDUN — the 2020 paper replaced the 100-leaf threat-tree walk with **35 threat-type cards**; the 2024 redesign refines this to **33 cards** built on an updated threat knowledge base. Roughly the privacy-side parallel of Elevation of Privilege for security: a workshop where each card prompts a structured discussion on whether a specific privacy threat applies to the team's system.

**When to choose GO over PRO:**
- Cross-functional team (architects, developers, privacy officers, legal) where structural DFD analysis is too heavy.
- Sprint-pace privacy threat modelling where a 60-minute to 4-hour workshop is the available slot — pairs naturally with the time-boxed patterns in `time-pressured-threat-modelling.md`.
- Early discovery / kickoff, when the system DFD is not yet stable enough to drive interaction-by-interaction analysis.
- Teams new to privacy threat modelling who would stall on the LINDDUN PRO mapping table.

The card deck plus a system sketch are all that is required — no mapping tables and no threat-tree catalogues during the session. The cards are self-contained.

### 6.4 LINDDUN PRO — process pattern

The systematic DFD-iteration variant. PRO takes a Data Flow Diagram as input and iterates **over every interaction between DFD elements**, considering the *sending*, *transfer* and *receiving* of data at each interaction. Threat elicitation is guided by the LINDDUN threat trees and a mapping table.

**When to choose PRO over GO:**
- Accountability and traceability of the analysis are required (regulated industry, PIA support, audit trail).
- The system has a stable DFD and the team can sustain a longer engagement.
- A more exhaustive coverage of the privacy threat space is needed than a card-deck workshop will produce.

The cost is lead time: PRO is longer than GO and assumes a privacy-engineering trained analyst is in the room. PRO's per-interaction walk mirrors STRIDE-per-Element / STRIDE-per-Interaction in structure — analysts familiar with STRIDE find PRO's flow recognisable.

### 6.5 LINDDUN MAESTRO (2025) — architecture-framework extension

For completeness: KU Leuven published *LINDDUN MAESTRO* in 2025 (Sion, Van Landuyt, Wuyts, Joosen) as an architecture-framework-aware extension addressing reusability and knowledge-structure limitations identified in the GO / PRO line. The journal version appeared in *Software and Systems Modeling* (Springer, 2026); MAESTRO extends the DFD with six architectural viewpoints — application, communication, data, data subject, data lifecycle, and data access. `linddun.org` now lists MAESTRO alongside GO and PRO, but GO and PRO remain the recommended starting points for most engagements — consult `linddun.org` and current literature before planning a 2026+ engagement that would otherwise benefit from architecture-framework-level rigour. <!-- Audited 2026-09-16: LINDDUN GO / PRO / MAESTRO all confirmed current per linddun.org (GO knowledge base refreshed; GO presented at RSAC April 2026; MAESTRO journal paper in Software and Systems Modeling), retrieved 2026-09-16. Seven threat-category names unchanged. -->

### 6.6 Perspective (per Shostack and the current literature)

LINDDUN remains *the* serious privacy threat-modelling methodology in the same way STRIDE remains the serious security threat-modelling methodology. The terminology is still steep on first encounter, but GO has flattened the on-ramp substantially. Plug LINDDUN (GO or PRO) into the four-question framework next to or in place of STRIDE — they are complementary, and a system with both security and privacy stakes warrants both.

**Cross-references:** LINDDUN GO is the privacy-side parallel of the Elevation of Privilege card game — see `eop-card-deck.md`. For NIST Privacy Framework v1.1 (the privacy counterpart to CSF 2.0; still an Initial Public Draft as of September 2026, final pending), see `requirements-cookbook.md` §6.5. <!-- Audited 2026-09-16: NIST Privacy Framework v1.1 confirmed still IPD (NIST CSWP 40 ipd), no final release, per csrc.nist.gov/pubs/cswp/40, retrieved 2026-09-16. -->

---

## 7. Mitigating privacy threats (Ch. 8)

Three approaches: **avoid collecting** (minimisation), **encrypt cleverly**, or **constrain how data is used** (compliance and policy).

### 7.1 Minimisation

It is impossible to misuse information you don't have. **Minimisation is more reliable than any policy control on collected data.** Trade-off: minimising eliminates analytical utility.

Holly Towle's "personal data as toxic waste" framing (Towle, 2009) — ten principles for handling personally identifying information:

1. Do not touch it unless you have to.
2. If you have to touch it, learn how or whether to do so — mistakes can be fatal.
3. Do not use normal methods to transport (transfer) it.
4. Attempt to crack the whip over contractor handling.
5. Do not store some of it at all.
6. Store what you need, in a manner avoiding spills; limit access.
7. Be alert for suspicious odours and other red flags.
8. Report spills to relevant people and agencies.
9. Dispose of it only by special means.
10. Get ready to be sued or to incur unreasonable expense no matter how much care you take.

### 7.2 Cryptography for privacy

Each technique answers a different threat:

- **Hashing or encrypting data** — useful against accidental viewing or simple DB queries. *Warning:* simple hashing fails if the attacker can dictionary-attack — for SSNs, that's a billion hashes, cheap on modern hardware. For low-entropy data, encrypt with unique key + initialisation vector per plaintext.
- **Split-key systems** — useful when you fear unauthorised decryption. Encrypt as `m = ek1(ek2(plaintext))` so multiple parties must cooperate. For *availability* threats, k-of-n schemes allow recovery from a subset of keys.
- **Private Information Retrieval (PIR)** — useful when the threat is a DB owner watching client queries. PIR is bandwidth-intensive (retrieves much more than asked to mask what was wanted).
- **Differential Privacy** — useful when the threat is a *client* running multiple queries to violate the DB owner's privacy policy. Provides a way to measure information leakage and stop answering queries that exceed a budget. Strong protection — for a specific, formal definition of privacy.
- **Mixes and mix-like systems** — defend against traffic analysis. Maintain a pool of messages and release in batches. Use a *network* of mixes operated by different parties to avoid trusting a single mix. Two modes: interactive-time (Tor-like; usable for web browsing but weaker against traffic analysis) and batch (stronger, but adds latency).
- **Blinding** — defends against surveillance that uses cryptographic keys as identifiers. Example: anonymous voting registration where the certificate authority must validate Alice's right to vote without learning she voted. Alice multiplies her key by a blinding factor before sending; the CA signs the product; Alice divides out the factor. Maths is commutative in just the right way.

For any of these, **read the proper crypto literature before implementing** — see `domain-cryptosystems.md`.

**Data clean rooms and privacy-preserving record linkage** combine these primitives (SMPC, DP, TEEs) in managed environments where two or more parties run joint analytics without exposing raw data. AWS Clean Rooms, Snowflake Data Clean Rooms (GA on AWS/Azure/GCP since May 2024), Decentriq, Privacera, Google Ads Data Hub are the dominant offerings. For the design-time TM (operator-as-adversary and counterparty-as-adversary in the same model; budget management; the AU APP 8 / APP 11 / CDR overlay), see `confidential-computing-and-tees.md` §10. <!-- Audited 2026-05-26: data-clean-rooms cross-reference added per GitHub feature request #12. -->

### 7.3 Compliance and Policy

Two layers:

- **Organisational policies** — frustratingly vague statements ("only authorised people will be allowed access") that nonetheless function as requirements. Translate to a technical approach ("only members of security group X can access the data"), then enforce across the systems.
- **Regulatory requirements** — privacy law differs across jurisdictions (Australia: Privacy Act 1988 and APPs; EU: GDPR; California: CCPA/CPRA; etc.). Verify current obligations; this is a moving target.

**Industry point from Ch. 8:** in many cases organisations are *required by law* to collect data they would prefer not to hold, at great expense. There is a legitimate policy case for industry groups to argue against new and existing mandates to collect such data.

---

## Cross-references

- For STRIDE itself (the security mirror of LINDDUN), see `stride.md`.
- For requirements-cookbook coverage of privacy requirements (Fair Information Practices, Privacy by Design, Seven Laws of Identity, Microsoft Privacy Standards for Development) and **NIST Privacy Framework v1.1 (five Core functions verbatim and CSF 2.0 mapping)**, see `requirements-cookbook.md` §§7, 6.5.
- For the cryptographic primitives behind the privacy techniques, see `domain-cryptosystems.md`.
- For account-level privacy threats (names, IDs, SSNs, identity theft), see `domain-accounts-identity.md`.
- **For AI/ML-specific privacy threats (PLOT4AI, training-data memorisation, model inversion, membership inference, embedding leakage, federated-learning privacy), see `ai-privacy-techniques.md`.** <!-- Audited 2026-05-20: added cross-reference to AI/ML extension for PLOT4AI per topic-additions.md. -->
