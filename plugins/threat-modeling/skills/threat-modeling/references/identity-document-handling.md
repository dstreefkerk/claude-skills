# Identity Document Handling — DVS, FVS, Digital ID, and Data Toxicity

> **Legal disclaimer.** This file identifies regulatory framing for threat-modelling purposes. It is not legal advice. Verify current obligations with appropriately qualified counsel.
>
> Sources, retrieved May 2026:
> - **Identity Verification Services Act 2023** — Act No. 115 of 2023, Royal Assent 14 December 2023 (`legislation.gov.au/C2023A00115/asmade`); Attorney-General's Department (AGD) IVS pages (`ag.gov.au/national-security/identity-security/identity-verification-services`).
> - **Document Verification Service (DVS)** documentation, AGD; `idmatch.gov.au` (historical name).
> - **Face Verification Service (FVS)** documentation, AGD.
> - **Digital ID Act 2024 (Cth)** and Australia's Digital ID system / former TDIF (`digitalidsystem.gov.au`; `digitalidentity.gov.au` is the historical address). *Digital ID Amendment (Redress Framework) Rules 2026* — consultation March–April 2026; private-sector accreditation to join AGDIS opens 30 November 2026. Retrieved September 2026.
> - **OAIC IVS Assessment Reports** (`oaic.gov.au/privacy/privacy-assessments-and-decisions/privacy-assessments`).
> - **OAIC guidance on biometric information** under the Privacy Act 1988.
> - **AGD IVS Annual Report 2023-24** (published by the AG's Department).
> - **Per-state driver's licence format documentation** (Roads agencies of NSW, Victoria, Queensland, etc.).
> - **Optus 2022, Latitude 2023, Medibank 2022, MediSecure 2024 incident analyses** — see `au-regulated-industry-case-studies.md`.
<!-- Audited 2026-05-20: source-list refreshed with IVS Act 2023 Royal Assent date (14 December 2023, Act No. 115), AGD IVS Annual Report year corrected to 2023-24 (latest published per source-verification.md), and MediSecure 2024 added to incident references. -->
<!-- Audited 2026-09-16: Digital ID Act 2024 row updated — Redress Framework Rules 2026 in consultation, private-sector AGDIS accreditation opens 30 Nov 2026, canonical site now digitalidsystem.gov.au (retrieved 2026-09-16 per source-verification.md). IVS Act 2023 unchanged. -->


Australian identity documents — driver's licences, passports, Medicare cards, ImmiCards, Australian birth certificates — sit at the intersection of identity assurance and data toxicity. The 2022-2024 incident wave (Optus, Latitude, Medibank, MediSecure) put millions of Australian identity-document numbers into criminal markets. Replacing a driver's licence costs the holder time and the state issuer real money; replacing a Medicare number requires fraud evidence; replacing a passport costs the holder both money and travel disruption. The threat model for identity-document handling must internalise the *post-2022 reality*: identity documents are toxic data, and the verify-and-discard pattern is the dominant safe design.

## Table of contents

1. The Australian identity-document landscape
2. The Document Verification Service (DVS)
3. The Face Verification Service (FVS) and biometric verification
4. Australia's Digital ID system (formerly TDIF)
5. The Identity Verification Services Act 2023
6. Per-state driver's licence formats and the post-2022 changes
7. The data-toxicity lessons of Optus 2022 and Latitude 2023
8. Verify-and-discard vs verify-and-store — the design choice
9. Threat-model patterns for identity-document handling
10. Cross-references

---

## 1. The Australian identity-document landscape

The documents that an Australian financial-services, telecommunications, or onboarding flow typically handles:

| Document | Issuer | Replaceability | Sensitivity |
|---|---|---|---|
| **Driver's licence** (DL) | State / Territory road authority | Possible — slow, requires evidence of fraud; cost shared with the holder; some states now charge no fee post-Optus / Latitude | High — the most commonly accepted ID for in-person and remote verification; lifelong serial-number-style identifier |
| **Australian passport** | Department of Foreign Affairs and Trade (DFAT) | Possible — application, fee, travel disruption | High — the strongest single ID document in common civilian use |
| **Medicare card** | Services Australia | Possible — Medicare number can be reissued in cases of fraud | Sensitive — APP-defined sensitive (health information) |
| **Australian birth certificate** | State / Territory registry | Re-issued but the document itself doesn't change; the birth-event data is permanent | High — used in 100-point checks |
| **Citizenship certificate / ImmiCard** | Department of Home Affairs | Re-issue process | High |
| **Tax File Number (TFN)** | Australian Taxation Office | Re-issue requires demonstrated compromise; rare | High — APP 9 restricted identifier |
| **Other state IDs** | State / Territory | Variable | Variable |

Two recurring threat-modelling truths:

- **None of these are secrets.** They function as identifiers in a system that historically assumed possession of the document meant the holder was who they claimed to be. That assumption is increasingly wrong; data brokers and breach data make the underlying numbers widely available.
- **Replacement is expensive.** When an identity document leaks, the affected individual bears time, fee, and disruption costs. The OAIC's serious-harm analysis under the NDB scheme places identity-document data near the top of the serious-harm scale (`australian-privacy-landscape.md` §3).

---

## 2. The Document Verification Service (DVS)

The Document Verification Service is operated by the Attorney-General's Department. It allows a participating entity to submit biographic information from an identity document and receive a yes/no match against the issuer's source registry. The DVS *does not return the underlying source-of-truth data* — only confirmation.

### 2.1 What the DVS does

- Submitter sends document type plus key fields (document number, given name, surname, date of birth — varies by document).
- AGD's DVS hub forwards the query (de-identified for the issuer where appropriate) to the relevant issuer (state road authority, DFAT, Services Australia, etc.).
- Issuer responds match / no-match.
- Hub returns the result to the submitter.

### 2.2 Participating entities

The DVS is used by Commonwealth agencies, state and territory agencies, and accredited private-sector entities. As of the IVS Annual Report 2023-24, the DVS was used over 133 million times by approximately 2,228 entities. <!-- Audited 2026-05-20: corrected report year from 2024-25 to 2023-24 (the latest published annual report by AGD). -->


### 2.3 Threat-model implications

- **The DVS is a verification primitive, not a data store.** Treat it as such. Submitting to the DVS is appropriate; *retaining what was submitted* is the design choice that matters.
- **DVS responses cannot be replayed as identity proof later.** The match is point-in-time. If the system needs ongoing identity assurance, design for re-verification, not retention.
- **Audit logging at the submitter side** captures the fact of a query and the result — useful for compliance demonstration without retaining the underlying document.
- **The DVS is itself a regulated service under the IVS Act 2023** — see §5.

---

## 3. The Face Verification Service (FVS) and biometric verification

The FVS allows a participating entity to verify a person's facial image against the image on their government-issued ID (passport image; driver-licence image where the state participates).

### 3.1 The FVS process

- Submitter captures a *probe* image from the person.
- Image plus document key fields are submitted to the FVS hub.
- The hub returns a match score and a configurable yes/no based on the threshold.

### 3.2 Biometric data is sensitive under the Privacy Act

Biometric information (face, fingerprint, voice, iris) is sensitive information under the Privacy Act 1988. Collection generally requires consent and a permitted purpose. Storage and use carry the strongest APP 11 obligations.

### 3.3 Threat-model implications

- **Biometric data is non-revocable.** Once exfiltrated, it cannot be reissued. The Shostack baseline (`domain-accounts-identity.md` §2.4) applies; the AU regulatory layer adds APP 11 and (where applicable) the IVS Act.
- **Pair biometric with possession.** A biometric stored on the user's device (Apple Face ID / Touch ID; Android BiometricPrompt) unlocks a possession factor (the device). The biometric never leaves the device. This is materially safer than server-side biometric matching.
- **Threshold tuning is the security knob.** Set the false-accept rate (FAR) and false-reject rate (FRR) commensurate with the risk. Document the threshold; revisit on incident.
- **Liveness checks.** Photo-of-a-photo, video-of-a-screen, and deepfake-video attacks are the modern threat. Liveness (passive or active) is now expected. The threat is rising — assume liveness defences will be defeated by stronger deepfake tooling and design for layered controls (`ai-mitigations.md` for the model-attack side).

---

## 4. Australia's Digital ID system (formerly TDIF)

The **Digital ID Act 2024 (Cth)** establishes Australia's federated Digital ID system. The former Trusted Digital Identity Framework (TDIF) provided the accreditation framework that informed the legislative model.

### 4.1 The system at a glance

- **Identity providers (IdPs)** — accredited entities that establish a person's identity. myID (formerly myGovID — operated by the ATO) is the dominant Commonwealth IdP; state and private IdPs exist or are accreditable.
- **Identity exchanges** — accredited entities that broker identity between IdPs and relying parties without seeing the underlying data.
- **Relying parties** — entities that consume an identity assertion (an Australian Government service; a state agency; a private-sector accredited consumer).
- **Attribute providers** — entities that provide attributes (e.g. driver-licence number) in addition to the core identity.

### 4.2 Threat-model implications

For an organisation integrating with Digital ID as a relying party:

- The integration replaces document-handling with an *identity assertion* from an accredited IdP. The relying party does not need to see, capture, or store the underlying document.
- The trust chain (IdP → exchange → relying party) introduces new trust boundaries. Each crossing has cryptographic protection plus contractual obligations.
- The assertion is short-lived. Persistence requires re-assertion or storage of the assertion in a compliant way.
- Outage planning matters. Digital ID outages have happened; the design needs a non-Digital-ID fallback that doesn't degrade security to verify-and-store.

For an organisation considering becoming an accredited IdP or attribute provider:

- The accreditation regime imposes substantial controls and audit obligations. Detailed treatment is beyond this file; consult `digitalidsystem.gov.au` (or the Accreditation Rules under the 2024 Act).

### 4.3 Status as at September 2026

- **Private-sector participation.** From **30 November 2026**, accredited private-sector entities may apply to join the Australian Government Digital ID System (AGDIS) — until then AGDIS participation is government-only, though private providers can already be *accredited* outside AGDIS. For a relying party this widens the pool of IdPs whose assertions may arrive; the trust-chain analysis in §4.2 must be repeated per accredited IdP, not done once for myID.
- **Redress Framework.** The *Digital ID Amendment (Redress Framework) Rules 2026* (consultation March–April 2026) establish support for individuals affected by digital-ID fraud or a cyber-security incident in an accredited AGDIS service. Once made, an accredited provider's incident-response plan needs a redress path alongside NDB notification (`australian-privacy-landscape.md` §3) — treat it as an additional obligation triggered by the same incident, not a substitute.

<!-- Audited 2026-09-16: added §4.3 — Digital ID Act 2024 status: Redress Framework Rules 2026 in consultation; private-sector accreditation to AGDIS opens 30 November 2026; per digitalidsystem.gov.au and source-verification.md, retrieved 2026-09-16. -->

---

## 5. The Identity Verification Services Act 2023

The IVS Act 2023 (Act No. 115 of 2023; Royal Assent 14 December 2023) provides a Commonwealth legislative basis for the operation of identity verification services by the AGD — the DVS, the FVS, and related services. The Act:

<!-- Audited 2026-05-20: confirmed IVS Act 2023 as Act No. 115 of 2023; Royal Assent 14 December 2023. AGD has published the IVS Annual Report for 2023-24. -->


- Specifies which identity verification services may be operated and for what purposes.
- Imposes privacy obligations on participating entities (information cannot be retained beyond authorised purposes; cannot be used for purposes other than identity verification).
- Imposes reporting and review obligations on the AGD (annual report; periodic review).
- Provides oversight and compliance mechanisms.

### 5.1 Threat-model implications

- **Participation in the DVS / FVS now carries explicit statutory privacy obligations.** Previously the regime was largely contractual. Now there is a statute. Treat participation as a regulated activity.
- **Retention restrictions.** The verify-and-discard design (§8) is reinforced by the IVS Act. Retention of DVS-source data beyond what the Act authorises is a contravention.
- **OAIC oversight.** The OAIC has published assessment reports on DVS gateway service providers and the DVS hub. Findings are public. Threat-model the OAIC-review process into the operational lifecycle (`oaic-pia-process.md`).

---

## 6. Per-state driver's licence formats and the post-2022 changes

Driver's licences are issued by each state and territory. Each issuer designs its own card format, including a card number that is distinct from the licence number. After Optus 2022, several state issuers introduced or accelerated **card-number reissuance schemes** so that customers whose card numbers had been exposed could request a new card with a new number without paying for the change.

State-specific patterns (high-level, May 2026):

| Jurisdiction | Card number distinct from licence number? | Free reissue post-breach? |
|---|---|---|
| NSW | Yes — card number printed; licence number stable | Yes — Service NSW process post-Optus |
| Victoria | Yes — card number plus licence number | Yes — VicRoads post-Optus |
| Queensland | Yes — card-number scheme introduced as part of digital DL rollout | Yes — TMR post-Optus |
| Other states / territories | Mixed; check the specific issuer | Mixed |

[Audit note 2026-05-20: per-state details vary and change. Confirm with the issuer for current rules.]

The threat-model implication: if your system captures a driver's licence, capture the *card number* (or whatever the issuer-specific anti-fraud field is) — not just the licence number. The card number rotates; the licence number does not. Holders who have been breached and reissued cards present a new card number against an unchanged licence number. Validation against the source-of-truth (DVS) returns the current state.

---

## 7. The data-toxicity lessons of Optus 2022 and Latitude 2023

Each incident (detail in `au-regulated-industry-case-studies.md`) reinforced the same lesson:

| Incident | What was held | Why it was toxic |
|---|---|---|
| **Optus 2022** | Names, DOB, address, phone, e-mail, passport numbers, driver's-licence numbers for ~9.5M Australians | Verification-grade identity data retained at scale across a multi-year window; an unauthenticated API enabled bulk extraction; the data is now permanent input to identity-takeover attacks |
| **Latitude 2023** | Names, DOB, address, driver's-licence numbers (7.9M), passport numbers (~53k) | Identity documents collected through a long-running credit-application process and retained through a service provider; the breach was via the provider — the holder was Latitude |
| **Medibank 2022** | Health claims data, identifying information for ~9.7M Australians | Health data is APP-sensitive; the breach combined identity exposure with health information; some data was leaked publicly to extort the company |
| **MediSecure 2024** | Prescription records for ~12.9M Australians | E-prescription records linking health condition to identity; the operating entity went into liquidation after the breach |

### 7.1 What every Australian threat model should now treat as default

- **Identity-document numbers are not secrets.** Treat them as identifiers that an attacker can be assumed to possess for any individual. Authentication-grade trust based on knowledge of the number is wrong.
- **Storage is the problem.** The Optus pattern (data retained for years across many former customers) is the modal failure. Storage policy is a first-class threat-model control.
- **Vendor and processor exposure is your exposure.** The Latitude pattern (breach at the processor) is recurrent. APP 8 cross-border and CPS 231 / CPS 230 outsourcing obligations are not formalities (`vendor-data-sharing-threats.md`).
- **The OAIC's reasonable-steps standard now reads against the post-2022 baseline.** *"We didn't know"* is not available against incidents that have been broadly reported.

---

## 8. Verify-and-discard vs verify-and-store — the design choice

The single most consequential design decision in identity-document handling. The choice:

### 8.1 Verify-and-discard

- Collect the identity-document fields.
- Submit to DVS (or equivalent verification primitive).
- On a match, store *only the fact of verification* and a non-identifying handle / hash that allows future audit without storing the underlying document.
- Discard the underlying fields and (especially) the document scan.

**When verify-and-discard is appropriate:** the system needs identity assurance at a point in time, but does not need to re-present the document. Most onboarding flows. Most KYC initial-checks where AML/CTF record-keeping is satisfied by a different artefact (audit log, verification token, signed assertion).

### 8.2 Verify-and-store

- Collect the identity-document fields.
- Submit to DVS.
- Store the underlying fields and the scan because regulatory or operational requirements demand it.

**When verify-and-store is appropriate:** where a statute *requires* record-keeping (AML/CTF Act for the regulated period; specific lender record-keeping under credit law); where the document is itself the artefact (passport for travel; visa for immigration); where downstream operational use of the data is unavoidable.

### 8.3 The decision discipline

For every identity-document-handling flow, document:

- The justification for collection (APP 3).
- The justification for retention if any beyond verification.
- The retention period (driven by AML/CTF, credit, or other obligation; bounded).
- The destruction procedure when the period expires.
- The encryption, access, and audit controls during retention (APP 11).
- The notification language to the holder (APP 5).

Default to verify-and-discard. Justify any retention against a named requirement. Where retention is justified, plan the destruction.

### 8.4 Workflows that quietly accumulate documents

The recurring failure: a flow designed as verify-and-discard ends up retaining documents because some downstream system kept them.

- Document-scan attachments in customer support tickets.
- Email confirmations including the uploaded scan.
- Backup snapshots of the upload bucket.
- Analytics pipelines copying upload metadata.
- Replicated databases with the original tables.

Threat-model every downstream system that *could* see the document, not only the system that *should*. The minimisation discipline (`privacy-techniques.md` §7.1) extends to the secondary stores.

---

## 9. Threat-model patterns for identity-document handling

### 9.1 The standard flow — verify-and-discard

```
Customer → Upload UI → API
   API → DVS submission (de-identified where possible) → Match result
   On match:
     - Store: verification_id, verified_at, document_type,
              expiry_check_result, audit_log_id
     - Discard: scan image, document number, all other fields
     - Notify customer: "We verified your identity document. We
                        do not retain the underlying details."
   On no-match:
     - Discard the submission
     - Customer-facing prompt: try again or human review
```

Per-element STRIDE on this flow:

- **Upload UI (S).** Spoofing the customer is the threat; require strong authentication on the upload session.
- **Upload payload (I).** Document scans in transit; TLS required; field-level encryption where the upload path is multi-stage.
- **API (E).** Default deny; the upload endpoint is authenticated; payload size limits.
- **DVS submission (T).** Tamper-resistant transport (mTLS or signed); audit trail of submission.
- **Storage of verification record (R).** Audit log of the verification, not of the document.
- **Customer notification (S/I).** Notice via APP 5; what was collected, what was discarded.

### 9.2 Threat patterns to elicit

- **Replay of an old verification.** A verification record from 2 years ago does not assure current identity. Re-verify on material change (account upgrade, large transaction, withdrawal of credit).
- **Document forgery against the source registry.** DVS catches forgeries because it checks against the source. But the FVS biometric step may be necessary where document forgery is plausible (high-value transactions; high-risk customers).
- **Same person, multiple identities.** AML/CTF risk. Cross-reference against the entity's own customer base (where lawful).
- **Liveness bypass.** Deepfake-video and photo-of-photo attacks against FVS. Liveness checks; layered fraud signals.
- **Vendor exposure.** The DVS gateway service provider is a trust boundary. CPS 230 makes the vendor relationship a material service provider concern (`vendor-data-sharing-threats.md`).
- **Bulk-extraction defence.** OWASP API rate limiting and per-credential quota (`api-mitigations.md` §4); detection of API behaviour that resembles bulk verification (Optus 2022 lesson).
- **Customer-support reuse.** A support agent asking *"What's your driver's licence number?"* is collecting the document again — usually unnecessarily. Train the support process to reference the verification record, not re-collect.

### 9.3 Worked example — onboarding for a non-bank lender

A non-bank lender's onboarding captures the driver's licence and the Medicare card for KYC. AML/CTF rules require retention of records for 7 years; the lender is a reporting entity.

Design:

- Driver's licence: submitted to DVS; verification record retained for the AML/CTF period; scan and licence number retained encrypted (KMS-managed key; per-customer envelope encryption) for the AML/CTF period; access restricted to compliance personnel with audit logging.
- Medicare card: submitted to DVS where the lender is authorised; verification record retained; the Medicare number is *not* retained beyond the verification (APP 9 and APP 11 minimisation discipline; AML/CTF record-keeping is satisfied by the driver-licence record).
- At 7 years and 30 days post-relationship-end, automated job destroys the retained scans, encryption keys are tombstoned, audit log of destruction is retained for the statutory period.
- The privacy collection notice (APP 5) names: what is collected, why (KYC for AML/CTF), how long it is retained, who it is shared with (AUSTRAC on lawful request, the DVS for verification), how to access (APP 12) and correct (APP 13).

This design is the threat-model artefact — not a regulatory submission document.

---

## 10. Cross-references

- For the foundational AU privacy regime (APPs, NDB, 2024 amendments) under which identity-document handling sits, see `australian-privacy-landscape.md`.
- For the financial-services regulatory frame (KYC under AML/CTF; APRA prudential standards) that drives most identity-document handling decisions, see `financial-services-regulatory-frame.md` §§7-8.
- For the universal threats to "what you have" / "what you are" factors and biometric considerations, see `domain-accounts-identity.md` §§2.3-2.4 and §4.
- For PIA process applied to a new identity-document handling flow, see `oaic-pia-process.md`.
- For ML / AI applied to identity assurance (liveness; fraud signals), see `regulated-ai-decisioning.md` and `ai-mitigations.md`.
- For vendor (DVS gateway provider; biometric vendor; OCR / KYC vendor) trust-boundary handling, see `vendor-data-sharing-threats.md`.
- For incidents — Optus 2022, Latitude 2023, Medibank 2022, MediSecure 2024, Service NSW 2020 — see `au-regulated-industry-case-studies.md`.
- For STRIDE on the identity-document flow, see `stride.md`.
- For OAuth / OIDC layer underpinning Digital ID assertions, see `oauth2-and-oidc-threats.md`.
- For the upload flow's API-side threats (BOLA, mass assignment, SSRF), see `rest-api-design-threats.md`.
- For data minimisation and crypto-for-privacy patterns, see `privacy-techniques.md` §§7.1-7.2.
- For risk acceptance under APP 11 reasonable-steps and post-2022 baseline, see `security-risk-negotiation.md`.
