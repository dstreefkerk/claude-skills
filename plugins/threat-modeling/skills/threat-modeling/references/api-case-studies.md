# API Breach Case Studies

> Sources per incident, with retrieval dates noted. Public reporting; vendor post-mortems where available; regulator filings where applicable. Each case is presented as the public record stands; where the technical detail is incomplete, the gap is marked.

Eight worked incidents covering BOLA at scale, unauthenticated endpoints, account-recovery API flaws, third-party access propagation, and token forgery. For each: what happened, the API-threat category missed, what to apply to your own modelling.

## Table of contents

1. T-Mobile API breach (January 2023)
2. Twitter API breach disclosed (August 2022)
3. Optus breach (September 2022)
4. Latitude Financial breach (March 2023)
5. Coinbase MFA bypass (May 2021 disclosed October 2021)
6. USPS Informed Delivery / Informed Visibility (November 2018)
7. Peloton API exposure (January 2021 disclosed May 2021)
8. Facebook View As access-token forgery (September 2018)
9. Cross-cutting patterns
10. Cross-references

---

## 1. T-Mobile API breach (January 2023)

**Sources:** T-Mobile SEC 8-K filing 19 January 2023; *BleepingComputer* 19 January 2023; *Krebs on Security* 20 January 2023; Wallarm and Salt incident analyses 2023; *The Stack* analysis January 2023. Retrieved 2026-05-20.

### 1.1 What happened

T-Mobile disclosed via SEC 8-K that on 5 January 2023 it detected unauthorised data access through *"a single Application Programming Interface (API)"*. Investigation found the activity began approximately 25 November 2022. Approximately **37 million** current postpaid and prepaid customer accounts were impacted.

The API allowed the attacker to obtain personal data including name, billing address, e-mail, phone number, date of birth, T-Mobile account number, plan features, and number of lines. The SEC filing notes the API *"did not allow"* access to driver's licence, government ID, SSN, password / PIN, or payment card data.

T-Mobile cut off the attacker's access on 6 January 2023, one day after detection. By that point the attacker had been extracting data for approximately 41 days.

### 1.2 Threat-model categories missed

- **API1:2023 BOLA at scale.** Public reporting consistently describes a single API endpoint allowing an authenticated caller to obtain data for any customer account, without per-object authorisation tying the caller's identity to the customer being queried.
- **API4:2023 / API6:2023 Resource and business-flow controls.** The 41-day window during which 37M records were extracted suggests insufficient anomaly detection on the volume of data leaving via that API.
- **API9:2023 Improper Inventory Management.** Public commentary speculated the affected API was a less-prominent path, less-tested than the main customer-facing API. (T-Mobile has not publicly confirmed the specific endpoint.) [Gap — public detail does not specify the exact endpoint or pre-existing controls; analysis based on the SEC 8-K and journalistic reporting, retrieved May 2026.]
- **Insufficient logging / alerting.** Detection in January for activity beginning in late November represents a 6-7 week detection gap on what was reportedly a high-volume extraction.

### 1.3 What to apply

- Treat per-object authorisation as a precondition for every endpoint that takes an object identifier; test the negative case (`rest-api-design-threats.md` §1).
- Anomaly detection at the per-credential level, baselined on prior volume (`api-mitigations.md` §6 plus `multi-tenant-and-partner-api-threats.md` §6).
- Inventory discipline: every endpoint catalogued, tested, monitored (`api-mitigations.md` §11).
- Per-credential egress quotas — limits on total data extracted per window (`api-mitigations.md` §4.2).

---

## 2. Twitter API breach disclosed (August 2022)

**Sources:** Twitter Privacy Office statement 5 August 2022; HackerOne report submitted January 2022; *BleepingComputer* 5 August 2022, 27 November 2022; *Malwarebytes Labs* 8 August 2022; Pentasecurity analysis August 2022. Retrieved 2026-05-20.

### 2.1 What happened

In January 2022, a researcher reported via HackerOne that a Twitter API permitted account enumeration by e-mail address or phone number: submitting an e-mail / phone returned the associated Twitter ID even when the user had set privacy controls to prevent this. The vulnerability was introduced by a June 2021 code change.

In July 2022 a threat actor offered data on **5.4 million** Twitter users for sale. Twitter confirmed in August 2022 that the data had been extracted via the previously-patched API bug. The dataset included e-mail addresses, phone numbers, and public profile information correlated to the account.

In November 2022, the data was posted publicly on a hacking forum. A larger dataset (200M records, reportedly built from the same vulnerability run at scale) circulated later.

### 2.2 Threat-model categories missed

- **API3:2023 Broken Object Property Level Authorization** (formerly API3:2019 *Excessive Data Exposure* — fits the 2022-era treatment). The API was designed to confirm or deny whether a Twitter account exists for a given e-mail / phone. The privacy setting was supposed to prevent the correlation; the implementation didn't apply it on this endpoint.
- **API6:2023 Unrestricted Access to Sensitive Business Flows.** The lookup endpoint was a legitimate flow; running it across millions of e-mail / phone candidates is a business-flow abuse the rate limit didn't catch.
- **API1:2023 BOLA** at a property-disclosure level: the linkage between a phone number and an account is the protected object.

### 2.3 What to apply

- Privacy settings must be enforced at every API endpoint that can return the same data, not just the UI-visible ones (`rest-api-design-threats.md` §2).
- Business-flow rate limits separate from API rate limits (`api-mitigations.md` §4.3).
- Adversarial test corpora that exercise the "enumerate by e-mail" flow at volume; pen tests scoped to API surface (`api-mitigations.md` §13).

---

## 3. Optus breach (September 2022)

**Sources:** Office of the Australian Information Commissioner statements October 2022, August 2025 (`oaic.gov.au/news/media-centre/australian-information-commissioner-takes-civil-penalty-action-against-optus`); Australian Government / Minister for Cyber Security press conferences September-October 2022; *iTnews*, *ABC News*, *Sydney Morning Herald* coverage September 2022; Wikipedia article *2022 Optus data breach* (retrieved 2026-05-20); *secdim* and *ManageEngine* technical analyses. Retrieved 2026-05-20.

### 3.1 What happened

In September 2022 Optus, Australia's second-largest telecommunications provider, disclosed a data breach affecting up to **9.5 million** current and former customers — approximately 40% of the Australian population. Data exfiltrated included names, dates of birth, addresses, phone numbers, e-mail addresses, passport numbers, and driver's licence numbers.

Public reporting indicates the breach occurred via an unauthenticated API endpoint — reportedly exposed via a test environment that was inadvertently reachable from the public Internet, with no authentication required. The endpoint returned customer records given a sequential identifier.

In 2025 the OAIC initiated civil penalty proceedings against Optus in the Federal Court alleging serious breach of Australian Privacy Principle 11.1 (reasonable steps to protect personal information). Remediation costs reportedly exceeded AUD 140 million. <!-- Audited 2026-05-20: OAIC proceedings remain ongoing as of retrieval — no final determination yet (oaic.gov.au, retrieved 2026-05-20). --> <!-- Audited 2026-09-16: OAIC v Optus Federal Court proceedings re-confirmed ongoing — no judgment or settlement as of retrieval (oaic.gov.au/news, retrieved 2026-09-16). -->

### 3.2 Threat-model categories missed

- **API2:2023 Broken Authentication.** Unauthenticated production endpoint — the strongest possible failure of API2.
- **API9:2023 Improper Inventory Management.** A test environment reachable on the production Internet boundary, with production data, indicates inventory and environment-parity controls failed.
- **API1:2023 BOLA.** Sequential IDs were enumerable; with no authentication, every customer record was reachable.
- **API8:2023 Security Misconfiguration.** The deployment configuration permitted the test environment to receive public traffic.

### 3.3 What to apply

- Production and non-production environments must be hard-separated at the network boundary; non-production never reachable from the Internet with production data (`api-mitigations.md` §11; `cloud-data-network-mesh.md` §§4-5).
- Every endpoint authenticates; the empty exception set is documented (`api-mitigations.md` §1).
- Discovery scans against the public boundary on a continuous basis to find unauthenticated endpoints (`api-mitigations.md` §11).
- For Australian-regulated entities, APP 11.1 obligation language belongs in the requirements (`requirements-cookbook.md` §7).

---

## 4. Latitude Financial breach (March 2023)

**Sources:** Latitude Financial ASX disclosures 16 March 2023, 27 March 2023, 1 May 2023; *BleepingComputer*, *iTnews*, *CPO Magazine*, *SecurityWeek* coverage March-July 2023; *Information Age (ACS)* analysis on financial impact 2023; *UpGuard* Australia data breaches retrospective; OAIC joint AU-NZ investigation announcement 10 May 2023 (`oaic.gov.au/news/media-centre/joint-australianew-zealand-investigation-into-latitude-group`). Retrieved 2026-05-20.

### 4.1 What happened

In March 2023 Latitude Financial, an Australian consumer-credit provider, disclosed a cyber incident. Initial estimate: 328,000 records. Within weeks, the estimate revised to approximately **14 million** customers and applicants from Australia and New Zealand.

The attacker obtained an employee credential from one of Latitude's service providers — public reporting identifies DXC Technology, a major outsourcing partner that handled Latitude's customer data infrastructure. Using the credential, the attacker accessed Latitude data held with two service providers.

Records included **7.9 million** driver's licence numbers and approximately **53 000** passport numbers, plus names, dates of birth, addresses, and phone numbers. Latitude reported AUD 76 million in pre-tax costs from the incident.

The OAIC and the New Zealand Office of the Privacy Commissioner (OPC) commenced a joint investigation on 10 May 2023 — the first joint AU-NZ privacy investigation under their respective Acts. The investigation examines compliance with Australian Privacy Principle 11.1 and the equivalent New Zealand obligations. <!-- Audited 2026-05-20: joint AU-NZ investigation remains ongoing — no final determination as of retrieval per oaic.gov.au, retrieved 2026-05-20. --> <!-- Audited 2026-09-16: no 2026 OAIC / OPC determination on Latitude located — left as ongoing (oaic.gov.au, retrieved 2026-09-16). -->

### 4.2 Threat-model categories missed

- **API10:2023 Unsafe Consumption of APIs** — applied to the inverse direction. Latitude's threat surface included the credentials and access patterns of its service providers. A compromise at the service provider became a compromise of Latitude.
- **Partner / supplier credential hygiene.** The credential's scope of access was wide; the credential was not bound to specific systems or to specific access patterns; MFA was insufficient to defeat the credential theft (vector not publicly detailed).
- **API4:2023 / API6:2023.** 14 million records over an unspecified window suggests insufficient detection on bulk extraction by a single credential, however legitimate the credential appeared.

### 4.3 What to apply

- Treat partner / service-provider credentials as part of your threat model; their compromise is your compromise (`multi-tenant-and-partner-api-threats.md` §4).
- Scope-limit every partner credential; per-partner rate limits and per-partner egress quotas (`multi-tenant-and-partner-api-threats.md` §§3, 6).
- Contractual security requirements for partners: MFA mandatory; quarterly credential rotation; incident-notification timelines.
- Per-tenant / per-partner egress anomaly detection independent of platform-level monitoring.

---

## 5. Coinbase MFA bypass (May 2021 disclosed October 2021)

**Sources:** Coinbase letter to California Attorney General September 2021 (publicly available via state-AG filings); *CoinDesk* 1 October 2021; *BleepingComputer* 1 October 2021; *The Record* 1 October 2021; *Threatpost* 4 October 2021. Retrieved 2026-05-20.

### 5.1 What happened

Between March and 20 May 2021, attackers compromised at least **6 000** Coinbase customer accounts. Coinbase disclosed the incident publicly on 1 October 2021.

The attack chain:

1. Attacker phished or obtained Coinbase credentials (Coinbase stated the credentials were not exfiltrated from Coinbase itself).
2. Attacker also compromised the customer's e-mail.
3. Attacker initiated account recovery / SMS-based 2FA via an API flaw in Coinbase's SMS account-recovery flow — public reporting describes a flaw allowing attackers to receive (or bypass) the SMS 2FA token in the recovery flow when they had the e-mail and password.
4. Attacker withdrew funds.

Coinbase remediated the SMS account-recovery flow and reimbursed affected customers.

### 5.2 Threat-model categories missed

- **API2:2023 Broken Authentication** — specifically the account-recovery branch. The recovery flow bypassed the strength the login flow ostensibly enforced.
- **`domain-accounts-identity.md` §3** — account recovery as a parallel and often weaker authentication channel. Coinbase 2021 is the canonical recent example of recovery undermining MFA.
- **API1:2023 / API5:2023** — the recovery endpoint did not enforce a check that the recovery request matched the same context as the prior authenticated session.

### 5.3 What to apply

- Account recovery is part of the authentication threat model; it is often the weakest path (`domain-accounts-identity.md` §3).
- SMS as a recovery factor is a known weakness — SIM swap, SMS interception, recovery-flow bypasses. Where possible, recovery requires a higher-assurance factor (hardware key, password manager).
- Multi-channel recovery — recovery requires response on more channels than the attacker is likely to control simultaneously (`domain-accounts-identity.md` §3.6).
- Recovery-attempt audit trail — every recovery attempt logged, with the principal claiming the recovery and the resolution.
- Notify on every available channel during recovery (`domain-accounts-identity.md` §3.1).

---

## 6. USPS Informed Delivery / Informed Visibility (November 2018)

**Sources:** *Krebs on Security* 21 November 2018; *Infosecurity Magazine* 22 November 2018; *SC Media* 21 November 2018; Salt Security incident analysis. Retrieved 2026-05-20.

### 6.1 What happened

The U.S. Postal Service exposed an API on `usps.com` that allowed any authenticated `usps.com` user to access account details for any other user — approximately **60 million** users. Account details included username, e-mail address, account number, street address, phone number, and other PII.

The API supported wildcard queries: an authenticated user could request all records matching a pattern. In some cases the API also permitted modifying other users' account details.

A researcher reportedly notified USPS more than a year before disclosure; receiving no response, the researcher escalated to journalist Brian Krebs in November 2018. USPS patched within days of the public reporting.

### 6.2 Threat-model categories missed

- **API1:2023 BOLA.** The API authenticated the caller but did not check that the authenticated caller was permitted access to the specific records returned.
- **API5:2023 BFLA.** The "modify other users' details" capability was reachable without administrative authentication.
- **API4:2023 Unrestricted Resource Consumption.** Wildcard queries returned arbitrary numbers of records; no per-credential limit on result count.
- **API9:2023 Improper Inventory Management.** The endpoint was reachable but seemingly under-documented and under-monitored.
- **Vulnerability disclosure / incident response process.** A year-long unresponsiveness to a researcher is itself a threat-model failure — see `organisational-adoption.md` for the human / process angle.

### 6.3 What to apply

- Every endpoint that returns records is scoped to the caller's permitted set; wildcard queries reject by default (`rest-api-design-threats.md` §1.1).
- Bulk endpoints have per-credential limits and per-credential audit (`api-mitigations.md` §4).
- Vulnerability disclosure process documented, monitored, time-bounded (`organisational-adoption.md`).
- Internal red-team / pen-test exercising the BOLA pattern on the canonical APIs (`api-mitigations.md` §13).

---

## 7. Peloton API exposure (January 2021 disclosed May 2021)

**Sources:** Pen Test Partners disclosure post 5 May 2021 (`pentestpartners.com/security-blog/tour-de-peloton-exposed-user-data/`); *TechCrunch* 5 May 2021; *Security Magazine* 7 May 2021; *Infosecurity Magazine* 6 May 2021; *Gizmodo* 5 May 2021; *Bank Info Security* 6 May 2021. Retrieved 2026-05-20.

### 7.1 What happened

Pen Test Partners discovered that Peloton APIs exposed user data — including age, gender, city, weight, workout statistics, and birthday — for any user, including users whose profiles were set to private.

Two vulnerabilities:

1. **Unauthenticated endpoint.** A Peloton API endpoint required no authentication; anyone who knew the URL could query any user's data.
2. **Broken object-level authorisation.** Once Peloton partially-remediated by adding authentication, the endpoint became accessible to any authenticated Peloton user — meaning user A could still access user B's private data.

Disclosure timeline: PTP reported privately 20 January 2021; received an acknowledgement but no further response. On 2 February 2021 Peloton silently and partially remediated (the unauthenticated path; not the BOLA). After 90 days of disclosure-policy waiting, PTP escalated via a trusted journalist; Peloton's CISO engaged shortly afterwards; the BOLA was fixed within 7 days of CISO involvement.

### 7.2 Threat-model categories missed

- **API1:2023 BOLA** — the canonical instance. *Authenticated* doesn't mean *authorised*.
- **API2:2023 Broken Authentication.** The unauthenticated endpoint shipped to production with no authentication despite returning the same data as the authenticated UI path.
- **Privacy controls not enforced at the API.** The UI honoured "private profile"; the API didn't. The privacy setting was a UI feature, not an authorisation policy.
- **Vulnerability disclosure response.** Same pattern as USPS — researcher report ignored until escalated.

### 7.3 What to apply

- The user's privacy settings are enforced at the API endpoint, not by the UI rendering layer (`rest-api-design-threats.md` §2.3).
- Partial fixes for vulnerability disclosure: dangerous. Fix it all or pause and re-engage; don't silently half-fix.
- Vulnerability disclosure SLA: acknowledge within 1 business day; investigate within 1 week; remediate within the disclosure window or negotiate explicitly.
- Authenticated-stranger test case on every endpoint: a logged-in user who isn't the data owner attempts access; expected failure.

---

## 8. Facebook View As access-token forgery (September 2018)

**Sources:** Facebook Security Update 28 September 2018 (`about.fb.com/news/2018/09/security-update/`); Auth0 *Facebook's "View As" Security Breach Impacts 50 Million Accounts* 28 September 2018; *NPR* 28 September 2018; *The Hacker News* 28 September 2018; *WeLiveSecurity* (ESET) 1 October 2018; *Reflare* technical analysis. Retrieved 2026-05-20.

### 8.1 What happened

In September 2018, Facebook disclosed that an attacker chained three bugs to forge access tokens for *almost 50 million* user accounts.

The chain:

1. The "View As" feature lets a user see their profile as another user would see it. As a privacy/diagnostic tool.
2. The video uploader had been modified in July 2017 to add a "happy birthday" video composer, which incorrectly displayed on the "View As" page.
3. The composer's access-token logic was incorrect: it generated an access token with permissions for the **Facebook mobile app**, but for the **friend whose name was entered into "View As"**, not for the viewing user.
4. The attacker extracted that token via the page, then used it to log in as the friend, then repeated to pivot to that friend's friends, and so on.

Facebook reset access tokens for the impacted ~50 million accounts and pre-emptively for a further 40 million who had used "View As" in the past year — about 90 million users had to log back in.

### 8.2 Threat-model categories missed

- **API2:2023 Broken Authentication.** A token-issuance bug allowed token forgery — the strongest version of API2 (an issued, valid token for the wrong principal).
- **OAuth-style elevated privilege.** The video composer ran with permissions appropriate for the mobile app and a logged-in user; in the "View As" context, the user identity should have shifted but the token issuance didn't follow.
- **Feature interaction.** Three independent code changes interacted to create the forgery. The 2017 video-uploader change wasn't threat-modelled against the "View As" feature; subsequent reviews didn't catch the composition.
- **Token scope and audience binding.** A token generated for one context (mobile app, view-as friend) was accepted in another (web, as that friend). Audience and context-binding failures across token uses.

### 8.3 What to apply

- Token issuance is a critical path; threat-model it on every code change that touches it (`oauth2-and-oidc-threats.md` §§3-4).
- Feature-interaction reviews: when a change in feature A affects feature B, re-threat-model feature B (`processing-and-validation.md` §1).
- Sender-constrained tokens (DPoP, mTLS) would have reduced the impact: a forged bearer token alone wouldn't allow login from a different context (`oauth2-and-oidc-threats.md` §6).
- Per-action audience checks on tokens; reject tokens not issued for the consuming context.
- Pivot detection: after a credential is used to log in as user A, then quickly used to log in as user B, then user C, this is a pattern detectable by behavioural monitoring.

---

## 9. Cross-cutting patterns

| Pattern | Incidents |
|---|---|
| **BOLA at scale** (per-object authorisation missing) | T-Mobile 2023, USPS 2018, Peloton 2021, Optus 2022 |
| **Unauthenticated endpoint shipped to production** | Optus 2022, Peloton 2021 (initial) |
| **Recovery / token-issuance flow weaker than login** | Coinbase 2021, Facebook View As 2018 |
| **Partner / service-provider credential compromise** | Latitude 2023 (and Snowflake 2024 customers — see `cloud-incident-case-studies.md`); Salesloft Drift / Salesforce 2025 (UNC6395 — stolen third-party OAuth integration tokens used to run bulk SOQL exports across hundreds of Salesforce tenants, 8-18 August 2025; canonical disclosure `cloud.google.com/blog/topics/threat-intelligence/data-theft-salesforce-instances-via-salesloft-drift`) — the over-scoped connected-app token pattern in `oauth2-and-oidc-threats.md` §4.10 and `multi-tenant-and-partner-api-threats.md` §4 |
| **Business-flow abuse via API** | Twitter 2022 (e-mail enumeration), USPS 2018 (wildcard query) |
| **Detection gap** (months between attack start and detection) | T-Mobile 2023 (~6 weeks), Twitter 2022 (~6 months), Latitude 2023 (~2 weeks) |
| **Vulnerability disclosure response failure** | USPS 2018 (one year), Peloton 2021 (months) |
| **Property-level over-exposure (privacy setting not enforced)** | Peloton 2021, Twitter 2022 |

<!-- Audited 2026-09-16: Salesloft Drift / Salesforce 2025 (UNC6395) added as a one-line pointer in the partner-credential row per cloud.google.com/blog/topics/threat-intelligence/data-theft-salesforce-instances-via-salesloft-drift (published 27 August 2025, updated 28 August 2025), retrieved 2026-09-16. The eight worked incidents are historical and unchanged. -->

Every incident in this file maps to one or more OWASP API Top 10 categories. The categories were not new in 2023 or 2019 — most were predictable from the 2014 Shostack baseline plus standard authorisation discipline. The breach pattern is execution failure, not unknown-unknowns.

The single dominant lesson: **authorisation is the dominant API failure mode.** Across these eight incidents:

- BOLA / BOPLA / BFLA contributed to T-Mobile 2023, USPS 2018, Peloton 2021, Optus 2022, Twitter 2022, Facebook View As 2018 (token-scope failure is a form of EoP).
- Broken authentication contributed to Coinbase 2021, Optus 2022, Peloton 2021, Latitude 2023.

Authentication is *one* failure mode. Authorisation is the rest. Modelling discipline must reflect the asymmetry.

---

## 10. Cross-references

*Cross-references:*
- For the dominant-failure-mode discussion, see `api-security-overview.md` §2.
- For OWASP API Top 10 verbatim, see `owasp-api-top10.md`.
- For OAuth / token / OIDC threats illustrated by Facebook View As 2018 and Coinbase 2021, see `oauth2-and-oidc-threats.md`.
- For REST design failures illustrated by T-Mobile, USPS, Peloton, Optus, Twitter, see `rest-api-design-threats.md`.
- For multi-tenant and partner-compromise patterns illustrated by Latitude, see `multi-tenant-and-partner-api-threats.md`.
- For mitigations that would have helped per incident, see `api-mitigations.md`.
- For cloud-native incident case studies (Capital One, SolarWinds, CodeCov, Storm-0558, Snowflake, Medibank), see `cloud-incident-case-studies.md`.
- For CI/CD-side supply-chain incidents (SolarWinds, CodeCov, XZ Utils, tj-actions), see `cicd-case-studies.md`.
- For account-recovery threat model illustrated by Coinbase 2021, see `domain-accounts-identity.md` §3.
- For Australian regulatory overlay (APP, OAIC) referenced in Optus 2022, see `requirements-cookbook.md` §7.
- For the discussion of vulnerability disclosure as a process, see `organisational-adoption.md`.
- For STRIDE foundations, see `stride.md`.
