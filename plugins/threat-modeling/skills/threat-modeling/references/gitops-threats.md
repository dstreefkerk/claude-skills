# GitOps Threats

> Sources: ArgoCD security documentation (`argo-cd.readthedocs.io/en/stable/operator-manual/security/`, retrieved 2026-05-20); Flux security model (`fluxcd.io/flux/security/`, retrieved 2026-05-20); CNCF *Open GitOps Principles v1.0* (`opengitops.dev`); Microsoft Threat Matrix for Kubernetes; OWASP Kubernetes Top Ten 2025 edition (K01 Insecure Workload Configurations, K02 Overly Permissive Authorization Configurations, K09 Broken Authentication Mechanisms; `kubernetes-top10.owasp.org`); CISA / NSA *Defending CI/CD Environments* (June 2023) §"Plan, build, and test for resiliency"; Datadog *State of Cloud Security 2025* (November 2025), Sysdig *Cloud-Native Security and Usage Report 2026* (April 2026); public ArgoCD CVEs (CVE-2022-24348 path traversal, CVE-2024-21661 DoS, CVE-2024-31989 unauthenticated API enumeration); Bitnami Sealed Secrets and SOPS (originally Mozilla, now a CNCF project at `github.com/getsops/sops`) documentation; External Secrets Operator (`external-secrets.io`). <!-- Audited 2026-05-20: retrieval dates updated; vendor doc URLs verified current --> <!-- Audited 2026-09-16: OWASP Kubernetes Top Ten updated to the 2025 edition — old K06 "Broken Authentication & Authorization" is now split across K02 and K09 per kubernetes-top10.owasp.org; Sysdig 2025 → 2026; SOPS attribution updated to CNCF/getsops; Bitnami catalogue change (28 Aug 2025) added in §7; ArgoCD / Flux security docs re-read, no structural change; retrieved 2026-09-16 -->

GitOps treats a Git repository as the single source of truth for cluster state. A controller (ArgoCD, Flux, Rancher Fleet, Jenkins X, Weave GitOps) watches the repo and reconciles cluster state to match. The pattern collapses deploy time: a merged PR can reach production within minutes with no further pipeline involvement. The trade-off is that the source repo becomes — directly — production's control plane. This file enumerates GitOps-specific threats and the project-scoping, sealed-secrets, and admission-verification controls that contain them. For the SCM controls on the source repo, see `source-control-threats.md`. For the container-image side that GitOps deploys, see `container-supply-chain.md` and `kubernetes-threats.md`.

## Table of contents

1. The GitOps pattern and what changes in the threat model
2. ArgoCD and Flux attack surface
3. Repository compromise propagates instantly — the central threat
4. App-of-apps and multi-tenant cluster sync
5. RBAC of the GitOps controller itself
6. Sealed secrets, SOPS, and secret-in-Git patterns
7. Helm charts as supply chain
8. Drift exploitation and reconciliation as forensic-evidence eraser
9. Manual override and break-glass gaps
10. Detection and operational controls
11. Cross-references and live sources

---

## 1. The GitOps pattern and what changes in the threat model

In a classic pipeline, a deploy happens because a deploy step ran. The pipeline holds the deploy credential; the deploy is a one-shot action. In GitOps:

- A controller running **inside the cluster** holds the deploy credential (its own RBAC and the optional `Secret` to fetch the source).
- A controller continuously reconciles cluster state to match the source.
- Changes to production happen because the source changed, not because a pipeline ran.

Consequences for threat modelling:

- **There is no "deploy gate" between merge and production** unless one is built explicitly. Anything that reaches `main` (or the configured ref) is deployed within minutes.
- **The blast radius of source-repo compromise is the cluster.** Not a single deploy; ongoing reconciliation will continue to apply attacker state until the source is fixed *and* the cluster is reset.
- **The controller has standing privilege.** Unlike a pipeline job that gets a short-lived OIDC token, the controller has long-lived RBAC inside the cluster.
- **Drift is information** — both a defence (catches manual change), and an attack surface (the attacker can hide changes inside reconciliation noise).

CNCF *GitOps Principles v1.0* defines GitOps by four properties: declarative, versioned and immutable, pulled automatically, continuously reconciled. Each property has a security consequence; this file treats the consequences.

---

## 2. ArgoCD and Flux attack surface

### 2.1 ArgoCD components

- **`argocd-server`** — the API + UI process. Authenticates users (local accounts, OIDC, SSO), authorises against project / role bindings.
- **`argocd-repo-server`** — fetches Git, runs `helm template` / `kustomize build`, holds repo credentials.
- **`argocd-application-controller`** — the reconciler. Applies manifests to managed clusters via Kubernetes API; holds the kubeconfig for each cluster.
- **`argocd-dex-server`** — embedded OIDC bridge for SSO.
- **Redis** — caching.

Threat surface: each component has its own RBAC, secret stores, and network reach. The application controller's kubeconfig is the cluster's god-mode credential.

### 2.2 Flux components (`flux2`)

- **`source-controller`** — fetches Git repos, OCI repos, Helm repos, S3 buckets.
- **`kustomize-controller`** — reconciles `Kustomization` resources.
- **`helm-controller`** — reconciles `HelmRelease` resources.
- **`notification-controller`** — sends notifications, accepts webhooks.
- **`image-automation-controller`** and **`image-reflector-controller`** — automated image tag updates back to Git.

Threat surface: similar in shape; Flux is more modular than ArgoCD. The kustomize and helm controllers hold the Kubernetes apply credential.

### 2.3 Known CVE classes

- **Path traversal in repo fetch** (ArgoCD CVE-2022-24348, others) — an attacker controlling a `kustomization.yaml` could read outside the repo via symlink or `..` traversal, leaking files from the controller's filesystem.
- **Authentication bypass and JWT verification flaws** (several Flux CVEs over the years) — accessing the API without authentication.
- **Unauthenticated access to the controller's cache** (ArgoCD CVE-2024-31989, CVSS 9.0) — an attacker with network access to the Redis cache could modify cached manifests, and thereby what the controller deployed, without touching the API at all. <!-- Audited 2026-09-16: CVE-2024-31989 recharacterised — it is unauthenticated Redis cache access leading to manifest tampering / privilege escalation, not an API authentication bypass; per github.com/argoproj/argo-cd/security/advisories/GHSA-9766-5277-j5hr, retrieved 2026-09-16. -->
- **DoS via expensive template rendering** (CVE-2024-21661 and others) — a malicious manifest blocks reconciliation for the whole cluster.
- **RBAC privilege escalation through project configuration** — a project with overly broad `clusterResourceWhitelist` lets the project owner deploy cluster-scoped resources (RBAC, CRDs) they shouldn't.

Keep the controller patched. Subscribe to project security advisories. Both ArgoCD and Flux maintain security disclosures on their websites.

---

## 3. Repository compromise propagates instantly — the central threat

In a classic pipeline, repo compromise → next build → next deploy. The defender has time to detect.

In GitOps, repo compromise → next sync cycle → production. The sync cycle is typically 1–3 minutes for ArgoCD's default `polling-interval` or near-instant for webhook-triggered sync.

### 3.1 The threat shape

- Attacker compromises a developer account with write access to the GitOps repo (see `source-control-threats.md` §2).
- Attacker pushes a malicious manifest — say, a `Deployment` that runs a cryptominer, or a `Secret` that exfiltrates other secrets, or a `ServiceAccount` with `cluster-admin` ClusterRoleBinding.
- ArgoCD / Flux observes the change within minutes, applies it.
- The cluster now hosts the malicious workload.

### 3.2 Mitigations

- **Treat the GitOps repo as production.** Mandatory branch protection; required reviewers; signed commits; CODEOWNERS coverage; audit log alerting on every change. See `source-control-threats.md` §§3-5.
- **Separate environments by branch or directory.** `prod` reconciles from `main`; `staging` from `develop`; `dev` from `dev` branch. Branch protection on `main` is stricter than on `develop`.
- **Promotion-gated pipelines.** Even with GitOps, separate the *PR-merge-to-environment-branch* event from the *promotion-to-next-environment* event. A merge to `main` deploys to dev; promotion to staging is a separate, gated PR; promotion to prod another.
- **Manifest source-repo not the same as application source-repo.** App code in repo A; manifests / Helm values in repo B. Different access controls; an app developer can change app code without changing what the cluster runs (which is gated by the manifest repo).
- **Image admission verification.** Even if a malicious manifest references an unsigned image, the cluster's admission controller (Kyverno verify-images, Sigstore policy controller, Connaisseur) refuses the deploy. See §10 below and `cloud-native-mitigations.md` §5.

The image-signing-and-verification pattern is the single most useful defence-in-depth: a compromised manifest repo cannot deploy an unsigned image; the attacker would need to compromise the signing identity too.

---

## 4. App-of-apps and multi-tenant cluster sync

### 4.1 App-of-apps pattern

ArgoCD's *App-of-Apps* pattern: a parent `Application` resource defines child `Application` resources, which in turn define workloads. Convenient for managing many apps from one parent. *Catastrophic if the parent is compromised* — the parent can create arbitrary children pointing at any source. Common pattern: parent is in a "core" repo with strict controls; children point at team-specific repos with looser controls; this works only if the parent has tight schema validation on the children it accepts.

Mitigations:

- **Parent-only repo with restrictive PR review.** The "core" repo accepts changes only via security-team-approved PRs.
- **Schema-validate child Applications.** Don't accept arbitrary children; enforce that child sources match an allow-list, child destinations match the project's clusters, child sync policies are non-self-elevating.
- **Project-scope the children.** Each child Application must reference a specific ArgoCD Project; the Project bounds the resources and clusters the child can deploy to.

### 4.2 Multi-tenant cluster sync

A single ArgoCD or Flux instance managing multiple teams' workloads on multiple clusters. The threat: one team's compromise reaches another team's resources. Mitigations:

- **ArgoCD Projects with `sourceRepos`, `destinations`, `clusterResourceWhitelist`, `namespaceResourceWhitelist`, `roles`.** Each team gets a project; the project's specs are the trust boundary.
- **Network policies and RBAC isolation** between team namespaces (see `kubernetes-threats.md` §§5-7).
- **Sigstore-verified image policy** scoped per namespace.
- **Per-team Flux instance** as a stricter alternative — one Flux installation per tenant, with cluster RBAC isolation.

The default ArgoCD install allows projects to deploy anything to anywhere. Tightening project specs is mandatory in any multi-tenant setup.

---

## 5. RBAC of the GitOps controller itself

The application controller (ArgoCD) or kustomize/helm controllers (Flux) hold the credential to apply manifests. The credential's scope determines the blast radius of controller compromise.

### 5.1 The common mistake

ArgoCD's default in-cluster destination uses the `argocd-application-controller` ServiceAccount, which is granted `cluster-admin` in the default installation. *(ArgoCD documentation: "By default, Argo CD is installed with `cluster-admin` privileges. This is required if Argo CD is managing the cluster on which it is installed.")*

The same is true for Flux — the kustomize-controller and helm-controller ServiceAccounts have broad RBAC by default.

If the controller (or its credential) is compromised, the attacker has cluster-admin.

### 5.2 Tightening

- **Multi-cluster setups: the controller runs on a "management" cluster.** Its credential to each managed cluster is a `kubeconfig` with project-bounded RBAC, not cluster-admin. Compromise of the controller still touches the managed clusters but with scoped permissions.
- **For single-cluster Flux**: split workload responsibilities — different `Kustomization` resources reconciled by different ServiceAccounts. Each ServiceAccount has only the RBAC needed for its workload. ArgoCD has analogues via `serviceAccount` field on Application destinations.
- **Read-only mirrors of the controller in a different namespace** for high-assurance: the read-only mirror notifies on drift but doesn't apply.
- **Per-Application RBAC impersonation** in ArgoCD: the controller assumes a per-Application identity rather than using its own cluster-admin.

### 5.3 Controller credential storage

The kubeconfigs / service-account tokens to each managed cluster live in Kubernetes Secrets in the controller's namespace. These Secrets are the master keys. Threats:

- A pod in the same namespace can mount the Secret. Mitigation: NetworkPolicy + Pod Security Standards restrict what runs in the controller namespace.
- A pod with `cluster-admin` (via misuse) can read the Secret regardless of namespace.
- Audit-log every read of the controller's credential Secrets.
- Rotate per-cluster credentials regularly.

---

## 6. Sealed secrets, SOPS, and secret-in-Git patterns

Git is not the right place for plain-text secrets. The patterns that try to make it acceptable:

### 6.1 Bitnami Sealed Secrets

A `SealedSecret` CRD is an encrypted blob committed to Git. The cluster-side `sealed-secrets-controller` holds the decryption key and decrypts at apply time, producing a regular `Secret`. Threats:

- **Controller key compromise.** The sealing key is in the cluster; cluster compromise → all secrets compromised.
- **Key rotation.** The default key rotates every 30 days but old keys must remain for decryption — long-lived key material.
- **Scope of seal.** Sealed Secrets can be cluster-wide (any namespace can apply with the same encrypted blob) or namespace-locked. Namespace-locked is much safer; the encrypted blob only decrypts in its declared namespace.

### 6.2 Mozilla SOPS (Secrets OPerationS)

SOPS (originally a Mozilla project; a CNCF project maintained under the `getsops` organisation since 2023) encrypts YAML/JSON files using keys from KMS providers (AWS KMS, Azure Key Vault, GCP KMS), PGP, or age. The encrypted file lives in Git; the controller (or a Flux Kustomization SOPS decryptor; ArgoCD via a plugin) decrypts at apply time. Threats:

- **KMS-key access control** is the trust boundary. Whoever can decrypt with the KMS key can read all secrets. IAM policies and key policies must be tight.
- **`.sops.yaml` rules govern which keys encrypt which files.** Misconfiguration encrypts a high-sensitivity secret under a low-sensitivity key.
- **Re-encryption when keys rotate.** Easier in concept than in practice; orphan files encrypted under retired keys.

### 6.3 Vault Operator and External Secrets Operator

A cluster controller fetches secrets from an external store (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager) and reconciles them into Kubernetes Secrets. Threats:

- **Workload identity to the external store** is the central control. If the controller's workload identity is over-permissive, it can read more secrets than it should.
- **Controller compromise** reads everything it has permission to fetch.
- **Network reachability** to the external store. The cluster must be able to reach it; that path is also a candidate exfiltration path.

### 6.4 Anti-pattern: secrets in Git in plain text

Still common despite years of advice. Detection via secret scanning (`source-control-threats.md` §7). Rotate any exposed secret immediately.

### 6.5 The summary

Each pattern has its own threat model. Pick one, configure it correctly, audit it. Don't ship multiple secret patterns in parallel — each is a separate failure mode.

---

## 7. Helm charts as supply chain

Helm charts are templated Kubernetes manifests. Often consumed from public Helm repos (`charts.bitnami.com`, `kubernetes-sigs/...`, vendor-specific repos like `argo`, `prometheus-community`, `gitlab/runner`). Threats:

- **Public chart compromise.** A popular chart's maintainer account is taken over; a new version is malicious. Same shape as npm / PyPI maintainer compromise. *(Bitnami — owned by Broadcom since its acquisition of VMware — moved the free `docker.io/bitnami` image catalogue to a limited community tier on 28 August 2025, archived older tags under `docker.io/bitnamilegacy` with no further updates, and placed maintained hardened images behind the commercial Bitnami Secure Images subscription; OCI charts at `docker.io/bitnamicharts` remain but may reference images that no longer receive patches. Chart and image hosting migrations are themselves a threat-model concern — a chart silently re-pointed at an unmaintained legacy image is a supply-chain regression.)* <!-- Audited 2026-09-16: Bitnami catalogue change per github.com/bitnami/charts/issues/35164, retrieved 2026-09-16; replaces the earlier "acquired by Broadcom in 2024" wording -->
- **Mutable chart-version tag.** A Helm repository advertises `mychart-1.2.3`; the maintainer can re-upload the same version with different contents. Some repos enforce immutability; many don't.
- **Templating-time arbitrary code.** Helm templates can invoke Go template functions that read environment, perform DNS lookups, or call external services. A malicious chart can be a vector for runtime side effects during `helm template`.
- **Values-file injection.** A chart that interpolates user-supplied values into a `securityContext` allows the values-supplier to elevate privileges (`runAsRoot: true`).
- **OCI-registry-hosted charts** inherit container-registry threats (`container-supply-chain.md` §4).

Mitigations:

- **Pin charts by digest** where the registry supports it (OCI registries do).
- **Mirror trusted charts internally** (same proxy pattern as `dependency-and-registry-threats.md` §8).
- **Chart linting and policy-as-code.** `helm lint`, kubeconform, Kyverno policies on the rendered output.
- **Verify chart signatures** where the chart-maintainer publishes them (Sigstore-signed OCI charts).
- **Render-then-apply pattern.** Render the chart in CI to a manifest; commit the rendered manifest to the GitOps repo; reconcile that. Removes template-time side effects from the cluster.

---

## 8. Drift exploitation and reconciliation as forensic-evidence eraser

### 8.1 Drift hides attacker change

GitOps reconciliation reverts cluster state to match Git. If an attacker compromises the cluster (e.g. via a Kubernetes RBAC escalation), their changes will be reverted on next sync — unless they also compromise the Git source. So an attacker who compromises only the cluster:

- Plants a backdoor; reconciliation removes it within minutes.
- Logs are erased on pod recreation; forensic data lost.
- Detection window for the cluster compromise itself shrinks.

This is sometimes treated as a feature (auto-remediation) and sometimes as a bug (lost forensics). For high-assurance, prefer **detection-and-investigation over auto-revert** on critical drifts; alert and pause reconciliation pending investigation.

### 8.2 Hidden change via dual compromise

An attacker who compromises *both* the Git source *and* the cluster modifies both consistently; no drift; no alert. Mitigations:

- **Image admission verification with signed-by-trusted-identity policy** — even with both repos compromised, the image-signing identity is a separate trust boundary.
- **Out-of-band integrity monitoring** — runtime EDR (Falco, Tetragon, Wiz Runtime) on the controller and on workloads, independent of GitOps reconciliation.
- **Build-time provenance verification** — SLSA L2+ provenance attached to images, verified at admission, prevents a malicious image from being deployed even if both repos are compromised.

### 8.3 Auto-sync vs manual sync

ArgoCD supports `automated: { prune: true, selfHeal: true }` (full auto), `automated: { prune: false }` (apply only, no delete), and manual sync (controller proposes, human applies). Threats vary:

- **`automated.selfHeal: true`** removes any out-of-band change immediately. Convenient but erases forensic evidence.
- **`automated.prune: true`** deletes resources removed from Git. Catastrophic if a malicious PR removes a critical resource.
- **Manual sync** gives the strongest gate but requires operator vigilance.

Production GitOps usually settles on `automated.selfHeal: true, automated.prune: false`, plus sync-window restrictions for high-risk hours.

---

## 9. Manual override and break-glass gaps

GitOps as orthodoxy says *every change goes through Git*. Reality: incidents require manual cluster changes. Break-glass procedures must exist; they must also be governed.

### 9.1 The threats

- **Manual override leaves no audit trail in Git.** The Git source still reflects the old state; reconciliation will revert the manual fix.
- **Break-glass roles are over-permissive.** "Emergency role" with `cluster-admin` permanently — useful but a perpetual target.
- **No reconciliation pause during break-glass.** Manual fix applied; reconciliation reverts before fix is committed back to Git.
- **No tracking of manual changes back to Git.** Manual fix never gets committed; cluster drifts from Git permanently.

### 9.2 Mitigations

- **Just-in-time elevation for break-glass.** Roles granted on-demand (e.g. via `octosts`, `Teleport`, `JIT IAM`), audited, time-bound, requiring secondary approval.
- **Pause reconciliation during incident.** ArgoCD `sync-window` overrides; Flux `Suspend`. Re-enable explicitly post-incident, after Git is reconciled to actual state.
- **Post-incident reconciliation.** A runbook step: commit the manual change back to Git, with an incident-number reference; resume reconciliation.
- **Audit-log every break-glass.** Both the cluster API server audit (kube-apiserver audit policy) and the SCM audit (post-incident commit).

---

## 10. Detection and operational controls

What to watch for:

- **Drift events on critical Applications / Kustomizations.** Sync-status not `Synced`, especially with `OutOfSync` reasons matching unexpected resource types (ClusterRoleBinding, ServiceAccount, NetworkPolicy).
- **New Applications created.** A new ArgoCD Application or Flux Kustomization at an unexpected source repo or namespace.
- **Sync-policy changes.** `automated.selfHeal` toggled, `prune` toggled, sync-windows modified.
- **Repository credential changes.** New `argocd-repo-server` repo credential added, especially with org-level repo access.
- **Project changes.** ArgoCD Project spec modifications (sourceRepos, destinations, clusterResourceWhitelist).
- **Controller API access.** API logins from unexpected IPs / users; unusual command sequences.
- **CVE advisories.** Subscribe to ArgoCD and Flux security feeds.

Operational controls:

- **Image admission verification (Kyverno, Sigstore policy-controller, Connaisseur).** Even if a malicious manifest reaches the cluster, an unsigned image fails admission.
- **Pod Security Standards** at the namespace level (see `kubernetes-threats.md` §7).
- **Network Policies** restricting controller-to-API and pod-to-pod traffic.
- **Falco / Tetragon / Wiz Runtime** detecting runtime anomalies independent of GitOps.
- **SBOM / vulnerability scanning** of images referenced in manifests, continuously.

For full Kubernetes-side admission and runtime controls, see `kubernetes-threats.md` §§7-9 and `cloud-native-mitigations.md` §§2-3.

---

## 11. Cross-references and live sources

- For the source-repo threats that propagate through GitOps, see `source-control-threats.md` (branch protection, signed commits, PR review, secret scanning).
- For the IaC layer (Terraform, CloudFormation) that often precedes GitOps to create the cluster, see `iac-threats.md`.
- For Kubernetes-specific threats (RBAC, etcd, kubelet, admission, pod security) that GitOps touches, see `kubernetes-threats.md`.
- For container image signing and SBOM, see `container-supply-chain.md` §§7-8.
- For runtime cluster controls (Kyverno, OPA Gatekeeper, Falco, Tetragon, image signing verification), see `cloud-native-mitigations.md` §§2-4.
- For SLSA / in-toto / Sigstore frameworks, see `supply-chain-frameworks.md`.
- For requirements covering CI/CD deploy authorisation, 2PR, audit logging, see `requirements-cookbook.md` §§3.1, 8.6.

Live sources to fetch when applying this file:

- ArgoCD security guidance (`argo-cd.readthedocs.io/en/stable/operator-manual/security/`).
- Flux security model (`fluxcd.io/flux/security/`).
- CNCF *Open GitOps Principles* (`opengitops.dev/`).
- Bitnami Sealed Secrets (`github.com/bitnami-labs/sealed-secrets`).
- SOPS (CNCF, `github.com/getsops/sops`).
- External Secrets Operator (`external-secrets.io`).
- Microsoft Threat Matrix for Kubernetes (`microsoft.github.io/Threat-Matrix-for-Kubernetes/`).
- OWASP Kubernetes Top Ten, 2025 edition (`kubernetes-top10.owasp.org`).
- Argo and Flux CVE feeds.

[Gap — Rancher Fleet, Jenkins X GitOps, and CodeFresh GitOps Cloud are less broadly deployed; the patterns in §§3-9 carry forward but verify against vendor documentation. *Open GitOps* working group standards continue to evolve as of September 2026.]
