# Software Supply Chain Frameworks

> Sources: SLSA v1.2 (`slsa.dev/spec/v1.2/`, November 2025, retrieved 2026-05-20); in-toto v1.0 attestation specification (`in-toto.io`, CNCF graduated April 2025); Sigstore documentation (`docs.sigstore.dev`, cosign v3.x / fulcio / Rekor v2, 2025); SPDX (`spdx.dev`, ISO/IEC 5962:2021) and CycloneDX (`cyclonedx.org`); NIST SP 800-204D *Strategies for the Integration of Software Supply Chain Security in DevSecOps CI/CD Pipelines* (February 2024); NIST SP 800-218 *Secure Software Development Framework (SSDF) v1.1* (February 2022); NIST SP 800-161 Rev. 1 *Cybersecurity Supply Chain Risk Management Practices* (May 2022); CISA / NSA *Defending CI/CD Environments* (CSI U/OO/170159-23, June 2023); OpenSSF Scorecard v5.5.0 (`github.com/ossf/scorecard`, 23 April 2026, retrieved 2026-05-20); OpenSSF Best Practices Badge (`bestpractices.dev`); OWASP Top 10 CI/CD Security Risks v1.0 (October 2022, `owasp.org/www-project-top-10-ci-cd-security-risks/`). <!-- Audited 2026-05-20: SLSA v1.0 → v1.2 (Nov 2025, Source Track); in-toto v1.0 CNCF graduated April 2025; Sigstore cosign v3.x / Rekor v2 (2025); OpenSSF Scorecard v5.5.0 (23 April 2026, 24 checks) --> <!-- Audited 2026-09-16: SLSA v1.2, in-toto v1.0, OpenSSF Scorecard v5.5.0, OWASP CI/CD Top 10 v1.0, CISA/NSA CSI, SP 800-204D, SP 800-161r1 all confirmed unchanged; cosign current release v3.1.3 (6 August 2026) per github.com/sigstore/cosign; NIST SSDF v1.2 IPD (SP 800-218r1, Dec 2025) noted in §5 — v1.1 remains operative; CSAF 2.1 still CSD03 (§4b); retrieved 2026-09-16 -->

This file is the framework reference for the CI/CD extension — the verbatim taxonomies, level definitions, practice IDs, and check names that any threat-model report should cite when arguing about supply-chain controls. Threats and controls are elsewhere; this file is the catalogue.

## Table of contents

1. SLSA v1.2 Build and Source tracks — levels verbatim
2. in-toto and the attestation model
3. Sigstore — cosign, fulcio, rekor
4. SBOM formats (SPDX, CycloneDX)
5. NIST SSDF v1.1 — practice IDs verbatim
6. NIST SP 800-204D — five strategies
7. NIST SP 800-161 Rev. 1 — outline
8. OpenSSF Scorecard — check list verbatim
9. OpenSSF Best Practices Badge — tiers
10. OWASP Top 10 CI/CD Security Risks — verbatim
11. CISA / NSA *Defending CI/CD Environments* — recommended mitigations verbatim
12. Cross-references and live sources

---

## 1. SLSA v1.2 Build and Source tracks — levels verbatim

SLSA (Supply-chain Levels for Software Artifacts) **v1.2** (`slsa.dev/spec/v1.2/levels`, November 2025) defines a *Build track* of four levels and introduces the *Source track* as a stabilised concept (previously signalled as future work in v1.0). The *Dependencies track* remains under development as of retrieval 2026-05-20. v1.2 is backwards-compatible with v1.1. <!-- Audited 2026-05-20: SLSA updated v1.0 → v1.2 (November 2025, Source Track added) per slsa.dev/spec/v1.2/, retrieved 2026-05-20 -->

| Level | Name | Description | Intended for | Requirements |
|---|---|---|---|---|
| **Build L0** | No guarantees | *"No requirements—L0 represents the lack of SLSA."* | Development or test builds on a single machine (e.g., unit tests). | None. |
| **Build L1** | Provenance exists | *"Package has provenance showing how it was built. Can be used to prevent mistakes but is trivial to bypass or forge."* | Projects wanting quick SLSA benefits without changing build workflows. | Consistent build process allowing others to form expectations; *"Provenance exists describing how the artifact was built, including the build platform, build process, and top-level inputs"*; provenance distributed to consumers per ecosystem convention. |
| **Build L2** | Hosted build platform | *"Builds run on a hosted platform that generates and signs the provenance."* | Organisations seeking moderate security benefits by switching to hosted build platforms. | All L1 requirements, plus: *"Build platform runs on dedicated infrastructure, not an individual's workstation, and the provenance is tied to that infrastructure through a digital signature"*; downstream verification validates provenance authenticity. |
| **Build L3** | Hardened builds | *"Builds run on a hardened build platform that offers strong tamper protection."* | Most software releases (requires significant platform changes). | All L2 requirements, plus: build platform implements controls preventing runs from influencing each other and preventing secret-material access to user-defined build steps. |

As of v1.2 (November 2025), the *Source track* is part of the specification — addressing source-repository protections (branch protection, code-review enforcement, signed commits) as a separately-attested track to complement build provenance. The *Dependencies track* remains future work. Confirm against `slsa.dev/spec/v1.2/` for current state. <!-- Audited 2026-05-20: updated to note Source Track is now part of v1.2 spec -->

### 1.1 What each level protects against

- **L0** — nothing.
- **L1** — honest mistakes and debugging confusion. *"Trivial to forge."*
- **L2** — post-build tampering by anyone without the signing key. Deters unsophisticated adversaries.
- **L3** — forging or evading verification requires exploiting a vulnerability beyond most adversaries' capabilities.

### 1.2 Threat-modelling usage

For each artefact in the system being modelled, identify the current SLSA Build Level and the target level; mark gaps as threats. L3 is feasible with GitHub Actions, GitLab CI, Google Cloud Build, and other platforms using their respective SLSA-compliant provenance modes. **Provenance alone is not enough — verification must run at admission.** Build → sign → verify → admit; if verification is absent, L3 provenance and L1 are functionally equivalent in defending production.

---

## 2. in-toto and the attestation model

in-toto (`in-toto.io`) is a framework for cryptographically signed software-supply-chain attestation. Specification **v1.0** is stable; the project **graduated within CNCF in April 2025**, signalling maturity and broad adoption. <!-- Audited 2026-05-20: noted in-toto v1.0 specification and CNCF graduation April 2025 per source-verification table --> Core abstractions:

- **Step**: a single operation in the pipeline (clone, lint, test, build, sign, deploy). Each step produces an artefact and a signed *Link metadata* document.
- **Layout**: a signed document defining which steps are expected, who is authorised to perform each, what materials each consumes, and what products each produces.
- **Materials and products**: inputs and outputs of each step, identified by content hash.
- **Verification**: a verifier ingests the layout, all step Link metadata, and the final artefact, then confirms the chain.

in-toto is the format underlying SLSA's provenance (`https://in-toto.io/Statement/v1`) and the basis of Sigstore-signed attestations. SLSA Build L3 essentially mandates an in-toto-style provenance attestation produced by a hardened builder and signed by the builder's identity.

For threat modelling: in-toto layouts define the legitimate pipeline shape. Deviation from the layout (an extra step, a different signer, a different material hash) is the detectable signal of supply-chain compromise. Use in-toto attestation in the *Attest* strategy of NIST SP 800-204D (see §6).

---

## 3. Sigstore — cosign, fulcio, rekor

Sigstore (Linux Foundation / OpenSSF, `sigstore.dev`) is the dominant open-source signing infrastructure for the cloud-native ecosystem. Three primary components:

- **cosign** (current: **v3.x** — v3.1.3 at 6 August 2026; v2.6.0+ still widely deployed) — CLI for signing and verifying container images, blobs, attestations, and software releases. `cosign sign`, `cosign verify`, `cosign attest`, `cosign verify-attestation`.
- **fulcio** — short-lived certificate authority that issues code-signing certificates bound to an OIDC identity (GitHub Actions workflow, GitLab CI job, Google Workspace user, etc.). The certificate is valid for ~10 minutes; the identity binding survives in the transparency log.
- **rekor** (current: **Rekor v2**, GA 2025) — append-only, tamper-evident transparency log of signing events. Public instance at `rekor.sigstore.dev`; private instances supported.

**Ecosystem adoption since 2024:** Homebrew (May 2024), PyPI (November 2024), Maven Central (January 2025) — Sigstore-backed signing is now part of mainstream package-registry hygiene. <!-- Audited 2026-05-20: cosign v3.x / Rekor v2 (2025); Homebrew/PyPI/Maven Central adoption dates added per source-verification table -->

### 3.1 Keyless signing — the threat-model implications

- Sigstore enables **keyless signing**: there is no long-lived signing key to protect. The OIDC identity is the trust root.
- The supply chain shifts from *"protect the signing key"* to *"protect the OIDC issuer"*. The threat surface becomes the GitHub Actions workflow file (or equivalent), the OIDC provider, and the rekor log.
- Verification at admission: configure Kyverno or Sigstore's Cosigned admission controller to require valid signatures bound to specific OIDC identities (e.g. `https://github.com/myorg/myrepo/.github/workflows/release.yml@refs/heads/main`).
- Sigstore-signed images can additionally carry SLSA provenance attestations, SBOM attestations, and vulnerability-scan attestations.

### 3.2 Verification policy

A verification policy specifies:

- **Who signed**: by OIDC identity (`certificate-identity`) and issuer (`certificate-oidc-issuer`).
- **What attestations are required**: SLSA provenance with a specific predicate type, an SBOM, a vulnerability-scan result with no critical findings.
- **Where verification runs**: at the registry on push, at the cluster on admission, at deploy time in CI.

Cross-reference `container-supply-chain.md` §7 for cosign details and `cloud-native-mitigations.md` §5 for admission-side verification.

---

## 4. SBOM formats (SPDX, CycloneDX)

A Software Bill of Materials (SBOM) is a structured inventory of components in a build artefact. Two dominant formats:

### 4.1 SPDX

- *Software Package Data Exchange*. Originated 2010 by Linux Foundation.
- ISO/IEC 5962:2021 — standardised in 2021.
- Lifecycle: declared, concluded, detected components; license fields; package relationships; per-file hashes.
- Format: TagValue, JSON, YAML, RDF, XML.

### 4.2 CycloneDX

- OWASP project, originated 2017.
- Format: JSON, XML, ProtoBuf.
- Strong support for vulnerability attestation (VEX), service inventory, and SaaS-BOM.
- Often preferred by the application-security community for its richer vulnerability model.

### 4.3 Generation, signing, verification

Generation tools: Syft (Anchore), Trivy (Aqua), SPDX SBOM Generator, GitHub Dependency Graph, Microsoft SBOM Tool, Snyk. Most tools produce one or both formats.

**Generation alone is not security.** SBOMs must be:

- **Signed** (cosign attests an SBOM against an artefact identity).
- **Consumed** at procurement (third-party software) and at deploy (internal builds).
- **Verified** at admission against the artefact and against known-good signers.
- **Mapped against vulnerability databases** (NVD, OSV, GitHub Advisory Database, ecosystem-specific advisories) to identify vulnerable components.

Per CISA / NSA *Defending CI/CD Environments* §"Implement software bill of materials (SBOM) and software composition analysis (SCA)": *"Beware, however, that malicious actors can manipulate the content of SBOMs as well as other artifacts in the pipeline, so SBOMs cannot be presumed accurate."* The SBOM is data, not truth — its integrity depends on the signing infrastructure that vouches for it.

For SBOM-at-the-container-image level, see `container-supply-chain.md` §8.

**HBOM — Hardware Bill of Materials** is the hardware analogue of SBOM (and **AIBOM** for AI models — see `ai-mitigations.md` §6). HBOM enumerates the hardware components in a finished product: chips by part number, board revisions, third-party modules, firmware-blob versions per component. CISA published HBOM guidance in 2023; adoption is emerging in regulated sectors (defence, medical devices, US federal procurement, EU CRA conformity work). HBOM is a prerequisite for credible response to hardware supply-chain compromise (counterfeit components, interdicted chips, vendor-firmware reflash). For the device-level threat-modelling treatment of HBOM and the EU CRA / UK PSTI / EMB3D context that drives demand for it, see `hardware-firmware-embedded.md` §6.3. <!-- Audited 2026-05-26: HBOM cross-reference added per GitHub feature request #5. -->

---

## 4a. VEX — Vulnerability Exploitability eXchange

<!-- Audited 2026-05-26: VEX section added per GitHub feature request #7 Part B. Four status values verbatim per CISA *Minimum Requirements for Vulnerability Exploitability eXchange (VEX)*, April 2023, at cisa.gov/sites/default/files/2023-04/minimum-requirements-for-vex-508c.pdf, retrieved 2026-05-26. -->

VEX is a specification for documenting the **exploitability status of vulnerabilities** within software components. The companion to SBOM: where SBOM says *"this product contains component X at version Y"*, VEX says *"and this CVE in X-Y does (or does not) affect this product because of how X is used here"*. CISA encourages adoption.

### Four status values verbatim

Per CISA *Minimum Requirements for VEX* (April 2023):

1. **Not Affected** — No remediation or mitigation is required. The vulnerability does not affect the listed products.
2. **Affected** — The vulnerability is exploitable in the product.
3. **Fixed** — These product versions contain a fix for the vulnerability.
4. **Under Investigation** — The vendor or development team is still assessing whether the vulnerability is exploitable in this product. This is a temporary status — it acknowledges the CVE and signals that analysis is in progress.

For *Not Affected*, VEX requires a **status justification** from a canonical set (component not present; component cannot be controlled by adversary; vulnerable code not in execute path; inline mitigation already exists; etc. — see CISA *VEX Status Justifications*, June 2022).

### VEX as a TM artefact

VEX is both an *output* of threat-modelling work and an *input* to others' threat models:

- **Output.** When the TM determines a CVE in a bundled component does not apply (because of architectural choices — the vulnerable function is unreachable, the input precondition is impossible, the component is sandboxed), VEX is the standardised way to communicate that determination. The justification field is the TM's reasoning, machine-readable.
- **Input.** When the team consumes upstream software with VEX statements, the upstream vendor's VEX guides the TM — *Affected* CVEs flow into the threat list; *Not Affected* CVEs are filtered (provided the justification is acceptable). The TM no longer treats every CVE in every dependency as equal threat.

### When VEX is required

EU CRA Annex I Part II (see `hardware-firmware-embedded.md` §8.1) makes vulnerability-handling processes a manufacturer obligation; VEX is the dominant machine-readable answer. US federal procurement under EO 14028 increasingly requires VEX alongside SBOM. Track for sector-specific requirements at procurement time.

---

## 4b. CSAF v2.0 — Common Security Advisory Framework

<!-- Audited 2026-05-26: CSAF v2.0 section added per GitHub feature request #7 Part B. CSAF v2.0 is the OASIS Standard (18 November 2022); approved as ISO/IEC 20153 in May 2025. Specification at docs.oasis-open.org/csaf/csaf/v2.0/csaf-v2.0.html, retrieved 2026-05-26. -->

CSAF v2.0 is the OASIS Standard for machine-readable security advisories. Replaces the older CVRF (Common Vulnerability Reporting Framework). **ISO/IEC 20153 since May 2025.** Maintained by the OASIS CSAF Technical Committee. CSAF 2.1 is in progress — Committee Specification Draft 03 dated 11 September 2026 — and is not yet an OASIS Standard; cite v2.0 as normative until 2.1 is approved. <!-- Audited 2026-09-16: first-time audit of §4b; CSAF 2.1 status checked at docs.oasis-open.org/csaf/csaf/v2.1/csaf-v2.1.html (CSD03, 11 Sep 2026), retrieved 2026-09-16 -->

### Profiles

CSAF is profile-based — the same document structure carries different content types:

- **CSAF Base** — general security advisory.
- **Informational Advisory** — guidance with no vulnerability content.
- **Security Advisory** — traditional vendor advisory.
- **Security Incident Response** — incident-driven advisories.
- **Generic Security Advisory** — minimum-requirements advisories.
- **VEX** — the VEX profile (§4a above is delivered as CSAF VEX documents in production).

### Relationship to SBOM and VEX

The triad **SBOM + VEX + CSAF** is increasingly the procurement expectation for software supply chain in regulated sectors:

- **SBOM** says *what is in the product*.
- **VEX** says *how known vulnerabilities in the SBOM components affect the product*.
- **CSAF** is the *machine-readable transport format* that carries both — SBOM-referenced advisories and VEX status statements — between vendors and consumers.

For the SBOM formats (SPDX, CycloneDX) see §4 above. For the connection to NIST SSDF, see §5. For the EU CRA's vulnerability-handling requirements that operationally drive CSAF / VEX adoption in EU markets, see `hardware-firmware-embedded.md` §8.1.

### CSAF distribution and discovery

CSAF v2.0 specifies how documents are discovered and disclosed — through CSAF Trusted Providers, provider metadata files, and ROLIE (Resource-Oriented Lightweight Information Exchange) feeds. Consumers can subscribe to vendor CSAF feeds and ingest advisories machine-readably; this is the mechanism that makes per-CVE TM workflow tractable at fleet scale.

---

## 5. NIST SSDF v1.1 — practice IDs verbatim

NIST SP 800-218 *Secure Software Development Framework v1.1* (February 2022) organises practices into four groups: **Prepare the Organization (PO)**, **Protect the Software (PS)**, **Produce Well-Secured Software (PW)**, **Respond to Vulnerabilities (RV)**. The practice IDs are reusable across compliance frameworks (EO 14028 Federal acquisition, FAR rule, ISO 27034).

*Status note:* NIST released SP 800-218r1 (**SSDF v1.2**) as an Initial Public Draft on 17 December 2025 under Executive Order 14306; the comment period closed 30 January 2026 and no final publication date has been announced. **v1.1 remains the operative final standard**; the practice IDs below are v1.1 verbatim. Re-check `csrc.nist.gov/pubs/sp/800/218/r1/ipd` before citing v1.2 in a requirements document. <!-- Audited 2026-09-16: SSDF v1.2 IPD status added per source-verification table; v1.1 practice tables left verbatim; retrieved 2026-09-16 -->

### 5.1 Prepare the Organization (PO)

| ID | Practice |
|---|---|
| **PO.1** | Define Security Requirements for Software Development |
| **PO.1.1** | Identify and document all security requirements for the organisation's software development infrastructures and processes |
| **PO.1.2** | Identify and document all security requirements for organisation-developed software |
| **PO.1.3** | Communicate requirements to all third parties who will provide commercial software components to the organisation |
| **PO.2** | Implement Roles and Responsibilities |
| **PO.2.1** | Create new roles and alter responsibilities for existing roles as needed |
| **PO.2.2** | Provide role-based training for all personnel with responsibilities that contribute to secure development |
| **PO.2.3** | Obtain upper management or authorising official commitment to secure development |
| **PO.3** | Implement Supporting Toolchains |
| **PO.3.1** | Specify which tools or tool types must or should be included in each toolchain |
| **PO.3.2** | Follow recommended security practices to deploy, operate, and maintain tools and toolchains |
| **PO.3.3** | Configure tools to generate artefacts of their support of secure software development practices |
| **PO.4** | Define and Use Criteria for Software Security Checks |
| **PO.4.1** | Define criteria for software security checks and track throughout the SDLC |
| **PO.4.2** | Implement processes, mechanisms, etc. to gather and safeguard the necessary information in support of the criteria |
| **PO.5** | Implement and Maintain Secure Environments for Software Development |
| **PO.5.1** | Separate and protect each environment involved in software development |
| **PO.5.2** | Secure and harden development endpoints |

### 5.2 Protect Software (PS)

| ID | Practice |
|---|---|
| **PS.1** | Protect All Forms of Code from Unauthorised Access and Tampering |
| **PS.1.1** | Store all forms of code based on the principle of least privilege so that only authorised personnel, tools, services, etc. have access |
| **PS.2** | Provide a Mechanism for Verifying Software Release Integrity |
| **PS.2.1** | Make software integrity verification information available to software acquirers |
| **PS.3** | Archive and Protect Each Software Release |
| **PS.3.1** | Securely archive the necessary files and supporting data (e.g., integrity verification information, provenance data) to be retained for each software release |
| **PS.3.2** | Collect, safeguard, maintain, and share provenance data for all components of each software release (e.g., in an SBOM) |

### 5.3 Produce Well-Secured Software (PW)

| ID | Practice |
|---|---|
| **PW.1** | Design Software to Meet Security Requirements and Mitigate Security Risks |
| **PW.1.1** | Use forms of risk modelling — such as threat modelling, attack modelling, or attack surface mapping — to help assess the security risk for the software |
| **PW.1.2** | Track and maintain the software's security requirements, risks, and design decisions |
| **PW.1.3** | Build in support for using standardised security features and services |
| **PW.2** | Review the Software Design to Verify Compliance with Security Requirements and Risk Information |
| **PW.2.1** | Have a qualified person (or people) or automated processes review the software design |
| **PW.4** | Reuse Existing, Well-Secured Software When Feasible Instead of Duplicating Functionality |
| **PW.4.1** | Acquire and maintain well-secured software components for use by the organisation's software |
| **PW.4.2** | Create and maintain well-secured software components in-house |
| **PW.4.4** | Verify that acquired commercial, open-source, and all other third-party software components comply with the requirements |
| **PW.5** | Create Source Code by Adhering to Secure Coding Practices |
| **PW.5.1** | Follow all secure coding practices that are appropriate to the development languages and environment |
| **PW.6** | Configure the Compilation, Interpreter, and Build Processes to Improve Executable Security |
| **PW.6.1** | Use compiler, interpreter, and build tools that offer features to improve executable security |
| **PW.6.2** | Determine which compiler, interpreter, and build-tool features should be used and how each should be configured |
| **PW.7** | Review and/or Analyze Human-Readable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements |
| **PW.7.1** | Determine whether code review (human) and/or code analysis (tools) should be used |
| **PW.7.2** | Perform the code review and/or code analysis based on the organisation's secure coding standards |
| **PW.8** | Test Executable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements |
| **PW.8.1** | Determine whether executable code testing should be performed |
| **PW.8.2** | Scope the testing, design the tests, perform the testing, and document the results |
| **PW.9** | Configure Software to Have Secure Settings by Default |
| **PW.9.1** | Define a secure baseline by determining how to configure each setting that has an effect on security |
| **PW.9.2** | Implement the default settings (or groups of default settings), and document each setting for software administrators |

(*PW.3 was moved to PO.1.3 in v1.1; PW.4.3 moved to PW.1.3; PW.4.5 moved to PW.4.1 and PW.4.4; PW.5.2 moved to PW.5.1 as example.*)

### 5.4 Respond to Vulnerabilities (RV)

| ID | Practice |
|---|---|
| **RV.1** | Identify and Confirm Vulnerabilities on an Ongoing Basis |
| **RV.1.1** | Gather information from software acquirers, users, and public sources |
| **RV.1.2** | Review, analyse, and/or test the software's code to identify or confirm the presence of previously undetected vulnerabilities |
| **RV.1.3** | Have a policy that addresses vulnerability disclosure and remediation |
| **RV.2** | Assess, Prioritise, and Remediate Vulnerabilities |
| **RV.2.1** | Analyse each vulnerability to gather sufficient information about risk to plan its remediation |
| **RV.2.2** | Plan and implement risk responses for vulnerabilities |
| **RV.3** | Analyse Vulnerabilities to Identify Their Root Causes |
| **RV.3.1** | Analyse identified vulnerabilities to determine their root causes |
| **RV.3.2** | Analyse the root causes over time to identify patterns |
| **RV.3.3** | Review the software for similar vulnerabilities to eradicate a class of vulnerabilities |
| **RV.3.4** | Review the SDLC process, and update it if appropriate to prevent (or reduce the likelihood of) the root cause recurring |

### 5.5 Usage in requirements

The US Federal *CISA Secure Software Development Attestation Form* (March 2024) requires self-attestation against subsets of SSDF for federal software acquisitions. The EU Cyber Resilience Act (CRA; vulnerability- and incident-reporting obligations in force since 11 September 2026, full application 11 December 2027) references similar practices. <!-- Audited 2026-09-16: CRA reporting obligations commenced 11 Sep 2026 via ENISA Single Reporting Platform per digital-strategy.ec.europa.eu/en/policies/cra-reporting, retrieved 2026-09-16 --> Map any organisation's SDLC against the SSDF table to identify gaps. Cross-reference `requirements-cookbook.md` §3.1.

---

## 6. NIST SP 800-204D — five strategies

NIST SP 800-204D *Strategies for the Integration of Software Supply Chain Security in DevSecOps CI/CD Pipelines* (February 2024) structures supply-chain security around five strategies:

| § | Strategy | Definition |
|---|---|---|
| 1 | **Verify** | Verify identity of all actors (committer, builder, signer, deployer) and integrity of all inputs (code, dependencies, base images, configurations). |
| 2 | **Monitor** | Continuously monitor pipeline activity, anomalous behaviour, and unexpected access. |
| 3 | **Control** | Apply least privilege, segregation of duties, branch protection, code-owner reviews, signed commits. |
| 4 | **Attest** | Generate signed, verifiable attestations of pipeline activity (commits, builds, scans, deployments) using in-toto / SLSA. |
| 5 | **Respond** | Plan for and exercise incident response in the supply chain (revoke signing keys, rotate credentials, retract artefacts). |

Pairs naturally with NIST SP 800-218 (SSDF — §5 above) controls and SP 800-161 Rev. 1 (C-SCRM — §7 below).

Use as the *narrative structure* of a threat-model report so stakeholders unfamiliar with developer terminology can follow:

- *Verify* maps to source-control, build-environment, dependency-and-registry threat sections.
- *Monitor* maps to detection and audit-log analysis sections.
- *Control* maps to branch protection, RBAC, OIDC sub-claim, and policy-as-code sections.
- *Attest* maps to SLSA / in-toto / Sigstore / SBOM sections.
- *Respond* maps to credential rotation, key revocation, and artefact retraction sections.

---

## 7. NIST SP 800-161 Rev. 1 — outline

NIST SP 800-161 Rev. 1 *Cybersecurity Supply Chain Risk Management Practices for Systems and Organizations* (May 2022) is a broader C-SCRM framework — applicable to any commercially-acquired component (hardware, software, services), not only software supply chain.

Relevant SCRM practices for CI/CD:

- **Supply Chain Risk Management Plan** — documented identification, assessment, response to supply-chain risk.
- **Supplier Risk Assessment** — formal assessment of each supplier's security posture; SSDF self-attestation forms part of this.
- **Continuous Monitoring** of supplier and component status, including subscription to advisories.
- **Tampering and counterfeit controls** — relevant to hardware, also applies to firmware and signed software.
- **Critical-component identification** — which components, if compromised, affect mission?

Cross-reference `requirements-cookbook.md` §3.1 for the requirements-side overlay.

---

## 8. OpenSSF Scorecard — check list verbatim

OpenSSF Scorecard **v5.5.0** (`github.com/ossf/scorecard`, 23 April 2026, retrieved 2026-05-20) automates assessment of an open-source repository's security posture. Each check returns a score 0–10. v5.5.0 includes the publicly enumerated 19 checks listed below (with additional preview / experimental checks bringing the total to 24 per project metadata). Verbatim list: <!-- Audited 2026-05-20: OpenSSF Scorecard updated to v5.5.0 (23 April 2026) per github.com/ossf/scorecard -->

| Check | One-line description |
|---|---|
| **Binary-Artifacts** | Is the project free of checked-in binaries? |
| **Branch-Protection** | Does the project use Branch Protection? |
| **CI-Tests** | Does the project run tests in CI, e.g. GitHub Actions, Prow? |
| **CII-Best-Practices** | Has the project earned an OpenSSF Best Practices Badge at the passing, silver, or gold level? |
| **Code-Review** | Does the project practice code review before code is merged? |
| **Contributors** | Does the project have contributors from at least two different organisations? |
| **Dangerous-Workflow** | Does the project avoid dangerous coding patterns in GitHub Action workflows? |
| **Dependency-Update-Tool** | Does the project use tools to help update its dependencies? |
| **Fuzzing** | Does the project use fuzzing tools, e.g. OSS-Fuzz, QuickCheck or fast-check? |
| **License** | Does the project declare a license? |
| **Maintained** | Is the project at least 90 days old, and maintained? |
| **Pinned-Dependencies** | Does the project declare and pin dependencies? |
| **Packaging** | Does the project build and publish official packages from CI/CD? |
| **SAST** | Does the project use static code analysis tools, e.g. CodeQL, LGTM, SonarCloud? |
| **Security-Policy** | Does the project contain a security policy? |
| **Signed-Releases** | Does the project cryptographically sign releases? |
| **Token-Permissions** | Does the project declare GitHub workflow tokens as read only? |
| **Vulnerabilities** | Does the project have unfixed vulnerabilities? |
| **Webhooks** | Does the webhook defined in the repository have a token configured to authenticate the origins of requests? |

### 8.1 Threat-modelling usage

- Run Scorecard against critical dependencies. Low scores on `Maintained`, `Code-Review`, `Pinned-Dependencies`, `Signed-Releases`, `Token-Permissions`, `Dangerous-Workflow`, and `Vulnerabilities` correlate strongly with supply-chain-incident susceptibility.
- Run Scorecard against your own repos as part of internal SSDF assessment.
- The `Token-Permissions` check specifically detects the broad-token footgun in GitHub Actions (see `build-environment-threats.md` §4); use it as a continuous canary.
- A sudden Scorecard score drop on an upstream package is a signal worth investigating.

---

## 9. OpenSSF Best Practices Badge — tiers

OpenSSF Best Practices Badge (`bestpractices.dev`; the older `bestpractices.coreinfrastructure.org` host redirects) is a self-attestation framework with three tiers: <!-- Audited 2026-09-16: canonical URL updated to bestpractices.dev per batch 4 verification, retrieved 2026-09-16 -->

- **Passing** — basic OSS best practices (license, public bug tracker, basic vulnerability handling, etc.).
- **Silver** — passing plus additional rigour (cryptography requirements, dynamic-analysis testing, controlled-vocabulary-of-vulnerabilities response, etc.).
- **Gold** — silver plus enterprise-level rigour (formal architectural review, formal threat-model documentation, etc.).

Required for *passing*: 66 criteria. Silver adds further criteria; Gold further still. Many of the criteria map directly to SSDF practices (especially PO.2 training, PS.1 access control, PW.1 threat modelling, RV.1 vulnerability handling).

OpenSSF Scorecard's `CII-Best-Practices` check measures the badge tier. Use the badge as a comparative metric for OSS dependency selection.

---

## 10. OWASP Top 10 CI/CD Security Risks — verbatim

OWASP Top 10 CI/CD Security Risks v1.0 (`owasp.org/www-project-top-10-ci-cd-security-risks/`, retrieved May 2026):

| ID | Risk |
|---|---|
| **CICD-SEC-1** | Insufficient Flow Control Mechanisms |
| **CICD-SEC-2** | Inadequate Identity and Access Management |
| **CICD-SEC-3** | Dependency Chain Abuse |
| **CICD-SEC-4** | Poisoned Pipeline Execution (PPE) |
| **CICD-SEC-5** | Insufficient PBAC (Pipeline-Based Access Controls) |
| **CICD-SEC-6** | Insufficient Credential Hygiene |
| **CICD-SEC-7** | Insecure System Configuration |
| **CICD-SEC-8** | Ungoverned Usage of 3rd Party Services |
| **CICD-SEC-9** | Improper Artifact Integrity Validation |
| **CICD-SEC-10** | Insufficient Logging and Visibility |

Use as a checklist in any CI/CD threat-model review. The per-risk treatment with examples and mitigations is on the OWASP project page; the structural advice maps to the deeper references in this skill:

| OWASP ID | Maps to |
|---|---|
| CICD-SEC-1 Insufficient Flow Control | `source-control-threats.md` §3 (branch protection / rulesets) |
| CICD-SEC-2 Inadequate IAM | `source-control-threats.md` §2; `build-environment-threats.md` §3 |
| CICD-SEC-3 Dependency Chain Abuse | `dependency-and-registry-threats.md` |
| CICD-SEC-4 Poisoned Pipeline Execution | `source-control-threats.md` §4; `build-environment-threats.md` §2 |
| CICD-SEC-5 Insufficient PBAC | `source-control-threats.md` §3; `gitops-threats.md` §5 |
| CICD-SEC-6 Insufficient Credential Hygiene | `build-environment-threats.md` §4 |
| CICD-SEC-7 Insecure System Configuration | `build-environment-threats.md` §§2, 9; `iac-threats.md` §2 |
| CICD-SEC-8 Ungoverned 3rd Party Services | `build-environment-threats.md` §8; `dependency-and-registry-threats.md` |
| CICD-SEC-9 Improper Artifact Integrity Validation | This file §§1-4; `container-supply-chain.md` §7; `cicd-mitigations.md` §4 |
| CICD-SEC-10 Insufficient Logging and Visibility | `source-control-threats.md` §12; `cicd-mitigations.md` §10 |

---

## 11. CISA / NSA *Defending CI/CD Environments* — recommended mitigations verbatim

CISA / NSA *Defending Continuous Integration/Continuous Delivery (CI/CD) Environments* (CSI U/OO/170159-23, June 2023). Three threat scenarios with recommended mitigations and full *Active Hardening* catalogue.

### 11.1 Threat scenarios

**Scenario 1**: *"MCAs acquire a developer's credential to access a Git repository service (e.g., stolen personal token, SSH key, browser cookie, or login password). Typically, an MCA will go after 1) valid accounts for a source code repository, 2) valid accounts for a CI/CD Service, or 3) valid admin account of a server hosting a source code repository."*

Recommended mitigations: Minimize the use of long-term credentials; Utilize two-person rules (2PR) for all code updates; Secure user accounts; Implement least-privilege policies for CI/CD access; Implement network segmentation and traffic filtering.

**Scenario 2**: *"Supply chain compromise of an application library, tool, or container image in a CI/CD pipeline that leads to a poisoned DevSecOps environment."*

Recommended mitigations: Restrict untrusted libraries and tools; Analyze committed code; Implement endpoint detection and response (EDR) tools and auditing; Keep CI/CD tools up-to-date; Maintain up-to-date software and operating systems.

**Scenario 3**: *"Supply chain compromise of a CI/CD environment that 1) modifies the CI/CD configuration, 2) injects code into the IaC configuration, 3) injects code into the source code, or 4) injects a malicious or vulnerable dependency."*

Recommended mitigations: Analyze committed code; Integrate security scanning as part of the CI/CD pipeline; Keep audit logs; Implement EDR tools; Add signature to CI/CD configuration and verify it; Implement software bill of materials (SBOM) and software composition analysis (SCA).

### 11.2 Active hardening — full mitigation catalogue verbatim

**Authentication and access mitigations.**

- Use NSA-recommended cryptography.
- Minimize the use of long-term credentials.
- Add signature to CI/CD configuration and verify it.
- Utilize two-person rules (2PR) for all code updates.
- Implement least-privilege policies for CI/CD access.
- Secure user accounts.
- Secure secrets.
- Implement network segmentation and traffic filtering.

**Development environment mitigations.**

- Maintain up-to-date software and operating systems.
- Keep CI/CD tools up-to-date.
- Remove unnecessary applications.
- Implement endpoint detection and response (EDR) tools.

**Development process mitigations.**

- Integrate security scanning as part of the CI/CD pipeline.
- Restrict untrusted libraries and tools.
- Analyze committed code.
- Remove any temporary resources.
- Keep audit logs.
- Implement software bill of materials (SBOM) and software composition analysis (SCA).
- Plan, build, and test for resiliency.

### 11.3 Appendix A — ATT&CK mapping

CISA / NSA's Appendix A maps CI/CD threats to MITRE ATT&CK techniques. Selected for the threat model:

| ATT&CK Tactic | Techniques |
|---|---|
| Initial Access | T1195 Supply Chain Compromise; T1195.002 Compromise Software Supply Chain; T1078 Valid Accounts |
| Execution | T1609 Container Administration Command; T1059 Command and Scripting Interpreter |
| Persistence | T1136 Create Account; T1098 Account Manipulation; T1098.001 Additional Cloud Credentials; T1098.002 Additional Email Delegate Permissions; T1098.003 Additional Cloud Roles; T1098.004 SSH Authorized Keys; T1543 Create or Modify System Process; T1546 Event Triggered Execution; T1525 Implant Internal Image |
| Privilege Escalation | T1078.004 Cloud Accounts |
| Defense Evasion *(in ATT&CK v18 and earlier; split in v19 — see audit note below)* | T1211 Exploitation for Defense Evasion; T1530 Data from Cloud Storage; T1557 Adversary-in-the-Middle; T1610 Deploy Container; T1611 Escape to Host; T1613 Container and Resource Discovery; T1550 Use Alternate Authentication Material; T1562 Impair Defenses |
| Credential Access | T1111 Multi-Factor Authentication Interception; T1212 Exploitation for Credential Access; T1528 Steal Application Access Token; T1606.002 SAML Tokens; T1552.004 Private Keys; T1556 Modify Authentication Process |
| Lateral Movement | T1059 Command and Scripting Interpreter; T1068 Exploitation for Privilege Escalation; T1098 Account Manipulation; T1078 Valid Accounts |
| Exfiltration | T1020 Automated Exfiltration; T1041 Exfiltration Over C2 Channel; T1048 Exfiltration Over Alternative Protocol; T1537 Transfer Data to Cloud Account |

D3FEND countermeasures are mapped per-technique; see the CSI for the full table. Cross-reference `mitre-attack-cloud-and-containers.md`. <!-- Audited 2026-05-20: CISA / NSA June 2023 document predates ATT&CK v19 (28 April 2026), in which the "Defense Evasion" tactic was split into "Stealth" and "Defense Impairment". The CISA/NSA mapping is preserved verbatim above; when applying to current matrices, redistribute the listed techniques across the v19 Stealth and Defense Impairment tactics per attack.mitre.org. --> <!-- Audited 2026-09-16: ATT&CK current release is v19.2 (28 April 2026 agile release); no v20 at retrieval; the note above stands -->

---

## 12. Cross-references and live sources

- For where each framework lands in actual threat modelling, see the other files in this extension (`cicd-overview.md` for routing).
- For container-image-level applications of SLSA, in-toto, Sigstore, SBOM, see `container-supply-chain.md`.
- For ATT&CK techniques, see `mitre-attack-cloud-and-containers.md`.
- For per-incident application of SLSA / SSDF / OpenSSF Scorecard, see `cicd-case-studies.md`.
- For requirements derivation from these frameworks, see `requirements-cookbook.md` §3.1 (external components), §3.3 (response), §6 (compliance overlay).
- For Zero Trust as the higher-level architectural frame, see `cloud-native-mitigations.md` §1.

Live sources:

- SLSA spec v1.2 (`slsa.dev/spec/v1.2/`).
- in-toto specifications v1.0 (`github.com/in-toto/attestation`; CNCF graduated April 2025).
- Sigstore documentation (`docs.sigstore.dev`; cosign v3.x, Rekor v2).
- SPDX specification (`spdx.dev/specifications/`).
- CycloneDX specification (`cyclonedx.org/specification/`).
- NIST SSDF v1.1 (`csrc.nist.gov/publications/detail/sp/800-218/final`).
- NIST SP 800-204D (`csrc.nist.gov/publications/detail/sp/800-204d/final`).
- NIST SP 800-161 Rev. 1 (`csrc.nist.gov/publications/detail/sp/800-161/rev-1/final`).
- OpenSSF Scorecard v5.5.0 (`github.com/ossf/scorecard`).
- OpenSSF Best Practices Badge (`bestpractices.dev`).
- OWASP Top 10 CI/CD Security Risks v1.0 (`owasp.org/www-project-top-10-ci-cd-security-risks/`).
- CISA / NSA *Defending CI/CD Environments* (`media.defense.gov/2023/Jun/28/2003249466/-1/-1/0/CSI_DEFENDING_CI_CD_ENVIRONMENTS.PDF`).

[Gap — SLSA *Source track* now part of v1.2 (November 2025); SLSA *Dependencies track* remains future work as of 2026-09-16. EU Cyber Resilience Act (CRA; reporting obligations in force since 11 September 2026, full application 11 December 2027) compliance maps imperfectly to SSDF; verify against regulator guidance. PEP 740 / Sigstore on PyPI (Nov 2024), Homebrew (May 2024), Maven Central (Jan 2025), npm Sigstore-backed provenance and npm trusted publishing (GA 2025) are now mainstream; continue to monitor ecosystem state.] <!-- Audited 2026-09-16: gap note refreshed -->
