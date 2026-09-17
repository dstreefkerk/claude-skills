# Cloud-Native Mitigations

> Sources: NIST SP 800-207 *Zero Trust Architecture* (NIST, August 2020); NIST SP 800-207A *Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Cloud Environments* (NIST, September 2023); CNCF Cloud Native Security Whitepaper v2 (CNCF TAG-Security, 2022); CISA Zero Trust Maturity Model v2.0 (April 2023); Open Policy Agent and Gatekeeper documentation (`openpolicyagent.org`); Kyverno documentation (`kyverno.io`); Falco documentation (`falco.org`); Tetragon documentation (`tetragon.io`); HashiCorp Vault documentation; AWS Secrets Manager / Azure Key Vault / GCP Secret Manager; External Secrets Operator (`external-secrets.io`); Sigstore (`docs.sigstore.dev`); CIS Benchmarks for Kubernetes / Docker / AWS / Azure / GCP; OpenSSF Scorecard. Retrieved May 2026; re-verified September 2026. <!-- Audited 2026-09-16: NIST SP 800-207 / 800-207A, CISA ZTMM v2.0, CNCF Cloud Native Security Whitepaper v2 confirmed unchanged; CIS Kubernetes Benchmark v2.0.0 → v2.0.1; Sysdig report → 2026 edition; Notary v2 renamed Notation. Retrieved 2026-09-16. -->

The other files in the cloud-native extension enumerate threats. This file enumerates the **mitigations** — the controls that show up in well-designed cloud-native architectures and that should appear in a complete threat-model deliverable's *"What are we going to do about it?"* answer (the third of the four questions in `SKILL.md`).

For per-STRIDE-letter mitigation guidance, see `mitigations.md` (Shostack Ch. 8). This file covers the cloud-native-specific control families.

## Table of contents

1. Zero Trust Architecture (NIST SP 800-207)
2. Workload identity and short-lived credentials
3. Policy as code — admission control with OPA/Gatekeeper and Kyverno
4. Runtime security — Falco and Tetragon
5. Image signing and verification — Sigstore, cosign, attestations
6. Secrets management — Vault, External Secrets Operator, CSI Secrets Store Driver
7. Hardening baselines — CIS Benchmarks, Pod Security, security baselines
8. Shift-left vs shift-right balance
9. Cross-references and live sources

---

## 1. Zero Trust Architecture (NIST SP 800-207)

NIST SP 800-207 (August 2020) is the canonical formal articulation of "identity is the perimeter". For cloud-native, it provides the structural model. SP 800-207A (September 2023) specifically extends it to cloud-native multi-cloud.

### The seven tenets — verbatim

1. *"All data sources and computing services are considered resources."*
2. *"All communication is secured regardless of network location."*
3. *"Access to individual enterprise resources is granted on a per-session basis."*
4. *"Access to resources is determined by dynamic policy."*
5. *"The enterprise monitors and measures the integrity and security posture of all owned and associated assets."*
6. *"All resource authentication and authorization are dynamic and strictly enforced before access is allowed."*
7. *"The enterprise collects as much information as possible about assets, network infrastructure and comms and uses it to improve its security posture."*

### Logical components

NIST SP 800-207 splits a Zero Trust deployment into:

- **Policy Engine (PE)** — decides whether to allow access based on policy and signals.
- **Policy Administrator (PA)** — establishes/terminates sessions per the PE's decision.
- **Policy Enforcement Point (PEP)** — the choke point at which the decision is enforced.

For cloud-native systems, the PEPs are: API gateways, service-mesh sidecars (Istio Envoy, Linkerd linkerd-proxy), workload-identity issuers (SPIRE), cluster admission controllers, cloud IAM. Multiple PEPs in a single request path is normal — defence in depth.

For implementation maturity, see CISA's *Zero Trust Maturity Model v2.0* (April 2023) with five pillars: *Identity, Devices, Networks, Applications & Workloads, Data*. CISA's maturity model is the standard US Federal reference and increasingly cited in industry.

### Practical implications for the threat model

- **Authenticate every API call**, internal and external. mTLS or token-based on every service-to-service hop.
- **Authorise every API call** against dynamic policy (not "on subnet X").
- **Continuously evaluate posture** — device, identity, behavioural signals — and downgrade access dynamically.
- **Encrypt in transit always**, regardless of network location. Internal networks are not trusted.

For Australian sector readers, ASD's *Essential Eight* and *ISM* maturity models overlay onto Zero Trust naturally. See `requirements-cookbook.md`.

---

## 2. Workload identity and short-lived credentials

The mitigation that retires the single largest category of cloud-credential incidents (Snowflake 2024; ongoing infostealer trends; *Verizon DBIR 2026* — although vulnerability exploitation has now overtaken credential theft as the single largest entry point, stolen credentials remain a top-two vector). See `cloud-iam-and-identity.md` §3 for the threats; this section covers the mitigation pattern. <!-- Audited 2026-05-20: DBIR 2024 → 2026 edition. -->

The pattern:

1. **No long-lived credentials in workloads.** No AWS access keys, Azure client secrets, GCP service-account JSON keys baked into images, env vars, or config files.
2. **Each workload has a cryptographic identity** issued by the platform (IRSA, Azure Workload Identity, GCP Workload Identity, SPIFFE).
3. **Workloads exchange the identity for short-lived API tokens** at call time (STS AssumeRoleWithWebIdentity, equivalent on other clouds).
4. **Tokens are scoped narrowly** by audience, by purpose, by source.
5. **Trust policies bind to specific identity claims** (specific namespace, specific ServiceAccount, specific GitHub repo and branch).

OIDC federation extends the pattern to non-cloud workloads — GitHub Actions, GitLab CI, CircleCI, and others can all federate to cloud IAM with short-lived tokens. Replace stored secrets with federation everywhere it is supported.

For Kubernetes, also disable default ServiceAccount token mounting on pods that do not call the K8s API (`automountServiceAccountToken: false`).

---

## 3. Policy as code — admission control with OPA/Gatekeeper and Kyverno

Admission controllers enforce policy *before* a resource is admitted to the cluster. Two dominant open-source policy engines for Kubernetes:

- **OPA Gatekeeper** (Open Policy Agent) — uses Rego policy language; supports Constraint Templates and Constraints; CNCF graduated.
- **Kyverno** — Kubernetes-native; policies expressed as YAML K8s resources; supports mutate, validate, generate, verifyImages; CNCF graduated.

Use cases (covering both engines):

| Use case | Policy effect |
|---|---|
| Forbid privileged containers, `hostPath` mounts, host networking | Validating policy; reject pods that violate |
| Require resource limits and requests | Validating; reject pods without |
| Require non-root user | Validating |
| Require image signing (cosign signature present and valid) | Validating; verifyImages in Kyverno; ratify / Connaisseur in Gatekeeper |
| Require image from approved registries | Validating |
| Require labels for ownership, environment, data classification | Validating; mutating to auto-add |
| Auto-inject sidecar (mesh, secrets, observability) | Mutating |
| Generate NetworkPolicies for new namespaces | Generating (Kyverno) |
| Require specific ServiceAccount for specific workloads | Validating |
| Block resource creation in specific namespaces | Validating |

Policy-engine threats themselves (covered in `kubernetes-threats.md` §9):

- Malicious admission webhook compromises the cluster.
- `failurePolicy: Ignore` lets policy bypass when the webhook is unreachable; safer is `Fail` with the webhook in HA.
- Webhook ordering matters when multiple webhooks mutate / validate.
- Policy authoring complexity → buggy policies that don't enforce what intended.

Pair admission control with **cloud-side policy engines**: AWS Organizations SCPs, Azure Policy, GCP Organization Policies. SCPs/Org Policies prevent the cluster from doing things at the IAM layer even if cluster RBAC permits them.

---

## 4. Runtime security — Falco and Tetragon

Admission control catches problems at deploy time. **Runtime security tools** catch problems at execution time. Two CNCF-graduated tools dominate the open-source landscape:

- **Falco** — kernel-level event monitor (originally Sysdig); uses eBPF (modern driver) or a kernel module; matches syscall events against rules; CNCF graduated.
- **Tetragon** — Cilium/Isovalent; eBPF-based; deeper hook coverage and enforcement (not just detection); a sub-project of the CNCF-graduated Cilium project, growing rapidly.

Detection patterns useful in cloud-native:

| Pattern | Why it matters |
|---|---|
| Shell spawned in a container | Container should have a single process; shell == unusual |
| Outbound connection to unknown IP | Possible C2 or data exfiltration |
| Process reading sensitive files (`/etc/shadow`, `~/.kube/config`, `~/.aws/credentials`) | Lateral movement / credential theft |
| Modifications to `/etc/passwd`, `/etc/shadow`, ssh keys | Persistence |
| New executables written to typically read-only paths | Drop-and-execute pattern |
| `mount` syscall on a hostPath mount that shouldn't be mounted | Container escape preparation |
| Use of `nsenter`, `unshare`, `setns` from a container | Container escape technique |
| Kubelet API access from pods | Discovery / privilege escalation |
| Unusual ServiceAccount token reads | Token theft preparation |

Commercial equivalents: Aqua, Sysdig Secure, Wiz Runtime Sensor, Datadog Cloud Workload Security, Lacework, SentinelOne Cloud Workload Protection, CrowdStrike Falcon Cloud Workload Protection.

Runtime security complements rather than replaces admission and policy. Run both.

---

## 5. Image signing and verification — Sigstore, cosign, attestations

Image-signing mitigations are the supply-chain answer to *"is this artefact what I expect?"*. See `container-supply-chain.md` for the threat side; this section focuses on the verification pipeline.

The pipeline:

1. **Build** the image in a SLSA L2+ pipeline.
2. **Sign** the image and emit signed attestations (SBOM, vulnerability-scan results, SLSA provenance) using cosign (keyless via fulcio, or with a key).
3. **Publish** signatures and attestations to the registry alongside the image.
4. **Verify** at deploy time. Verification policies live in the admission controller (Kyverno `verifyImages`, Cosigned, Connaisseur, ratify for OPA/Gatekeeper) and reference the expected signer identity (e.g. specific GitHub Actions workflow OIDC subject).
5. **Reject** any image without a valid signature from an allow-listed signer.

Verification policy granularity:

- **By signer identity.** Only `https://github.com/myorg/myrepo/.github/workflows/release.yml@refs/heads/main` may sign images that run in `prod` namespaces.
- **By SLSA level.** Only images with SLSA L3 provenance.
- **By vulnerability count.** Only images with zero `CRITICAL` CVEs in the SBOM attestation.

Without verification policy, signing is theatre. Most maturity surveys (Datadog State of Cloud Security 2025; Sysdig Cloud-Native Security and Usage Report 2026) find image signing broadly *generated* but rarely *enforced*.

Adjacent: **Notation** (the Notary Project, CNCF; formerly "Notary v2") for OCI artefact signing — moving toward common ground with Sigstore. <!-- Audited 2026-09-16: Notary v2 → Notation / Notary Project (notaryproject.dev). -->

---

## 6. Secrets management — Vault, External Secrets Operator, CSI Secrets Store Driver

For application-level secrets, the canonical pattern:

- **A centralised secrets store** with strong access control, audit, and rotation: HashiCorp Vault (open-source or HCP), AWS Secrets Manager, Azure Key Vault, GCP Secret Manager, Kubernetes Secrets-with-Encryption-At-Rest (last resort).
- **Workload-identity authentication** to the store (no static credentials to read secrets).
- **Pull-at-runtime**, not bake-into-image.
- **Rotate secrets routinely**; revoke on workload change.
- **Audit reads.**

For Kubernetes, two patterns to pull from external stores:

| Pattern | How it works | Tradeoffs |
|---|---|---|
| **External Secrets Operator (ESO)** | Operator watches `ExternalSecret` CRDs; pulls from Vault / AWS Secrets Manager / etc.; materialises as native K8s Secrets | Secrets land in etcd (encrypt at rest); workloads consume as normal env/file mounts |
| **CSI Secrets Store Driver** | CSI volume mount; secret materialised in pod's filesystem at mount; rotates on driver poll | Secrets don't land in etcd; closer to runtime-fetch model |

Both reduce the *footprint* of secrets in the cluster compared to native Secrets. Neither eliminates the secrets entirely — they need to come from somewhere.

Vault-specific patterns: dynamic secrets (Vault issues per-workload database credentials with TTL); transit (Vault as encryption-as-a-service); PKI engine (Vault as mTLS CA); response wrapping (one-time-use secret retrieval).

---

## 7. Hardening baselines — CIS Benchmarks, Pod Security, security baselines

For a defence-in-depth baseline, apply published hardening benchmarks:

- **CIS Benchmarks** for Kubernetes (v2.0.1, retrieved 2026-09-16), Docker, AWS, Azure, GCP. Scan with kube-bench, Prowler, ScoutSuite, ARMO, Wiz, Datadog CSPM. <!-- Audited 2026-05-20: CIS Kubernetes Benchmark v1.10 → v2.0.0. --> <!-- Audited 2026-09-16: v2.0.0 → v2.0.1 per cisecurity.org/benchmark/kubernetes, retrieved 2026-09-16. -->
- **Kubernetes Pod Security Admission** (Restricted level by default for general workloads). Built into K8s, no external operator required.
- **AWS Security Hub / Azure Defender for Cloud / GCP Security Command Center** — provider-native baseline-conformance services.
- **Cloud provider Well-Architected Framework Security Pillar reviews** — quarterly self-assessment.

CIS Benchmarks intersect with all the other files in this extension:

- §1 *Control Plane Components* / §2 *etcd* / §3 *Control Plane Configuration* / §4 *Worker Nodes* / §5 *Policies* in CIS K8s ↔ `kubernetes-threats.md`.
- CIS AWS Foundations / Azure Foundations / GCP Foundations ↔ `cloud-iam-and-identity.md`, `cloud-data-network-mesh.md`.
- CIS Docker Benchmark ↔ `container-supply-chain.md` and `kubernetes-threats.md`.

Compliance overlays (ISO 27001:2022, SOC 2, PCI DSS v4.0.1, HIPAA, ASD Essential Eight, ISM, NIST CSF 2.0, NIS2, CSA CCM v4.1, NIST SP 800-53 Rev. 5 / Release 5.2.0) usually map onto CIS plus additional controls. See `requirements-cookbook.md` for the mapping. <!-- Audited 2026-05-20: refreshed framework versions — ISO 27001:2022, PCI DSS v4.0.1, NIST CSF 2.0, CCM v4.1, NIST SP 800-53 5.2.0. --> <!-- Audited 2026-09-16: SP 800-53 Release 5.2.0 (27 August 2025) confirmed as the current catalogue release per csrc.nist.gov/pubs/sp/800/53/r5/upd1/final; PCI DSS v4.0.1, CSF 2.0, CCM v4.1 unchanged. Retrieved 2026-09-16. -->

---

## 8. Shift-left vs shift-right balance

"Shift-left" — move security earlier in the lifecycle (IaC scanning in PR, image scanning at build, admission policy at deploy). "Shift-right" — instrument production (runtime security, behavioural analytics, anomaly detection, threat hunting).

Both are necessary; neither suffices.

**Shift-left wins**:

- Cheaper to fix; finding in PR vs production differs by 10–100×.
- Prevents whole classes of misconfiguration from ever reaching production.
- Closes the gap between developer intent and operational reality.

**Shift-right wins**:

- Detects what shift-left missed (zero-day vulnerabilities, novel attack patterns, insider abuse).
- Provides forensics during incidents.
- Adapts to runtime context (which signed workloads are misbehaving despite passing build).

A complete cloud-native control set has both. A common antipattern is investing heavily in one and treating the other as "covered" — usually shift-left first, with no production telemetry to see what slipped past.

Heuristic: every threat in the threat model has at least one **preventive** control and at least one **detective** control. If you can't name a detective control, you have no way to know the preventive control is working.

---

## 9. Cross-references and live sources

- For STRIDE-letter-by-letter mitigation guidance, see `mitigations.md`.
- For risk strategy choice (avoid/address/accept/transfer/ignore) on each cloud-native threat, see `risk-and-tradeoffs.md`.
- For requirements aligned to Zero Trust, CSA CCM, Essential Eight, ISM, see `requirements-cookbook.md`.
- For Kubernetes-specific controls referenced above, see `kubernetes-threats.md` §§8-9.
- For container supply-chain controls, see `container-supply-chain.md`.
- For IAM least-privilege patterns, see `cloud-iam-and-identity.md`.
- For STRIDE applied to AI/ML in addition to cloud-native, see `ai-pipeline-threats.md` and `ai-mitigations.md`.

Live sources to fetch when applying this file:

- NIST SP 800-207 / SP 800-207A.
- CISA Zero Trust Maturity Model.
- CNCF Cloud Native Security Whitepaper v2.
- OPA / Gatekeeper / Kyverno / Falco / Tetragon documentation.
- Sigstore documentation (`docs.sigstore.dev`).
- HashiCorp Vault / External Secrets Operator / CSI Secrets Store Driver.
- CIS Benchmarks.

[Gap — operational tool-by-tool maturity (e.g. comparing Wiz vs Prisma vs Orca vs Datadog CSPM in 2026) is out of scope and changes too fast for a skill reference; consult the latest annual Gartner / Forrester / IDC reports if vendor selection is the question.]
