# CI/CD Mitigations — Defence-in-Depth Catalogue

> Sources: CISA / NSA *Defending Continuous Integration/Continuous Delivery (CI/CD) Environments* (CSI U/OO/170159-23, June 2023); NIST SP 800-204D (February 2024); NIST SP 800-218 *SSDF v1.1* (February 2022); NIST SP 800-207 *Zero Trust Architecture* (August 2020); SLSA v1.2 (`slsa.dev/spec/v1.2/`, November 2025); Sigstore documentation (`docs.sigstore.dev`, cosign v3.x / Rekor v2, 2025); StepSecurity *Harden-Runner* documentation (`docs.stepsecurity.io/harden-runner/`); GitHub Docs *Security hardening for GitHub Actions*; OWASP Top 10 CI/CD Security Risks v1.0 (October 2022); OpenSSF Scorecard v5.5.0 (`github.com/ossf/scorecard`, 23 April 2026). <!-- Audited 2026-05-20: SLSA v1.0 → v1.2; Sigstore cosign v3.x / Rekor v2; OpenSSF Scorecard v5.5.0 added --> <!-- Audited 2026-09-16: CISA/NSA CSI, SP 800-204D, SSDF v1.1 (v1.2 IPD exists — see supply-chain-frameworks.md §5), SP 800-207, SLSA v1.2, OpenSSF Scorecard v5.5.0, OWASP CI/CD Top 10 v1.0 confirmed unchanged; StepSecurity Harden-Runner docs and GitHub security-hardening docs re-read, no structural change; cosign v3.1.3 current; retrieved 2026-09-16 -->

This file is the **defence-in-depth catalogue** for the CI/CD extension. Where the other files define threats, this file defines the controls that contain them. Each section names a control family, who owns it, what it protects against, and how to apply it. For SLSA / SSDF / OpenSSF Scorecard mappings, see `supply-chain-frameworks.md`. For Kubernetes-side admission and runtime, see `cloud-native-mitigations.md`.

## Table of contents

1. The defence-in-depth model — five layers
2. Source-control controls
3. Build-environment controls
4. Artefact-integrity controls (signing, attestation, SBOM)
5. Deploy-gate controls
6. Build-time vs runtime credential separation
7. Egress allow-listing for build runners
8. Drift detection and runtime verification
9. Detection and audit-log alerts
10. Incident response — credential rotation, key revocation, artefact retraction
11. Mitigations matrix — controls × OWASP CI/CD Top 10
12. Cross-references and live sources

---

## 1. The defence-in-depth model — five layers

A robust CI/CD posture stacks defences such that compromise of any single layer does not reach production:

| Layer | What it defends | Primary controls |
|---|---|---|
| **1. Identity** | Who can touch source, build, registry, deploy | MFA (phishing-resistant); SSO with conditional access; fine-grained PATs; OIDC federation; just-in-time elevation |
| **2. Source** | What reaches `main` and what `main` controls | Branch protection; signed commits; CODEOWNERS; PR review; secret scanning |
| **3. Build** | What runs and with what authority | Ephemeral runners; OIDC federation; pinned third-party Actions; least-privilege `GITHUB_TOKEN`; egress allow-list |
| **4. Artefact** | What gets signed, attested, and verified | SLSA L2+ provenance; Sigstore signing; SBOM generation and verification; admission-time signature check |
| **5. Deploy** | What runs in production | Admission controllers (Kyverno, OPA, Sigstore policy-controller); image-signature verification; runtime EDR; drift detection |

Each layer fails individually in some incident or another. Together they form the defence. The five highest-impact public CI/CD incidents (`cicd-case-studies.md`) each defeated one or two layers; none defeated all five.

NIST SP 800-204D's five strategies (Verify, Monitor, Control, Attest, Respond) map across these layers; CISA / NSA *Defending CI/CD Environments* groups mitigations by Authentication / Environment / Process; SLSA Build levels are concerned primarily with layers 3 and 4. Pick a framing that matches your audience.

---

## 2. Source-control controls

### 2.1 Identity hygiene

- **Mandatory phishing-resistant MFA** for all human accounts on GitHub / GitLab / Bitbucket / Azure DevOps. FIDO2 hardware keys or platform authenticators (Touch ID, Windows Hello). TOTP and SMS MFA remain phishable and SIM-swappable; use only where stronger isn't available.
- **SSO with conditional access** (managed-device enforcement, geo-based, risk-based). SCIM provisioning so user lifecycle matches identity-provider lifecycle.
- **Fine-grained PATs** with explicit repository scopes and ≤90 day expiry. Deny org-wide classic-PAT creation.
- **GitHub Apps / GitLab Apps** for automation in place of PATs; short-lived installation tokens.
- **Just-in-time elevation** for org-owner and admin roles. Tools: `octosts`, Teleport, custom JIT.

### 2.2 Branch protection / repository rulesets

- **Default-deny rulesets** on `main` and release branches. `bypass: none` (or limited to break-glass team).
- **Two-person rule** — required reviewers ≥1, and `Require approval of most recent push` so the reviewer can't be the pusher.
- **Code-owner-enforced review** with comprehensive CODEOWNERS coverage including a top-level `*` rule.
- **Required signed commits** on protected branches.
- **Required status checks** (`Require branches to be up to date before merging`).
- **Linear history** required; `Restrict force pushes` and `Restrict deletions` on.
- **Required signed tags** where the platform supports it; on GitHub, enable **immutable releases** (GA 28 October 2025) so release tags cannot be moved or deleted after publication (see `source-control-threats.md` §6.2). <!-- Audited 2026-09-16: immutable releases GA per github.blog changelog 2025-10-28, retrieved 2026-09-16 -->
- **Rulesets / branch-protection configuration changes audit-log-alerted.**

### 2.3 Bot-account governance

- Inventory Dependabot, Renovate, Snyk PRs, lint bots, format bots. Each has elevated permissions; each is a candidate target.
- **Separate Dependabot secrets** from Actions secrets so PR-triggered workflows have no production credentials.
- **Auto-merge only for trusted bots, only for patch-version bumps, only after status checks pass.**
- **Audit GitHub Apps / OAuth Apps periodically.** Who installed what, when, with what scopes, last used when?

Detail in `source-control-threats.md`.

---

## 3. Build-environment controls

### 3.1 Runner hygiene

- **Ephemeral runners only** for any production-touching build. One-job-per-runner lifetime. `--ephemeral` flag for GitHub `actions-runner`; per-job pods for `actions-runner-controller`; equivalents for other systems.
- **Network isolation** of self-hosted runners. Dedicated subnet; no path to production; egress through allow-listed proxy.
- **No self-hosted runners on public repos.** Use managed runners or a separate pool.
- **Tag-based scoping** of runners (`build-untrusted`, `build-trusted`, `deploy`). Workflows declare which tier they need.
- **Hardening baseline**: STIG / CIS; EDR (CrowdStrike, SentinelOne, Wazuh, etc.); audit logging.

### 3.2 Workflow hygiene

- **Default-deny `permissions:` at workflow level.** Grant minimum at the job level (`contents: read`, `id-token: write` for OIDC).
- **Pin third-party Actions to 40-character commit SHA**, never tag. Dependabot / Renovate updates the pin via PR.
- **Org-level Actions allow-list**: GitHub Settings → Actions → "Allow specified actions and reusable workflows" with explicit `owner/repo@<sha>` entries.
- **Avoid `pull_request_target` with checkout of PR HEAD.** Where required, gate on collaborator-or-approver check.
- **Never interpolate `github.event.*` user-controlled fields into `run:` strings.** Capture into `env:`, reference from script.

### 3.3 OIDC federation done correctly

- **Tight `sub` claim** on the cloud-side trust policy. Match specific refs / environments / job_workflow_refs — never `repo:org/*` wildcards.
- **Validate `aud` explicitly.**
- **Validate `repository_owner`** so a fork cannot satisfy the trust policy with `:pull_request` sub.
- **Validate `job_workflow_ref`** for reusable workflows whose trust flows through a central, well-protected source.
- **Scope cloud roles narrowly** so even token theft has bounded blast radius.
- **Alert on AssumeRoleWithWebIdentity** calls from unexpected source IPs.

### 3.4 Secrets management

- **No long-lived cloud secrets in CI**. OIDC federation for AWS, Azure, GCP, Vault. CISA / NSA: *"Minimize the use of long-term credentials."*
- **External secret manager** for irreducible cases (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager). The runner authenticates via OIDC to retrieve only the secrets needed for the job.
- **Avoid `set -x` in steps that touch secrets.** Be conservative with `echo`-debugging.
- **Treat masking as defence in depth, not boundary.** Base64 / hex / partial print defeats it.
- **Audit `env`-touching third-party services.** CodeCov pattern — `env` shipped to a third-party processor is a leak path.

Detail in `build-environment-threats.md`.

---

## 4. Artefact-integrity controls (signing, attestation, SBOM)

### 4.1 SLSA level requirements

Per SLSA v1.2 (November 2025), the Build track defines four levels (L0–L3) and the Source track is now stabilised:

- **SLSA Build L1 minimum** for every production artefact — provenance exists.
- **SLSA Build L2 target** for everything important — hosted build platform, signed provenance, verified at consumption.
- **SLSA Build L3 for highest-assurance components** (cryptography libraries, base images, deploy tooling) — hardened build platform preventing cross-run influence.
- **SLSA Source track** (new in v1.2) for source-repository protections (branch protection, code-review enforcement, signed commits) — addresses slow-burn maintainer-trust threats (see `cicd-case-studies.md` §5 XZ Utils). <!-- Audited 2026-05-20: SLSA Source track added per v1.2 specification -->

Each cloud-native CI platform supports SLSA at some level:

- GitHub Actions: L3 with `actions/attest-build-provenance` (GA 2024+).
- GitLab CI: L2 with native SLSA provenance.
- Google Cloud Build: L3 with native SLSA provenance.
- Buildkite: L2 with Sigstore integration.
- Tekton: L2 via Tekton Chains.

### 4.2 Signing

- **Sign every container image** with cosign at build time. Keyless (OIDC-bound certificate from Fulcio) for the lowest-friction path.
- **Sign every release artefact** (binary, wheel, jar, .deb / .rpm) with cosign or ecosystem-native signing.
- **Sigstore + GitHub Actions** ties signature to workflow identity, so a signature carries the source.
- **Verify signatures at admission** with Kyverno, OPA Gatekeeper, Sigstore policy-controller, or Connaisseur. The policy specifies *who signed* (OIDC identity) and *what attestations are required*.

### 4.3 SBOM and attestation

- **Generate an SBOM** (SPDX or CycloneDX) at build time with Syft / Trivy / SPDX SBOM Generator.
- **Attach the SBOM as a cosign attestation** to the image.
- **Verify the SBOM at deploy** — admission policy refuses an image without a valid SBOM attestation.
- **Map SBOM components against CVE feeds continuously** — NVD, OSV, GitHub Advisory, ecosystem advisories.
- **VEX (Vulnerability Exploitability eXchange)** attestations from upstream — declare which CVEs are exploitable in your context.

### 4.4 Reproducible builds

- **Hermetic build environments** — same inputs → same output byte-for-byte.
- **Multi-host comparison** — two independent rebuilds of the same source on independent runners produce the same digest; comparison catches single-runner tampering.
- **Bazel, Nix, Earthly, Buck2** support hermetic builds natively.

Detail in `supply-chain-frameworks.md` and `container-supply-chain.md`.

---

## 5. Deploy-gate controls

### 5.1 Required-reviewer environments

- **GitHub Environments with required reviewers** for production. The deploy step references `environment: production`; the workflow pauses until a designated reviewer approves.
- **GitLab Protected Environments** with deployment approval rules.
- **Azure DevOps Approvals and checks** on Environments.

### 5.2 GitOps without auto-promotion

- **Manifest source-repo separate from app source-repo.** App developer can change app code without changing what production runs.
- **Environment-per-branch promotion**: dev → staging → prod, each gate behind a PR review.
- **ArgoCD Project scoping** with `sourceRepos`, `destinations`, `clusterResourceWhitelist`.
- **Auto-sync only for non-production**; manual or two-person approval for prod.

Detail in `gitops-threats.md`.

### 5.3 Admission-time verification

- **Kyverno** policies: `verifyImages` (require Sigstore signatures, specific identities), `validate` (Pod Security Standards, ServiceAccount restrictions), `mutate` (enforce read-only root filesystems).
- **Sigstore policy-controller** for image signing verification at admission.
- **OPA Gatekeeper** with image, RBAC, and resource policies.
- **Falco / Tetragon** for runtime detection of anomalous workload behaviour.

Detail in `cloud-native-mitigations.md` §§3-5.

---

## 6. Build-time vs runtime credential separation

A key control: **the credential that builds is not the credential that runs**.

### 6.1 Build-time credentials

What the build runner needs:

- Read access to source repo (`GITHUB_TOKEN` with `contents: read`).
- Push access to artefact registry (`packages: write`, or a registry-specific token).
- OIDC token bound to the build identity for signing (`id-token: write`).
- Limited cloud authority for deploying *the build's own infrastructure* (e.g. promoting an image to a registry).

Build-time credentials live for the duration of a build. They should not include production data-plane access.

### 6.2 Runtime credentials

What the running workload needs:

- Cloud role for accessing data-plane resources (databases, queues, object storage).
- Service-account token in Kubernetes.
- TLS certificates for mTLS.

Runtime credentials live for the workload's lifetime, scoped to specific resources, distributed via workload identity (IRSA / Workload Identity / Managed Identities) or secrets injected from a manager at pod start.

### 6.3 The separation

- A compromise of the build runner gives the attacker build-time credentials only. They can push a malicious artefact, but they cannot read production data directly.
- A compromise of a running workload gives the attacker runtime credentials only. They can read production data, but they cannot push a new image (no registry-write permission).
- Both are needed for the full SolarWinds-style chain.

Mitigation: never grant a build runner access to a production database. Don't write deploy-time secrets to the runtime environment. If a workload needs a build-time secret (e.g. a deploy SSH key), construct the workflow so the build emits an artefact and the runtime fetches the secret separately, ideally via OIDC.

Cross-reference `cloud-iam-and-identity.md` §3 (workload identity).

---

## 7. Egress allow-listing for build runners

CodeCov 2021 and tj-actions 2025 both succeeded because runner egress to attacker IPs was unrestricted. Egress allow-listing transforms an exfiltration attempt into a logged, blocked event.

### 7.1 The mechanism

- **StepSecurity Harden-Runner**: a GitHub Action that runs at workflow start and configures runner egress allow-list. Outbound to undeclared destinations is blocked and logged; the action's own dashboard shows anomalies across runs.
- **GitHub's *Network access for self-hosted runners***: enterprise-tier control restricting outbound to specific endpoints.
- **Custom proxy with allow-listing**: runners egress through an HTTP proxy that allow-lists by destination domain.
- **Cloud security groups**: build-runner subnets allow-list outbound to known package-registry / cloud-API endpoints.

### 7.2 Practical pattern

Allow-list:

- The package registries your build resolves from (npm, PyPI, Maven, etc., or your internal proxy).
- The cloud APIs your build calls (`*.amazonaws.com`, `*.googleapis.com`, `*.microsoft.com`).
- The artefact registry you push to.
- The OIDC token endpoint of GitHub / GitLab / your identity provider.
- Any third-party service the build legitimately integrates with (Sentry, Datadog, Honeycomb, etc.) — explicit list.

Deny everything else by default. Periodically review the allow-list; revoke unused entries.

### 7.3 What it catches

- Dependency-confusion-style exfiltration to attacker IPs.
- Post-install hooks calling home.
- CodeCov-pattern script tampering reaching attacker destinations.
- tj-actions-pattern secret dump where the secret would later need to be fetched by the attacker.
- Cryptojackers connecting to mining pools.

---

## 8. Drift detection and runtime verification

The pipeline produced a signed, attested, SBOM-bearing image. The Kubernetes admission controller verified it on deploy. What ensures it stays correct?

### 8.1 Drift detection

- **Cloud audit log review** for resource modifications outside the IaC pipeline. AWS Config, Azure Policy, GCP Policy Controller produce drift alerts.
- **Terraform drift detection** via Terraform Cloud / Driftctl / scheduled `terraform plan`.
- **GitOps reconciliation drift alerts**: ArgoCD `OutOfSync`, Flux `Reconciliation failed`.
- **Image-pinning drift**: a Deployment's `image:` field changing from a digest pin to a tag pin signals tampering.

### 8.2 Runtime verification

- **Falco / Tetragon / Wiz Runtime / Sysdig Secure** detect runtime anomalies — unexpected `exec`, unexpected egress, file modifications, syscall patterns.
- **CrowdStrike Falcon / SentinelOne / Microsoft Defender** EDR on nodes / Kubernetes hosts.
- **Cloud-native runtime image attestation**: Sigstore policy-controller re-verifies image signatures periodically; if a long-running pod's image tag now points elsewhere, alert.

### 8.3 Continuous SBOM verification

- **Periodic re-scan of deployed artefacts** against CVE feeds. A package that was clean at build time may have a published CVE next week.
- **GitHub Dependency Graph + Dependabot Alerts** on deployed components.
- **Trivy / Grype / Snyk** scanning of cluster images on a schedule.

Detail in `cloud-native-mitigations.md` §3.

---

## 9. Detection and audit-log alerts

The control plane of every CI/CD-adjacent system produces audit logs. Wire them into a SIEM (Splunk, Sentinel, Google Security Operations (formerly Chronicle), Panther, Wiz Cloud Detection and Response, Datadog Cloud SIEM). <!-- Audited 2026-09-16: Chronicle renamed Google Security Operations --> High-signal events:

| Source | Event |
|---|---|
| SCM | Branch-protection / ruleset modified or disabled; admin / owner team membership change; new GitHub App / OAuth App installed; PAT created with `repo` / `workflow` / `admin:*`; mass clone by a single token; tag move on a released ref; force-push to protected branch; repository transferred |
| CI orchestrator | Workflow file change in a PR from outside contributor; secret created / modified; new runner registered; runner from unexpected source IP; OIDC token minted with unexpected audience |
| Cloud control plane | AssumeRoleWithWebIdentity from unexpected IP / for unexpected role; IAM policy change; trust policy change; KMS key policy change; CloudTrail / Activity Log disabled |
| Artefact registry | Image push from unexpected identity; tag modification on immutable-tagged repo; bucket policy change |
| IaC state backend | State-file read by unexpected identity; force-unlock; bucket policy change |
| GitOps controller | Application / Kustomization spec change; new repo credential; sync-policy change; project spec change |
| Runtime cluster | Privileged container created; RBAC binding to `cluster-admin`; ServiceAccount token rotation; pod execution on a node it shouldn't reach |
| Egress proxy | Outbound to non-allow-listed destination |

Per CISA / NSA *Defending CI/CD Environments* §"Keep audit logs": *"An audit log should provide clear information on who committed, reviewed, and deployed what, when, and where."*

For each event, define alert severity, on-call rotation, and response runbook. Cross-reference `cloud-incident-case-studies.md` for incident patterns to back-test detections against.

---

## 10. Incident response — credential rotation, key revocation, artefact retraction

CI/CD-specific IR plays. Per NIST SP 800-204D *Respond* strategy and CISA / NSA §"Plan, build, and test for resiliency".

### 10.1 Credential rotation

- **Inventory every credential a compromised component had access to.** For CodeCov 2021, this meant every secret in the `env` of every CI run. For tj-actions 2025, every secret in the runner memory of every workflow using the action.
- **Rotate cloud access keys, service-principal secrets, registry tokens, signing identities.**
- **Rotate OIDC trust policies** if the trust policy itself was reachable from the compromise.
- **Revoke long-lived PATs and OAuth tokens** that may have been exposed.

### 10.2 Key revocation

- **Sigstore-signed artefacts**: revoke the OIDC identity that did the signing, or change the trust policy to refuse signatures from that identity going forward.
- **GPG-signed releases**: publish a revocation certificate; communicate to downstream consumers.
- **TLS certificate revocation**: standard PKI revocation processes.

### 10.3 Artefact retraction

- **Mark malicious artefacts as withdrawn** in the registry. npm has `npm unpublish` (constrained); PyPI has `yank` (preserves the version but warns); container registries vary.
- **Communicate the compromised version range** publicly. CodeCov, Ledger, Wiz / StepSecurity (tj-actions), and Andres Freund (XZ) all published clear version ranges in their disclosures.
- **Force-rebuild and re-sign clean artefacts.**
- **Provide a verified path forward** for consumers — published checksums, signed releases, advisory feeds.

### 10.4 Resilience testing

- **Exercise the IR runbook** periodically. CISA / NSA: *"Plan, build, and test for resiliency. Build the pipeline for high availability, and test for disaster recovery periodically."*
- **Tabletop exercises** simulating each of the case-study patterns from `cicd-case-studies.md`.
- **Game days** practising signing-key revocation, registry-tag retraction, OIDC trust policy modification.

---

## 11. Mitigations matrix — controls × OWASP CI/CD Top 10

| OWASP risk | Primary controls |
|---|---|
| **CICD-SEC-1** Insufficient Flow Control | Branch protection / rulesets (§2.2); environment-gated deploys (§5.1); GitOps environment-per-branch promotion (§5.2). |
| **CICD-SEC-2** Inadequate IAM | Phishing-resistant MFA (§2.1); SSO + conditional access (§2.1); fine-grained PATs (§2.1); GitHub Apps over OAuth (§2.1); OIDC federation (§3.3); least-privilege RBAC throughout. |
| **CICD-SEC-3** Dependency Chain Abuse | Lockfile + integrity hashes; allow-listed registries; SBOM verification (§4.3); OpenSSF Scorecard on dependencies; PR review on new direct deps; Sigstore-backed signing. |
| **CICD-SEC-4** Poisoned Pipeline Execution | Untrusted code in secrets-free job; required-reviewer approval for fork PRs; avoid `pull_request_target` with PR-HEAD checkout (§3.2); ephemeral runners (§3.1); no self-hosted runners on public repos. |
| **CICD-SEC-5** Insufficient PBAC | Tight OIDC `sub` claim (§3.3); narrow cloud-role scopes; build-time vs runtime credential separation (§6); ArgoCD project scoping (§5.2). |
| **CICD-SEC-6** Insufficient Credential Hygiene | OIDC over stored secrets (§3.3); external secret manager (§3.4); rotate any exposed credential (§10.1); avoid `set -x` (§3.4); no secrets in environment of third-party-touching jobs (§3.4). |
| **CICD-SEC-7** Insecure System Configuration | Runner hardening baseline (§3.1); patch CI tools promptly (CISA / NSA *"Keep CI/CD tools up-to-date"*); IaC policy-as-code (`iac-threats.md` §7); remove temporary resources (CISA / NSA §"Remove any temporary resources"). |
| **CICD-SEC-8** Ungoverned 3rd Party Services | Pin Actions to SHA (§3.2); org-level allow-list (§3.2); review Actions before use; OIDC over stored cloud secrets (§3.3); egress allow-list (§7); audit OAuth Apps (§2.3). |
| **CICD-SEC-9** Improper Artifact Integrity Validation | Sign artefacts (§4.2); verify at admission (§5.3); SBOM verification (§4.3); SLSA L2+ provenance (§4.1); reproducible builds (§4.4). |
| **CICD-SEC-10** Insufficient Logging and Visibility | Audit-log alerts (§9); SIEM integration (§9); egress proxy logs (§7); runtime EDR (§8.2); incident-response readiness (§10). |

---

## 12. Cross-references and live sources

- For threats each control defends against, see the other CI/CD references (`cicd-overview.md` for routing).
- For Kubernetes-side admission control and runtime verification, see `cloud-native-mitigations.md` and `kubernetes-threats.md`.
- For SLSA level definitions, SSDF practice IDs, OpenSSF Scorecard checks, OWASP CI/CD Top 10 verbatim, see `supply-chain-frameworks.md`.
- For incident-specific application of these controls, see `cicd-case-studies.md`.
- For requirements expression of these controls (NIST SSDF, ISM, ASD Essential Eight, CSA CCM, PCI DSS v4), see `requirements-cookbook.md`.
- For Zero Trust as the architectural frame, see `cloud-native-mitigations.md` §1 (NIST SP 800-207 seven tenets).
- For cloud IAM (workload identity, IMDS, token theft, role chain), see `cloud-iam-and-identity.md`.
- For ATT&CK technique-by-technique mappings, see `mitre-attack-cloud-and-containers.md` and `supply-chain-frameworks.md` §11.3.

Live sources to fetch when applying this file:

- CISA / NSA *Defending CI/CD Environments* (June 2023).
- NIST SP 800-204D (February 2024).
- NIST SP 800-218 SSDF v1.1.
- NIST SP 800-207 Zero Trust Architecture.
- SLSA spec v1.2 (`slsa.dev/spec/v1.2/`).
- Sigstore documentation (`docs.sigstore.dev`; cosign v3.x, Rekor v2).
- StepSecurity Harden-Runner documentation (`docs.stepsecurity.io/harden-runner/`).
- GitHub Docs *Security hardening for GitHub Actions* (`docs.github.com/en/actions/security-guides/security-hardening-for-github-actions`).
- OpenSSF Scorecard v5.5.0 (`github.com/ossf/scorecard`).
- OWASP Top 10 CI/CD Security Risks v1.0 (`owasp.org/www-project-top-10-ci-cd-security-risks/`).

[Gap — GitHub *immutable releases* are GA (October 2025) but the *Immutable Actions* packaging model, GitHub's *Network access for self-hosted runners* enterprise-tier control, and ecosystem-specific signing (PyPI PEP 740, npm Sigstore provenance and trusted publishing) continue to evolve as of September 2026. Re-verify provider-specific feature availability when designing controls. EU CRA and US FAR attestation rules cascade through procurement; engagement with regulator guidance is jurisdiction-specific.]
