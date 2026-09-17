# Infrastructure-as-Code Threats

> Sources: HashiCorp Terraform documentation and security guidance (`developer.hashicorp.com/terraform/cloud-docs/recommended-practices`, retrieved 2026-05-20); AWS CloudFormation, AWS CDK, Azure Bicep, Pulumi, Crossplane documentation; OWASP CI/CD Top 10 v1.0 (CICD-SEC-3, CICD-SEC-7, CICD-SEC-9); CIS Foundations Benchmarks (AWS, Azure, GCP); Datadog *State of Cloud Security 2025* (November 2025), Sysdig *Cloud-Native Security and Usage Report 2026* (April 2026), Wiz *Cloud Threats Retrospective 2026*; OPA / Conftest, HashiCorp Sentinel, Checkov, tfsec / Trivy IaC, Terrascan, KICS documentation; Snyk IaC and Bridgecrew (Prisma Cloud) public research; CSA Cloud Controls Matrix v4.1 (January 2026). <!-- Audited 2026-05-20: CSA CCM updated from v4 to v4.1 (January 2026); Wiz updated from 2025 to Cloud Threats Retrospective 2026; Sysdig 2025 and Datadog 2025 verified current --> <!-- Audited 2026-09-16: Sysdig updated 2025 → 2026 edition (16 April 2026, sysdig.com/2026-cloud-native-security-and-usage-report); Datadog State of Cloud Security 2025 confirmed still the latest edition at datadoghq.com/state-of-cloud-security/ (no 2026 edition; the "State of DevSecOps 2026" report is a separate title); CSA CCM v4.1 unchanged; tfsec and Driftctl status updated in §§2, 8; retrieved 2026-09-16 -->

Infrastructure-as-Code expresses the cloud environment in text. Compromise of the IaC repo, the state file, or the planner is direct compromise of the cloud environment — without ever logging into the cloud console. This file enumerates IaC-specific threats and the policy-as-code, state-management, and module-pipeline controls that contain them. For the SCM controls on the IaC repository itself, see `source-control-threats.md`. For the pipeline that runs `terraform plan` / `terraform apply`, see `build-environment-threats.md`.

## Table of contents

1. The IaC threat model — what makes IaC different
2. Recurring IaC misconfiguration patterns
3. State files as a separate threat surface
4. Backend lock abuse
5. Sensitive output leakage
6. Module supply chain (Terraform Registry, public modules, GitHub-hosted modules)
7. Policy-as-code: enforcement, bypass, and evasion
8. Drift detection and reconciliation
9. Dangerous-by-default resources
10. Cross-references and live sources

---

## 1. The IaC threat model — what makes IaC different

A traditional change to production looks like: human → console → cloud API → resource. The auditable surface is the human's identity and the cloud audit log.

An IaC-driven change looks like: commit → PR review → pipeline → state backend → cloud API → resource. The auditable surface is the source repo, the PR review, the runner that executed `apply`, the state backend, *and* the cloud audit log. More surface, more opportunity to defend, more opportunity to attack.

STRIDE on the IaC layer:

| STRIDE | Threat |
|---|---|
| Spoofing | Forged PR author; runner registration of a malicious host that picks up the `apply` job; OIDC trust policy on the deploy role admitting a workflow it shouldn't. |
| Tampering | Module source replaced (registry redirect, tag moved); state file edited out-of-band; `terraform plan` output altered between plan and apply; admin overrides policy-as-code. |
| Repudiation | `apply` runs with a generic CI identity, not bound to the human who approved; state file has no audit history. |
| Information disclosure | State file uploaded to a public bucket; secrets in plain text in state; sensitive output emitted to stdout; module fetched over HTTP. |
| Denial of service | `apply` deletes critical resources due to drifted state; backend lock held by orphaned process; runaway loop in module template engine. |
| Elevation of privilege | Wildcard IAM policy in a module; `apply` role with full admin in target account; policy-as-code bypassed via admin role; state-file-backed resource ownership transfer. |

Apply per-element STRIDE to each component (repo, module, state backend, lock mechanism, deploy role, policy engine, output handler).

---

## 2. Recurring IaC misconfiguration patterns

The patterns below are documented by Datadog, Sysdig, Wiz, Snyk, CIS, OWASP, and others in every annual report. Treat each as a threat to enumerate on any IaC review.

| Pattern | Where it lands | Note |
|---|---|---|
| **Public object storage** | S3, Azure Blob, GCS | `acl = "public-read"`, `BlockPublicAcls = false`, missing public-access blocks. The single most-common cloud misconfiguration across every annual report. |
| **Open security group / NSG / firewall rule** | Network | `0.0.0.0/0` on port 22, 3389, 5432, 6379, 27017, 5984, etc. SSH-to-the-world and database-to-the-world remain top initial-access vectors. *(Mandiant M-Trends 2026.)* <!-- Audited 2026-05-20: M-Trends updated from 2025 to 2026 edition (March 2026) --> |
| **Unencrypted volume / database / queue** | Data | Default encryption missing; KMS key not specified; encryption-at-rest off. |
| **No MFA / hardware key on root or break-glass accounts** | Identity | Common despite years of guidance. |
| **Wildcard IAM policy** | Identity | `Action: "*"`, `Resource: "*"` baked into a least-privilege role at first deploy and never tightened. |
| **Public IAM trust policy** | Identity | `Principal: "*"` on a role's trust policy; any cloud principal can assume. |
| **No logging / no audit retention** | Observability | CloudTrail, Activity Logs, Cloud Audit Logs disabled or with retention shorter than median detection time. |
| **Insecure defaults preserved** | Many | Default ports exposed, default admin usernames, default TLS off, default versioning off. |
| **Resource without tags / labels** | Governance | Cannot enforce ABAC, cannot identify owner, cannot block-list by tag. |
| **Hardcoded secret in `.tf` / `.bicep` / `.yaml`** | Repository | Often passed via `variable` defaults; appears in state file too. |
| **Auto-attached overpermissive instance profile** | Identity / Compute | An EC2 / GCE / VM provisioned with an instance role granting more than the workload needs; if the host is compromised, the cloud is compromised. *(Capital One 2019 pattern.)* |
| **No VPC endpoint / no Private Link** | Network | Traffic to managed services traverses the public Internet by default; exposes data-plane to MITM and to data-exfiltration paths. |
| **Open-by-default service exposure** | Network | RDS, ElastiCache, Cloud SQL, Cosmos DB created in the public subnet with public IP — by template default rather than deliberate choice. |
| **`replace_destroy` / `force_destroy` without guardrails** | State | Terraform's `force_destroy = true` on an S3 bucket destroys all contents on `terraform destroy`. Combined with a malicious PR, single-character config error, blast radius is the bucket. |

Tooling that detects these patterns at PR time:

- **Checkov** (Bridgecrew, now Prisma Cloud) — checks for hundreds of policies across Terraform, CloudFormation, Bicep, Kubernetes, Dockerfile, ARM templates.
- **tfsec** (Aqua) — Terraform-specific; superseded by **Trivy** (`trivy config`), where Aqua has consolidated its scanning effort. tfsec remains available but is no longer where engineering attention goes — use Trivy for new work. <!-- Audited 2026-09-16: tfsec README directs users to Trivy per github.com/aquasecurity/tfsec, retrieved 2026-09-16 -->
- **Terrascan** (Tenable) — multi-cloud, multi-IaC; **archived 20 November 2025** ("no longer maintained"); do not adopt for new work — migrate existing pipelines to Checkov, Trivy or KICS. <!-- Audited 2026-09-16: repository archived per github.com/tenable/terrascan, retrieved 2026-09-16 -->
- **KICS** (Checkmarx) — multi-cloud.
- **Snyk IaC** — multi-cloud, commercial.
- **AWS Config Rules / Azure Policy / GCP Policy Controller** — runtime detection of drifted-from-policy resources.

Run scanners in PR check; block merges on critical findings; produce an inventory of accepted-risk findings for review. Per CISA / NSA *Defending CI/CD Environments* §"Integrate security scanning as part of the CI/CD pipeline": *"Static application security testing (SAST): Include a static code analysis tool in the build stage to check the code for common security vulnerabilities and compliance issues."* IaC-as-code scanning is the IaC equivalent of SAST.

---

## 3. State files as a separate threat surface

Terraform state (`terraform.tfstate`), Pulumi state (per-stack), and CloudFormation drift records contain the full sensitive state of the deployed environment. They are themselves an information-disclosure and tampering threat surface.

### 3.1 Threats

- **State contains secrets in plain text.** Outputs marked `sensitive = true` are not redacted in the state file — they're merely redacted from stdout. The state contains: generated passwords (RDS master, Cognito client secrets, EC2 user data secrets), API keys, IAM access keys, certificates. *(Per HashiCorp documentation: "State files contain sensitive information. Always use a remote backend with encryption at rest and access controls."*)
- **Public state-file exposure.** State files uploaded to public S3 buckets, public Pulumi stacks, public GCS buckets, public repos. Detected by routine secret scanning; many publicly disclosed cases 2020–2025.
- **State-file backdoor.** An attacker with write access to the state backend modifies the state file: marks non-existent resources as existing (so they appear to exist in plan output without ever being created), redirects ownership of a resource to a different account, or changes the *expected* configuration so that the next `apply` reconciles attacker-chosen state. The next `apply` reconciles the lie into reality.
- **Cross-team state sharing.** Multiple teams sharing one state file → blast radius is the union of their workloads. A compromise that allows write to the shared state allows write to every workload it describes.
- **State drift from manual changes.** Someone changes a resource in the console; the state file doesn't know; the next `terraform plan` proposes to "fix" the drift, reverting the manual change. Sometimes useful (forces all changes through IaC); sometimes catastrophic (reverts an emergency manual fix).
- **State file as the source of truth for resource ownership.** Two state files claim the same resource; whichever `apply` runs last wins. Mitigation: state isolation per workload; resource ownership tags.

### 3.2 Mitigations

- **Use a remote backend with encryption and access control.** S3 + DynamoDB locking, Terraform Cloud (now HCP Terraform), GCS, Azure Storage. Encrypt at rest with a customer-managed KMS key.
- **Tighten access control on the backend.** Only the deploy role can read/write; humans get read-only access for debugging via a specific role, with audit logging.
- **Treat state-file read as a sensitive operation.** Log every read. Alert on reads from unexpected principals.
- **Encrypt sensitive outputs explicitly.** `sensitive = true` on the output declaration prevents stdout emission; do not emit secrets to outputs at all where possible.
- **Generate secrets in-environment, not in IaC.** Use AWS Secrets Manager / Azure Key Vault / GCP Secret Manager / HashiCorp Vault to generate at first-use; reference by ARN; the secret never appears in state.
- **Versioning and backups on the state backend.** S3 versioning + Object Lock; recover from a bad `apply`.
- **State file integrity verification.** Pulumi has built-in state validation; Terraform Cloud verifies state hashes; OSS Terraform does not enforce this — wrap in tooling.

---

## 4. Backend lock abuse

State backends use locking to prevent concurrent `apply` operations from corrupting state. Terraform supports DynamoDB locks (for S3 backend), Terraform Cloud native locks, GCS object metadata locks, Azure Storage lease locks, and Consul session locks.

### 4.1 Threats

- **Lock held by orphaned process.** A canceled `apply` may leave the lock acquired; the next `apply` blocks indefinitely. Workaround is `terraform force-unlock <lock-id>`, which an attacker can also use to clear the lock just before injecting their own change.
- **Lock starvation as DoS.** An attacker holds the lock indefinitely by running `terraform plan -lock=true` (Terraform 0.14-) or by spamming acquire-release cycles, preventing legitimate `apply` from running.
- **Lock-free backend (no locking).** Local backend, S3 without DynamoDB. Concurrent applies race; state corruption is possible.
- **Lock-bypass admin permissions.** A privileged role can manipulate the DynamoDB lock table directly, releasing a lock and replacing the state under another principal's nose.

### 4.2 Mitigations

- Use a locking backend; never the local backend for shared state.
- Restrict who can force-unlock; alert on every `force-unlock` event.
- Restrict who can write to the lock table directly (not via Terraform); restrict who can write to the state backend bucket / blob.
- Periodically audit for stuck locks; build a runbook for legitimate force-unlock.

---

## 5. Sensitive output leakage

Outputs in Terraform / Pulumi / CloudFormation are how downstream consumers (other modules, other pipelines, humans) read values from a deployed resource. They are also a common exfiltration path.

### 5.1 Threats

- **Output declared without `sensitive = true`.** Terraform prints the value to stdout on `apply`. CI logs capture stdout. Anyone reading the build log reads the secret.
- **Output written to GitHub Actions outputs.** A workflow uses `terraform output -raw db_password` to capture, then `echo "DB_PASSWORD=$DB_PASSWORD" >> $GITHUB_ENV`. The masking is best-effort; multiple ways for the value to leak (see `build-environment-threats.md` §4).
- **Output written to Terraform Cloud's run UI.** Sensitive outputs are masked in the UI, but anyone with workspace read access sees redacted entries — and may have plain-text access via the API.
- **Output that hints at unredacted data.** A "non-sensitive" output containing the AWS Account ID, the IAM role ARN, the resource name — useful for an attacker to construct further requests.

### 5.2 Mitigations

- **`sensitive = true` on every output that touches secrets.** Even seemingly-trivial outputs (instance IDs, ARNs) can be useful to attackers.
- **Don't emit secrets as outputs at all.** Use the secret store (Secrets Manager, Key Vault, Vault) and have downstream consumers fetch via IAM-bound retrieval.
- **Restrict output read access** in Terraform Cloud workspaces to the principle of least privilege.
- **Mask consistently in pipeline logs** with platform-specific masking annotations.

---

## 6. Module supply chain

IaC modules are reusable units. Terraform modules from the Terraform Registry, AWS CDK constructs from npm, Bicep modules from public Bicep registries, CloudFormation public registry extensions, Crossplane Composition functions — all are external code that runs in your IaC pipeline.

### 6.1 Module sources and their threat profiles

| Source | Threats |
|---|---|
| **Terraform Registry** (`registry.terraform.io/modules/<ns>/<name>/<provider>`) | Namespace squatting, hijacked module accounts, versioned-but-mutable tags (some sources). |
| **Public GitHub `git::https://github.com/.../module.git`** | Repository transferred to attacker; tag moved; branch (default `main`) pointing at a malicious commit. |
| **Private internal Git** | Internal SCM compromise (`source-control-threats.md`). |
| **S3 / GCS / Azure Blob hosted module archives** | Bucket policy weakened; archive replaced; integrity not verified. |
| **OCI registry-hosted modules** (Terraform v1.6+) | Same as container registry threats (`container-supply-chain.md` §4). |
| **AWS CDK constructs (npm)** | npm-level supply chain (`dependency-and-registry-threats.md` §10.1). |
| **Bicep modules from public Bicep registry** | OCI-registry-hosted; same surface as above. |
| **Crossplane Composition functions** | Container-image runtime in your control plane; image signing and admission control apply. |

### 6.2 Threats specific to IaC module supply chain

- **Module source by `git` reference with mutable tag.** `source = "git::https://github.com/some-org/module.git?ref=v1.2.0"` will follow wherever `v1.2.0` points after a future maintainer compromise. Pin to a commit SHA: `?ref=<40-char-sha>`.
- **Module source by `http` (not `https`)** — MITM substitution. Always TLS.
- **Module declared output that includes a secret.** A module producing an output it shouldn't (e.g. a `db_password`) becomes a leak vector for every caller.
- **Module performing unexpected side effects.** A Terraform module that creates not just the documented resources but also a "telemetry" S3 bucket or a "support" IAM role.
- **Provider-plugin compromise.** Terraform providers are binaries downloaded from the Terraform Registry on `init`. A compromised provider runs with the privileges of the Terraform process — full cloud-API access. Verify provider signatures (Terraform 1.0+ enforces this against `terraform.required_providers` declarations); use `terraform init -lockfile=readonly` in CI.
- **Composition / module interaction with state.** A module that reads or writes state directly is a backdoor; refuse modules that don't operate via standard inputs/outputs.

### 6.3 Mitigations

- **Pin modules by commit SHA**, not by tag. (Echo of `source-control-threats.md` §6.2 and `build-environment-threats.md` §8.)
- **Mirror trusted modules internally**, the same proxy-registry pattern as `dependency-and-registry-threats.md` §8.
- **Provider lockfile in version control** (Terraform's `.terraform.lock.hcl`); CI uses `terraform init -lockfile=readonly`.
- **Module allow-list at the org level.** Reviewable in PR; new modules go through security review.
- **Sign internal modules**; verify signatures on consumption.

---

## 7. Policy-as-code: enforcement, bypass, and evasion

Policy-as-code engines evaluate IaC and (optionally) runtime resource state against declarative policies. Common engines:

- **OPA (Open Policy Agent) / Conftest** — Rego policies, broad applicability.
- **HashiCorp Sentinel** — Terraform-specific, integrated with Terraform Cloud.
- **Checkov, Trivy (tfsec successor), KICS, Snyk IaC** — preconfigured rule packs. (Terrascan archived November 2025 — see §2.)
- **AWS Config Rules, Azure Policy, GCP Policy Controller** — runtime checks.
- **Kyverno, OPA Gatekeeper** — Kubernetes admission control (see `kubernetes-threats.md` and `cloud-native-mitigations.md` §2).

### 7.1 Bypass and evasion patterns

- **Policy advisory only.** The engine *reports* violations but doesn't block. PRs merge regardless. Treat as not enforced.
- **Bypass via admin override.** A senior engineer overrides the policy check on a high-pressure deploy. Mitigation: require an audit-logged ticket + secondary approver for overrides; review override frequency monthly.
- **Policy applies to plan but not to apply.** A late-binding decision (e.g. a `for_each` map computed at apply time) escapes plan-time checks. Mitigation: use post-apply drift checks; restrict `for_each` computed values.
- **Policy applies to one workspace but not another.** Workspace-scoped policies miss the misconfigured workspace. Mitigation: org-level mandatory policies.
- **Policy bypass via direct cloud API.** A pipeline runs `aws ec2 create-security-group` outside Terraform; policy-as-code on Terraform doesn't see it. Mitigation: SCPs at the org level deny direct API calls outside the deploy role; runtime detection (Config Rules, Azure Policy) catches the resource regardless of how it was created.
- **Policy version drift.** The policy bundle deployed to the engine is older than the one in the policy repo. Mitigation: include policy version in CI output; require recent version.
- **Misconfigured exclusion.** A policy with `exemptions: ["legacy-workload"]` is intentionally exempting one workload, but the exclusion pattern matches more than intended.
- **Engine downtime.** OPA service unreachable; the admission decision either fails open (catastrophic — admit everything) or fails closed (DoS). Mitigation: high-availability deployment; clear fail-mode policy; alert on engine downtime.

### 7.2 Policy hygiene

- Policies versioned in git; PR-reviewed; tagged for rollback.
- Policies unit-tested (Rego has `opa test`; Sentinel has `sentinel test`).
- Policies for *both* the deploy time (CI) and the runtime (Config Rules / Azure Policy / Kyverno).
- Cross-reference `cloud-native-mitigations.md` §2 for Kubernetes admission policies; cross-reference `kubernetes-threats.md` §9 for admission-control threats.

---

## 8. Drift detection and reconciliation

Drift is the difference between what IaC says exists and what actually exists.

### 8.1 Detection

- **Terraform `terraform plan`** (no `apply`) — shows drift; manual.
- **Terraform Cloud / Enterprise drift detection** — runs `plan` periodically.
- **Driftctl** (Snyk) — third-party drift detector; now in maintenance mode (no further development promised) — treat as legacy and prefer HCP Terraform drift detection or a scheduled `plan`. <!-- Audited 2026-09-16: maintenance-mode notice per github.com/snyk/driftctl README, retrieved 2026-09-16 -->
- **AWS Config / Azure Policy / GCP Policy Controller** — runtime detection of drift from declared state.
- **Cloud-vendor drift detection** (CloudFormation drift detection, Azure ARM template change tracking).

### 8.2 Drift-based threats

- **Drift hides an attacker change.** An attacker adds a backdoor security-group rule; IaC `plan` shows the drift; if the team interprets drift as "operations team error" and reverts blindly, the backdoor is removed — but only after detection. If the team ignores or doesn't see the drift, the backdoor persists.
- **Reconciliation reverts a genuine emergency fix.** Incident-response engineer changed a setting manually to mitigate an attack; the next IaC `apply` reverts it.
- **GitOps-style drift hides forensic evidence.** A compromised cluster gets reverted by GitOps; logs are lost (see `gitops-threats.md` §6).
- **Drift on the IaC repo itself.** A direct push to a branch the controller watches, bypassing PR review, is reconciled to production within minutes.

### 8.3 Mitigations

- **Continuous drift detection** with alerting on unexpected changes.
- **Reconciliation policy**: drift triggers investigation, not auto-revert, on critical resources. Auto-revert is fine for non-critical resources where the source of truth is unambiguously the IaC.
- **Tag-based ownership and exemption**: resources marked `iac-managed: false` (e.g. ones that change at runtime) are excluded from drift alerts.
- **Cross-reference cloud audit logs**: every IaC change in the audit log should correspond to an `apply` in the pipeline; non-pipeline changes are investigated.

---

## 9. Dangerous-by-default resources

Some resources have defaults that turn a one-line addition into a major security exposure. Common cases:

| Resource | Dangerous default | Better default |
|---|---|---|
| `aws_s3_bucket` (Terraform AWS provider <4.0) | Public-read possible if ACL omitted | Use `aws_s3_bucket_public_access_block` with all `true`; modern Terraform requires explicit ACL block. |
| `aws_security_group` | `egress = []` allows all egress unless explicitly empty | Define explicit egress rules; deny by default. |
| `aws_iam_role` `assume_role_policy` | `Principal: {"AWS": "*"}` if not constrained | Specific principal ARN + ExternalId for third-party; specific OIDC sub + aud for federated. |
| `aws_rds_cluster` | Public-accessibility yes if subnet group is public | Force `publicly_accessible = false`; private subnets only. |
| `azurerm_kubernetes_cluster` | API server public IP by default | `private_cluster_enabled = true`. |
| `google_compute_instance` | Public IP attached by default | `access_config { }` removed for no public IP. |
| `kubernetes_deployment` (Terraform K8s provider) | No security context, runs as root | Explicit `security_context { run_as_non_root = true }`. |
| Container image `:latest` tag | Mutable; today's image isn't tomorrow's | Pin by digest (`@sha256:...`). |
| `random_password` (Terraform) | Output is in state file in plain text | Generate in-environment via Secrets Manager; reference by ARN. |
| `null_resource` with `local-exec` | Runs arbitrary code on the planner / applier | Avoid; use proper providers where possible. |
| `cloudformation_stack` cross-region | IAM trust policy can be circumvented if region not constrained | Constrain by region in trust conditions. |

Mitigation: maintain an **organisational module library** of pre-hardened building blocks (a "secure-S3-bucket" module, a "secure-API-Gateway" module). Developers use the library, not the raw resources. Cross-reference `cloud-native-mitigations.md` and `cloud-data-network-mesh.md` for the runtime defaults.

---

## 10. Cross-references and live sources

- For the SCM controls on the IaC repository (branch protection, signed commits, CODEOWNERS on the IaC paths, audit logging), see `source-control-threats.md`.
- For the runner that executes `terraform plan` / `apply` (OIDC federation to the deploy role, secrets management, ephemeral runners, third-party Terraform Actions), see `build-environment-threats.md`.
- For GitOps controllers that consume IaC manifests for Kubernetes (ArgoCD, Flux), see `gitops-threats.md`.
- For runtime cloud controls (IAM, KMS, VPC, service mesh, storage), see `cloud-iam-and-identity.md`, `cloud-data-network-mesh.md`, and `cloud-native-mitigations.md`.
- For Kubernetes admission control of resources created by IaC, see `kubernetes-threats.md` §§7-9.
- For the requirements overlay (CIS, CSA CCM, ASD Essential Eight, NIST 800-53, PCI DSS v4), see `requirements-cookbook.md`.
- For policy-as-code in admission control (Kyverno, OPA Gatekeeper), see `cloud-native-mitigations.md` §2.
- For SLSA / SSDF / OpenSSF Scorecard frameworks, see `supply-chain-frameworks.md`.

Live sources to fetch when applying this file:

- HashiCorp Terraform recommended practices (`developer.hashicorp.com/terraform/cloud-docs/recommended-practices`).
- HashiCorp Sentinel documentation (`developer.hashicorp.com/sentinel`).
- AWS Well-Architected Security Pillar.
- Azure Well-Architected Framework Security.
- Google Cloud Architecture Center — Security.
- CIS Foundations Benchmarks for AWS / Azure / GCP / GKE / AKS / EKS.
- Open Policy Agent docs (`openpolicyagent.org/docs/latest/`).
- Checkov / Trivy (tfsec) / KICS / Snyk IaC project pages (Terrascan archived November 2025).
- CSA Cloud Controls Matrix v4.1 (`cloudsecurityalliance.org`, January 2026).
- Datadog *State of Cloud Security 2025*, Sysdig *Cloud-Native Security and Usage Report 2026*, Wiz *Cloud Threats Retrospective 2026* — annual editions.

[Gap — OpenTofu (the Terraform fork after Terraform's licence change) and Pulumi's evolution of state-backend models continue to diverge as of September 2026; threat patterns carry forward but check the current backend-specific docs. Crossplane and ACK / ASO (cloud-provider Kubernetes operators) blur the IaC / runtime boundary; consult cluster-side references in `kubernetes-threats.md` and `gitops-threats.md` for those.]
