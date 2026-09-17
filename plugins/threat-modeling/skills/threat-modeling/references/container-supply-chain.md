# Container and Software Supply Chain Threats

> Sources: NIST SP 800-204D *Strategies for the Integration of Software Supply Chain Security in DevSecOps CI/CD Pipelines* (NIST, February 2024); NIST SP 800-218 *Secure Software Development Framework (SSDF) v1.1* (NIST, February 2022; a v1.2 Initial Public Draft closed for comment 30 January 2026 — v1.1 remains the operative version); NIST SP 800-161 Rev. 1 *Cybersecurity Supply Chain Risk Management Practices for Systems and Organizations* (NIST, May 2022); SLSA v1.2 (November 2025; `slsa.dev` — introduces the Source Track); Sigstore (`sigstore.dev`) — cosign v3.x (v3.1.3, 6 August 2026), fulcio, rekor v2 (2025); in-toto v1.0 specification (CNCF graduated April 2025; `in-toto.io`); CISA *Securing the Software Supply Chain* series (CISA/NSA/ODNI, 2022–2023); CNCF Software Supply Chain Best Practices Whitepaper (CNCF TAG-Security, 2021); OpenSSF Scorecard v5.5.0 (`github.com/ossf/scorecard`, 23 April 2026); XZ Utils backdoor (CVE-2024-3094) post-mortems (Datadog Security Labs, Akamai, Wiz, March–April 2024); CodeCov 2021 post-mortem (`about.codecov.io/security-update/`); SolarWinds 2020 (CISA AA20-352A; Mandiant; CrowdStrike SUNSPOT analysis). <!-- Audited 2026-05-20: SLSA → v1.2 (Source Track); Sigstore cosign v3.x / Rekor v2; in-toto v1.0 graduated; OpenSSF Scorecard v5.5.0; Codecov URL updated. --> <!-- Audited 2026-09-16: SLSA v1.2, in-toto v1.0, OpenSSF Scorecard v5.5.0 confirmed still current; cosign point release v3.1.3 noted (github.com/sigstore/cosign/releases); SSDF v1.2 IPD noted with v1.1 still operative (csrc.nist.gov/pubs/sp/800/218/r1/ipd). Retrieved 2026-09-16. -->

Container images are software artefacts assembled from many parties: base OS images, application dependencies, the build runner, the signer, the registry. Each is a candidate compromise point. This file enumerates the supply-chain threat surface for containers and the canonical defences. The pipeline that produces the image is itself a supply-chain element — for the pipeline threats specifically, see `cicd-overview.md` and `build-environment-threats.md`.

## Table of contents

1. The container supply chain — five elements to model
2. Build-time vs run-time — where threats originate vs manifest
3. Base image and base-image dependency threats
4. Registry threats and image trust
5. Dependency confusion, typosquatting, and library compromise
6. SLSA — verifiable provenance levels
7. Sigstore — cosign, fulcio, rekor
8. SBOM, in-toto, and attestation
9. The XZ Utils pattern — slow-burn maintainer compromise
10. Dockerfile and image-build anti-patterns
11. Cross-references and live sources

---

## 1. The container supply chain — five elements to model

For threat-modelling purposes, decompose the container supply chain into five elements. Each is a separate trust boundary; each has its own STRIDE per-element treatment.

| Element | What it is | Threats clustering here |
|---|---|---|
| **Source code** | The repository (your code + manifests) | Repo compromise (lost token, weak 2FA, branch-protection bypass), malicious PR/commit, dependency-file tampering |
| **Dependencies** | First- and transitive-degree packages, libraries, base images | Malicious package upload, typosquatting, dependency confusion, hijacked maintainer account, compromised library version |
| **Build** | CI/CD pipeline + build runners | Compromised runner, leaked build credentials, tampered build steps, poisoned cache, malicious self-hosted runner |
| **Signing / attestation** | Image signing, SBOM signing, provenance attestation | Stolen signing key, signing-key forgery, missing attestation verification, replay |
| **Distribution / registry** | Container registry (Docker Hub, ECR, ACR, GCR, GHCR, Artifactory, Harbor) | Unauthenticated push, image substitution, registry-account compromise, deletion of audit history |

NIST SP 800-204D structures supply-chain security in DevSecOps CI/CD around five **strategies** — verify, monitor, control, attest, and respond — applied across these elements. Use this as the structure for a top-down threat narrative when presenting to a non-specialist audience.

---

## 2. Build-time vs run-time — where threats originate vs manifest

A useful pivot: a supply-chain threat **originates at build time** but **manifests at run time** — sometimes months later. The threat-model implications are different from data-plane vulnerabilities.

- **Detection is asymmetric.** Run-time signals (a pod making outbound calls to an unknown IP) only trigger after the build-time compromise has shipped to production. By then the same image may be running across the fleet.
- **Blast radius scales with deployment.** A poisoned base image hits every workload that pulls it. A compromised npm package hits every build that resolves it.
- **Time-to-detect is long.** SolarWinds 2020 ran undetected for 9+ months; CodeCov 2021 for 2 months; XZ Utils 2024 was discovered weeks before broad release. Median industry detection time for supply-chain incidents is months — and although median dwell time has dropped to 14 days overall, vulnerability exploitation (32% of intrusions) is now the dominant initial-access vector. *(Mandiant M-Trends 2026.)* <!-- Audited 2026-05-20: M-Trends 2024 → 2026 edition. -->
- **Mitigations are mostly preventive, not detective.** Image signing, provenance attestation, SBOM verification, and policy enforcement at admission run before the workload starts. By the time a runtime EDR sees the malicious behaviour, the foothold is well-established.

**Heuristic: threat-model the build, not just the run.** STRIDE the build pipeline as a service in its own right. See `cicd-overview.md` for full CI/CD treatment, with deep dives in `build-environment-threats.md`, `source-control-threats.md`, and `cicd-case-studies.md`.

---

## 3. Base image and base-image dependency threats

Most container images start `FROM` a parent image. The parent's contents are inherited — including any malicious or vulnerable packages.

Threats to consider:

- **Untrusted base image.** Pulling `FROM` an arbitrary user image on Docker Hub. Microsoft Threat Matrix for Kubernetes calls this *Compromised image in registry*. Use vendor-published distroless images, Google's `gcr.io/distroless/*`, or vendor-signed official images for the language runtime.
- **`latest` tag drift.** Using mutable tags means tomorrow's build pulls a different base than today's. Pin by digest (`sha256:...`), not tag.
- **Inherited CVEs.** Even a vendor base image carries CVEs in libc, openssl, glibc, jq, etc. Scan with Trivy, Grype, Snyk, Wiz, or built-in scanners (Docker Scout, GitHub container vulnerability scanning).
- **Inherited secrets / metadata.** Some images bundle credentials or build-environment metadata. Inspect with `docker history`, `dive`, `crane`.
- **Embedded malware.** Cryptojacking miners shipped inside community-uploaded base images. *(Aqua Nautilus 2024 report.)*
- **Build-args leaking into image layers.** `--build-arg SECRET=xxx` followed by `RUN echo $SECRET > /tmp/x` permanently embeds the secret in the layer history.

Mitigations:

- Pin base images by digest.
- Use minimal/distroless base images so attack surface shrinks.
- Run image-scanning at build time and admission time.
- Apply SP 800-190 image-risk controls (image provenance, scanning, hardened image storage).
- Treat new base-image versions as code changes — review them, don't auto-pull.

---

## 4. Registry threats and image trust

The registry is a trust boundary. Compromise of the registry, or of credentials that can push to it, means cluster-wide image substitution.

Threats:

- **Unauthenticated push.** Misconfigured private registries that allow anonymous push (CIS DLP-like findings).
- **Stolen push credentials.** Leaked from CI/CD, dev laptops, or `~/.docker/config.json` files in S3.
- **Account takeover at the registry.** Docker Hub credential stuffing, ECR cross-account misconfiguration.
- **Image substitution.** Tag re-pushed with a malicious image. If consumers pull by tag, they get the new content silently.
- **Public-registry compromise.** Operator-level compromise of Docker Hub, GHCR, etc. Historically rare but consequential.
- **Registry replication / mirror chain.** Mirror chains amplify a single compromise.
- **Deletion of audit history.** Registry logs disabled or purged; can't trace what was pushed when.

Mitigations:

- **Sign images** (Sigstore cosign — see `§7`). Verify signatures at admission with Connaisseur, Kyverno, OPA/Gatekeeper.
- **Reference by digest** in production manifests. Helm and CI/CD systems should record the digest at deploy time.
- **Run a private registry** with TLS, mTLS for push, and Hard MFA on push roles.
- **Restrict registry write access** by branch, project, and signer.
- **Enable image scanning** continuously on the registry, not just at build time — CVEs published after build still apply.

---

## 5. Dependency confusion, typosquatting, and library compromise

For application-level dependencies (npm, PyPI, Go modules, Maven, NuGet, Crates), four threat patterns are routine:

- **Dependency confusion** (Birsan, 2021). An internal package name registered publicly with a higher version number; package manager preferentially resolves the public one, executing attacker code on the build runner. Mitigation: pin to private-registry-only scopes (`@org/`), proxy public registries through a single private registry that resolves internal-first, set `package-lock.json` / `pnpm-lock.yaml` / equivalent and verify against integrity hashes.
- **Typosquatting**. `reqests` for `requests`, `loadash` for `lodash`. Mitigation: lockfiles + integrity hashes + signed maintainer review for new dependencies.
- **Hijacked maintainer account**. Weak 2FA on a high-popularity package's maintainer account, takeover via password reset or session theft. Mitigation: only allow signed releases; pin versions and rotate cautiously; monitor advisory feeds.
- **Trusted-maintainer compromise.** Maintainer goes rogue (rare) or sells the package (occasional). *(Recent cases: `event-stream` 2018; `colors.js` 2022; XZ Utils 2024.)*
- **Compromised release.** Upstream signing key stolen, malicious version pushed under the legitimate name (e.g. various PyPI campaigns 2022–2024).

For build-time defences applicable across language ecosystems:

- **Lockfiles + integrity hashes** (`package-lock.json`, `yarn.lock`, `Gemfile.lock`, `go.sum`, etc.). Verify hashes at install.
- **Allow-list registries** at the build runner; block direct internet npm/PyPI in CI.
- **OSV / GitHub advisory feeds** integrated into PR review (Dependabot, Renovate, OSV-Scanner).
- **OpenSSF Scorecard checks** on critical dependencies.
- **SBOM generation and verification** (`§8`).

---

## 6. SLSA — verifiable provenance levels

SLSA (Supply-chain Levels for Software Artifacts) is a framework for graded, verifiable build provenance. v1.2 (November 2025) defines a *Build* track of four levels and introduces a *Source* track. <!-- Audited 2026-05-20: updated v1.0 → v1.2 per slsa.dev, retrieved 2026-05-20. -->

| Level | Name | Summary | What it protects against |
|---|---|---|---|
| **Build L0** | No guarantees | No requirements. Provenance, if any, is unverified. | Nothing. |
| **Build L1** | Provenance exists | Consistent build process; provenance documents what was built, by what platform, from what inputs; provenance distributed with the artefact. | Honest mistakes; debugging and analysis support. *Trivial to forge.* |
| **Build L2** | Hosted build platform | All of L1, plus builds on a dedicated build platform with digitally signed provenance; verifiers validate authenticity. | Post-build tampering by anyone without the signing key. Deters unsophisticated adversaries. |
| **Build L3** | Hardened builds | All of L2, plus strong controls preventing cross-run influence and restricting signing-key access from user-defined build steps. | Forging or evading verification requires exploiting a vulnerability beyond most adversaries' capabilities. |

SLSA v1.2 (November 2025) introduces the *Source track* (previously indicated as future work in v1.0). The Source track adds verifiable expectations about source-control hygiene (branch protection, signed commits, two-person review). v1.2 is backwards-compatible with v1.1. Confirm against `slsa.dev` for current state. <!-- Audited 2026-05-20: Source Track now defined in v1.2. -->

Usage in threat modelling:

- For each container image in the system, identify its current SLSA Build Level and the target level. Mark gaps as threats.
- L3 is feasible with GitHub Actions, GitLab CI, Google Cloud Build, and others using their respective SLSA-compliant provenance modes.
- Provenance alone is not enough — *verification* must run at admission. Build → sign → verify → admit; if verification is absent, L3 provenance and L1 are functionally equivalent in defending production.

SLSA pairs with **Sigstore** (provenance signing) and **in-toto** (provenance format) — see `§7` and `§8`.

---

## 7. Sigstore — cosign, fulcio, rekor

Sigstore (Linux Foundation / OpenSSF) is the dominant open-source signing infrastructure for the cloud-native ecosystem. Three components:

- **cosign** — CLI for signing and verifying container images, blobs, and attestations.
- **fulcio** — short-lived certificate authority that issues code-signing certificates bound to an OIDC identity (GitHub Actions workflow, Google Workspace user, etc.). The certificate is valid for ~10 minutes; the identity binding survives in the transparency log.
- **rekor** — append-only, tamper-evident transparency log of signing events. Public instance available; private instances supported.

Threat-model implications:

- Sigstore enables **keyless signing**: there is no long-lived signing key to protect. The OIDC identity is the trust root.
- The supply chain shifts from *"protect the signing key"* to *"protect the OIDC issuer"*. The threat surface becomes the GitHub Actions workflow file (or equivalent), the OIDC provider, and the rekor log.
- Verification at admission: configure Kyverno or Sigstore's Cosigned admission controller to require valid signatures bound to specific OIDC identities (e.g. `https://github.com/myorg/myrepo/.github/workflows/release.yml@refs/heads/main`).
- Sigstore-signed images can additionally carry SLSA provenance, SBOMs, and vulnerability scan attestations.

For verification policies and the relationship to SLSA, see `cloud-native-mitigations.md` §5.

---

## 8. SBOM, in-toto, and attestation

**SBOM** (Software Bill of Materials) is a structured inventory of components in a build artefact. Two dominant formats:

- **SPDX** (Linux Foundation, ISO/IEC 5962:2021)
- **CycloneDX** (OWASP)

Generation tools: Syft, Trivy, SPDX SBOM Generator, GitHub Dependency Graph. Generation alone is not security — SBOMs must be *consumed*, signed, and *verified* at admission. Most maturity programmes (Datadog State of Cloud Security 2025; Sysdig Cloud-Native Security and Usage Report 2026) report SBOMs broadly generated but rarely enforced. <!-- Audited 2026-09-16: Sysdig report → 2026 edition; Datadog 2025 confirmed latest. -->

**in-toto** is a framework for cryptographically signed software-supply-chain attestation: each step in the build pipeline (clone, test, build, sign, deploy) produces a signed attestation of *what input was used and what output was produced*. Verifying the final artefact requires verifying the chain. in-toto is the format underlying SLSA's provenance, and the basis of Sigstore-signed attestations.

CISA's *Securing the Software Supply Chain* (2022–2023) recommends consuming SBOMs and attestations both at procurement (third-party software) and at deploy (internal builds), then verifying against known-good signers and SLSA levels.

For a threat-model report, the controls to call out are: SBOM generation at build, attestation signing, admission-controller enforcement at deploy. Each is a candidate gap.

---

## 9. The XZ Utils pattern — slow-burn maintainer compromise

CVE-2024-3094 (XZ Utils backdoor) deserves explicit treatment because it represents a category that other defences do not protect against.

The pattern (Datadog Security Labs *XZ Utils backdoor: Everything you need to know*, April 2024; Akamai; Wiz):

- A previously unknown contributor became co-maintainer of `xz-utils` (a near-ubiquitous compression library on Linux) over a ~2-year period.
- They merged a backdoor into versions 5.6.0 and 5.6.1 of the library.
- The backdoor modified `liblzma`'s build process such that, when `sshd` indirectly loaded `liblzma` via `libsystemd` (a common Linux-distribution patch), it replaced the function pointer for `RSA_public_decrypt` with malicious code that extracts a command from the authenticating client's certificate, verifies it with the threat actor's key, and passes it to `system()` for pre-authentication RCE.
- Discovery was incidental — Andres Freund noticed unusual sshd CPU usage and 500 ms latency in a Debian sid system, traced it to `liblzma`, and disclosed it 29 March 2024 before the backdoored version reached stable distributions broadly.
- CVSS 10.0; attributed to a sophisticated, likely state-aligned actor based on patience and operational security.

Threat-model takeaways:

- **Maintainer-level supply-chain compromise** is undetectable by ordinary scanners (the malicious code passes review by the compromised maintainer; signatures verify; the package builds normally).
- **Mitigations are sociotechnical, not just technical**: OpenSSF best-practices badges, multi-maintainer review, contributor identity verification, OpenSSF Scorecard, sponsor critical OSS dependencies, monitor for unexpected upstream changes.
- **Defence in depth at runtime**: even with a backdoored `sshd`, defence-in-depth (no public sshd, jump-host MFA, EDR on bastions, network egress controls) constrains exploitation.

The XZ pattern motivates SLSA's Source Track (now defined in SLSA v1.2, November 2025), and motivates the OpenSSF Alpha-Omega project on critical-OSS investment. <!-- Audited 2026-05-20: SLSA Source Track now exists in v1.2. -->

For the full case as a threat-model object lesson, see `cloud-incident-case-studies.md` §6.

---

## 10. Dockerfile and image-build anti-patterns

Common image-build anti-patterns are well-documented (Snyk *10 Docker Image Security Best Practices*; Google *Best Practices for Building Containers*; Docker Bench for Security). Treat each as a threat to enumerate on the threat-model checklist.

| Anti-pattern | Why it matters |
|---|---|
| `FROM` a `:latest` or mutable tag | Today's image isn't tomorrow's. Reproducibility and integrity both suffer. |
| Running as root inside the container | Combined with a `hostPath` mount or capability, escalates to node root. |
| `--privileged` containers | Effectively root on the node; defeats most pod-level isolation. |
| Embedded secrets (in env, in layer history) | Image layers are world-readable to anyone who can pull. |
| Build-args with sensitive values | Persist in image metadata. Use `--mount=type=secret` or external secret stores. |
| Single-stage builds carrying build toolchains into production | Bigger attack surface; compilers, package managers in production image. |
| No `HEALTHCHECK` / `STOPSIGNAL` | Operationally meaningful (failed deployments retry indefinitely; pods don't shut down cleanly) and can intersect with DoS. |
| `ADD` instead of `COPY` for local files | `ADD` does URL fetch and tar extraction silently; `COPY` is explicit and reviewable. |
| Hard-coded UIDs that overlap with host users | Surprise privilege overlap when `hostPath` is mounted. |
| No `USER` directive | Defaults to root; chain to "running as root" above. |
| No `.dockerignore` | Local secrets, `.git`, build outputs leak into the image context. |

For automated checks, run `hadolint`, `docker-bench-security`, `trivy config`, and the Dockerfile linters built into Docker Desktop, Docker Scout, and most IDEs.

---

## 11. Cross-references and live sources

- For pipeline-side threats (the build itself, secrets in CI, GitHub Actions compromise, SLSA / SSDF / OpenSSF Scorecard, worked CI/CD incidents), see `cicd-overview.md`, `build-environment-threats.md`, `supply-chain-frameworks.md`, and `cicd-case-studies.md`.
- For cluster-side admission enforcement of signing and SBOM policies, see `kubernetes-threats.md` §9 and `cloud-native-mitigations.md` §§3–5.
- For specific incidents (SolarWinds, CodeCov, XZ Utils), see `cloud-incident-case-studies.md` §§3, 4, 6.
- For requirements (ESF, NIST SSDF, EU CRA — vulnerability and severe-incident reporting obligations in force since 11 September 2026 via ENISA's Single Reporting Platform; remaining obligations from 11 December 2027), see `requirements-cookbook.md`. <!-- Audited 2026-09-16: CRA reporting obligations commenced on schedule 11 September 2026 per digital-strategy.ec.europa.eu/en/policies/cra-reporting, retrieved 2026-09-16. -->
- For STRIDE foundations, see `stride.md`.
- For Aucsmith personas extended with named contemporary supply-chain actors, see `attackers-and-assets.md` and `mitre-attack-cloud-and-containers.md` §5.

Live sources to fetch when applying this file:

- SLSA spec (`slsa.dev/spec/v1.2/`) and current version page.
- Sigstore documentation (`docs.sigstore.dev`).
- NIST SP 800-204D, SP 800-218, SP 800-161 Rev. 1 (`csrc.nist.gov`).
- CISA Software Supply Chain advisories (`cisa.gov/topics/cybersecurity-best-practices/securing-software-supply-chain`).
- CNCF TAG-Security supply-chain whitepapers (`github.com/cncf/tag-security`).
- OpenSSF Scorecard (`securityscorecards.dev`) and Best Practices Badge (`bestpractices.dev`; the former `bestpractices.coreinfrastructure.org` address redirects there).

[Gap — SLSA pairing with CRA (EU Cyber Resilience Act; reporting obligations applicable since 11 September 2026, the remaining obligations from 11 December 2027) is evolving and not finalised in this skill. The Source Track in SLSA v1.2 (November 2025) is finalised but field experience and tool support are still emerging. <!-- Audited 2026-05-20: Source Track is now defined in SLSA v1.2. -->]
