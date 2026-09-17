# Build-Environment Threats

> Sources: GitHub Docs *Security hardening for GitHub Actions* and *About security hardening with OpenID Connect* (`docs.github.com/en/actions/security-for-github-actions`, retrieved 2026-05-20); GitLab Docs *CI security best practices* and *OIDC* (`docs.gitlab.com/ee/ci/`, retrieved 2026-05-20); Jenkins Security Advisories (`jenkins.io/security/advisories`); CircleCI 2023 incident report; AWS / Azure / GCP OIDC federation documentation; OWASP CI/CD Top 10 v1.0 (CICD-SEC-3, CICD-SEC-4, CICD-SEC-5, CICD-SEC-6, CICD-SEC-7); CISA / NSA *Defending CI/CD Environments* (June 2023); Codecov April 2021 post-mortem (`about.codecov.io/security-update/`); CrowdStrike *SUNSPOT Malware: A Technical Analysis* (January 2021); StepSecurity *Harden-Runner* (`docs.stepsecurity.io/harden-runner/`) and Wiz analyses of tj-actions/changed-files (CVE-2025-30066, March 2025; `wiz.io/blog/github-action-tj-actions-changed-files-supply-chain-attack-cve-2025-30066`). <!-- Audited 2026-05-20: Codecov URL updated to about.codecov.io/security-update/; Wiz/StepSecurity URLs added per source-verification table --> <!-- Audited 2026-09-16: GitHub / GitLab / AWS / Azure / GCP OIDC docs are living pages (re-read 2026-09-16; claim table in §3.1 still matches GitHub's documented OIDC token claims; no 2026 change to pull_request_target semantics found); StepSecurity Harden-Runner active; incident citations historical and unchanged -->

The build runner is the executor — the place where code runs with secrets, signing keys, and (often) deploy authority. Most pipeline compromises ultimately manifest on the runner. This file enumerates runner-specific threats and the federation, isolation, and hygiene controls that contain them. For what reaches the runner from the SCM, see `source-control-threats.md`. For what the runner does with dependencies, see `dependency-and-registry-threats.md`.

## Table of contents

1. The runner as STRIDE target
2. Managed runners vs self-hosted runners
3. OIDC federation — done correctly, and the common footguns
4. Secrets in pipelines — env, logs, masking, exfiltration
5. Build-cache poisoning
6. Artefact tampering and build reproducibility
7. Parallel-job races and shared state
8. Third-party Actions and reusable workflows
9. Platform-specific notes (GitHub Actions, GitLab CI, Jenkins, CircleCI, Buildkite, Tekton)
10. Cross-references and live sources

---

## 1. The runner as STRIDE target

The runner — a managed agent on a shared fleet, a Kubernetes pod scaling on demand, or a long-lived self-hosted VM — handles source, dependencies, secrets, signing material, and deploy credentials within a single short-lived environment. STRIDE produces these characteristic threats:

| STRIDE | Threat on the runner |
|---|---|
| Spoofing | Self-hosted runner registration of an attacker-controlled host; OIDC subject-claim wildcards admitting an unintended workflow; impersonation of a build-bot identity via stolen registration token. |
| Tampering | Source-file replacement during build (SolarWinds SUNSPOT); cache contents replaced by an earlier malicious job; build script overridden via PR-title injection; output artefact rewritten between build and sign. |
| Repudiation | Job log truncated or disabled; runner image rebuilt and audit history lost; signed-provenance not generated. |
| Information disclosure | Secret printed via `set -x`; secret in build log via injection (PR title, PR body, branch name); CI memory dumped to logs (tj-actions 2025); environment leaked to a curl call (CodeCov 2021); secret persisted in a cache. |
| Denial of service | Runner-fleet exhaustion via fork-PR floods; runaway cost via auto-scale; cache eviction storms; pipeline-loop exhaustion via bot triggers. |
| Elevation of privilege | OIDC token minted with broader audience than intended; admin-bypass on workflow approval gate; persistent runner reused across tenants giving job B access to job A's filesystem; third-party Action invoking docker-in-docker with `--privileged`; runner with IMDS unblocked stealing the host instance's IAM role. |

The build is part of the supply chain — apply STRIDE to the runner, the workflow file, the registration mechanism, the OIDC trust policy, the cache, the artefact-upload path, and any third-party Action invoked.

---

## 2. Managed runners vs self-hosted runners

### 2.1 Managed runners (GitHub-hosted, GitLab Shared Runners, CircleCI fleet, Cloud Build, CodeBuild, Azure Pipelines Microsoft-hosted)

The provider runs the runner; you get an ephemeral instance per job. Properties relevant to threat modelling:

- **Ephemeral by default.** Each job gets a fresh VM (or container). State does not survive between jobs.
- **Multi-tenant compute.** The fleet is shared with other tenants. Provider isolation defends against cross-tenant escape; provider compromise (rare but consequential) exposes every tenant.
- **No persistent local credentials.** Anything stored is wiped at job end.
- **Egress is unrestricted** by default. Any IP reachable from the public Internet is reachable from the runner.

Threats specific to managed runners:

- **Provider-side compromise** — out of tenant scope; provider's responsibility under shared responsibility. Mitigation: monitor provider security advisories.
- **Image drift** — the base image on the runner changes silently between job runs; behaviour reproducibility drifts. Mitigation: pin tools you depend on; do not rely on the runner's pre-installed tool versions for security-critical work.
- **Egress unrestricted by default.** Used in CodeCov 2021 (the modified Bash uploader curled `env` to an attacker IP) and tj-actions 2025 (workflow logs accessed by anyone who could read the public repo). Mitigation: where the platform supports it, restrict egress (`StepSecurity Harden-Runner`, GitHub *Restrict network access for self-hosted runners*, allow-list-based egress on cloud-hosted runners via custom builds).

### 2.2 Self-hosted runners

You run the runner. Common patterns: a VM in your VPC, a Kubernetes pod via `actions/actions-runner-controller` or `kubernetes-executor`, a bare-metal machine for a niche workload. Properties:

- **Network reach into private infrastructure** — by design, often the reason you self-host.
- **Long-lived by default.** Unless you build for ephemerality, the runner survives across jobs.
- **Local filesystem persistence.** Artefacts from a previous job remain on disk.
- **Runner registration tokens.** Whoever can register a runner on a repo can register an attacker-controlled host.

Threats specific to self-hosted runners (OWASP CICD-SEC-4 *Poisoned Pipeline Execution*, CICD-SEC-7 *Insecure System Configuration*):

- **Persistent runner reuse.** Job A's `npm install` leaves `node_modules` on disk; job B for a different repo reads them. Job A's environment variables — including secrets that should not survive — may be cached in shells, logs, or temp files.
- **Cross-repository runner sharing.** A runner pooled at org level handles repo A's secret-bearing job, then repo B's untrusted PR job. Repo B reads repo A's secret material from disk.
- **Network position as production pivot.** A runner inside the production VPC has reachability to production. Compromise of the runner = lateral move into production. *(SolarWinds 2020 falls in this class.)*
- **Public-repo runner availability.** A self-hosted runner registered to a public repo will execute jobs for any PR — including PRs from attackers — by default. This is the canonical *"don't use self-hosted runners with public repositories"* warning from GitHub Docs.
- **Runner-registration token theft.** The registration token allows any host to join the runner pool. Treat like a high-privilege credential.
- **IMDS access from the runner.** A self-hosted runner on EC2/GCE/Azure VM has access to the host's instance-metadata service. A malicious PR can curl IMDS, retrieve the instance role's credentials, and pivot. Mitigation: IMDSv2 with hop-limit 1; block IMDS at the runner's network layer; or use ephemeral pod-based runners with workload identity.

Mitigation patterns for self-hosted:

- **Ephemeral runners only**: one job per runner lifetime; `--ephemeral` flag for GitHub `actions-runner`; per-job pods for `actions-runner-controller`.
- **Network isolation**: runners in a dedicated subnet with no path to production; egress through a proxy with allow-listing.
- **No self-hosted runners on public repos**, ever. Use managed runners or a separate pool for public-repo jobs.
- **Tag-based scoping**: runners labelled by tier (`build-untrusted`, `build-trusted`, `deploy`); workflows declare which tier they need; runner controllers enforce the scoping.
- **Hardening baseline**: STIG / CIS hardening, EDR on the host, audit logging, no shared SSH keys.

---

## 3. OIDC federation — done correctly, and the common footguns

OIDC federation lets the CI runner exchange a short-lived workflow-identity token for cloud credentials, with **no long-lived secret stored in CI**. CISA / NSA *Defending CI/CD Environments* §"Minimize the use of long-term credentials" recommends this pattern. AWS, Azure, GCP, HashiCorp Vault, Snowflake, and many SaaS providers support OIDC federation with GitHub Actions, GitLab CI, Azure DevOps, and CircleCI.

It works only if the cloud-side trust policy validates the right claims. The common footguns turn OIDC from a hardening control into a remote-code-execution path.

### 3.1 GitHub Actions OIDC token claims

Per GitHub Docs *About security hardening with OpenID Connect*, the JWT contains:

| Claim | Example |
|---|---|
| `iss` | `https://token.actions.githubusercontent.com` |
| `aud` | configurable per cloud (default: `https://github.com/<org>`) |
| `sub` | `repo:<org>/<repo>:ref:refs/heads/<branch>` *or* `repo:<org>/<repo>:environment:<env>` *or* `repo:<org>/<repo>:pull_request` |
| `repository` | `<org>/<repo>` |
| `repository_owner` | `<org>` |
| `repository_visibility` | `public` / `private` / `internal` |
| `ref` | `refs/heads/main` (etc.) |
| `workflow` | the workflow name |
| `job_workflow_ref` | the reusable workflow's repo + ref (when applicable) |
| `actor` | the user who triggered the run |
| `run_id`, `run_number`, `run_attempt` | run identifiers |
| `iat`, `nbf`, `exp` | issue / not-before / expiry timestamps |

A cloud-side trust policy validates a subset of these against the cloud's role's trust conditions.

### 3.2 The wildcard-subject footgun

The most common AWS IAM trust policy for GitHub OIDC federation looks like:

```json
{
  "Effect": "Allow",
  "Principal": { "Federated": "arn:aws:iam::111111111111:oidc-provider/token.actions.githubusercontent.com" },
  "Action": "sts:AssumeRoleWithWebIdentity",
  "Condition": {
    "StringEquals": { "token.actions.githubusercontent.com:aud": "sts.amazonaws.com" },
    "StringLike":   { "token.actions.githubusercontent.com:sub": "repo:myorg/myrepo:*" }
  }
}
```

The `*` after `:myrepo:` matches **every** ref, environment, and pull-request context. Consequences:

- A workflow on **any branch** of `myorg/myrepo` (including a feature branch a developer just pushed) can assume the role.
- A workflow on a **PR from a fork** (`sub: repo:myorg/myrepo:pull_request`) can assume the role *if* the workflow is invoked under `pull_request_target` (since `pull_request` runs forks with no secrets / no OIDC by default — see `source-control-threats.md` §4.2).
- An attacker who can land a workflow file on any branch (e.g. by branching, pushing, and triggering a workflow) gets the role.

Mitigations:

- **Tighten the `sub` claim** to specific contexts: `repo:myorg/myrepo:ref:refs/heads/main`, `repo:myorg/myrepo:environment:production`, `repo:myorg/myrepo:ref:refs/tags/v*`.
- **Use environment claims** (`repo:myorg/myrepo:environment:production`) plus required-reviewer environments on the GitHub side, so production deploy requires both a strict OIDC sub *and* a human approval.
- **Verify `job_workflow_ref`** for reusable workflows that should only be invoked from a specific trusted source.
- **Verify `repository_owner`** so a fork cannot satisfy the trust policy with `:pull_request` sub.

The same shape of footgun exists for Azure AD federated credentials (`subject` field, not regex) and for GCP Workload Identity Federation (attribute-mapping in the pool).

### 3.3 Audience-claim mistakes

A trust policy that does not validate `aud` accepts tokens issued for any audience — including audiences the OIDC issuer minted for a different cloud provider. Always validate `aud` explicitly. AWS's default `sts.amazonaws.com` audience is fine; for non-default cases, set the audience deliberately in the workflow (`audience: sts.amazonaws.com`) and validate it on the cloud side.

### 3.4 Reusable-workflow trust

When a workflow is reusable across many repos, the OIDC trust policy can permit `job_workflow_ref` matching a specific *centralised, well-protected* repo and ref. This is the cleanest pattern for *"every team uses the same deploy workflow but the trust policy doesn't trust every team's repo individually"* — the trust flows through the reusable workflow itself.

### 3.5 OIDC token leakage

The OIDC token, once minted, is a bearer credential valid for several minutes. An attacker who can read the token (via log injection, via a third-party Action that exfiltrates it, via a runner compromise) can use it from anywhere to assume the cloud role. Mitigation: scope the cloud role narrowly (so even token theft limits blast radius); set token expiry as short as the workflow allows; alert on AssumeRoleWithWebIdentity calls from unexpected source IPs.

---

## 4. Secrets in pipelines — env, logs, masking, exfiltration

OWASP CICD-SEC-6 *Insufficient Credential Hygiene*. Per CISA / NSA *Defending CI/CD Environments* §"Secure secrets": *"Never pass secrets in plaintext anywhere in the pipeline. Ensure secrets (e.g., passwords and private keys) are never left embedded in software where they can be reverse-engineered out."*

### 4.1 Where secrets leak

- **`env: SECRET: ${{ secrets.X }}` printed by `set -x`**. Shell debug mode echoes commands including expanded env. Avoid `set -x` in steps that touch secrets.
- **`echo $SECRET` for debugging.** GitHub Actions and GitLab CI mask exact-value matches in logs (the masking is best-effort, defeated by base64 / hex transforms or by partial printing).
- **CI memory dump via process introspection.** The tj-actions 2025 incident dumped `/proc/self/maps` and surrounding memory to extract secrets that had been loaded into the runner process but were not in `env`. Masking does not protect against memory introspection.
- **Side-effects of debug actions.** `actions/upload-artifact` of a working directory containing temp files with secrets; `actions/upload-pages-artifact` of a build directory.
- **Long-lived cloud credentials in workflow env.** AWS access keys, Azure service-principal secrets, GCP service-account JSON keys stored as repo secrets and exposed to every job that references them. Replace with OIDC federation (§3).
- **Secrets passed across job boundaries.** Job A computes a secret, sets it as an output, job B consumes it. The output is masked in logs but stored unencrypted between jobs in the orchestrator's state. GitHub Actions has explicit `secrets:` inheritance for reusable workflows; use it rather than passing via outputs.
- **CodeCov 2021 pattern.** A pipeline that uploads coverage to a third-party service via a script the third party serves. The script can change underneath you. If the script processes `env`, the third party effectively reads your secrets. Mitigation: pin third-party scripts by SHA-256 checksum; rotate any credential the script touches if the script changes.
- **Secret in build cache / artefact.** A test fixture leaves a generated secret in `target/` or `dist/`; the cache action saves it; a future job restores it. Mitigation: cache-key construction excludes generated outputs; sensitive temp files cleaned up.

### 4.2 Masking and the trap of relying on it

GitHub Actions' `::add-mask::value` masks subsequent log emissions of *that exact string*. GitLab CI has a similar mechanism. The masking is defence in depth, not a security boundary:

- Base64-encoded, gzip-encoded, or hex-encoded variants of the secret are not masked.
- Substrings of the secret are not masked.
- Memory dumps bypass it entirely.

Treat masking as cosmetic protection against accidental disclosure, not as a control against deliberate exfiltration.

### 4.3 Secret-store integration

The preferred pattern: secrets live in a dedicated secret manager (HashiCorp Vault, AWS Secrets Manager, Azure Key Vault, GCP Secret Manager, 1Password Secrets Automation, Doppler). The runner authenticates to the secret manager via OIDC (no stored secret), retrieves only the secrets needed for the job, scopes the retrieval to a specific path. Rotate secrets in the manager; CI inherits the rotation automatically.

For build-time vs runtime credential separation, see `cicd-mitigations.md` §6.

---

## 5. Build-cache poisoning

Build caches (Docker layer cache, BuildKit cache, npm cache, pip wheel cache, Go module cache, Gradle / Maven cache, GitHub Actions `actions/cache`, GitLab CI cache) speed up builds by reusing artefacts from previous runs. They are also a path for attacker-controlled inputs to persist across job boundaries.

### 5.1 The attack

- An attacker submits a PR that runs the cache-saving step with a poisoned `node_modules` (e.g. a benign-looking package that includes a backdoored file in `node_modules/.bin/`).
- The cache is saved against a key that the next legitimate job will hit.
- The next job restores the cache, including the poisoned files, before executing further build steps.

GitHub Actions partially mitigates this with **scoped caches**: caches are partitioned by branch, with `main`-branch caches readable but not writable from feature-branch jobs. The catch: workflows from feature branches *can* still poison their own branch's cache, and `main` may inherit if cache-population order is wrong.

### 5.2 Mitigations

- **Strict cache key construction.** Include the commit SHA, the full lockfile hash, the OS and architecture. Don't just key on `package-lock.json` — key on its SHA-256.
- **Separate cache scopes per trust tier.** PR-build caches must not be readable from deploy jobs.
- **Periodic cache invalidation.** Time-based rotation forces caches to rebuild from sources, exposing tampering on next build.
- **Cache verification.** For high-assurance builds, hash the restored cache and compare to a known-good list.

For Docker layer caches specifically, BuildKit's `--cache-from` and `--cache-to` carry the same risks; pin cache sources to registries you control.

---

## 6. Artefact tampering and build reproducibility

### 6.1 Artefact tampering

The build produces an artefact (binary, JAR, wheel, container image, Helm chart, Terraform plan). An attacker who can modify the artefact between build and sign — or between sign and deploy — substitutes a malicious one.

SolarWinds SUNSPOT (2020) ran on the build host itself: SUNSPOT monitored MSBuild processes, identified the Orion compilation, backed up `InventoryManager.cs` with a `.bk` extension, wrote a backdoored replacement, allowed the build to proceed, then restored the original. The resulting Orion DLL was signed by SolarWinds' own legitimate code-signing key — the signature was authentic, the contents were backdoored. *(CrowdStrike, 11 January 2021.)*

Mitigations:

- **Hermetic, reproducible builds.** Same inputs → same output byte-for-byte. Multiple independent rebuilds of the same source from independent runners produce the same digest; comparing them catches single-runner tampering. (Bazel, Nix, Earthly, Buck2 support hermetic builds.)
- **Build attestation.** SLSA L2+ requires the build platform to produce a signed provenance attestation listing inputs, builder identity, build steps. Verifying the attestation at deploy time catches a tampered artefact whose provenance doesn't match.
- **Sign in the same process that built.** Don't pass the artefact through a chain of jobs before signing; sign on the runner that produced it. Or use Sigstore with `--certificate-identity` bound to the workflow identity, so the signature is provably from the right workflow.
- **Two-party build.** Critical builds run on two independent platforms; deploy requires both to produce matching digests.

### 6.2 Build reproducibility specifically

Even without a malicious tamper, non-reproducible builds (timestamps in binaries, embedded build-host names, non-deterministic compilation flags, embedded random nonces) mean two builds of the same source produce different artefacts. The defender cannot tell *"are these two artefacts the same code?"* by comparison. Reproducible-build hygiene is therefore part of supply-chain defence even before considering tampering.

---

## 7. Parallel-job races and shared state

Modern pipelines run jobs in parallel. Shared state — caches, registries, artefacts, deploy targets — creates race conditions exploitable by an attacker who can time their PR or push.

Common races:

- **Tag-and-deploy races.** Job A tags an image as `:latest`; the deploy job pulls `:latest`. An attacker times a different push such that a different image carries `:latest` when the deploy job pulls. Mitigation: deploy by digest, not by tag.
- **Workspace contention.** Two jobs on the same self-hosted runner share `$WORKSPACE`. Job A reads the file; job B (started in parallel by mistake) writes a malicious version mid-read. Mitigation: ephemeral runners; one-job-per-runner.
- **Registry race.** Two jobs push to the same image tag almost simultaneously. The last-write-wins on most registries; the build's artefact may not be the deploy's artefact. Mitigation: immutable tags on the registry (`immutability: true` on ECR; `tag immutability` on GCR); push by digest then alias.
- **Cache race.** Two jobs save the same cache key with different contents; restore can return either. Mitigation: include the run ID in the cache key for write paths.
- **OIDC token-claim race.** A workflow that reads `${{ github.ref }}` to decide what cloud role to assume can be tricked if the workflow can be triggered between branch-protection enable and disable windows. Mitigation: validate ref claims server-side via the OIDC trust policy, not client-side via workflow logic.

---

## 8. Third-party Actions and reusable workflows

OWASP CICD-SEC-8 *Ungoverned Usage of 3rd Party Services*. Third-party Actions execute in your pipeline with your secrets and your OIDC identity. Treat each as supply chain.

### 8.1 The threats

- **Tag-pinning to a mutable tag.** `uses: tj-actions/changed-files@v45` follows wherever the tag points. The tj-actions 2025 incident moved every version tag to a malicious commit; tag-pinned consumers received the malicious payload on the next workflow run. Action maintainers can now close this path with GitHub immutable releases (GA October 2025 — see `source-control-threats.md` §6.2); prefer Actions whose maintainers have enabled them, but keep pinning by SHA regardless. <!-- Audited 2026-09-16: immutable releases pointer added -->
- **Action retagging via maintainer-PAT compromise.** Without tag immutability on the registry, the maintainer can move the tag. If the maintainer's account is compromised, so can the attacker.
- **Maintainer-account compromise.** The Ledger Connect Kit pattern transferred from npm to GitHub Actions in 2025. An attacker takes over the maintainer's account and publishes a malicious version.
- **Dependency confusion at the Action level.** An attacker publishes `popular-action` under their own org name, mimicking a popular Action; consumers who typo the org find the attacker's Action.
- **Action calling another Action.** An Action you trust loads a transitive Action you didn't review. Trust transitively.
- **Action reading workflow files / secrets.** A composite Action runs in the workflow's process and can read everything the workflow can.

### 8.2 Mitigations

- **Pin Actions to a 40-character commit SHA**, not a tag (see `source-control-threats.md` §6.2).
- **Allow-list Actions at the repo or org level.** GitHub Settings → Actions → "Allow specified actions and reusable workflows" with explicit `owner/repo@<sha>` entries.
- **Review Actions before use.** Look for: post-install scripts, network egress, file system writes, attempts to read secrets or memory, calls to other Actions. Re-review periodically.
- **Restrict `GITHUB_TOKEN` permissions.** Set `permissions: {}` at the workflow root; grant minimum at the job level (`contents: read`, `id-token: write` for OIDC, etc.).
- **Use OIDC**, not stored cloud secrets — so a malicious Action exfiltrating env steals less.
- **Egress monitoring.** Tools like `StepSecurity Harden-Runner` (and GitHub's *Network access for self-hosted runners*) allow-list outbound destinations from the runner; deviation triggers alerts.

For reusable workflows specifically, **pin the called workflow by SHA**, and require that the called workflow's repo has its own protection (signed commits, branch protection, two-person rule). The whole point of reusable workflows is centralised trust — only achievable if the centralised workflow is well-defended.

---

## 9. Platform-specific notes

### 9.1 GitHub Actions

- Default-deny `permissions:` at the workflow level; grant minimum per job.
- Use environments with required reviewers for production deploys.
- Pin Actions to SHAs; rely on Dependabot / Renovate to PR updates.
- Configure org-level Actions allow-list.
- Use OIDC over stored cloud secrets.
- Restrict self-hosted runner registration to specific repos; never expose self-hosted runners to public repos.
- Avoid `pull_request_target` with checkout of PR HEAD (see `source-control-threats.md` §4.2).

### 9.2 GitLab CI

- Use *protected branches* and *protected environments* as the equivalent of GitHub environments.
- *Group access tokens* and *project access tokens* are scoped PAT analogues — prefer over personal PATs.
- *CI/CD Components* (2024+) bring the OIDC + reusable-workflow pattern to GitLab; same rules apply.
- Sast / Dast / Container scanning are first-party features; use them in MR pipelines.

### 9.3 Jenkins

- Jenkins has the longest list of historical security advisories of any CI system. Patch promptly. *(See `jenkins.io/security/advisories` archive.)*
- *Script Console* is a remote-code-execution path for anyone with Administer permission; restrict it.
- *Build agents (slaves)* run pipeline code; the master orchestrates. Master compromise is total. Use the Jenkins Distributed Builds security model: principal-only-on-master, agent-can't-write-to-master.
- Plugins are a substantial supply-chain surface. Audit installed plugins; remove unused; subscribe to advisories.
- For new Jenkins deployments, consider whether a more modern CI is the right answer.

### 9.4 CircleCI

- The January 2023 CircleCI incident — attacker compromise of an employee laptop with infostealer, then theft of CircleCI session tokens, then access to customer environment variables — is a useful study. Customers had to rotate every secret in CircleCI. *(CircleCI security incident report, January 2023.)*
- *Contexts* group secrets by environment; use them.
- OIDC federation supported as of 2022.

### 9.5 Buildkite

- *Hybrid* model: control plane is SaaS, runners are self-hosted by the customer.
- *Cluster tokens* register agents; treat as high-privilege credentials.
- *Job dispatch isolation* is the responsibility of the customer's agent configuration.

### 9.6 Tekton

- Cloud-native CI/CD on Kubernetes; pipelines are CRDs.
- ServiceAccount + RBAC + workload identity replace classic CI tokens.
- *Tekton Chains* generates SLSA provenance attestations for Tekton-built artefacts.

### 9.7 Cloud-managed (AWS CodeBuild / Azure Pipelines / GCP Cloud Build)

- Workload identity / IAM role on the build is the canonical credential — no stored secrets.
- Hermetic networking and VPC connectivity controls available; use them.
- Build logs are visible in CloudTrail / Activity Log / Cloud Audit Log; review.

---

## 10. Cross-references and live sources

- For who can push, merge, and approve before the pipeline ever runs, see `source-control-threats.md`.
- For dependency confusion, typosquatting, post-install hooks running on the runner, see `dependency-and-registry-threats.md`.
- For container image build, registry, and signing — the artefact side of what the runner produces — see `container-supply-chain.md`.
- For ArgoCD / Flux as the deploy mechanism *after* the runner pushes, see `gitops-threats.md`.
- For SolarWinds 2020 build-host tampering, CodeCov 2021 leaked-key script tampering, tj-actions 2025 maintainer-PAT compromise, see `cicd-case-studies.md` §§1, 2, 6.
- For SLSA build levels, Sigstore signing, in-toto attestation that turn the runner's output into verifiable artefacts, see `supply-chain-frameworks.md`.
- For Zero Trust and ephemeral-credential mitigations, see `cloud-native-mitigations.md` §§1, 2.
- For requirements covering DevOps authorisation, 2PR, and build-time vs runtime credential separation, see `requirements-cookbook.md` §§3.1, 8.6.
- For ATT&CK techniques: T1195 Supply Chain Compromise, T1078 Valid Accounts, T1609 Container Administration Command, T1059 Command and Scripting Interpreter, T1528 Steal Application Access Token. See `mitre-attack-cloud-and-containers.md`.

Live sources to fetch when applying this file:

- GitHub Docs *Security hardening for GitHub Actions* (`docs.github.com/en/actions/security-guides/security-hardening-for-github-actions`).
- GitHub Docs *About security hardening with OpenID Connect* (`docs.github.com/en/actions/security-for-github-actions/security-hardening-your-deployments/about-security-hardening-with-openid-connect`).
- GitLab Docs *CI/CD security best practices* (`docs.gitlab.com/ee/ci/`).
- AWS Docs *Using IAM Roles for Service Accounts* and *Configure GitHub Actions OIDC* (`docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html`).
- Azure Docs *Workload identity federation* (`learn.microsoft.com/en-us/entra/workload-id/workload-identity-federation`).
- GCP Docs *Workload Identity Federation* (`cloud.google.com/iam/docs/workload-identity-federation`).
- StepSecurity *Harden-Runner* documentation (`docs.stepsecurity.io/harden-runner/`).
- CISA / NSA *Defending CI/CD Environments* §"Authentication and access mitigations" (June 2023).

[Gap — Buildkite, Tekton, and Argo Workflows have less mature OIDC story than GitHub Actions and GitLab CI as of May 2026; verify current provider docs. Provider-side runner-fleet compromise events are rare and not publicly inventoried; assume the threat exists and architect for resilience.]
