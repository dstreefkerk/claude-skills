# CI/CD Threat Modelling — Overview

> Sources: OWASP Top 10 CI/CD Security Risks v1.0 (`owasp.org/www-project-top-10-ci-cd-security-risks/`, retrieved May 2026); CISA / NSA *Defending Continuous Integration/Continuous Delivery (CI/CD) Environments* (CSI U/OO/170159-23, June 2023); NIST SP 800-204D *Strategies for the Integration of Software Supply Chain Security in DevSecOps CI/CD Pipelines* (February 2024); NIST SP 800-218 *SSDF v1.1* (February 2022); SLSA v1.2 (`slsa.dev`, November 2025, retrieved 2026-05-20); cloud-native extension's `cloud-native-overview.md` and `container-supply-chain.md`. <!-- Audited 2026-05-20: SLSA updated from v1.0 to v1.2 (November 2025, introduces Source Track) per slsa.dev, retrieved 2026-05-20 --> <!-- Audited 2026-09-16: OWASP CI/CD Top 10 v1.0, CISA/NSA CSI, SP 800-204D, SSDF v1.1 (v1.2 IPD noted in supply-chain-frameworks.md §5), SLSA v1.2 all confirmed unchanged; retrieved 2026-09-16 -->

The CI/CD pipeline is **production infrastructure that builds production infrastructure**. A pipeline that can build, sign, push, and deploy artefacts has, by definition, every privilege necessary to compromise the runtime fleet. CISA and NSA put it plainly: *"The CI/CD pipeline is a distinct and separate attack surface from other segments of the software supply chain. MCAs can multiply impacts severalfold by exploiting the source of software deployed to multiple operational environments."* *(CISA / NSA 2023, Conclusion.)*

This file orients the reader to the CI/CD-specific extension of the skill. Each section routes into one of the deeper CI/CD references. For the broader cloud-native context, see `cloud-native-overview.md`. For the four-questions framework that anchors all threat modelling, see `SKILL.md`.

## Table of contents

1. What "CI/CD" means for threat modelling
2. The control plane and the data plane of a pipeline
3. New trust boundaries to draw
4. The central threat — *"the pipeline can deploy anything"*
5. STRIDE applied to the pipeline — what carries, what changes
6. New attacker classes
7. CI/CD universal heuristics
8. Decision tree into the other CI/CD files

---

## 1. What "CI/CD" means for threat modelling

For the purpose of this extension, the CI/CD system is the union of:

- **Source-control platform.** GitHub, GitLab, Bitbucket, Azure DevOps Repos, self-hosted Git (Gerrit, Gitea). Includes branch protection, signed commits, ruleset enforcement, dependent bot accounts (Dependabot, Renovate), and the developer endpoints that authenticate to it. Treated in `source-control-threats.md`.
- **Build orchestrator and runners.** GitHub Actions, GitLab CI, Jenkins, CircleCI, Buildkite, Tekton, Argo Workflows, Google Cloud Build, AWS CodeBuild, Azure Pipelines. Includes managed-runner fleets and self-hosted runners. Treated in `build-environment-threats.md`.
- **Dependency and artefact registries.** npm, PyPI, Maven Central, NuGet, Crates.io, Go modules, Docker Hub, ECR, GHCR, Artifactory, Harbor — both as inbound dependencies and outbound artefacts. Treated in `dependency-and-registry-threats.md` and (for containers) `container-supply-chain.md`.
- **Infrastructure-as-Code platform.** Terraform, CloudFormation, Pulumi, AWS CDK, Bicep, Crossplane, and the state backends that hold them. Treated in `iac-threats.md`.
- **GitOps controllers.** ArgoCD, Flux, Rancher Fleet, Jenkins X. Treated in `gitops-threats.md`.
- **Signing, attestation, and admission infrastructure.** Sigstore (cosign, fulcio, rekor), in-toto attestations, SLSA provenance, SBOMs, admission controllers (Kyverno, OPA Gatekeeper, Connaisseur). Treated in `supply-chain-frameworks.md`.

The pipeline is not just a delivery mechanism for other threat models. It has its own assets (source, secrets, signing keys, attestations, artefacts), its own actors (developers, bots, reviewers, runners, third-party Actions), and its own trust boundaries. Threat-model it as such.

NIST SP 800-204D structures the CI/CD security strategy around five operations, applied to every stage of the pipeline:

| § | Strategy | What it means |
|---|---|---|
| 1 | **Verify** | Verify identity of all actors (committer, builder, signer, deployer) and integrity of all inputs (code, dependencies, base images, configurations). |
| 2 | **Monitor** | Continuously monitor pipeline activity, anomalous behaviour, and unexpected access. |
| 3 | **Control** | Apply least privilege, segregation of duties, branch protection, code-owner reviews, signed commits. |
| 4 | **Attest** | Generate signed, verifiable attestations of pipeline activity (commits, builds, scans, deployments) using in-toto / SLSA. |
| 5 | **Respond** | Plan for and exercise incident response in the supply chain (revoke signing keys, rotate credentials, retract artefacts). |

These map onto NIST SSDF practice families (PO, PS, PW, RV — see `supply-chain-frameworks.md` §5) and CISA / NSA *Defending CI/CD Environments* mitigation categories (authentication and access, development environment, development process).

---

## 2. The control plane and the data plane of a pipeline

The single most useful pivot for a CI/CD threat model — the same `cloud-native-overview.md` §2 distinction, applied to the pipeline itself.

**Data plane of the pipeline.** What the pipeline operates on: source files, dependency manifests, lockfiles, build artefacts, container images, deployment manifests, Terraform plans. STRIDE-on-the-data-plane asks about file integrity, dependency resolution, artefact tampering, output disclosure — recognisable supply-chain questions.

**Control plane of the pipeline.** What decides how the data plane is processed: branch protection rules, the workflow YAML, ruleset enforcement, runner allocation, secret stores, OIDC trust policies, admission controllers, the GitOps controller's RBAC. STRIDE-on-the-control-plane asks completely different questions — about who can edit a workflow file, who can disable a required status check, what subject claim a deployment role accepts, who can mint a code-signing identity, what happens when the controller's RBAC is `cluster-admin`.

Threats migrate between the two. A 2014-era *"attacker tampered with a build output"* threat (data plane) is interesting; the 2025 equivalent *"attacker compromised the GitHub Action that runs on every PR, retagged it under all version aliases, and then read CI runner memory to exfiltrate the OIDC token of every dependent repository"* (control plane → data plane → control plane of downstream systems) has fleet-wide blast radius. The tj-actions/changed-files 2025 incident (`cicd-case-studies.md` §6) is exactly that shape.

**Model the pipeline's control plane and data plane on separate DFDs.** Folding them together hides the control-plane threats that produce the worst incidents.

---

## 3. New trust boundaries to draw

The pipeline introduces trust boundaries that do not exist in a runtime DFD. At minimum, mark these on the diagram:

| Boundary | Crosses between | Threats clustering at the boundary |
|---|---|---|
| **Developer → repository** | Developer endpoint and SCM platform | Phished credentials, infostealer-extracted session tokens, stolen SSH keys, OAuth-token theft (Heroku / Travis 2022). See `source-control-threats.md`. |
| **Repository → build runner** | SCM and CI orchestrator | Webhook spoofing, poisoned pipeline execution via `pull_request_target`, third-party Action compromise (tj-actions 2025). See `build-environment-threats.md` and `source-control-threats.md`. |
| **Runner → cloud / production** | Build runner and the deployment target | OIDC trust-policy misconfiguration (wildcard subject claims), long-lived secret exposure, IMDS abuse on self-hosted runners. See `build-environment-threats.md` §4 and `supply-chain-frameworks.md` §3. |
| **Runner → registry** | Build runner and artefact registry | Stolen push credentials, image substitution at the tag, missing signing. See `dependency-and-registry-threats.md` and `container-supply-chain.md`. |
| **Registry → admission controller** | Artefact registry and the deploy mechanism | Unsigned image admitted, SBOM not verified, attestation chain broken. See `supply-chain-frameworks.md` §§2-4 and `cloud-native-mitigations.md` §5. |
| **Source repo → GitOps controller** | Manifest source repo and the reconciliation engine | App-of-apps abuse, multi-tenant sync, sealed-secret compromise, manifest tampering propagating in minutes. See `gitops-threats.md`. |
| **Public registry → build runner** | Internet-resolvable package indexes and the build environment | Dependency confusion, typosquatting, post-install hooks executing in the runner. See `dependency-and-registry-threats.md`. |
| **State backend → IaC tool** | Terraform / Pulumi / CloudFormation state and the planner | State exfiltration, backend-lock bypass, state-file backdoor (next `apply` reconciles a lie). See `iac-threats.md` §3. |

Each boundary deserves explicit STRIDE per element. *"The whole pipeline is one trust boundary"* hides the threats — it is precisely the granularity here that exposes the SolarWinds-pattern, CodeCov-pattern, tj-actions-pattern incidents.

---

## 4. The central threat — *"the pipeline can deploy anything"*

A pipeline that can build, sign, and deploy is one mistake away from deploying an attacker's payload to every workload it owns. The five highest-impact public supply-chain incidents of the last six years follow the same pattern:

| Incident | Year | Pattern |
|---|---|---|
| SolarWinds / SUNSPOT | 2020 | Attacker implanted code in the build host that swapped a source file during MSBuild, producing a signed Orion DLL containing SUNBURST. *(CrowdStrike, 11 January 2021.)* |
| CodeCov Bash Uploader | 2021 | Attacker modified a downloadable upload script via a leaked GCS key; every CI run executed the modified script and exfiltrated `env` to attacker-controlled IPs. *(Codecov post-mortem, April 2021.)* |
| Heroku / Travis OAuth | 2022 | Attacker used stolen Heroku and Travis CI OAuth tokens to clone GitHub repositories of dozens of organisations, harvesting secrets to pivot further. *(GitHub Security blog, April 2022.)* |
| Ledger Connect Kit | 2023 | A phished former-employee npm token was used to publish three malicious versions of a widely embedded SDK that injected an Angel Drainer modal into wallet-connecting apps. *(Ledger post-mortem, 14 December 2023.)* |
| tj-actions/changed-files | 2025 | Compromised PAT on a maintainer bot account was used to retag every published version of a GitHub Action to point at a malicious commit that dumped CI runner memory to logs. *(StepSecurity, Wiz, CISA AA25-077A, 14–18 March 2025.)* |

Each pattern entered production through the pipeline, not through a runtime exploit. Each affected hundreds to tens of thousands of downstream organisations. None would have been prevented by stronger application-layer controls.

**The central threat to treat as the anchor of any CI/CD threat model:** *the pipeline can deploy anything, including the wrong thing, faster than the organisation can detect it.* Every section of the other files in this extension is, ultimately, a defence against this single property. Detail per-incident in `cicd-case-studies.md`.

---

## 5. STRIDE applied to the pipeline — what carries, what changes

STRIDE (`stride.md`) carries cleanly to the pipeline. The elements it asks about have new instances:

| STRIDE | Classic instance | CI/CD instances to add |
|---|---|---|
| **Spoofing** | User auth, server auth | Forged webhook (no HMAC); forged signed commit (weak signing posture); OIDC subject-claim wildcards admitting an unintended workflow; runner registration of an attacker-controlled host; impersonation of a Dependabot or Renovate bot. |
| **Tampering** | Database, file, message | Source-file replacement on the build host (SolarWinds SUNSPOT); workflow-file edit in a PR; force-pushed history; tag retargeted to a malicious commit (tj-actions 2025); Terraform state mutated; build cache poisoned; third-party Action's commit SHA silently re-bound. |
| **Repudiation** | User denies action | Pipeline run without signed provenance; audit log disabled or purged; container layer history scrubbed; commit pushed under a forged author. |
| **Information disclosure** | Files, queries, errors | Secret in `env` printed via `set -x`; secret in build log via PR-title injection; Terraform state file containing plain-text secrets uploaded to public bucket; CI memory dumped to workflow logs (tj-actions 2025); registry token in `.docker/config.json` leaked. |
| **Denial of service** | Network flood, request flood | Pipeline-loop exhaustion (queue saturated by malicious PR floods); cache eviction storms; cost-bomb on auto-scaled runners (*"Denial of Wallet"* for build minutes); registry rate-limit abuse. |
| **Elevation of privilege** | Buffer overflow, sudo abuse | OIDC trust-policy `sub: repo:org/*` admitting unintended workflows; self-hosted runner reused across jobs giving job B access to job A's secrets; admin-bypass on branch protection; Dependabot's elevated tokens used by a malicious workflow; GitOps controller running as `cluster-admin` deploying anything. |

Apply per-element STRIDE to each pipeline component (repository, workflow, runner, registry, signer, GitOps controller, IaC state). Apply also to the **deletion path** — soft-delete windows on registries, tag mutability, force-push-after-merge, and audit-log retention interact with repudiation in surprising ways.

---

## 6. New attacker classes

Beyond Aucsmith's 8 personas (`attackers-and-assets.md` App A) and the cloud-native classes in `cloud-native-overview.md` §6, CI/CD pipelines face specific actor types worth naming on the threat model:

- **Maintainer-account compromise actors.** Phishing or session-token theft against the maintainer of a high-popularity package or Action. Examples: Ledger Connect Kit 2023 (phished former-employee npm token); tj-actions/changed-files 2025 (compromised maintainer PAT). The defender's surface is the maintainer's MFA posture, the registry's session-token hygiene, and signed-release verification — none of which are inside the *consumer's* repository.
- **Slow-burn maintainer-trust adversaries.** A previously unknown contributor establishes co-maintainer status over months to years and ships a backdoor. XZ Utils 2024 (CVE-2024-3094) is the canonical example. The defender's surface is sociotechnical: contributor identity verification, multi-maintainer review, OpenSSF Scorecard, monitoring for unexpected upstream changes. *(Andres Freund disclosure, openwall.com, 29 March 2024.)*
- **Build-system implant actors.** Attackers who target the build host or runner to swap files at compile time. SolarWinds 2020 / SUNSPOT is the canonical example: SUNSPOT monitored MSBuild processes, backed up the original `InventoryManager.cs`, wrote a backdoored replacement, then restored the original after compile — producing a signed Orion DLL containing SUNBURST. *(CrowdStrike, 11 January 2021.)*
- **OAuth and integration-token thieves.** Attackers who compromise a third-party integration's OAuth-token store and use it to read or write across many connected repositories. Heroku / Travis CI 2022 is the canonical example. *(GitHub Security blog, April 2022.)*
- **Dependency-confusion automation campaigners.** Mass-uploaders of typosquatted, dependency-confused, or hijacked packages. Ongoing reporting from Phylum, Socket, Sonatype, JFrog, Checkmarx. Detail in `dependency-and-registry-threats.md`.
- **CI/CD cryptojackers.** Opportunistic attackers who compromise public repository CI minutes to run mining workloads, paid for by the victim's CI budget. *(Sysdig 2025 Cloud-Native Security and Usage Report.)* <!-- Audited 2026-09-16: Sysdig 2026 edition (9th annual, 16 April 2026, sysdig.com/2026-cloud-native-security-and-usage-report) is now current; the 2025 citation is retained because the cryptojacking finding was verified against that edition — re-verify against 2026 when this paragraph is next revised -->

For ATT&CK-style technique catalogues, the CISA / NSA *Defending CI/CD Environments* appendix maps CI/CD threats to MITRE ATT&CK Initial Access (T1195 Supply Chain Compromise, T1195.002 Compromise Software Supply Chain, T1078 Valid Accounts), Execution (T1609 Container Administration Command, T1059 Command and Scripting Interpreter), Persistence (T1098 Account Manipulation, T1098.001–004), Credential Access (T1528 Steal Application Access Token, T1552.004 Private Keys, T1606.002 SAML Tokens), Lateral Movement, and Exfiltration (T1537 Transfer Data to Cloud Account, T1041 Exfiltration Over C2 Channel). Cross-reference `mitre-attack-cloud-and-containers.md`.

---

## 7. CI/CD universal heuristics

Six heuristics that apply to nearly every CI/CD threat-modelling task. Three are promoted into `SKILL.md` as universal; the others live here.

1. **Threat-model the CI/CD pipeline as production infrastructure.** If a PR merged to `main` reaches production with no further gates, the threat surface of `main` is the threat surface of production. Engineers, GitHub Actions, third-party Actions, registries, and signing keys all sit inside production's trust boundary. *(See §4; SolarWinds 2020; CodeCov 2021; tj-actions 2025.)*
2. **Long-lived secrets in CI/CD are the threat. Prefer OIDC federation.** Long-lived AWS access keys, Azure service-principal secrets, or GCP service-account JSON keys stored as repo secrets are stolen with the repository, leaked via the build log, or exfiltrated via the next CodeCov pattern. OIDC federation with a strictly scoped subject claim eliminates the stored secret entirely. CISA / NSA *Defending CI/CD Environments* §"Authentication and access mitigations" recommends *"Minimize the use of long-term credentials"* and *"For software-to-software authentication, avoid using software-based long-term credentials as much as possible."*
3. **The build is part of the supply chain. So is the source repo, the registry, and the deploy mechanism. Each deserves its own threat model.** SolarWinds was a build threat; CodeCov was a build-host threat; XZ Utils was a source threat; tj-actions was a third-party-Action threat; Ledger was a registry threat. Treating *"the supply chain"* as a single trust boundary loses the distinctions that matter.
4. **Pin third-party Actions to a commit SHA, not a tag.** Tags are mutable. The tj-actions 2025 incident worked because a compromised maintainer PAT could move every version tag to a malicious commit. Pinned-to-SHA users were unaffected until they updated.
5. **The two-person rule for code matters. Pair it with code-owner-enforced reviews on critical paths.** CISA / NSA *Defending CI/CD Environments* §"Utilize two-person rules (2PR) for all code updates": *"No single developer should be able to check in code without another developer reviewing and approving the changes."* For deploy gates, the second person must not be the bot account.
6. **Treat detection time as a planning constraint, not an SLA.** SolarWinds was undetected for ~9 months; CodeCov for ~2 months. Median industry detection time for supply-chain incidents is measured in months. Plan for the case where the compromise is detected *after* it has shipped — credential rotation, key revocation, artefact retraction. NIST SP 800-204D *Respond* strategy and CISA / NSA *Plan, build, and test for resiliency* both speak directly to this. See `cicd-mitigations.md` §10.

---

## 8. Decision tree into the other CI/CD files

| Situation | Start here |
|---|---|
| Threat modelling a Git platform (GitHub, GitLab, Bitbucket, Azure DevOps), branch-protection bypass, PR abuse, signed commits, Dependabot/Renovate, fork-PR token leaks | `source-control-threats.md` |
| Threat modelling a build orchestrator and runners (managed or self-hosted), OIDC trust policies, secrets in env/logs, cache poisoning, parallel-job races, third-party Action review | `build-environment-threats.md` |
| Dependency confusion, typosquatting, lockfile manipulation, hijacked maintainer account, ecosystem-specific patterns (npm, PyPI, Maven, NuGet, Crates.io, Go modules) | `dependency-and-registry-threats.md` (and `container-supply-chain.md` for OCI registries) |
| IaC misconfiguration patterns, Terraform / CloudFormation / Pulumi / Bicep / Crossplane, state-file exposure, backend lock abuse, policy-as-code bypass | `iac-threats.md` |
| ArgoCD or Flux GitOps controller, app-of-apps abuse, sealed-secrets / SOPS, multi-tenant cluster sync, manifest-source-repo compromise | `gitops-threats.md` |
| SLSA levels, in-toto attestation, Sigstore (cosign, fulcio, rekor), SBOM (SPDX, CycloneDX), NIST SSDF practice IDs, OpenSSF Scorecard, OWASP Top 10 CI/CD Security Risks verbatim | `supply-chain-frameworks.md` |
| Worked CI/CD incident analysis (SolarWinds, CodeCov, Heroku / Travis, Ledger Connect Kit, XZ Utils, tj-actions/changed-files, ongoing PyPI / npm campaign patterns) | `cicd-case-studies.md` |
| Defence-in-depth catalogue: branch protection, signed commits, OIDC federation done correctly, ephemeral build environments, runner isolation, secrets management, deploy gates, SLSA level requirements, attestation verification, drift detection, runtime verification of deployed artefacts, build-time vs runtime credential separation | `cicd-mitigations.md` |

For broader cloud-native context (Kubernetes, serverless, container image runtime, cloud IAM), use the references in `cloud-native-overview.md` §8. For Shostack-era foundations (DFD, STRIDE, attack trees, attack libraries, mitigations, requirements), use the original references in `SKILL.md`.

---

## Cross-references

- For cloud-native trust boundaries (control plane vs data plane, workload identity, CI/CD as part of cloud-native), see `cloud-native-overview.md` §§2-3.
- For container-image-level supply chain (SLSA at the image level, Sigstore signing, Dockerfile anti-patterns, registry threats, dependency confusion at the OS-image level), see `container-supply-chain.md`.
- For STRIDE foundations, see `stride.md`.
- For attack libraries (OWASP CI/CD Top 10 as a library, CAPEC supply chain category), see `attack-libraries.md`.
- For attacker personas, see `attackers-and-assets.md` (Aucsmith) and `cloud-native-overview.md` §6 (named contemporary groups).
- For requirements covering supply-chain compliance (NIST SSDF practice IDs, SLSA levels in requirements form, CISA / NSA *Defending CI/CD Environments* as a requirements baseline, CRA and FAR attestation rules), see `requirements-cookbook.md` §3.1 and `supply-chain-frameworks.md`.
- For ATT&CK techniques in the CI/CD context, see `mitre-attack-cloud-and-containers.md` (T1195, T1078, T1199, T1098, T1528, T1552.004, T1606.002, T1041, T1537) and CISA / NSA *Defending CI/CD Environments* Appendix A.

[Gap — EU Cyber Resilience Act (CRA; reporting obligations in force since 11 September 2026, full application 11 December 2027) imposes attestation requirements on commercial software placed on the EU market; US FAR rule on software-attestation (CISA Secure Software Development Attestation Form) and OMB M-22-18 / M-23-16 cascade through federal procurement. Treatment in `requirements-cookbook.md` and `supply-chain-frameworks.md` is partial; verify against current regulator guidance closer to enforcement dates. Retrieval date: May 2026; CRA dates re-verified September 2026.] <!-- Audited 2026-09-16: CRA reporting obligations commenced 11 Sep 2026 per digital-strategy.ec.europa.eu/en/policies/cra-reporting, retrieved 2026-09-16 -->
