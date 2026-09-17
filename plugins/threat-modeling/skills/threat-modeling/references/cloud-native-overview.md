# Cloud-Native Threat Modelling — Overview

> Source: synthesis of CNCF Cloud Native Security Whitepaper v2 (CNCF TAG-Security, May 2022), NIST SP 800-190 (Application Container Security Guide, September 2017), NIST SP 800-204 series (Microservices, 2019–2023), and the existing Shostack-derived references in this skill. Retrieved through May 2026.

Cloud-native systems are still software — STRIDE applies, DFDs apply, trust boundaries apply. What changes is **where the boundaries sit, who runs the code, how identity propagates, and how fast the system mutates.** Six aspects break the assumptions baked into `domain-web-cloud.md` (Shostack 2014) and need separate treatment.

This file orients the reader. Each section routes into one of the deeper cloud-native references.

## Table of contents

1. What "cloud-native" means for threat modelling
2. The control plane and the data plane — two separate threat surfaces
3. New trust boundaries to draw
4. STRIDE applied to cloud-native — what carries, what changes
5. The shared-responsibility line, in practice
6. New attacker classes and adversary frameworks
7. Cloud-native universal heuristics
8. Decision tree into the other cloud-native files

---

## 1. What "cloud-native" means for threat modelling

The CNCF defines cloud-native systems as those that exploit four properties (CNCF Cloud Native Definition v1.0, June 2018): containers, dynamically orchestrated infrastructure, microservices, and declarative APIs. For threat-modelling purposes the consequences matter more than the labels:

- **Immutable, ephemeral workloads.** Pods, functions, and containers come and go in minutes. Operational concepts that assumed long-lived hosts — "patch the server", "log onto the box", "the file lives at this path" — collapse. Detection and forensic-response strategies must shift to artefact-level (image hashes, manifests) and stream-level (events, audit logs) signals.
- **Declarative, code-driven infrastructure.** Everything from a Kubernetes namespace to an S3 bucket policy is created from text files in a repository. The repository, the CI/CD pipeline, and the human who can merge into `main` are part of the production attack surface. See `iac-threats.md` and `cicd-overview.md`.
- **Workload identity, not network location.** Authentication is to a service principal (IAM role, service account, workload identity), not to an IP address. Identity is the new perimeter. See `cloud-iam-and-identity.md`.
- **Shared multi-tenancy at every layer.** Cluster nodes are shared between tenants of a namespace; cloud-provider hardware is shared between tenants of an account; managed services are shared between tenants of the world. Cross-tenant isolation failures cascade.
- **API-driven everything.** Cloud-provider APIs, Kubernetes APIs, mesh APIs, identity-provider APIs — every action crosses a network boundary, authenticates with a token, and is logged (or not). Each API call is a candidate trust-boundary crossing. STRIDE applies to every one of them.
- **Massive scale of identities and credentials.** Even a small Kubernetes cluster contains hundreds of service accounts, IAM roles, secrets, and tokens. Most are auto-provisioned and never reviewed. Credential hygiene is a programme-level concern, not a one-off audit. See `cloud-native-mitigations.md` §6.

The bottom line: the system you draw on the whiteboard has more elements, more boundaries, more identities, and a faster clock than a 2014 web/cloud architecture. The four questions from `SKILL.md` still apply — they just touch more surface.

---

## 2. The control plane and the data plane — two separate threat surfaces

The single most useful distinction in cloud-native threat modelling.

**Data plane.** The thing that handles your traffic. Pods receiving HTTP requests, Lambda functions executing on events, sidecar proxies forwarding mTLS. STRIDE-on-the-data-plane is a recognisable web-app exercise: it asks about user input, authorisation checks, encryption-in-transit, and rate-limiting. Most of `domain-web-cloud.md` and `attack-libraries.md` applies here.

**Control plane.** The thing that decides what the data plane looks like. The Kubernetes API server, the cloud-provider control plane (AWS API, Azure ARM, GCP API), the service-mesh control plane (Istiod, Linkerd's controller), the GitOps controller (ArgoCD, Flux), the admission controllers, the CI/CD pipeline. STRIDE-on-the-control-plane asks completely different questions — about RBAC, admission policy, signing of manifests, and whether the human merging a PR can effectively `kubectl exec` into any pod they want.

Threats migrate. The 2014-era *"the attacker compromised a web server"* threat is interesting; the 2026 equivalent *"the attacker compromised the GitHub Action that builds and pushes the image that the cluster pulls and runs as a privileged DaemonSet"* is far worse because the blast radius is the whole fleet, not a single host. Verizon's *2026 Data Breach Investigations Report* identifies vulnerability exploitation as the top breach entry point (~31% of breaches) — overtaking credential theft — and the most leveraged vulnerabilities are in pipeline and platform components, not application code. <!-- Audited 2026-05-20: updated from DBIR 2024 to 2026 edition (Verizon, 19 May 2026). -->

**Model the control plane and the data plane on separate DFDs.** If you only have one DFD, the control-plane threats hide inside arrows labelled "config", and they are precisely the threats that produce the worst incidents (SolarWinds, CodeCov, Storm-0558 — see `cloud-incident-case-studies.md`).

---

## 3. New trust boundaries to draw

Beyond the boundaries in `stride.md` §3, cloud-native systems have **at least six additional trust boundaries** worth marking explicitly on the DFD:

| Boundary | Crosses between | Threats clustering at the boundary |
|---|---|---|
| **Workload identity** | Application code and any cloud-provider or platform API | Token theft, role assumption, confused-deputy, IMDS SSRF. See `cloud-iam-and-identity.md`. |
| **Cluster boundary** | Pods/containers and the Kubernetes API server | RBAC bypass, kubelet API abuse, etcd compromise, admission-controller bypass. See `kubernetes-threats.md`. |
| **Tenant boundary (cloud)** | One cloud-account/subscription/project and another | Cross-account role assumption, public-resource access, KMS key-policy abuse. See `cloud-data-network-mesh.md`. |
| **Tenant boundary (cluster)** | Namespaces in shared clusters, or pods on shared nodes | NetworkPolicy gaps, pod-to-pod lateral movement, node breakout. See `kubernetes-threats.md`. |
| **Build-time vs run-time** | The image/artefact being built and the image/artefact being executed | Supply chain compromise, image tampering, dependency confusion, malicious base image. See `container-supply-chain.md`. |
| **IaC layer** | A merged commit/manifest and a deployed resource | Pipeline compromise, state-file exfiltration, drift, malicious admission of unauthorised changes. See `iac-threats.md` and `cicd-overview.md`. |

**Heuristic: every cloud API call crosses a trust boundary.** If the call needs a credential, the credential is a juicy asset; if the call has authority, the authority is a privilege-escalation target; if the call is logged, the log is forensic evidence; if it is not logged, that is a separate threat. Mark API calls on the DFD with the credential and the destination scope.

---

## 4. STRIDE applied to cloud-native — what carries, what changes

STRIDE (`stride.md`) carries cleanly, but the elements it asks about have new instances. Apply per-element STRIDE to cloud-native artefacts:

| STRIDE | Classic instance | Cloud-native instances to add |
|---|---|---|
| **Spoofing** | User auth, server auth | Workload identity forgery (assumed roles, exchanged tokens); JWT/OIDC forgery (Storm-0558); service-account token reuse; impersonation of Kubernetes Service Account by mounted token. |
| **Tampering** | Database, file, message | Container image tampering; Helm chart tampering; Terraform state tampering; admission-webhook tampering; commit history tampering; ConfigMap/Secret object mutation. |
| **Repudiation** | User denies action | Tenant denies API call without CloudTrail/Activity Logs enabled at write-path; pipeline action without signed provenance; container action without runtime audit logging. |
| **Information disclosure** | Files, queries, errors | IMDS exposure; metadata-service SSRF; etcd unauthorised read; CloudFormation/Terraform state with secrets; Kubernetes Secrets visible to wrong namespace; misconfigured S3/blob/storage bucket. |
| **Denial of service** | Network flood, request flood | Resource quota exhaustion (CPU/memory/pods); pod-eviction loops; node exhaustion via privileged DaemonSet; cost-bomb via auto-scaling ("Denial of Wallet"); cluster autoscaler abuse. |
| **Elevation of privilege** | Buffer overflow, sudo abuse | Pod-to-node breakout via privileged container or hostPath mount; RBAC escalation via wildcard verbs; cluster-admin ClusterRoleBinding; IAM role chain ending in admin; cross-account trust policy with `*` principal; admission-controller bypass for policy-violating workloads. |

Every cloud-native artefact (an image, a manifest, a pipeline, a role, a policy, a mesh configuration) gets STRIDE applied per row. Apply also to the **deletion** path — eventual consistency, soft-delete windows, and bucket-versioning interact with repudiation and DoS in surprising ways.

For STRIDE-per-Interaction across data-plane services, see `stride.md` §4. For per-element guidance for AI/ML systems, see `ai-pipeline-threats.md`.

---

## 5. The shared-responsibility line, in practice

The "shared-responsibility model" (AWS, Azure, GCP all use the term) is genuinely useful: it says some of the threats are the provider's job and some are the tenant's. The problem is that the **exact location of the line moves with the service**, and threat-modelling errors come from misjudging where it falls.

Rule of thumb for STRIDE on managed services:

| Service tier | Tenant owns | Provider owns | Mistakes to avoid |
|---|---|---|---|
| **IaaS** (EC2, GCE, Azure VM) | Guest OS, app, identity, network config, data | Hypervisor, hardware, physical security | Assuming the host OS is "managed" because it's "cloud" |
| **Managed compute** (EKS, GKE, AKS, Fargate, Cloud Run, Container Apps) | Workload, image, RBAC, network policy, app identity | Control plane (in managed K8s), node OS (in fully managed compute) | Assuming RBAC is configured for you; assuming workload identity is wired correctly |
| **Serverless** (Lambda, Cloud Functions, Azure Functions) | Function code, runtime, IAM role, event-source policy | Execution environment, runtime patches, scaling | Assuming the role attached to the function is minimal; assuming the event source is authenticated. See `serverless-and-event-driven.md`. |
| **SaaS / managed data** (S3, DynamoDB, Snowflake, BigQuery) | Identity, access policy, data classification, encryption keys | The service itself, replication, durability | Assuming default sharing is private; assuming the integration credentials are short-lived. See Snowflake 2024 in `cloud-incident-case-studies.md`. |

**The shared-responsibility line is part of the threat model.** Draw it on the DFD as a thick trust boundary. Threats below it are the provider's; threats above it are yours; threats *at* it are the failure modes worth most attention (e.g. IMDS — see Capital One 2019). Provider-side vulnerabilities (cross-tenant escapes, control-plane bugs) are real but rare; tenant-side misconfigurations are the dominant cause of breaches in every annual report. *(Datadog State of Cloud Security 2025; Sysdig Cloud-Native Security and Usage Report 2026; Wiz Cloud Threats Retrospective 2026; Verizon DBIR 2026.)* <!-- Audited 2026-05-20: updated Wiz to Cloud Threats Retrospective 2026; Verizon DBIR to 2026 edition. --> <!-- Audited 2026-09-16: Sysdig report → 2026 edition (9th annual, 16 April 2026, sysdig.com/2026-cloud-native-security-and-usage-report); Datadog State of Cloud Security 2025 (October 2025) confirmed still the latest edition per datadoghq.com/state-of-cloud-security/; Wiz and DBIR 2026 unchanged. Retrieved 2026-09-16. -->

---

## 6. New attacker classes and adversary frameworks

In addition to Aucsmith's 8 personas (`attackers-and-assets.md` App A), cloud-native systems face contemporary adversary classes worth naming in the threat model:

- **Cloud-savvy cybercriminals.** Targets credentials, abuses managed-service APIs, exfiltrates from object storage. Examples: UNC5537 (Snowflake 2024), Scattered Spider / Octo Tempest (Okta-targeting groups 2023–2024).
- **State-aligned supply-chain operators.** Compromise upstream sources of code or trust. Examples: UNC2452 (SolarWinds 2020), Storm-0558 (Microsoft signing key, 2023), the actor behind XZ Utils (2024).
- **Cryptojackers.** Compromise containers, cloud functions, or CI/CD runners to mine cryptocurrency. Cheap, automated, account-bill-driven. *(Aqua Nautilus 2024 report; Sysdig 2026.)*
- **Ransomware-on-cloud groups.** Encrypt or delete buckets/databases and demand payment. Examples: campaigns against MongoDB-on-cloud, S3 deletion ransoms.

For a TTP-level catalogue, use **MITRE ATT&CK for Cloud and Containers** (`mitre-attack-cloud-and-containers.md`) as the adversary lens — analogous to how `mitre-atlas.md` is the adversary lens for AI. For named-actor profiles, MITRE ATT&CK's Groups database is the canonical contemporary equivalent of Aucsmith's personas; cross-reference `attackers-and-assets.md` § Aucsmith with the live ATT&CK Groups catalogue when an attacker list is needed.

---

## 7. Cloud-native universal heuristics

Six heuristics that apply to nearly every cloud-native threat-modelling task. Three are promoted into `SKILL.md` as universal; the others live here.

1. **Model the control plane and the data plane separately.** Threats migrate across the boundary; a single DFD hides them. *(See §2.)*
2. **The IAM policy is part of the threat model.** Permissions, trust policies, condition keys, and policy boundaries cause more cloud breaches than any other single category. Every role, service account, and workload identity gets STRIDE applied to its policy. *(See `cloud-iam-and-identity.md`.)*
3. **CI/CD is production infrastructure — model it as such.** If a PR merged to `main` reaches production with no further gates, the threat surface of `main` is the threat surface of production. Engineers, GitHub Actions, third-party Actions, registries, and signing keys all sit inside production's trust boundary. *(See `cicd-overview.md`; SolarWinds 2020; CodeCov 2021; tj-actions/changed-files 2025.)*
4. **Every cloud API call crosses a trust boundary.** Each call has a credential, an authority, and an audit-log entry (or doesn't). Each of those is a STRIDE candidate.
5. **Workload identity is the new perimeter.** Network ACLs and security groups remain useful for defence in depth, but the primary access-control decision is "does this identity have permission?" — not "is this on the right subnet?". Zero Trust (NIST SP 800-207, see `cloud-native-mitigations.md` §1) is the formal articulation.
6. **Threat-model the build, not just the run.** Run-time threats get attention because they are visible; build-time threats produce the headlining incidents because they multiply. *(See `container-supply-chain.md`, `cicd-overview.md`, and `cicd-case-studies.md`.)*

---

## 8. Decision tree into the other cloud-native files

Use the existing `domain-web-cloud.md` for classic web/browser/mobile/tenant–provider material from Shostack 2014. Use the files in this extension for cloud-native specifics:

| Situation | Start here |
|---|---|
| Adversary-centric catalogue for cloud and container TTPs | `mitre-attack-cloud-and-containers.md` |
| Kubernetes-specific threats (RBAC, etcd, kubelet, admission, pod security) | `kubernetes-threats.md` |
| Container image build, registry, signing, SBOM, dependency confusion | `container-supply-chain.md` |
| Lambda / Cloud Functions / Azure Functions / Step Functions / event-driven | `serverless-and-event-driven.md` |
| IaC (Terraform, CloudFormation, Pulumi, Bicep) misconfiguration patterns, state, policy-as-code | `iac-threats.md` |
| CI/CD as production infrastructure — overview and routing | `cicd-overview.md` (then `source-control-threats.md`, `build-environment-threats.md`, `dependency-and-registry-threats.md`, `gitops-threats.md`, `supply-chain-frameworks.md`, `cicd-case-studies.md`, `cicd-mitigations.md` as needed) |
| Cloud IAM, workload identity, IMDS, federated identity, token theft | `cloud-iam-and-identity.md` |
| Storage / data / network / service-mesh / API-gateway / WAF threats | `cloud-data-network-mesh.md` |
| Cloud-native mitigations (Zero Trust, OPA, Falco, signing, secrets, network policy) | `cloud-native-mitigations.md` |
| Real incidents to learn from (Capital One, SolarWinds, CodeCov, Log4Shell, Storm-0558, XZ Utils, Snowflake) | `cloud-incident-case-studies.md` |

For everything else — classic STRIDE, attack trees, mitigations, requirements, AI/ML — use the existing references from `SKILL.md`.

---

## Cross-references

- For Shostack-era cloud-tenant/provider material, see `domain-web-cloud.md` §§3-4.
- For STRIDE foundations, see `stride.md`.
- For attack libraries (CAPEC, OWASP), now extended with ATT&CK for Cloud and Containers, see `attack-libraries.md` and `mitre-attack-cloud-and-containers.md`.
- For attacker personas, see `attackers-and-assets.md` (Aucsmith) and `mitre-attack-cloud-and-containers.md` §5 (named contemporary groups).
- For requirements covering compliance frameworks that overlay cloud-native (CSA CCM, ASD Essential Eight, PCI DSS v4, ISM), see `requirements-cookbook.md`.

[Gap — provider-confidential CVEs and vendor-internal cross-tenant findings are deliberately out of scope; consult AWS/Azure/GCP security bulletins for the current state. Retrieval date: May 2026.]
