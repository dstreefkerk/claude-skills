# Australian Regulated-Industry Case Studies

> **Legal disclaimer.** This file identifies regulatory framing for threat-modelling purposes. It is not legal advice. Verify current obligations with appropriately qualified counsel.
>
> Sources per incident, retrieved May 2026:
> - **Optus 2022.** OAIC media releases; OAIC civil-penalty proceedings filed in Federal Court 2025 (`oaic.gov.au/news/media-centre/australian-information-commissioner-takes-civil-penalty-action-against-optus`); Deloitte external review references; House of Representatives Standing Committee on Economics hearings; Wikipedia *2022 Optus data breach*; *ABC News*, *iTnews*, *Sydney Morning Herald*, *secdim*, *ManageEngine* analyses. **No final determination as of retrieval — proceedings ongoing.**
> - **Medibank 2022.** OAIC civil-penalty proceedings commenced 5 June 2024 (`oaic.gov.au/news/media-centre/oaic-takes-civil-penalty-action-against-medibank`); OAIC concise statement (Johnson Winter Slattery analysis 2024); *BleepingComputer*; *Information Age (ACS)*; *The Record* on the lack-of-MFA findings; Medibank ASX disclosures. **No final determination as of retrieval — proceedings ongoing.**
> - **Latitude Financial 2023.** OAIC / OPC joint AU-NZ investigation commenced 10 May 2023 (`oaic.gov.au/news/media-centre/joint-australianew-zealand-investigation-into-latitude-group`); Latitude ASX disclosures March-May 2023; *BleepingComputer*; *iTnews*; *Information Age (ACS)* on financial impact; *SecurityWeek*; CPO Magazine; *UpGuard* retrospective. **No final determination as of retrieval — investigation ongoing.**
> - **HWL Ebsworth 2023.** HWLE public statements; *The Register*; *BleepingComputer*; *Privacy 108* analysis; *Eftsure* timeline.
> - **MediSecure 2024.** Department of Home Affairs / National Cyber Security Coordinator statements May-July 2024 (`homeaffairs.gov.au/about-us/our-portfolios/cyber-security/cyber-coordinator/medisecure-cyber-security-incident`); *HIPAA Journal*; *Cyber Daily*; *Security Magazine*; *Infosecurity Magazine*; *Eftsure* timeline.
> - **Service NSW 2020.** Audit Office of New South Wales report *Service NSW's handling of personal information* (December 2020); *iTnews*; *Information Age (ACS)*; Revenue NSW notification page.
<!-- Audited 2026-05-20: OAIC source URLs added for Optus, Medibank, Latitude per source-verification.md; ongoing-proceedings status noted explicitly for each. -->
<!-- Audited 2026-09-16: Optus and Medibank civil-penalty proceedings re-verified as still before the Federal Court with no judgment (source-verification.md, retrieved 2026-09-16). Latitude re-checked against oaic.gov.au/news/media-centre (query "Latitude"): the 10 May 2023 joint-investigation release remains the most recent OAIC item — no civil-penalty filing, determination, or closure as at 2026-09-16. One-line pointer to the first Privacy Act civil-penalty judgment (Australian Clinical Labs, judgment 8 October 2025; OAIC release 9 October 2025) added in §7.1 from oaic.gov.au/news/media-centre/australian-clinical-labs-ordered-to-pay-penalties-in-relation-to-medlab-pathology-data-breach-in-first-for-privacy-act. -->


Six worked incidents from 2020-2024 that shaped the Australian regulatory posture and the threat-modelling priorities for AU-operating organisations. Each case below uses the same structure: what happened, the APP(s) implicated and regulatory response, what threat-modelling category was missed, what to apply to your own modelling.

## Table of contents

1. Optus 2022 — unauthenticated API, identity-document exposure at scale
2. Medibank 2022 — third-party credential compromise, health-data exfiltration
3. Latitude Financial 2023 — third-party processor breach
4. HWL Ebsworth 2023 — legal-sector ransomware
5. MediSecure 2024 — e-prescription provider liquidation
6. Service NSW 2020 — staff-email phishing of government identity data
7. Cross-cutting patterns
8. Cross-references

---

## 1. Optus 2022 — unauthenticated API, identity-document exposure at scale

### 1.1 What happened

In September 2022 Optus, Australia's second-largest telecommunications carrier, disclosed a data breach affecting approximately **9.5 million** current and former customers. Data exfiltrated included names, dates of birth, addresses, phone numbers, email addresses, plus passport numbers and driver's licence numbers for substantial subsets of affected customers.

The technical root cause was an **unauthenticated API endpoint** reachable from the public Internet. The endpoint returned customer records given a sequential identifier, with no authentication required. Public reporting (House of Representatives hearings; Deloitte external review references) indicates that a test environment had been inadvertently exposed and accessible without authentication, with production data accessible through it.

### 1.2 APPs implicated and regulatory response

- **APP 11 (Security of personal information)** — the central allegation. The OAIC commenced civil-penalty proceedings in August 2025 alleging that from 17 October 2019 to 20 September 2022 Optus seriously interfered with the privacy of approximately 9.5 million Australians by failing to take reasonable steps to protect personal information.
- **APP 1 (Open and transparent management)** — the published policy did not reflect actual handling.
- **APP 3 (Collection)** — historical collection of identity documents at the scale revealed by the breach.

The OAIC alleged one contravention per affected individual; under the pre-2024-amendment penalty regime, maximum penalty of approximately AUD 2.22 million per contravention.

### 1.3 What threat-modelling category was missed

- **API authentication baseline.** Every Internet-reachable endpoint requires authentication; the empty-exception set is documented (`api-mitigations.md` §1). API2:2023 *Broken Authentication* is the canonical failure (`owasp-api-top10.md` §4).
- **Inventory and environment parity.** A test environment with production data, reachable from the public Internet, violates the principle of environment separation. API9:2023 *Improper Inventory Management* (`owasp-api-top10.md` §4).
- **BOLA at scale.** Sequential customer identifiers with no per-object authorisation, even if authentication existed (`rest-api-design-threats.md` §1).
- **Data minimisation.** Historical identity-document retention for 9.5M past and present customers compounded the impact. `identity-document-handling.md` §7-8.

### 1.4 What to apply

- Treat every public-Internet API endpoint as authenticated by default. Document any exception (with regulatory justification) and re-justify on each design review.
- Hard-separate production data from non-production environments at the network boundary. If production data must exist in a test environment, the environment is treated as production for all controls.
- Inventory every endpoint. Discover endpoints not in the documented schema; close them or document them.
- Drive identity-document retention to the minimum necessary; default to verify-and-discard (`identity-document-handling.md` §8).
- Run external discovery against the public boundary periodically — independent of the team that builds.

---

## 2. Medibank 2022 — third-party credential compromise, health-data exfiltration

### 2.1 What happened

In October 2022 Medibank, Australia's largest private-health insurer, disclosed a cyber incident affecting personal information of approximately **9.7 million** current and former customers. Sensitive health-claims information was exfiltrated and selectively leaked publicly on the dark web in subsequent weeks as part of an extortion attempt that Medibank refused to pay.

The technical root cause involved a **contractor's compromised credential**. The contractor — an IT Service Desk Operator with access to standard and elevated (admin) Medibank accounts — saved Medibank credentials in their personal browser profile. The profile synchronised to their personal home computer. The home computer was infected with information-stealer malware on 7 August 2022. The credentials were stolen. The attacker authenticated to Medibank's Global Protect VPN using only username and password — **MFA was not required** on that VPN gateway — and pivoted from there to the customer-data systems.

### 2.2 APPs implicated and regulatory response

- **APP 11 (Security of personal information)** — failure of reasonable steps, particularly the absence of MFA on a VPN gateway providing access to sensitive information.
- **APP 1 (Open and transparent management)**.
- Subsequent **APRA action** — Medibank is APRA-regulated as a private health insurer; APRA imposed an operational-risk capital adjustment.

The OAIC filed civil-penalty proceedings in the Federal Court in June 2024 alleging that from March 2021 to October 2022 Medibank seriously interfered with the privacy of 9.7 million Australians.

### 2.3 What threat-modelling category was missed

- **Authentication strength.** MFA absent on a privileged-access path is the canonical failure under APP 11 reasonable-steps standard (`domain-accounts-identity.md` §2.4; `oauth2-and-oidc-threats.md` §1).
- **Personal-device contamination of organisation credentials.** Browser-credential sync between work and personal contexts is a known threat (information-stealer malware class). MFA was the missing compensating control.
- **Lateral movement defence.** The compromise of a single credential led to bulk data exfiltration — privileged-access management and segmentation were insufficient.
- **Detection and response.** The window between intrusion (August) and detection (October) was the operational forcing function the threat model didn't include in scenario testing.

### 2.4 What to apply

- MFA on every privileged-access path. The VPN, the bastion host, the management console, the admin app. Phishing-resistant MFA where possible (hardware key, passkey).
- Contractor and vendor account management at parity with employee accounts — same MFA, same monitoring, same offboarding.
- Personal-device hygiene assumptions: the organisation cannot control the contractor's home computer. The defence is at the authentication path, not the device.
- Segmentation: a single credential should not enable bulk exfiltration. Per-action authorisation; least-privilege; per-tenant or per-cohort segmentation of the data layer (`multi-tenant-and-partner-api-threats.md` §5).
- Detection of bulk exfiltration patterns — anomaly detection on credential behaviour (`api-mitigations.md` §6); alerts on access patterns outside historical baseline.

---

## 3. Latitude Financial 2023 — third-party processor breach

### 3.1 What happened

In March 2023 Latitude Financial, an Australian consumer-credit provider, disclosed a cyber incident. Initial estimate: 328,000 records. The estimate revised to approximately **14 million** customers and applicants from Australia and New Zealand within weeks.

The technical root cause was a **compromised employee credential at a service provider** — public reporting identifies DXC Technology, a major outsourcing partner handling Latitude's customer-data infrastructure. The attacker used the credential to access Latitude data at the provider.

Records included **7.9 million driver's licence numbers** and approximately **53,000 passport numbers**, plus names, dates of birth, addresses, and phone numbers — much of it historical (multi-year retention).

### 3.2 APPs implicated and regulatory response

- **APP 11 (Security of personal information)** — including the obligation to take reasonable steps in respect of personal information handled by a service provider.
- **APP 8 (Cross-border disclosure)** — depending on which service-provider locations were involved.
- **OAIC investigation and proceedings** — **OAIC / OPC joint AU-NZ investigation commenced 10 May 2023; no final determination as of retrieval — investigation ongoing.** This was the first joint Australian and New Zealand privacy investigation. The investigation focuses on APP 11.1 compliance. [Audit note 2026-05-20: civil-penalty proceedings against Latitude were not yet filed as of retrieval — distinct from Optus (filed 2025) and Medibank (filed June 2024). Check `oaic.gov.au` for current state.] [Audit note 2026-09-16: re-checked — still no OAIC media release on Latitude after 10 May 2023; no proceedings, determination, or closure published.]
- Financial impact reported by Latitude at approximately AUD 76 million in pre-tax costs and provisions.

### 3.3 What threat-modelling category was missed

- **Vendor / service-provider trust boundary.** The processor's credentials and access patterns are the controlling entity's exposure. The Latitude→DXC trust boundary needed first-class threat treatment (`vendor-data-sharing-threats.md` §1).
- **CPS 231 / pre-CPS 230 outsourcing controls.** Whether or not the entity was APRA-regulated, the outsourcing-management discipline (audit rights, contractual security obligations, ongoing monitoring) applies.
- **Retention.** Multi-year retention of identity documents amplified the impact. The Optus 2022 lesson (data minimisation) generalises (`identity-document-handling.md` §7-8).
- **MFA at the processor.** The compromised credential indicates a similar gap to Medibank — MFA absent or inadequate on the processor side.

### 3.4 What to apply

- Treat every material service provider as a first-class trust boundary in the threat model. CPS 230 §3 now codifies this for APRA-regulated entities (`financial-services-regulatory-frame.md` §3).
- Audit-rights clauses in the processing agreement; exercise them periodically (`vendor-data-sharing-threats.md` §5).
- Contractual MFA mandate for processor staff accessing the controlling entity's data.
- Retention bounded by regulatory requirement; defaults to minimum; destruction at expiry is operational, not aspirational.
- Per-credential, per-session, per-action audit at the processor side made available to the controlling entity.

---

## 4. HWL Ebsworth 2023 — legal-sector ransomware

### 4.1 What happened

In April 2023 HWL Ebsworth, a large Australian commercial law firm, was attacked by the ALPHV/BlackCat ransomware group. The group exfiltrated approximately **4 terabytes of data** including client matter files. The firm declined to pay the ransom (US$4.6 million demanded). In June 2023 the group published approximately **1.45 terabytes** of data on the dark web.

Affected clients included Australian Government departments (Home Affairs, Australian Federal Police, ATO, Department of Defence, Department of Foreign Affairs, Commonwealth Director of Public Prosecutions), state governments (South Australia, Queensland, ACT), and a wide range of private-sector clients.

The technical entry vector has not been comprehensively detailed publicly; ransomware-group entry methods typically include phishing of credentials, exploitation of an externally-reachable application vulnerability, or compromise of a remote-access service.

### 4.2 APPs implicated and regulatory response

- **APP 11 (Security of personal information)** — across multiple client engagements involving personal information.
- **Government client implications** — many affected clients were Commonwealth or state agencies; the breach exposed agency-held personal information at a service provider.
- **Investigative responses by the Australian Government Solicitor and affected agencies.**

The HWL Ebsworth case crystallised the regulator and public attention on **professional services and legal-sector cyber risk**. Subsequent industry reporting noted improvements in legal-sector cyber posture; the case is regularly cited in vendor-due-diligence templates.

### 4.3 What threat-modelling category was missed

- **Sector-wide legal-services exposure.** Law firms hold concentrated, high-sensitivity information across many clients. The aggregation creates a high-value target. The threat model of the firm was insufficient relative to that aggregation.
- **Ransomware-class scenario testing.** Backup integrity, restoration capability, decision-making on payment, communication during incident — each needed prior testing.
- **Client-side vendor due diligence.** Affected clients had not (perhaps) treated HWLE as a material service provider with associated controls. The Latitude pattern applies — your processor's breach is your breach.

### 4.4 What to apply

- Treat law firms, accountants, and similar professional advisers as material service providers when they hold significant personal information on your behalf. CPS 230 §3 obligations and the `vendor-data-sharing-threats.md` checklist apply.
- Sector-wide threat models for professional-services organisations: the aggregation of client data creates a sector-specific threat the firm-by-firm model misses.
- Ransomware-specific scenario testing: backup restoration, communications, decision protocols.
- Incident readiness for cross-organisation impact: when your processor is breached, you receive a notification under your contract and the chain in `vendor-data-sharing-threats.md` §8 fires.

---

## 5. MediSecure 2024 — e-prescription provider liquidation

### 5.1 What happened

In April 2024 MediSecure, an Australian e-prescription delivery provider, suffered a ransomware attack. Approximately **6.5 terabytes of data** were exfiltrated, including the prescription information of up to **12.9 million Australians**. The attack was publicly disclosed on 16 May 2024. The exfiltrated data was offered for sale on a Russian-language hacking forum for US$50,000 on 24 May.

Data exposed included names, dates of birth, addresses, phone numbers, email addresses, and prescription-medication information — a direct link between identifying information and sensitive health condition.

The company sought Australian Government assistance to cover breach-notification costs; the assistance was not granted. MediSecure appointed administrators and liquidators in early June 2024. The investigation was ceased post-liquidation. The Department of Home Affairs (National Cyber Security Coordinator), the Australian Federal Police, and the Australian Signals Directorate were involved.

### 5.2 APPs implicated and regulatory response

- **APP 11 (Security of personal information)** — failure of reasonable steps for sensitive (health) information.
- **APP 6 (Use or disclosure)** — health information is APP-sensitive; primary-purpose limitations strict.
- **My Health Records Act 2012** — depending on the specific data linkage to My Health Records.
- **The NDB scheme** — 12.9 million affected individuals; notifications were ongoing through 2024.

The case attracted attention as an example of the **operational risk to a sector-specific service provider** — when a single provider holds data for a whole-of-population population (e-prescriptions were used by a significant fraction of Australians), the provider's failure is a public-policy event.

### 5.3 What threat-modelling category was missed

- **Health-information sensitivity at scale.** APP-sensitive data; combined with identity; long-term retention.
- **Sector-essential-service risk.** A provider whose collapse disrupts a public-policy service has different operational risk than a typical SaaS.
- **Backup and restoration.** Ransomware-class incidents test the restoration capability; the provider's response is unclear from public reporting.
- **Affordability of incident response.** The provider could not bear the cost of notification — a structural threat-model concern (capacity to respond is part of the model).

### 5.4 What to apply

- Sector-essential providers need a level of operational-risk readiness commensurate with their public-policy role.
- Health-information handling requires APP 11 reasonable-steps at the *higher* end of the spectrum given sensitivity.
- The incident-response capacity (including financial capacity for notification at scale) is part of the threat model.
- For customers / partners of essential-service providers: alternative-provider arrangements, exit plans, and contingency funding.

---

## 6. Service NSW 2020 — staff-email phishing of government identity data

### 6.1 What happened

In March 2020 Service NSW (the New South Wales Government's customer-services agency) suffered two cyber-security attacks within a short period. The attacks were business-email-compromise events: a phishing campaign mimicking an Office 365 warning prompted staff to visit a fake Office 365 login page that captured credentials.

The attacker accessed the email accounts of **47 staff members**. Within the accounts: approximately **3.8 million documents (738 GB of data)**, of which approximately **500,000 documents** contained customer information. The customer impact was eventually scoped to approximately **104,000 customers**.

The breach was disclosed publicly on 14 May 2020.

### 6.2 APPs implicated and regulatory response

- **APP 11 (Security of personal information)** — though Service NSW as a NSW Government agency is subject to the NSW *Privacy and Personal Information Protection Act 1998*, the substantive analysis is parallel.
- **NSW Audit Office report** — the Audit Office of NSW published a detailed report (December 2020) on Service NSW's handling of personal information, urging significant improvements in data handling, retention, and access control.

The case is the canonical Australian example of **staff-email-account compromise** as a personal-information breach mechanism — distinct from the application-layer Optus / Latitude / Medibank pattern.

### 6.3 What threat-modelling category was missed

- **Email as a sensitive-data store.** Staff inboxes contained personal information across many customer interactions. Inboxes were not modelled as a data store with sensitivity equal to the underlying systems.
- **Phishing-resistant MFA.** SMS or app-based MFA can be phished; phishing-resistant MFA (hardware keys, passkeys, certificate-based) significantly raises the bar.
- **Logging and visibility on email access.** The data exfiltration via email-search-and-download lacked anomaly detection.
- **Data-minimisation in correspondence.** Staff routinely retained customer-information attachments in email; better practice is reference-by-link to a controlled system.

### 6.4 What to apply

- Treat staff email as a high-sensitivity data store; classify accordingly; segment access; log searches and downloads.
- Phishing-resistant MFA on every email account (`oauth2-and-oidc-threats.md` §6 for sender-constrained token analogues).
- Anti-phishing controls at the email gateway — proven, layered.
- Data-handling policies that move personal information off email into controlled systems where possible.
- Inbox-retention policies that bound the accumulation of personal information.
- Anomaly detection on email-search-and-download patterns.
- User-side training; combined with technical controls; assume people will fail under pressure (Stajano-Wilson scam principles per `domain-human-factors.md`).

---

## 7. Cross-cutting patterns

| Pattern | Cases |
|---|---|
| **Authentication missing or weak on a privileged path** | Optus (none on API); Medibank (no MFA on VPN); Service NSW (phishable MFA on email) |
| **Vendor / processor as the breach vector** | Latitude (DXC contractor credential); Medibank (contractor credential); HWL Ebsworth (clients' data at the law firm) |
| **Identity-document retention amplifying impact** | Optus (passport, DL for 9.5M); Latitude (DL for 7.9M, passport for ~53k) |
| **Sensitive (APP-sensitive) data combined with identity** | Medibank (health + ID); MediSecure (health + ID); Service NSW (ID across many transactions) |
| **Multi-year retention enabling bulk historical data leak** | Optus (multi-year customer roll); Latitude (long credit-application records) |
| **Detection gap (weeks-to-months between intrusion and detection)** | Medibank (Aug intrusion, Oct disclosure); Latitude (extended detection process); Service NSW (March attack, May disclosure) |
| **APRA-regulated entity with APP 11 + prudential consequence** | Medibank (private-health insurer; APRA-regulated); Latitude (consumer credit; complex regulatory exposure) |
| **OAIC civil penalty proceedings as standard regulatory response** | Optus (Federal Court filing 2025); Medibank (5 June 2024 filing); Latitude (OAIC/OPC joint AU-NZ investigation commenced 10 May 2023; ongoing — no civil-penalty filing yet) |
| **APP 11 reasonable-steps benchmark reset post-incident** | All six — each established a higher operational bar |

### 7.1 The compounding lesson

Each incident layered onto the prior. By the time of Latitude 2023, the *reasonable steps* standard had been visibly elevated by Optus 2022 and Medibank 2022. The OAIC's enforcement posture (filing civil-penalty proceedings) became the predictable response. The 2024 Privacy Act amendments codified this — lower-tier penalties for non-severe breaches, infringement notices issued by the OAIC directly.

The first civil penalties ever ordered under the Privacy Act followed in **Australian Clinical Labs (Medlab Pathology breach, February 2022)**: on 8 October 2025 the Federal Court (*Australian Information Commissioner v Australian Clinical Labs Limited* [2025] FCA 1224) ordered AUD 5.8 million — 4.2 million for the APP 11.1 failure to protect personal information, 800,000 for failing to carry out a reasonable and expeditious NDB assessment (s 26WH), and 800,000 for failing to notify the OAIC (s 26WK) — over roughly 223,000 affected individuals. It is not one of the six worked cases above, but it is the benchmark that the pending Optus and Medibank matters will be read against: the penalty weighting shows that NDB-scheme *assessment and notification* failures are penalised in their own right, separately from the security failure. <!-- Audited 2026-09-16: added per OAIC media release 9 October 2025, retrieved 2026-09-16 (oaic.gov.au/news/media-centre/australian-clinical-labs-ordered-to-pay-penalties-in-relation-to-medlab-pathology-data-breach-in-first-for-privacy-act). -->

The threat-modelling implication: **the AU regulatory bar moves upward incident-by-incident.** A control that was *reasonable* in 2021 may not be *reasonable* in 2026 against the post-Optus baseline. The threat model is re-walked against the current baseline, not the historical one.

### 7.2 The boards-care-now shift

Pre-Optus, board-level cyber engagement in Australia was uneven. Post-Optus / Medibank / Latitude, boards demand and receive regular cyber and privacy reporting. APRA's prudential expectations (CPS 234 / CPS 230) make this mandatory for regulated entities; the trend has spread to non-regulated organisations.

The threat-modelling implication: **threat-model outputs (the bug list; the risk register; the deferred-threats register) feed board-level reporting.** Quality and clarity of the outputs matter beyond the engineering team.

---

## 8. Cross-references

- For the AU privacy regulatory frame underpinning all six cases, see `australian-privacy-landscape.md`.
- For the financial-services prudential overlay (CPS 234, CPS 230, NCCP), see `financial-services-regulatory-frame.md`.
- For identity-document handling lessons from Optus and Latitude, see `identity-document-handling.md` §7.
- For vendor / processor threat-modelling from Medibank, Latitude, HWL Ebsworth, see `vendor-data-sharing-threats.md`.
- For PIA process that should run on a new processor or new data-sharing arrangement, see `oaic-pia-process.md`.
- For API authentication and BOLA underpinning Optus 2022, see `api-security-overview.md`, `owasp-api-top10.md`, `rest-api-design-threats.md`.
- For OAuth / token / MFA underpinning Medibank 2022 and Service NSW 2020, see `oauth2-and-oidc-threats.md`, `domain-accounts-identity.md`.
- For Manifesto framing (anti-pattern *Hero Threat Modeler* — the lone security architect who can't catch every case at scale), see `threat-modelling-manifesto-and-maturity.md` §1.5.
- For sprint-pace incident-response readiness, see `time-pressured-threat-modelling.md`, `continuous-threat-modelling.md`.
- For risk acceptance under post-incident-baseline scrutiny, see `security-risk-negotiation.md` §§2-3.
- For STRIDE applied to the recurring entry vectors (auth, vendor, ransomware), see `stride.md`.
- For cloud-native incident cross-references (Snowflake 2024 customers including AU exposure), see `cloud-incident-case-studies.md`.
- For API-side incident cross-references (Optus, Latitude as API-shaped failures), see `api-case-studies.md`.
