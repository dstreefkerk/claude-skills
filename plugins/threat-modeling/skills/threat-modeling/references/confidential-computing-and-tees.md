# Confidential computing and Trusted Execution Environments

> Sources (all retrieved 2026-05-25): Apple, *Private Cloud Compute: A new frontier for AI privacy in the cloud* (security.apple.com/blog/private-cloud-compute/, 10 June 2024); IETF RFC 9334, *Remote ATtestation procedureS (RATS) Architecture* (January 2023); Intel TDX overview (intel.com/content/www/us/en/developer/tools/trust-domain-extensions/overview.html); AMD SEV-SNP developer pages (amd.com/en/developer/sev.html); Arm Confidential Compute Architecture (arm.com/architecture/security-features/arm-confidential-compute-architecture); AWS Nitro Enclaves docs (docs.aws.amazon.com/enclaves/, docs.aws.amazon.com/kms/latest/developerguide/conditions-nitro-enclaves.html); Azure Confidential Computing (learn.microsoft.com/en-us/azure/confidential-computing/); Google Confidential Computing (cloud.google.com/confidential-computing); NVIDIA *Confidential Compute on NVIDIA Hopper H100* (images.nvidia.com/aem-dam/en-zz/Solutions/data-center/HCC-Whitepaper-v1.0.pdf); Confidential Computing Consortium (confidentialcomputing.io); TEE.fail paper (tee.fail/files/paper.pdf, 2025).

<!-- Audited 2026-05-25: new reference file added per GitHub feature request #4. Foundational gap closed for the 12-year-post-Shostack assessment. All canonical sources retrieved 2026-05-25. -->
<!-- Audited 2026-09-16: first full audit — light pass. RFC 9334 final and unchanged; TEE.fail (Oct 2025) status unchanged, no deployed silicon mitigation identified; Apple PCC five properties unchanged; vendor pages (TDX, SEV-SNP, CCA, Nitro, Azure, GCP, NVIDIA, CCC) carried forward without re-fetch per source-verification.md. Backlog pointers to issues #5 and #13 replaced with the published extension files. Retrieved 2026-09-16. -->

This file is the confidential-computing / TEE extension. Modern cloud architectures, AI inference, and regulated multi-party computation increasingly assume hardware-backed trust roots and remote attestation. The skill's pre-2024 baseline treats the cloud provider as part of the trusted base; this file walks through how the threat model changes when that assumption is replaced.

**Anti-hype tone, as `risk-and-tradeoffs.md` §"Fuzzing is not a mitigation" sets.** A TEE is a *reduction* in the trusted computing base, not an elimination of trust. §7 documents the limitations honestly — including the TEE.fail attack disclosed in 2025 that breaks SGX, TDX, and SEV-SNP via a sub-$1,000 DDR5 memory-bus interposer. Read §7 *before* recommending confidential computing in production.

## Table of contents

1. The trust-boundary shift — what changes about the DFD
2. The underlying hardware properties (Intel TDX, AMD SEV-SNP, Arm CCA, NVIDIA H100/B200)
3. Cloud-provider offerings (AWS, Azure, GCP)
4. Remote attestation — IETF RATS architecture (RFC 9334)
5. Apple Private Cloud Compute — the canonical worked example
6. Confidential AI — connection to the AI/ML extension
7. TEE limitations — side-channel attacks, attestation infrastructure, the trust-the-vendor problem
8. When to use confidential computing (and when not)
9. (Cross-references moved to §11 — see below)
10. Data clean rooms and privacy-preserving record linkage
11. Cross-references

---

## 1. The trust-boundary shift — what changes about the DFD

A standard cloud DFD draws the trust boundary around the cloud account: AWS / Azure / GCP infrastructure is *inside* the trust boundary, customer code and data sit on top. The cloud provider's operators, infrastructure software, and physical operations are part of the trusted base.

**With a TEE in the design, the cloud provider becomes part of the threat model — not part of the trusted base.** The DFD changes in two ways:

- A new trust boundary appears *inside* the cloud account, around the TEE itself. The provider's hypervisor, host OS, fleet-management plane, and physical operators sit *outside* the new boundary.
- Data flowing into the TEE crosses two boundaries (corporate → cloud account → TEE), not one. Each crossing demands its own threat consideration.

This is the substantive shift. Most legacy threat models assume *"the cloud provider operator is honest"*. Confidential computing replaces that assumption with *"the cloud provider operator may be hostile; cryptographic attestation and hardware-isolated memory limit the damage they can do."* Apple's Private Cloud Compute (§5) makes this shift explicit: Apple commits *"Apple operators cannot access PCC data"* as a technically enforceable property, not a policy commitment.

The DFD pattern:

- **External entity:** the cloud provider operator (no longer trusted by default).
- **Trust boundary:** the TEE perimeter (memory encryption, integrity, attestation-anchored identity).
- **Process inside the boundary:** the TEE workload.
- **Data flows crossing the boundary:** encrypted I/O, attestation-gated key release.

Run STRIDE on every flow crossing the new boundary. Pay particular attention to **Spoofing** (a hostile operator spoofing the TEE itself to the relying party) and **Tampering** (the operator tampering with the TEE's input or output channels outside the encrypted region).

---

## 2. The underlying hardware properties

Four hardware families currently underpin production confidential-computing offerings. Each provides slightly different properties and assumes a slightly different threat model.

### 2.1 Intel TDX — Trust Domain Extensions

Intel TDX runs guest VMs in **Secure-Arbitration Mode (SEAM)** — a new VMX root mode hosted by a CPU-attested SEAM module. Guests are called Trust Domains (TDs); each TD has encrypted memory and CPU state, integrity protection, and remote attestation. The hypervisor and host OS are *untrusted* by design.

- **Generally available** since the 4th Generation Intel Xeon Scalable Processor (Sapphire Rapids, 2023); broader rollout on Granite Rapids and Sierra Forest (2024-2025).
- **Attestation flow.** The TDX module produces a SEAMREPORT structure; an SGX-resident provisioning enclave converts the report into a remotely verifiable Quote signed by an Intel-rooted ECDSA key.
- **Threat model.** Hypervisor and host OS untrusted; firmware (BIOS, microcode) trusted; the TDX module itself trusted (CPU-attested but Intel-supplied).

### 2.2 AMD SEV-SNP — Secure Encrypted Virtualization, Secure Nested Paging

AMD SEV-SNP extends earlier SEV with integrity protection (the *Nested Paging* part). Guest memory is encrypted with a per-VM key; the hypervisor cannot read or coherently modify guest pages. Reverse Map Table (RMP) entries prevent the hypervisor from remapping guest memory.

- **Generally available** since 3rd Gen EPYC (Milan, 2021); current 4th/5th Gen (Genoa, Turin, 2024-2025) extend the feature set.
- **Attestation flow.** AMD-Secure Processor (PSP) signs an attestation report with an AMD-rooted VCEK (Versioned Chip Endorsement Key) or VLEK (Versioned Loaded Endorsement Key).
- **Threat model.** Hypervisor untrusted; PSP firmware trusted; AMD-supplied firmware in the root of trust.

### 2.3 Arm CCA — Confidential Compute Architecture

Arm CCA introduces the **Realm Management Extension (RME)** and a new world model: in addition to Secure and Non-secure worlds, Arm v9-A introduces a **Realm world** for confidential workloads and a **Root world** for the firmware that arbitrates between them. The Realm Management Monitor (RMM) manages Realm VMs.

- **Rollout in progress** on Arm v9-A platforms (Neoverse N3, V3 onwards); first commercial cloud offerings via partner CSPs from 2024 onwards.
- **Attestation flow.** Realm Initial Measurement (RIM) plus Realm Extensible Measurement (REM) signed by a CCA-rooted attestation key.
- **Threat model.** Hypervisor untrusted; Arm-supplied RMM trusted.

### 2.4 NVIDIA H100 / H200 / B200 GPU TEE

NVIDIA introduced confidential computing on the **H100 Hopper** GPU in 2023; subsequent H200 and the **B200 Blackwell** family extend the feature set. The GPU TEE is anchored in an on-die hardware root of trust; in CC-on mode the GPU enables hardware protection for code and data.

- **Use case.** Paired with a CPU TEE (Intel TDX with Sapphire Rapids, or AMD SEV-SNP) to provide an end-to-end confidential AI compute path — model weights and prompts protected from cloud-provider operators.
- **Attestation.** Intel Trust Authority (since GTC 2024) supports composite attestation that ties the CPU TEE and the NVIDIA GPU TEE into a single attestation result.
- **Blackwell extension.** B200 platforms can run TEE and non-TEE VMs on the same system, unlike Hopper which required full-platform passthrough.

### 2.5 Comparison matrix

| Property | Intel TDX | AMD SEV-SNP | Arm CCA | NVIDIA GPU TEE |
|---|---|---|---|---|
| Memory encryption | ✓ (MK-TME) | ✓ (per-VM) | ✓ | ✓ |
| Integrity protection | ✓ | ✓ (RMP) | ✓ (Granule Protection) | ✓ |
| Attestation root | Intel ECDSA | AMD VCEK/VLEK | Arm-rooted | NVIDIA-rooted |
| Hypervisor in TCB? | No | No | No | No |
| Vendor in TCB? | Yes (Intel) | Yes (AMD) | Yes (Arm) | Yes (NVIDIA) |
| Production maturity | GA 2023 | GA 2021 | Rolling out | H100 GA 2023; B200 GA 2024 |

**The vendor stays in the TCB.** In every confidential-computing design, you have replaced *"trust the cloud provider operator"* with *"trust the silicon vendor and the silicon vendor's microcode update history."* This is a real reduction in TCB for most threat models, but it is not zero.

---

## 3. Cloud-provider offerings

### 3.1 AWS — Nitro System and Nitro Enclaves

- **AWS Nitro System** — the underlying hardware-software architecture that lets AWS make the claim *"AWS operators cannot access customer data."* Nitro Cards offload hypervisor functions to dedicated silicon; the Nitro Controller eliminates a privileged host OS surface.
- **AWS Nitro Enclaves** — isolated VMs without persistent storage, interactive access, or external networking; communicate with the parent EC2 instance only via vsock. Cryptographic attestation via **AWS KMS condition keys**:
  - `kms:RecipientAttestation:ImageSha384` — controls KMS operations on the basis of the SHA-384 image digest (corresponds to PCR0).
  - `kms:RecipientAttestation:PCR<id>` — controls KMS operations on the basis of one of the six enclave PCR measurements (or a custom PCR ID).
- **DFD pattern.** Enclave parent instance → Nitro Enclave (vsock-only); Nitro Enclave → AWS KMS (attested decrypt); the enclave can only decrypt the protected payload if its image hash matches the condition key.

### 3.2 Azure — Confidential VMs and Confidential Containers

- **Confidential VMs.** DCasv5/ECasv5 series on AMD SEV-SNP; DCesv5/ECesv5 series on Intel TDX. Full-VM confidential computing for lift-and-shift.
- **Confidential Containers (AKS).** Pod-level confidential isolation on top of confidential VMs.
- **Azure Attestation.** Microsoft Azure Attestation service acts as the RATS Verifier (§4) and issues a JWT attestation token consumable by Relying Parties.

### 3.3 Google Cloud — Confidential VMs and Confidential GKE Nodes

- **Confidential VMs** on AMD SEV (since 2020) and AMD SEV-SNP; Intel TDX confidential VMs in GA in 2024.
- **Confidential GKE Nodes.** Per-node confidential compute for Kubernetes workloads.
- **Confidential Space** — a confidential-computing workload pattern with attestation tied to Google-managed workload identity for multi-party data analysis.

---

## 4. Remote attestation — IETF RATS architecture (RFC 9334)

`datatracker.ietf.org/doc/rfc9334/` — *Remote ATtestation procedureS (RATS) Architecture*, IETF, January 2023. This is the canonical, vendor-neutral architecture for remote attestation. Use the RATS terminology in DFDs to keep the design vendor-agnostic.

<!-- Audited 2026-05-25: RFC 9334 verified as current at datatracker.ietf.org/doc/rfc9334/, retrieved 2026-05-25. Three principal roles per §3. Two topological patterns (Passport, Background-Check) per §5. -->

### Three principal roles

- **Attester.** Produces **Evidence** about itself — typically the TEE workload, signed by an attestation key rooted in the silicon vendor's PKI.
- **Verifier.** Receives Evidence, applies appraisal policy (signature verification; comparison against Reference Values; freshness checks), and produces **Attestation Results**.
- **Relying Party.** Consumes Attestation Results and uses them to make a trust decision — typically *release this key only if the workload's measurement matches the expected value*.

Two supporting roles supply inputs to the Verifier:

- **Endorser.** Supplies signed statements about Attesters that the Verifier trusts (e.g. Intel publishes the signing certificate chain that anchors TDX Quotes).
- **Reference Value Provider.** Supplies the expected measurements (PCR values, image digests) that the Verifier compares against.

An entity may aggregate roles — a Verifier may also be a Relying Party; an Endorser may also be a Reference Value Provider.

### Two topological patterns

- **Passport Model.** The Attester sends Evidence to the Verifier, receives an Attestation Result, and presents it to the Relying Party. The Attestation Result acts like a passport — independently verifiable, signed by the trusted Verifier.
- **Background-Check Model.** The Attester presents Evidence directly to the Relying Party, which sends it to the Verifier (in the background) for appraisal. The Relying Party then enforces.

AWS Nitro Enclaves + KMS condition keys is approximately Background-Check: the enclave presents its attestation document to KMS (acting as Verifier and Relying Party in one). Azure Attestation issuing a JWT consumed downstream is approximately Passport.

### DFD pattern

Draw the Attester, Verifier, and Relying Party as separate processes. The Evidence flow from Attester to Verifier is a high-integrity, freshness-sensitive flow — model staleness, replay, and spoofing as threats. The Attestation Result flow needs the same treatment. Cross-reference `stride.md` §3.

### What attestation actually proves — and does not

A valid attestation result proves: *the named workload, with the measured firmware and microcode, is running inside a TEE with the named vendor's silicon attestation key.* It does **not** prove:

- That the workload's source code matches the binary that was measured (you need reproducible builds for that — see `supply-chain-frameworks.md`).
- That the silicon vendor's attestation key has not been compromised (a TEE.fail-style attack against an attestation key — see §7 — defeats this).
- That the workload's source code is free of bugs.
- That the attested workload behaves as the relying party expects — only that it is the workload the relying party recognises by hash.

---

## 5. Apple Private Cloud Compute — the canonical worked example

Apple announced Private Cloud Compute (PCC) on 10 June 2024 (`security.apple.com/blog/private-cloud-compute/`) as the cloud-side compute platform for Apple Intelligence. PCC is the first widely-deployed consumer system to make the trust-boundary shift in §1 explicit and technically enforceable.

### The five committed properties verbatim

<!-- Audited 2026-05-25: Apple PCC five properties verbatim per security.apple.com/blog/private-cloud-compute/, retrieved 2026-05-25. Properties are the public technical commitments Apple makes for PCC. -->

1. **Stateless Computation** — *"Personal user data sent to PCC isn't accessible to anyone other than the user — not even to Apple."*
2. **Enforceable Guarantees** — *"Security and privacy guarantees are strongest when they are entirely technically enforceable."*
3. **No Privileged Runtime Access** — *"PCC must not contain privileged interfaces that would enable Apple's site reliability staff to bypass PCC privacy guarantees."*
4. **Non-Targetability** — *"An attacker should not be able to attempt to compromise personal data belonging to specific users without attempting a broad PCC system compromise."*
5. **Verifiable Transparency** — *"Security researchers need to be able to verify, with a high degree of confidence, that privacy and security guarantees match public promises."*

### Why this is the canonical worked example

- **Threat-boundary shift made explicit.** Apple commits, in public, that *Apple operators cannot access PCC data*. This is the position §1 describes; PCC is the first consumer-scale system to commit to it.
- **Technically enforceable, not policy.** *Enforceable Guarantees* is the architectural principle — guarantees are written into the silicon and the build pipeline, not into a policy document. Compare with the IT-side baseline where most cloud assurances are policy.
- **Verifiable.** *Verifiable Transparency* commits Apple to publishing PCC node software images for external security research. Compare with the AI/ML extension's discussion of black-box vs glass-box systems (`ai-mitigations.md`).
- **Non-targetability.** Even an Apple insider cannot compromise a specific user — they would have to compromise the entire PCC fleet to reach one user's data. This is the architectural property that closes off insider-threat targeting.

### Using PCC as a TM teaching tool

When discussing TEEs with stakeholders unfamiliar with the trust-boundary shift, use PCC as the worked example. The five properties give a checkable rubric for any confidential-computing design: *does our design technically enforce each of these five, or only state them as policy?* If a property is policy-only, the design has not yet reached PCC's bar.

Apple's published technical overview is the long-form source; the linked Apple blog and the PCC documentation in Apple's *Apple Security Research* portal are the canonical references.

---

## 6. Confidential AI — connection to the AI/ML extension

Confidential computing intersects the AI/ML extension at two points:

### 6.1 Confidential inference

The threat model: *the inference operator (a cloud provider or an AI vendor) should not be able to read user prompts or model outputs.* The solution: run the inference workload inside a CPU + GPU TEE; release the user's prompt to the workload only after attestation; release the model weights to the workload only after attestation.

Worked examples:

- **Apple Private Cloud Compute** (§5) — inference of Apple Intelligence cloud-tier requests inside PCC nodes; user prompts and outputs protected from Apple.
- **NVIDIA H100 / B200 + Intel TDX / AMD SEV-SNP** — composite attestation via Intel Trust Authority (or AWS / Azure / GCP equivalents) ties CPU and GPU TEEs together.
- **AWS Nitro Enclaves for ML inference** — enclave-resident inference; KMS condition keys protect model weights.

Cross-reference `llm-and-generative-ai-threats.md` for the broader threats against LLM-integrated apps, `agentic-ai-threats.md` for agent-side threats, and `ai-mitigations.md` for the catalogue of mitigations confidential inference complements (rather than replaces).

### 6.2 Confidential training (multi-party)

Multi-party model training where parties cannot expose their training data to each other (federated learning's stronger cousin). The TEE provides the joint-compute substrate; attestation gates each party's contribution.

Cross-reference `ai-privacy-techniques.md` for differential privacy and federated learning — confidential training is complementary to both, not a replacement.

### 6.3 What confidential AI does not do

- **Does not protect against model theft via output query.** A confidential-inference endpoint that returns inference results to clients is still a model-extraction target — see `adversarial-ml-attacks.md`.
- **Does not protect against prompt injection.** The Greshake et al. 2023 indirect-injection result holds inside a TEE — see `llm-and-generative-ai-threats.md`.
- **Does not protect against poisoning of the training data the TEE consumes.** TEE confidentiality is orthogonal to training-data integrity — see `ai-pipeline-threats.md`.

Confidential AI shrinks one specific threat surface (provider-operator-as-adversary). The other AI/ML threat surfaces remain.

---

## 7. TEE limitations — read before recommending

A TEE is a *reduction* in the trusted computing base, not an elimination of trust. Six limitations matter for design-time TM.

### 7.1 The TEE.fail attack (2025) — physical DDR5 interposition

Disclosed October 2025 (`tee.fail/files/paper.pdf`; Georgia Tech, Purdue, Synkhronix). A sub-USD 1,000 DDR5-bus interposer extracts secrets from **Intel SGX, Intel TDX, AMD SEV-SNP, and AMD Ciphertext Hiding** — including ECDSA attestation keys from Intel's Provisioning Certification Enclave (PCE), which breaks SGX and TDX *attestation*.

<!-- Audited 2026-05-25: TEE.fail attack covered per tee.fail/files/paper.pdf, retrieved 2026-05-25. Vendor advisories from Intel (notified April 2025), NVIDIA (notified June 2025), and AMD (notified August 2025). Mitigations involve memory-controller changes and are not deployed in current silicon. -->
<!-- Audited 2026-09-16: TEE.fail status re-checked via source-verification.md — no silicon-level mitigation shipped as of retrieval; the vendors' position remains that physical bus interposition is outside the SGX/TDX/SEV-SNP threat model, which is exactly why the design-time TM must state the physical-access assumption explicitly. No text change. -->

**Why this matters for design-time TM.** *The attestation key itself is in the threat model.* A motivated adversary with physical access to a confidential-computing host can defeat attestation for that host class. Threat models that assume *"attestation is unforgeable"* are wrong. Threat models that assume *"the cloud-provider operator does not have physical access"* are an explicit dependency on the provider's physical-security posture — make that assumption explicit and threat-model the violation case.

### 7.2 Multi-year history of side-channel attacks

- **Foreshadow / L1TF** (2018) — SGX read of L1 cache crossing trust boundary.
- **SGXPectre** (2018) — Spectre-class against SGX.
- **ÆPIC Leak** (January 2023) — uninitialised xAPIC register read leaking SGX data.
- **Downfall** (August 2023) — Gather Data Sampling exposing per-core state across SGX.
- **LVI / Load Value Injection** (2020) — transient-execution attack injecting attacker-controlled values into SGX execution.
- **TPM-Fail** (2019) — non-constant-time TPM 2.0 ECDSA implementations.
- Multiple SEV variants — SEVurity (2020), Cipherleaks, CacheWarp.

The pattern: TEE security improves with each microarchitectural revision and microcode update, *but new classes of attack appear with each new CPU generation*. Treat *"the current TEE has no known side-channel vulnerabilities"* as a temporary state, not a property of the design.

### 7.3 Attestation infrastructure itself is a target

The Verifier (§4) is a single point of failure. If the Verifier is compromised, the entire chain of trust collapses. Where the Verifier is a vendor-managed service (Azure Attestation, Intel Trust Authority), the vendor is in the TCB even when the workload runs on TEE silicon. Threat-model the Verifier as a high-value target — `cloud-iam-and-identity.md` patterns apply.

### 7.4 The trust-the-vendor problem

The silicon vendor's microcode update history, the vendor's firmware signing-key custody, the vendor's response to nation-state legal compulsion — all are inside the TCB. *"AWS operators cannot access customer data"* is true as far as Nitro Enclaves go; *"Intel cannot access TDX customer data"* is a stronger claim that depends on Intel's posture against legal compulsion in every jurisdiction. Apple's *Verifiable Transparency* property (§5) is an attempt to make this auditable — most providers do not match Apple's transparency commitment.

### 7.5 The small-TCB myth

Marketing claims about TEE TCB *"a few thousand lines of code"* refer to the **enclave runtime**, not the full attack surface. The full TCB includes:

- The silicon (microarchitectural attack surface — §7.1, §7.2).
- The CPU microcode (updated under vendor control).
- The firmware (BIOS / UEFI, vendor-supplied SEAM module, AMD PSP firmware, Arm RMM).
- The hypervisor's interaction with the TEE (TDX Module mediation; SEV-SNP RMP management).
- The Verifier (§7.3).
- The workload's own code (still on the TEE-internal side of the boundary).

The TCB is much larger than the workload. *"Small TCB"* is one of the most overclaimed properties in the marketing literature.

### 7.6 Performance and operational cost

TEEs have measurable overhead — memory encryption, attestation handshakes, restricted I/O. For most workloads this is acceptable; for some (low-latency trading, real-time control) it is not. The OT extension's deterministic-real-time concerns (`ot-ics-iot-threats.md` §6) apply. Confidential computing is not free in availability or latency budget.

---

## 8. When to use confidential computing — and when not

### Use confidential computing when

- **The cloud provider is in the threat model.** Regulated multi-tenant data, sovereign-jurisdiction handling, multi-party computation where parties cannot expose data to a common operator.
- **Insider threat against a specific user must be technically prevented.** Apple PCC's non-targetability property is the canonical case.
- **Customer-managed key material must be released only to a known workload.** AWS KMS attestation-condition pattern (§3.1) is the design.
- **AI inference operator cannot be trusted with user data.** Confidential AI (§6.1).

### Do not use confidential computing when

- **The team's threat model does not actually include the cloud provider.** Most teams' threats are not the cloud provider — they are credential theft, mis-scoped IAM, dependency confusion, exposed admin endpoints. Confidential computing does not address any of those. Bug-bar your real threats first (see `risk-and-tradeoffs.md` §5) — do not buy TEE silicon to defend against a threat your model does not include.
- **Performance budget cannot absorb TEE overhead** (sub-millisecond latency budgets; real-time control loops).
- **Reproducible builds are not yet in place.** Without reproducible builds, attestation only proves *"the workload matches the build pipeline output"*, not *"the workload matches the source code"*. The supply chain (`supply-chain-frameworks.md`) is the prerequisite, not the consequence.

### The right mental model

Confidential computing is a *deep* mitigation against a *narrow* threat: the cloud-provider operator. It is not a substitute for the breadth of mitigations needed across IAM (`cloud-iam-and-identity.md`), CI/CD (`cicd-overview.md`), supply chain (`supply-chain-frameworks.md`), or application security (`api-security-overview.md`).

A team that has not yet hardened the dependency graph, branch protection, OIDC trust policies, and IAM should not be reaching for confidential computing. A team that has done all of that, and whose remaining threat surface is *the cloud-provider-operator-as-adversary*, should be reaching for it.

---

## 10. Data clean rooms and privacy-preserving record linkage

<!-- Audited 2026-05-26: §10 added per GitHub feature request #12 (Disposition 4B in the issue #8 triage). Sources: AWS Clean Rooms docs (docs.aws.amazon.com/clean-rooms/); Snowflake Data Clean Rooms docs (snowflake.com/en/blog/secure-data-collaboration-data-clean-rooms/, May 2024 release notes); Decentriq materials; TikTok PrivacyGo; ISO/IEC 27559:2022 (privacy-enhancing data deidentification framework) — all retrieved 2026-05-26. -->

Data clean rooms are managed environments where two or more parties run joint analytics or model training **without exposing their respective raw data to each other or to the operator**. Practitioners in AU FS, retail, media, advertising, healthcare and CDR-affected entities increasingly encounter clean rooms in procurement; the design-time threat model for a clean room is materially different from a shared-data-warehouse arrangement.

### 10.1 The architectural patterns

Clean rooms combine privacy-engineering primitives differently depending on threat model and operator:

- **Secure multi-party computation (SMPC).** Parties run a joint protocol that computes the agreed function without revealing inputs to each other or to the operator. AWS Clean Rooms supports SMPC ("Cryptographic Computing") for specified join and aggregation workloads.
- **Differential privacy (DP).** Carefully calibrated noise added to query results at runtime; bounds per-individual contribution to outputs. AWS Clean Rooms Differential Privacy is a managed implementation; the budget (ε) is configured per analysis-rule. See `privacy-techniques.md` §7.2 for the underlying technique and `ai-privacy-techniques.md` §1 for the AI / DP overlap.
- **TEE-backed compute.** The clean room executes inside a Trusted Execution Environment (per §§2-4 above); attestation gates each party's contribution and the analyst's query authority. Snowflake Data Clean Rooms (GA on AWS, Azure, GCP since May 2024 in select regions) and Decentriq are the dominant TEE-backed offerings; TikTok PrivacyGo (open-source) deploys into Google Confidential Space.
- **Federated approaches.** Each party retains the data; the clean room orchestrates a federated query / federated learning job. Closer to `ai-privacy-techniques.md` §4 federated-learning patterns than to centralised clean-room compute.

Most production clean rooms combine techniques — e.g. TEE-backed compute with DP applied to the output, or SMPC with DP on aggregate counts.

### 10.2 Vendor offering snapshot (retrieval 2026-05-26)

- **AWS Clean Rooms** — fine-grained analysis rules; AWS Clean Rooms Differential Privacy (calibrated noise); Cryptographic Computing for SMPC join / aggregate; Clean Rooms ML for model-side workflows.
- **Snowflake Data Clean Rooms** — available on AWS, Azure, GCP since May 2024 in select regions; Row Access Policies and database roles for matching without PII exposure; cross-cloud orchestration.
- **Decentriq** — TEE-backed (Intel SGX / TDX / AWS Nitro) clean room with attestation-gated analyst queries.
- **Privacera** and **Google Ads Data Hub** — data-warehouse-side clean rooms with stricter query approval and audit.

### 10.3 How the TM changes when both the operator and counterparty are in the threat model

Traditional shared-data-warehouse TM treats the operator as trusted and the counterparty as the in-scope adversary. Clean-room TM treats **both as adversaries**: the operator must not be able to read raw data; the counterparty must not be able to extract individual-level data through the query interface.

Design-time positions:

- **Map every input contribution and every output release as separate flows.** Each contribution has a trust boundary (the contributor's environment → the clean-room boundary); each output release has a trust boundary (the clean-room boundary → the analyst's environment). Apply STRIDE to each.
- **Threat-model the operator-as-adversary.** If TEE-backed, this is the trust-boundary shift in §1. If SMPC, the protocol's collusion resistance is the property — read the protocol's security proof.
- **Threat-model the counterparty-as-adversary.** Query-side attacks (membership inference, model inversion via repeated query) drive the DP budget and the rate limits. Reconstruction attacks (combining many DP-protected outputs to undo the noise) drive the per-query and global budgets. Cross-reference `ai-privacy-techniques.md` for the technique inventory and `adversarial-ml-attacks.md` for membership inference.
- **Budget management is non-optional.** A clean room without an explicit ε budget across analyses is a misconfigured clean room. Budget exhaustion is a state the clean room must surface and the operator must enforce.

### 10.4 Australian regulatory frame

For AU-operating entities:

- **APP 8 cross-border disclosure.** A clean room where the operator and infrastructure sit outside AU constitutes disclosure under APP 8. Sovereign-cloud-hosted clean rooms (per `vendor-data-sharing-threats.md` §13) materially change the disclosure analysis.
- **APP 11 reasonable steps.** The clean-room architecture is the *reasonable step* against insider-and-counterparty disclosure for high-sensitivity data. Document the choice; it is a defensible position post-Optus / Latitude.
- **Consumer Data Right (CDR).** Clean-room patterns are emerging in CDR data-sharing arrangements; verify the accreditation overlay applies (`australian-privacy-landscape.md`).
- **Healthcare data.** Privacy Act + state health-records legislation. Clean-room patterns are increasingly cited in research-data-sharing arrangements; TGA-regulated data has additional overlay (see `medical-device-cybersecurity.md` for the TGA / SaMD frame). <!-- Audited 2026-09-16: "issue #13 backlog" pointer replaced with the published medical-device-cybersecurity.md extension. -->

### 10.5 Cross-reference

Clean rooms sit at the intersection of **confidential computing** (this file), **privacy techniques** (`privacy-techniques.md`), **AI privacy** (`ai-privacy-techniques.md` — federated-learning patterns translate directly), and **vendor-data sharing** (`vendor-data-sharing-threats.md` — the contractual frame for the clean-room relationship). Where the clean room is itself an AI-training environment, all four lenses apply concurrently.

---

## 11. Cross-references

- **For trust-boundary fundamentals** — `stride.md` §3.
- **For risk-strategy framing (when *not* to invest in confidential computing as a control)** — `risk-and-tradeoffs.md` §§1-3, §5 (bug bars).
- **For remote attestation as a design-time control under Tampering and Repudiation** — `mitigations.md` §§T, R (cross-referenced from the new entries in those sections per this issue).
- **For KMS / HSM / key custody patterns that confidential computing complements** — `cloud-data-network-mesh.md` §§ on KMS; `domain-cryptosystems.md` on key management.
- **For cloud workload identity (the IAM side of attestation)** — `cloud-iam-and-identity.md`.
- **For AI-side confidential inference and training** — `ai-mitigations.md` (mitigations catalogue), `ai-privacy-techniques.md` (DP / federated learning), `llm-and-generative-ai-threats.md` (prompt-injection persists inside a TEE).
- **For the supply chain prerequisite to meaningful attestation (reproducible builds, SLSA, in-toto, Sigstore)** — `supply-chain-frameworks.md`.
- **For OT-side TEEs and remote attestation in embedded devices** — `hardware-firmware-embedded.md` (secure boot, TPM, measured boot, MITRE EMB3D, EU CRA, UK PSTI) and `ot-ics-iot-threats.md` §7 (IoT OTA update channels). *[Audit note 2026-05-25: extension pending — issue #5 covers EU CRA, UK PSTI, secure boot, TPM, MITRE EMB3D.]* <!-- Audited 2026-09-16: extension now published; pointer updated. -->
- **For incident grounding around cloud-provider trust assumptions (Capital One, Storm-0558, Snowflake)** — `cloud-incident-case-studies.md`. Each of these is a case where confidential computing would *not* have helped — the failures were IAM, mis-scoped tokens, and customer-end credential theft, not provider-operator attack.
