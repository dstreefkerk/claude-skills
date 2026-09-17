# Requirements Cookbook

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 12 ("Requirements Cookbook").

Important threats violate important security requirements. Ideally those requirements are explicit, crisp, agreed within the development team, and understood by customers. Rarely the case. This file is a **cookbook of straw-man requirements** — starting points to be adapted to the system in front of you. Like a cookbook, you can't simply serve the raw text to your guests; you adapt it for the meal.

## Table of contents

1. The interplay of requirements, threats, and mitigations
2. Business requirements
3. **Prevent / Detect / Respond** — frame for requirements
4. **People / Process / Technology** — frame for requirements
5. Development vs. acquisition requirements
6. Compliance-driven requirements — §6.1 CSA CCM v4.1; §6.2 NIST CSF 2.0; §6.3 NIST SP 800-53 Rev. 5; §6.4 PCI-DSS v4.0.1
7. Privacy requirements — FIPs, Privacy by Design, Seven Laws of Identity, MPSD
8. STRIDE requirements — by AINCAA letter
9. Non-requirements — operational; warnings; Microsoft's 10 Immutable Laws

---

## 1. The interplay of requirements, threats, and mitigations

Three-way relationship:

- **Threats help identify requirements** — finding a threat may reveal an implicit requirement.
- **Real threats violate requirements** — once a requirement exists, threats against it have clear priority.
- **Impossible-to-mitigate implies non-requirement** — if you genuinely can't mitigate it, document it as a non-requirement (with caveats — see below).
- **Compliance flows mitigation → requirement** — the only case where mitigations seem to drive requirements without a threat. Many security professionals resent compliance work for exactly this reason.

**Watch out for the reductio ad absurdum:** declaring "the network is trusted, all network threats are out of scope" is silly. If you're new to threat modelling, be **extremely** cautious about removing requirements because you're unsure how to mitigate the threats. Spend days to weeks investigating what others have done in similar circumstances before declaring something out of scope. Experience makes that investigation faster.

---

## 2. Business requirements

What business stakeholders will recognise (some orgs call these *goals*, *mission*, or *vision*).

### 2.1 Outshining the competition

Use when security is a customer requirement or a competitive differentiator:

1. The product is no less secure than the typical competitor.
2. The product is no less secure as measured by X than the typical competitor.
3. The product is no less secure as measured by X than market leader Y.
4. The product will ship fewer security updates than the competition. (Caution: this can incentivise hiding vulnerabilities — don't.)
5. The product will have fewer exploitable vulnerabilities than the typical competitor.
6. The product will have fewer exploitable vulnerabilities than the market leader Y.
7. The product will be viewed as more secure than the typical competitor.
8. The product line will be viewed as more secure than the typical competitor.
9. We will be able to use security as a competitive advantage.
10. We will be able to use this security feature/property as a competitive advantage.

### 2.2 Industry requirements

Particular industries impose particular requirements: payment processing (PCI), medical devices (re-certification controlled by law — substantial defence in depth becomes a hard requirement), emergency-responder tools (likely to come under particular attack). Identify and adopt the industry-specific frame.

### 2.3 Scenario-driven requirements

Stories, scenarios, and use cases are powerful for general requirements elicitation. There's no structured way to derive security requirements from them — *security is rarely the goal of a feature*. Few product managers write *"and then Mallory will try to break into the product by..."* Even for explicit security features (e.g. access control), it's rare to have a manager write *"Alice adds a group to allow write access, then tests whether the explicit deny rule for Bob still holds."*

---

## 3. Prevent / Detect / Respond — frame for requirements

Common operational frame. (One large bank focuses most energy on response, assuming compromise.) Use as a frame for development requirements as much as for operations.

### 3.1 Prevention

#### Operational isolation
1. All production systems isolated from public Internet by firewalls.
2. All production systems isolated from internal development and operational systems (such as HR).
3. All traversals of isolation boundaries authenticated by more than IP and port numbers.
4. All production systems deployed on VMs distinct from other production systems (one app, one VM).
5. All cloud systems isolated from competitors. (Easy to write, hard to achieve.)

#### Least privilege
1. No production application runs with privileges.
2. No production application runs with privileges without a threat-model analysis and pen test.
3. Any production application that requires privileges has those privileges isolated into a small component.
4. Application acquisition includes a discussion of threat models and operational security guidance.

#### Account management (see also `domain-accounts-identity.md`)
1. Account creation is managed and tracked; service accounts have a responsible person.
2. Accounts for people are terminated when the person leaves.
3. Accounts are periodically audited to ensure someone is responsible for each.

#### Vulnerability management — your own products
1. We have a public policy encouraging the reporting of security flaws.
2. We have a public policy encouraging the reporting and make it easy to do so.
3. We have a public policy encouraging reporting by paying for them (bug bounty).
4. We have a public policy encouraging the reporting of flaws in our online services.
5. We have a public policy encouraging reporting of flaws in our online services, and explain what testing is acceptable.
6. We have automatic update functionality built into our product.
7. Automatic update functionality is on by default.
8. We support only the latest version, security fixes require an update.
9. Latest version only, fixes require updates that may include feature changes.
10. Public policy on support lifetime, security fixes for all currently supported products.
11. Public channel for vulnerability announcements, dedicated to that purpose (suitable for someone subscribing to many such feeds).

*Note:* "we will sue security researchers" backfires. Cisco CSO John Stewart on the Mike Lynn lawsuit: *"we did some silly things"* and *"we created a firestorm"*.

#### Vulnerability management — external components
1. We will only discover security issues when they're important enough for the media to discuss. (Anti-requirement.)
2. Each group maintains its own list of dependencies.
3. We maintain a single list of dependencies to track for updates.
4. We track dependencies and assign a person to read updates and generate action.
5. Dependency-tracking SLA: no more than four hours from announcement to bug filed, 24×365.
   - a. Response = risk assessment and possibly an action plan.
   - b. Response = test and roll all patches of severity X without risk assessment.
   - c. Response = deploy all patches and believe in rollback.
6. We maintain a testbed to roll out new patches before production.
7. We use VMs taken from production to test patches before rolling them in.
8. We have patch-management software that deploys to all operational services.

For contemporary supply-chain frameworks that express these requirements at higher fidelity — SLSA build provenance levels, NIST SSDF practice IDs verbatim, OpenSSF Scorecard checks, SBOM consumption and verification — see `supply-chain-frameworks.md`.

### 3.2 Detection

Most intrusions are detected by a third party — even in regulated industries. Two goals: incident detection and incident analysis. Four monitoring families (see `risk-and-tradeoffs.md` for detail): change detection, signature attack detection, anomaly attack detection, impact detection.

**Operational:**
1. We will detect attacks of type X within time Y.
2. We will detect 75% of attacks of type X within time Y, and 50% of the remainder within Y.

**Product:**
1. Our product uses the word "security" in all log messages that we expect are security related.
2. Our product logs in a way that helps detect attacks.
3. Our product logs login attempts in a way that helps detect attacks.
4. Our product tracks repeated attempts to perform any action and flags them in the logs.

The line between detection and response is fuzzy. Don't categorise rigidly.

### 3.3 Response

Plan for *"nuke the entire site from orbit; it's the only way to be sure"* (Ripley, *Aliens*). Good separation between product, configuration, and data lets a response team nuke the (compromised) product install while preserving (also potentially compromised but possibly recoverable) configuration and data. Publishing signatures/hashes for shipped code helps response teams verify integrity.

1. We have an incident response plan.
2. We have an incident response plan in a binder on a shelf somewhere. (Anti-pattern.)
3. We have an incident response plan and run annual/quarterly/monthly drills.
4. Intrusion-detection SLA: no more than four hours from detection to response execution, 24×365.
5. Intrusion-detection SLA: no more than eight business hours from detection to response, during normal business hours.
6. Our incident response plan will [not] be designed to preserve court-quality evidence.
7. Senior administrators are trained in our incident response plan.
8. All administrators are trained in our incident response plan.
9. All administrators have a wallet card with first-response steps and contact info.
10. All incidents have a lessons-learned document.
11. Lessons-learned documents are sized to the incident.
12. Lessons-learned shared with the appropriate people.
13. Lessons-learned shared with all employees.
14. Lessons-learned shared with all employees and partners.
15. Lessons-learned published when we're required to report a breach.
16. Lessons-learned published so others can learn from our mistakes. (After Amazon's major outage, Netflix used Amazon's published RCA to improve their own service.)

---

## 4. People / Process / Technology — frame for requirements

### 4.1 People

Two categories: **trustworthiness** (how much authority and discretion someone has — handled via background checks at hire and ongoing, subject to local law) and **skills** (sometimes attested by certifications).

1. Employees with cash management responsibility undergo background checks for financial crimes.
2. Employees with cash management responsibility undergo credit checks.
3. Employees with cash management responsibility undergo *regular* credit checks.
4. Employees dealing with children certify no criminal conviction.
5. Employees dealing with children certify no criminal conviction in the last seven years.
6. Employees dealing with children undergo a criminal background check.
7. Prospective employees have an opportunity to contest information returned, since background checks are often inaccurate.

### 4.2 Process

Drafting a security operations guide is a good way to elicit product security requirements.

### 4.3 Technology

This whole book is about the technology, *and yet* — focus on those technologies where you can most directly address threats. As skills grow, expand horizons along your supply chain.

---

## 5. Development vs. acquisition requirements

When developing from scratch, the addressable requirements set is much larger than when acquiring. Few systems are truly built from scratch — security requirements are constrained by inputs. Burroughs 5500 computers (1960s) had memory architecture resistant by design to stack-smashing attacks; that capability is hard to procure today. Document what you *do* and *do not* support — on Windows, defending against the administrator account is not supported (Culp, 2013).

---

## 6. Compliance-driven requirements

If you face multiple compliance frameworks, consider buying a **unified compliance framework** product — it maps across PCI, SOC2, ISO27001, HIPAA, etc.

### 6.1 Cloud Security Alliance

Two documents: the **controls domains** and the **Cloud Controls Matrix**.

Control domains: governance and enterprise risk management; legal issues; compliance and audit; information management and data security; traditional security; business continuity and disaster recovery; data centre operations; incident response; application security; encryption and key management; identity and access management; virtualisation; security as a service. (Plus architecture, portability and interoperability — less directly security-relevant.)

The Cloud Controls Matrix is currently at **v4.1** (January 2026; supersedes v4.0). CCM v4.1 and CAIQ v4.1 are combined; CSA STAR transition to v4.1 is underway. Controls are mapped across architecture areas (physical, network, compute, storage, application, data), corporate governance, cloud delivery models (SaaS/PaaS/IaaS), and service providers vs tenants. Each maps to ISO/IEC 27001:2022, ISO/IEC 27002:2022, NIST SP 800-53 Rev. 5, FedRAMP, PCI-DSS v4.0.1, and similar control families. <!-- Audited 2026-05-20: updated from CCM v4.0 to v4.1 (January 2026) per cloudsecurityalliance.org/research/cloud-controls-matrix/, retrieved 2026-05-20. -->

For AI systems in the cloud, CSA's **AI Controls Matrix (AICM)** — v1.0 released 9 July 2025, v1.1 October 2025; 243 control objectives across 18 domains — builds on CCM v4.1 and maps to ISO/IEC 42001:2023, ISO/IEC 27001:2022 and NIST AI RMF 1.0. Use it as the CCM-shaped overlay when the compliance frame is CSA STAR and the system includes AI components; see `ai-governance-and-requirements.md` for the AI governance frame itself. <!-- Audited 2026-09-16: CCM v4.1 confirmed current (refreshed 27 January 2026); AICM pointer added per cloudsecurityalliance.org/artifacts/ai-controls-matrix, retrieved 2026-09-16. -->

### 6.2 NIST Cybersecurity Framework 2.0

The NIST Cybersecurity Framework (CSF) is voluntary US guidance broadly adopted internationally. **CSF 2.0** was released 24 February 2024 and adds **Govern** as a sixth core function. The six functions verbatim:

<!-- Audited 2026-05-20: NIST CSF 2.0 section added per topic-additions.md §3 and known-issues.md, retrieved 2026-05-20. Six functions verbatim per nist.gov/cyberframework. -->

1. **Govern** — Establish cybersecurity strategy, roles, policy and oversight *(added in CSF 2.0)*
2. **Identify** — Understand assets, risks, and business context
3. **Protect** — Implement safeguards to ensure service delivery
4. **Detect** — Identify cybersecurity events and anomalies
5. **Respond** — Take action during and after incidents
6. **Recover** — Restore capabilities and services post-incident

The Govern function was added to recognise that cybersecurity outcomes depend on organisational risk-management context — leadership, policy, roles, and oversight. For Australian-operating teams, Govern maps closely to APRA CPS 230 (Operational Risk Management, effective 1 July 2025; targeted amendments effective 1 July 2026) and the governance pillar of Australia's Voluntary AI Safety Standard (September 2024 — condensed for general use into DISR's *Guidance for AI Adoption*, October 2025, whose first essential practice is *decide who is accountable*). See `australian-privacy-landscape.md` and the financial-services regulatory frame for the AU mapping. <!-- Audited 2026-09-16: NIST CSF 2.0 six functions confirmed unchanged per nist.gov/cyberframework; CPS 230 targeted amendments (finalised 30 April 2026, effective 1 July 2026) per apra.gov.au; Guidance for AI Adoption per industry.gov.au/publications/guidance-for-ai-adoption — mandatory AI guardrails did not proceed (National AI Plan, December 2025). Retrieved 2026-09-16. -->

### 6.3 NIST SP 800-53 control families

The canonical US federal control catalogue. Current edition: **NIST SP 800-53 Rev. 5 / Release 5.2.0** (27 August 2025). Release 5.2.0 adds SA-15(13), SA-24, SI-02(07) and revises SI-07(12). Required for U.S. federal agencies under FISMA.

<!-- Audited 2026-05-20: NIST SP 800-53 Rev. 5 / Release 5.2.0 (27 August 2025) noted as current per csrc.nist.gov/publications/detail/sp/800-53/rev-5/final, retrieved 2026-05-20. Shostack Ch. 12 originally cited "NIST 800-200" but the canonical control catalogue is 800-53; the family-name list below is from 800-53. -->
<!-- Audited 2026-09-16: Release 5.2.0 re-verified as the current release on csrc.nist.gov/pubs/sp/800/53/r5/upd1/final (no 5.2.1 / Rev. 6 listed), retrieved 2026-09-16. A reported September 2026 catalogue update could not be confirmed on the canonical page — re-check next audit. -->

Items marked * align to one or more STRIDE threats.

- Access control, including authorisation*
- Awareness and training
- Audit and accountability, including traceability of actions back to accounts*
- Certification, accreditation, and security assessments
- Configuration management
- Contingency planning
- Identification and authentication*
- Incident response
- Maintenance
- Media protection
- Physical and environment protection
- Planning, including plans for organisational information systems and controls
- Personnel security, including hiring criteria, managing termination, and compliance-failure penalties
- Risk assessment of threats
- Systems and service acquisition
- System and communication protection*
- System and communication integrity*

### 6.4 PCI-DSS

For Australian-operating teams: the AU regulatory layer (APP 11 reasonable-steps; APRA CPS 234 and CPS 230 for prudentially-regulated entities; NCCP / RG 209 / AUSTRAC for sectoral overlays; the 2024 Privacy Act amendments) is documented in `australian-privacy-landscape.md` and `financial-services-regulatory-frame.md`. These layer over (rather than replace) the frameworks below.

<!-- §6.5 NIST Privacy Framework is positioned after PCI-DSS so cybersecurity frameworks (CSF 2.0, 800-53, PCI-DSS) read together before the privacy counterpart. The full privacy frame is §7 (FIPs, PbD, Seven Laws, MPSD); §6.5 covers the NIST framework alignment specifically because the natural reading path is "I'm already using CSF 2.0 — what's the privacy equivalent?" -->


Current version: **PCI-DSS v4.0.1** (11 June 2024). v4.0 retired 31 December 2024; v4.0.1 is now the only active version. Of the 64 new requirements introduced by v4.0, 13 applied immediately and the remaining 51 future-dated requirements became mandatory on 31 March 2025 — all are now enforced in every assessment. <!-- Audited 2026-09-16: PCI-DSS v4.0.1 confirmed as the only valid version, no v5 announced; future-dated requirement count clarified (51 of 64) per pcisecuritystandards.org, retrieved 2026-09-16. -->

<!-- Audited 2026-05-20: updated to PCI-DSS v4.0.1 (current active version per pcisecuritystandards.org/document_library/, retrieved 2026-05-20). v4.0 retired 31 Dec 2024. -->

The twelve high-level requirements remain (note the wide range of specificity — v4.0.1 elaborates each into much greater detail than below):

1. Install and maintain a firewall configuration to protect cardholder data.
2. Do not use vendor-supplied defaults for system passwords and other security parameters.
3. Protect stored cardholder data.
4. Encrypt transmission of cardholder data across open, public networks.
5. Use and regularly update anti-virus software.
6. Develop and maintain secure systems and applications.
7. Restrict access to cardholder data by business need-to-know.
8. Assign a unique ID to each person with computer access.
9. Restrict physical access to cardholder data.
10. Track and monitor all access to network resources and cardholder data.
11. Regularly test security systems and processes.
12. Maintain a policy that addresses information security.

### 6.5 NIST Privacy Framework

The NIST Privacy Framework is the privacy counterpart to NIST CSF and is, in NIST's wording, *"modeled after the Cybersecurity Framework"*. **Privacy Framework v1.0** was published 16 January 2020 (NIST CSWP 01162020). **Privacy Framework v1.1 — Initial Public Draft (IPD)** was released as **NIST CSWP 40 (IPD)** on **14 April 2025**; the public comment period closed 13 June 2025 and the final release was still pending at the time of this audit (track `csrc.nist.gov/pubs/cswp/40/nist-privacy-framework-11` for the final).

<!-- Audited 2026-05-25: NIST Privacy Framework section added per GitHub feature request #1. v1.1 is in Initial Public Draft state (NIST CSWP 40 IPD, 14 April 2025); final release still pending as of 2026-05-25. Five Core functions per the IPD retain the -P suffix from v1.0 to disambiguate from CSF functions. Verified against nist.gov/privacy-framework, nist.gov/privacy-framework/new-projects/privacy-framework-version-11, and csrc.nist.gov/pubs/cswp/40, retrieved 2026-05-25. -->
<!-- Audited 2026-09-16: NIST Privacy Framework v1.1 confirmed still IPD — no final release published — per csrc.nist.gov/pubs/cswp/40, retrieved 2026-09-16. v1.0 remains the operative final standard. -->

The five Core functions (the Privacy Framework keeps the **-P suffix** from v1.0 to disambiguate from CSF functions of the same name):

1. **Identify-P** — Develop the organisational understanding to manage privacy risk for individuals arising from data processing.
2. **Govern-P** — Develop and implement the organisational governance structure to enable an ongoing understanding of risk management priorities.
3. **Control-P** — Develop and implement appropriate activities to enable organisations or individuals to manage data with sufficient granularity to manage privacy risks.
4. **Communicate-P** — Develop and implement appropriate activities to enable organisations and individuals to have a reliable understanding and engage in a dialogue about how data are processed and associated privacy risks.
5. **Protect-P** — Develop and implement appropriate data processing safeguards.

**Mapping to NIST CSF 2.0** (see §6.2 for the CSF 2.0 functions). Privacy Framework v1.1 is described by NIST as a *"modest update"* whose primary purpose is realignment with CSF 2.0:

| Privacy Framework v1.1 (Core function) | NIST CSF 2.0 counterpart | Overlap |
|---|---|---|
| Identify-P | Identify | Shared — asset, data and risk inventory; in PF, focused on data processing |
| Govern-P | Govern (CSF 2.0's added function) | Shared — strategy, policy, oversight; v1.1 realignment elevates this peering |
| Control-P | *(no direct CSF counterpart)* | Privacy-specific — data-management granularity for privacy risk |
| Communicate-P | *(no direct CSF counterpart)* | Privacy-specific — transparency and dialogue with data subjects |
| Protect-P | Protect | Shared — safeguards; in PF, focused on data processing |
| *(no PF counterpart)* | Detect / Respond / Recover | Cybersecurity-specific — incident-side functions |

Where an organisation runs both frameworks, NIST positions them as a combined cybersecurity-and-privacy programme. *Control-P* and *Communicate-P* are the privacy-specific functions with no CSF equivalent — these are typically where privacy-engineering investment that does not already flow from a cybersecurity programme is needed.

**AI-related additions in v1.1.** The IPD introduces explicit guidance on AI privacy concerns (Section 1.2.2): roles, responsibilities and accountability for AI-related privacy risks; training on non-consented data; privacy attacks such as data reconstruction, prompt injection, and membership inference; biases in decision-making systems; generative AI misuse. Cross-reference with `ai-governance-and-requirements.md` for NIST AI RMF 1.0 and AI 600-1 GenAI Profile, and with `regulated-ai-decisioning.md` for the Australian ADM transparency obligations commencing 10 December 2026.

For Australian-operating teams the Privacy Framework layers under the Privacy Act 1988 and the 13 APPs — see `australian-privacy-landscape.md`. For privacy threat-finding methodology (LINDDUN GO / LINDDUN PRO; Solove; Contextual Integrity), see `privacy-techniques.md`.

---

## 7. Privacy requirements

For Australian-operating teams, the AU privacy frame (Privacy Act 1988; 13 APPs verbatim; NDB scheme; 2024 amendments; ADM transparency obligations; CDR; IVS Act) is in `australian-privacy-landscape.md`. The OAIC PIA process is in `oaic-pia-process.md`. For the NIST Privacy Framework v1.1 — the privacy counterpart to NIST CSF 2.0 with five Core functions — see §6.5 above (read first if the organisation already aligns to CSF 2.0).

### 7.1 Fair Information Practices (FIP)

Originates in 1973 U.S. HEW report. Original five (sometimes presented as eight in OECD form):

1. Notice / Awareness
2. Choice / Consent
3. Access
4. Security
5. Enforcement / Redress

The OECD's 1980 *Guidelines on the Protection of Privacy and Transborder Flows of Personal Data*, the EU's Data Protection Directive (and GDPR by extension), and Canada's PIPEDA all derive from FIP. Many software engineers find these too generic for design-time use.

### 7.2 Privacy by Design

Seven principles from the Ontario Privacy Commissioner:

1. Proactive
2. By Default
3. Embedded
4. Positive Sum
5. Life-cycle Protection
6. Visibility / Transparency
7. Respect for Users

Criticised as vague and leaving open questions when engineering systems (Gürses, 2011).

### 7.3 The Seven Laws of Identity

Kim Cameron (Microsoft) on digital identity systems:

1. **User Control and Consent** — Technical identity systems must only reveal information identifying a user with the user's consent.
2. **Minimal Disclosure for a Constrained Use** — The solution that discloses the least amount of identifying information and best limits its use is the most stable long-term solution.
3. **Justifiable Parties** — Disclosure of identifying information is limited to parties with a necessary and justifiable place in the identity relationship.
4. **Directed Identity** — A universal identity system supports both omni-directional identifiers (for public entities) and uni-directional identifiers (for private entities), facilitating discovery while preventing unnecessary correlation handles.
5. **Pluralism of Operators and Technologies** — A universal identity system channels and enables the inter-working of multiple identity technologies from multiple identity providers.
6. **Human Integration** — The universal identity metasystem must define the human user as a component of the distributed system integrated through unambiguous human-machine communication mechanisms offering protection against identity attacks.
7. **Consistent Experience Across Contexts** — The unifying identity metasystem must guarantee its users a simple, consistent experience while enabling separation of contexts through multiple operators and technologies.

These laws can be inverted into threats — *"does the system get appropriate consent?"*, *"does the system disclose identifying information not required?"* — but inversion loses the richness.

### 7.4 Microsoft Privacy Standards for Development (MPSD)

Prescriptive document with scenarios (notice, choice, onward transfer, access, security, data integrity) and requirements per scenario. Built on FIPs but designed for developers. Customer-focused, not principles-focused.

---

## 8. STRIDE requirements — by AINCAA letter

Properly *"the AINCAA requirements"*, but the catchy name wins. Mapping:

| Threat | Property |
|---|---|
| Spoofing | Authentication |
| Tampering | Integrity |
| Repudiation | Non-Repudiation |
| Information Disclosure | Confidentiality |
| Denial of Service | Availability |
| Elevation of Privilege | Authorisation |

### 8.1 Authentication

For API and OAuth-shaped systems, see `oauth2-and-oidc-threats.md` §§3, 7 (RFC 9700 normative recommendations; grant-type selection) and `api-mitigations.md` §1 for the authentication-strategy pattern.

**Is authentication required for various activities?**
1. Anonymous people can create/read/update/delete items.
2. All authenticated users can create/read/update/delete items.
3. An enumerated subset of users can create/read/update/delete items.

**How strong an authentication is required?**
1. Single-factor authentication is sufficient for activity X.
2. Single-factor + risk-management check is sufficient for activity X.
3. Two-factor authentication is sufficient for activity X.
4. We will control the authentication database.
5. The IT/marketing/sales department will control the authentication database.
6. We will allow an outside organisation (e.g. Facebook) to control our authentication database.
7. We will allow an outside organisation to control *part* of our authentication database, such as "signed-in users", but not administrators.
8. Authentication only possible for people in IP range X.
9. Authentication only possible for people in physical location X (in the building; in the United States). *Weak, buggy, or expensive — pick your trade-off.*

**Account life cycle** (see `domain-accounts-identity.md` for the full Ch. 14 treatment):
1. Anyone can create an account.
2. Anyone with an e-mail address can create an account.
3. Anyone with a validated e-mail address can create an account.
4. Anyone with a credit-card number can create an account.
5. Anyone with a valid, authorisable credit card can create an account.
6. Anyone with a credit card who can tell us how much we charged can create an account.
7. Anyone with a bank account who can tell us how much we charged can create an account.
8. Only an authorised admin can create normal accounts.
9. Only two authorised admins can create a new admin account (with notification to all admins and the auditing team).
10. Anyone can close their account at any time; data deleted as soon as possible.
11. Anyone can close their account at any time; data deleted after a cooling-off period.
12. Anyone can close their account at any time; data kept for business purposes.
13. Anyone can close their account at any time; data kept for N time to satisfy regulatory requirements.
14. Administrator participation required to close an account.
15. When admin participation required, account must be globally inaccessible within N minutes.

### 8.2 Integrity

1. Data will be protected from arbitrary tampering.
2. Data subject to modification by an enumerated set of authorised users only.
3. These files/records subject to modification by enumerated authorised users only.
4. These files/records modified by enumerated authorised users only, edit actions logged.
5. These files/records modified by enumerated authorised users only, edit content logged.
6. These files/records unwritable when the system is in operation.
7. These files/records append-only when the system is in operation.
8. Modifications cryptographically detectable.
9. Modifications cryptographically detectable with commonly available tools.
10. Data sent over this inter-process channel protected from tampering by the OS.
11. Data sent over this channel protected from tampering by a cryptographic integrity mechanism.
12. Messages protected from tampering by a cryptographic integrity mechanism.

**Note:** integrity-on-the-channel does not protect the data once it has left the channel (e.g. encrypted e-mail server-to-server doesn't protect the message after a recipient forwards it altered — message-level integrity does).

### 8.3 Non-Repudiation

1. The system shall maintain logs.
2. The system shall protect its logs.
3. The system shall protect its logs from administrators.
4. The logs will survive compromise of a host (e.g. by writing to a remote system).
5. The logs will allow account compromise to be differentiated from behaviour change.
6. The logs will resist counterparty fraud (e.g. cryptographic signatures).
7. The logs will resist insider tampering (e.g. hash chains, write-once media).

### 8.4 Confidentiality

1. Data in file/database available only to authorised users.
2. Data in file/database available only to authorised users, even if computers/disks/tapes are stolen.
3. Data in file/database available only to authorised users, even if computers stolen while turned on.
4. The name/existence of this datastore exposed only to authorised users.
5. The content of communication between Alice and Bob exposed only to authorised users.
6. The topic of communication between Alice and Bob exposed only to authorised users.
7. The existence of communication between Alice and Bob exposed only to authorised users.

### 8.5 Availability

1. The system shall be available 99% of the time.
2. The system shall be available 100% of the time.
3. The system shall be available 100% of the time, and we will pay our customers if it's not.
4. The system shall be available for N% of the time, including planned maintenance.
5. Only authenticated users will be able to cause the system to spend 10× more CPU than they have spent.
6. The system will resist a simple DoS such as synflooding by a 50,000-host botnet.
7. The system will resist a simple DoS such as HTTPS connection initiation by a 50,000-host botnet.
8. The system will resist a customised DoS by a 50,000-host botnet.

(*The 50,000 figure is somewhat arbitrary — large enough to be a substantial threat, small enough that there are likely many around.*)

### 8.6 Authorisation

For API authorisation specifically (BOLA / BFLA / BOPLA, ABAC vs RBAC vs scopes vs Zanzibar, policy-as-code), see `api-mitigations.md` §2 and `owasp-api-top10.md` §§4 (API1, API3, API5).

1. The system shall have a central authorisation engine.
2. The system shall have a central authorisation engine with a configurable policy.
3. Authorisation controls stored with the item being controlled (e.g. ACL on each object).
4. Authorisation controls stored in a central location.
5. The system shall limit who can read data at a higher security level. *(Bell–LaPadula model.)*
6. The system shall limit who can write data to a higher integrity level. *(Biba model — describes how an OS protects itself from programs running as a normal user.)*
7. The authorisation engine works with accounts or account groups.
8. The authorisation engine works with roles (properties of accounts).

**Cloud / DevOps authorisation and audit:**
1. Any developer is authorised to push code to pre-production.
2. Any developer is authorised to push code to production.
3. Any production change requires only test-pass complete.
4. These production changes only are possible with test-pass completion.
5. Every production change requires human sign-off.
6. Every change must be designed and tested to roll back.
7. Every production change can be tracked to a person.
8. Every production change can be tracked to a test run.

For the CI/CD-specific elaboration of these requirements — branch protection, OIDC federation, signed commits, ephemeral runners, two-person-rule code review, audit-log alerts — see `cicd-overview.md`, `source-control-threats.md`, and `cicd-mitigations.md`.

---

## 9. Non-Requirements

For the sprint-pace negotiation of non-requirements (where the *won't* often results from accept-and-document conversations with the PM), see `security-risk-negotiation.md` §§3-5 and the risk-acceptance form pattern in §4.

Document what the system *won't* do, so management, operations, and customers aren't surprised.

### 9.1 Operational non-requirements

**Have an operational guide.** Two purposes: **transparency** (sets customer expectations; avoids unpleasant surprises) and **requirements elicitation** (writing down what operators must do reveals when those requirements are unrealistic — leading to feature additions or removals).

**Defend against malware in the right way.** Trying to defend a system against malware already on the system is complex and probably futile, except for OS creators and security-software vendors. Focus on preventing the EoP threats that let malware run in the first place.

**Decide if defending against admin is a requirement.** Most systems should not try. Malicious admins can do an enormous range of damage. Cryptography may let data *transit* through such systems safely, but decrypting on a system controlled by a malicious admin gives them passwords and plaintext. If you must defend, you likely need a two-person rule on every administrative action.

### 9.2 Warnings and prompts

Some things can't be secured in code and are dangerous enough that the system should warn before proceeding. See `domain-human-factors.md` (Ch. 15) for NEAT (Necessary, Explanatory, Actionable, Tested) warning design.

### 9.3 Microsoft's "10 Immutable Laws"

From Microsoft: *"Don't hold your breath waiting for an update that will protect you from the issues we'll discuss below. It isn't possible for Microsoft or any software vendor to 'fix' them, because they result from the way computers work"* (Culp, 2013).

1. If a bad guy can persuade you to run his program on your computer, it's not solely your computer any more.
2. If a bad guy can alter the operating system on your computer, it's not your computer any more.
3. If a bad guy has unrestricted physical access to your computer, it's not your computer any more.
4. If you allow a bad guy to run active content in your website, it's not your website any more.
5. Weak passwords trump strong security.
6. A computer is only as secure as the administrator is trustworthy.
7. Encrypted data is only as secure as the decryption key.
8. An out-of-date virus scanner is only marginally better than no virus scanner at all.
9. Absolute anonymity isn't practically achievable, online or offline.
10. Technology is not a panacea.

Laws 1, 2, and 4 are slight variants on the same idea — the repetition is to draw out the implications across deployment contexts.

---

## Cross-references

- For threats that violate each STRIDE requirement, see `stride.md`.
- For mitigations for each STRIDE letter, see `mitigations.md`.
- For account life-cycle detail, see `domain-accounts-identity.md`.
- For NEAT warning design, see `domain-human-factors.md`.
- For privacy techniques behind the privacy requirements (LINDDUN GO / LINDDUN PRO, Solove, Contextual Integrity, Nymity Slider, IETF RFC 6973), see `privacy-techniques.md`.
- For risk strategies when accepting a non-requirement, see `risk-and-tradeoffs.md`.
- **For cloud-native requirements overlays — NIST SP 800-207 Zero Trust tenets verbatim, CSA Cloud Controls Matrix v4.1 domains, NIST SP 800-204 series microservices controls, CIS Benchmarks (Kubernetes, Docker, AWS, Azure, GCP), Australia's Essential Eight and ISM, NIST SSDF SP 800-218 v1.1, NIST C-SCRM SP 800-161, SLSA v1.2 build levels — see `cloud-native-mitigations.md` and the cloud-native domain files.** For AI/ML requirements (NIST AI RMF 1.0 and AI 600-1 GenAI Profile, EU AI Act Regulation (EU) 2024/1689 phase-in 2025–2028 — high-risk obligations deferred by the Digital Omnibus, Regulation (EU) 2026/1744, to 2 December 2027 for Annex III and 2 August 2028 for Annex I, while Article 50 transparency duties commenced 2 August 2026 as scheduled — Australia's Voluntary AI Safety Standard September 2024 and DISR *Guidance for AI Adoption* October 2025, ISO/IEC 42001:2023), see `ai-governance-and-requirements.md`. <!-- Audited 2026-05-20: framework versions refreshed against source-verification.md. --> <!-- Audited 2026-09-16: EU AI Act phase-in updated for the Digital Omnibus deferrals (Regulation (EU) 2026/1744, OJ 24 July 2026, in force 27 July 2026) per eur-lex.europa.eu/eli/reg/2026/1744/oj; AU Guidance for AI Adoption added; SSDF v1.1 / SLSA v1.2 / CCM v4.1 / SP 800-207 confirmed current. Retrieved 2026-09-16. -->
