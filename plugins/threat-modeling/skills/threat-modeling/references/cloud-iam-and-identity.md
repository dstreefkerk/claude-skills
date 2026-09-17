# Cloud IAM and Identity

> Sources: AWS IAM documentation, AWS *Security Best Practices for AWS IAM* (current); Azure RBAC and Entra ID documentation; Google Cloud IAM documentation; AWS *IAM Access Analyzer* documentation; Capital One 2019 breach: DOJ filings; *KrebsOnSecurity* (2019); AWS post-incident analysis; *Wiz Cloud Threats Retrospective 2026*; US Cyber Safety Review Board (CSRB) *Review of the Summer 2023 Microsoft Exchange Online Intrusion* (final report, 20 March 2024); Microsoft MSRC blog *Results of Major Technical Investigations for Storm-0558 Key Acquisition* (September 2023; updated March 2024); Datadog *State of Cloud Security 2025*; NIST SP 800-207 *Zero Trust Architecture* (NIST, August 2020); NIST SP 800-207A *A Zero Trust Architecture Model for Access Control in Cloud-Native Applications in Multi-Cloud Environments* (NIST, September 2023); CSA Cloud Controls Matrix v4.1 (January 2026). <!-- Audited 2026-05-20: Wiz report → Cloud Threats Retrospective 2026; CSRB final report date corrected to 20 March 2024; CCM updated v4 → v4.1. --> <!-- Audited 2026-09-16: all sources re-verified unchanged — CSRB report, MSRC Storm-0558 post-mortem, SP 800-207 / 800-207A, CCM v4.1, Wiz 2026, Datadog State of Cloud Security 2025 (still the latest edition). No edits required. Retrieved 2026-09-16. -->

Cloud IAM misconfiguration is one of the most common root causes of cloud breaches in the major industry reports (Mandiant M-Trends 2026; Wiz Cloud Threats Retrospective 2026; Datadog State of Cloud Security 2025; CrowdStrike Global Threat Report 2026; Verizon DBIR 2026). This file catalogues the misconfiguration patterns, the workload-identity primitives that replace them, and the cross-tenant and federated-identity threats that account for the highest-impact incidents (Capital One 2019; Storm-0558 2023). <!-- Audited 2026-05-20: refreshed threat-report editions. -->

## Table of contents

1. The IAM threat surface in cloud
2. Common IAM misconfiguration patterns
3. Workload identity — IRSA, Workload Identity, Managed Identities
4. The Instance Metadata Service (IMDS) and SSRF
5. Cross-account and federated-identity threats
6. Token theft, token forgery, session abuse
7. Confused deputy
8. STRIDE on IAM
9. Detection and continuous validation
10. Cross-references and live sources

---

## 1. The IAM threat surface in cloud

Cloud IAM systems unify what classic on-prem broke into Active Directory + sudoers + network ACLs. The result: every workload, user, pipeline, function, and federated identity authenticates and authorises through one policy engine per cloud (AWS IAM + STS; Azure RBAC + Entra ID; GCP IAM). The engine evaluates:

- **Identity** — the principal (user, role, service account, workload identity, federated identity).
- **Authority** — the policies attached (identity-based, resource-based, organisation/Service Control Policies, permission boundaries, ABAC tags).
- **Context** — conditions (source IP, MFA, time, tag, principal org, SourceArn, ExternalId).
- **Authentication** — proof of identity (long-lived access keys, short-lived STS tokens, SAML assertions, OIDC tokens, mTLS certificates).

Every cloud API call passes through this engine. Every misconfiguration is therefore a threat to enumerate. The 2025 *Datadog State of Cloud Security* report found IAM-related findings dominate every cloud security tool's output volume.

**Heuristic from `SKILL.md`: the IAM policy is part of the threat model.** Annotate every identity on the DFD with the policies attached, and STRIDE the policy itself.

---

## 2. Common IAM misconfiguration patterns

Recurring patterns documented by AWS Access Analyzer, GCP Recommender, Azure Defender for Cloud IAM, and every annual cloud-security report:

| Pattern | Why it's a threat | Where it's commonly found |
|---|---|---|
| **Wildcard actions and resources** (`Action: "*"`, `Resource: "*"`) | Defeats least privilege; one compromise → broad blast radius | Developer roles "for convenience"; service accounts that grew over time |
| **Over-permissive admin roles** (e.g. `AdministratorAccess` to many humans and machines) | Every assumer can do anything | Default break-glass roles used for daily work |
| **Wildcard principals on trust policies** (`Principal: "*"`) | Any AWS account can assume the role | Roles shared with vendors then never tightened |
| **Trust policies without conditions** (no `aws:SourceAccount`, no `sts:ExternalId` for third-party access) | Confused deputy susceptibility — see `§7` | Roles created for SaaS integrations |
| **Long-lived access keys** (especially for humans; especially `iam:CreateAccessKey`-able service accounts) | Theft, leakage, hard rotation | Legacy automation scripts; service accounts predating OIDC |
| **No MFA on privileged users** | Account takeover via credential stuffing / phishing | Snowflake 2024 pattern; small fraction of cloud accounts globally have full MFA |
| **No MFA on root / global admin** | Single takeover → entire org | All clouds; AWS root account is famously prone |
| **`iam:PassRole` over-grant** | Privilege escalation by passing higher-privileged role to a controllable service | Common in CI/CD roles |
| **`iam:Update*` over-grant** | Self-modification path to admin | Developer roles |
| **Cross-account principal explosions** (`Principal: { AWS: ["arn:aws:iam::111111111111:root", …] }`) | Each listed account is now inside your trust boundary | M&A-era policies that accumulated |
| **Missing permission boundaries** | No upper bound on permissions a delegated role-creator can grant | Multi-team accounts |
| **No service control policies (SCPs) / Org Policies** | No org-wide guardrails | Single-account or weakly-organised tenants |
| **`Effect: Deny` overlooked** | Apparent permission grants are wholly negated by an explicit deny elsewhere — and the inverse: missing deny means default allow | Confusing audit experience |

**Detection at minimum**: AWS Access Analyzer External Access; AWS Access Analyzer Unused Access; Azure Identity Governance; Azure Defender for Cloud Identity recommendations; GCP Recommender IAM Insights. Run continuously, not point-in-time.

---

## 3. Workload identity — IRSA, Workload Identity, Managed Identities

For workloads (containers, functions, applications) to call cloud APIs, they need an identity. The historically common pattern — long-lived access keys baked into the workload — is the highest-risk pattern still in widespread use. Each major cloud provides a workload-identity primitive that replaces it:

| Cloud | Primitive | How it works |
|---|---|---|
| AWS / EKS | **IAM Roles for Service Accounts (IRSA)** | EKS Service Account is annotated with an IAM role ARN; cluster's OIDC provider issues a token for the ServiceAccount; pod exchanges via `sts:AssumeRoleWithWebIdentity` for an IAM role's STS credentials |
| AWS / Lambda + ECS + EC2 | **Execution role / Instance profile / Task role** | The IAM role is attached at the resource level; AWS delivers credentials at runtime via metadata or env |
| AWS / external (GitHub Actions, GitLab, etc.) | **IAM OIDC federation** | External issuer's OIDC token exchanged via `sts:AssumeRoleWithWebIdentity` for AWS STS credentials; trust policy specifies allowed `sub` claims |
| Azure | **Managed Identities** (system-assigned or user-assigned) | Azure resource carries an identity; tokens delivered via the IMDS-like endpoint (`169.254.169.254`); supports federation to non-Azure workloads via Workload Identity |
| Azure / Kubernetes | **Workload Identity (AKS)** | Federated identity credential maps a K8s ServiceAccount to an Entra ID app/managed identity via OIDC |
| GCP | **Workload Identity** | GKE ServiceAccount → IAM ServiceAccount via OIDC token exchange; no key files |
| GCP / external | **Workload Identity Federation** | External OIDC issuer (GitHub Actions, CI/CD, etc.) presents a token; GCP exchanges for a short-lived access token bound to an IAM ServiceAccount |
| Multi-cloud | **SPIFFE / SPIRE** | Open standard for workload identity, dominant in service-mesh ecosystems (Istio, Linkerd) |

Threats and mitigations specific to workload identity:

- **Trust policy too broad.** AWS IRSA trust policy with `sub: "system:serviceaccount:*:*"` accepts any namespace's ServiceAccount. Always scope to specific namespace and ServiceAccount.
- **Federation `sub` claim wildcards.** GitHub Actions OIDC federation with trust policy allowing any repository's workflow → any workflow in any forked repo can assume the role. Scope to specific `repository:owner/name:ref:refs/heads/main`. For full CI/CD-side treatment of OIDC federation from GitHub Actions / GitLab to cloud, see `cicd-overview.md` and `build-environment-threats.md`.
- **Cross-account workload identity.** A pod in cluster A federating to a role in account B without explicit conditions becomes a cross-account escalation path.
- **Default-mounted SA tokens.** Even with IRSA, the default-mounted in-cluster token can still talk to the K8s API. Set `automountServiceAccountToken: false` on pods that don't need it.
- **Token-issuer compromise.** OIDC issuer compromise = ability to issue tokens for any subject. Storm-0558 was, in essence, an issuer compromise.

For service-mesh workload identity (SPIFFE/SPIRE, Istio identities), see `cloud-data-network-mesh.md` §3.

**Attestation-as-identity (TEE workloads).** Where the IAM-asserted identity is insufficient — typically when the cloud-provider operator is in the threat model — workload identity can be cryptographically anchored to a TEE attestation result rather than to a long-lived role or service-account token. AWS KMS exposes `kms:RecipientAttestation:*` condition keys that gate key release on a Nitro Enclave's signed attestation document; Azure Attestation and Google Confidential Space provide equivalent patterns. The workload's identity becomes *"the workload that produced this attestation, with this measurement, inside this TEE"* — not *"the principal that holds this token"*. See `confidential-computing-and-tees.md` §§3-4. <!-- Audited 2026-05-25: attestation-as-identity cross-reference added per GitHub feature request #4. -->

---

## 4. The Instance Metadata Service (IMDS) and SSRF

The IMDS endpoint at `169.254.169.254` (AWS, Azure, GCP all use the same link-local IP) delivers credentials and metadata to workloads on a VM. It is one of the most-abused features in cloud history.

The Capital One pattern (2019):

1. WAF on an EC2 instance had an SSRF vulnerability that let attackers control the URL it fetched.
2. Attacker pointed the SSRF at `http://169.254.169.254/latest/meta-data/iam/security-credentials/`.
3. The IMDS returned the IAM role's STS credentials (AWS-issued).
4. The role (`ISRM-WAF-Role`) had broad S3 read access.
5. Attacker used the credentials to list and download S3 buckets — 100M+ records.

**IMDSv1 vs IMDSv2 (AWS).** IMDSv1 responds to any HTTP request from the local network without authentication. IMDSv2 requires a session token obtained via a `PUT /latest/api/token` call with a `X-aws-ec2-metadata-token-ttl-seconds` header — a request type most SSRF primitives can't perform. AWS recommends **IMDSv2 required** on every instance; tracked centrally via launch-template settings, control via SCPs and AWS Config rules.

Equivalent threat surfaces on Azure and GCP:

- **Azure IMDS**: similar endpoint; mitigation is `Metadata: true` header requirement (already required by Azure).
- **GCP metadata**: requires `Metadata-Flavor: Google` header, defending against simple SSRF.

Container-side equivalents:

- **Kubernetes pods reaching IMDS**. Pods in non-host networking can reach `169.254.169.254` unless NetworkPolicy blocks it. Block egress to 169.254.169.254/32 from pods that don't need workload-identity credentials. (Use Cilium FQDN policies or Calico NetworkPolicy.)
- **EKS-specific**: configure the IMDS hop limit to 1 so pods can't reach IMDS via the node (they use IRSA instead).

The Capital One incident remains the canonical cloud-IAM SSRF case study; see `cloud-incident-case-studies.md` §1.

---

## 5. Cross-account and federated-identity threats

For OAuth 2.0 / OIDC federated-identity threats (mix-up attacks, redirect-URI manipulation, audience confusion, JWT validation per RFC 8725, refresh-token theft) on the API-layer side, see `oauth2-and-oidc-threats.md`. Federation between an external OIDC issuer (e.g. GitHub Actions) and a cloud IAM trust policy combines both files.

Cloud-native systems typically span accounts/subscriptions/projects, often dozens for a large org. Cross-account/-subscription access is essential. The trust policies that enable it are an attack surface.

Patterns to threat-model:

- **Cross-account role assumption.** Account A trusts Account B for read access to a bucket. If Account B's account ID changes ownership, the trust is now with an unknown party. Mitigate with `aws:SourceOrgID` conditions (post-2021 feature).
- **External vendor roles.** Third-party SaaS integrations require cross-account roles. Use `sts:ExternalId` to defeat confused deputy (`§7`).
- **Federation hub-spoke.** SAML or OIDC federation from a central IdP to many cloud accounts. Compromise of the IdP = control of every account. (Okta 2023 incidents.)
- **Golden SAML.** Attacker who controls the SAML IdP signing key can issue valid assertions for any user, any group, any account.
- **Cross-region replication of credentials.** S3 cross-region replication, EBS snapshot sharing — sometimes cross trust boundaries silently.
- **Resource-based policies with wildcard principal.** S3 bucket policy `Principal: "*"` makes the bucket publicly accessible regardless of identity policies on consumers' side.

Federated identity threats specifically:

- **SAML signing-key compromise.** Adversary controls the IdP; forges assertions. Sigstore-style transparency logs are emerging but not yet ubiquitous for SAML.
- **OIDC signing-key compromise.** Storm-0558 was exactly this. See `cloud-incident-case-studies.md` §5.
- **`sub` claim manipulation.** Federated trust policies that match on `sub` claims must validate the issuer; missing issuer validation allows any IdP that issues tokens to assume.
- **Audience claim missing.** OIDC tokens without explicit `aud` validation can be replayed across services.

---

## 6. Token theft, token forgery, session abuse

Short-lived tokens (STS credentials, OAuth access tokens, OIDC ID tokens, SAML assertions, Kubernetes ServiceAccount JWTs) are the contemporary credential model. Their threat surface is different from passwords.

- **Token theft from environment / memory / log.** Token in env var → process compromise = token theft. Logged tokens in CloudTrail or App Insights = persistent disclosure. Token in browser localStorage = XSS-stealable.
- **Token theft from intermediaries.** OAuth flows that pass tokens through redirect URIs vulnerable to open-redirect; tokens in Referer headers; tokens in network mirrors.
- **Infostealer-extracted tokens.** Browser cookie databases, MSAL token caches, AWS CLI cache (`~/.aws/cli/cache/`), kubeconfig — all stored on disk. Infostealer malware extracts them. (Snowflake 2024 was credentials and tokens from infostealer logs.)
- **Token replay.** Token used from a different IP / device than originally issued. Detection requires session-binding (mTLS, DPoP, device-bound tokens) and IP/device anomaly detection.
- **Refresh-token theft.** Long-lived refresh tokens that survive token rotation. Steal once, use forever. Mitigate with refresh-token rotation and revocation tracking.
- **Token forgery via signing-key compromise.** Storm-0558 acquired a Microsoft MSA consumer signing key; forged tokens for Azure AD enterprise mail in 25+ organisations. Microsoft did not detect for ~30 days. Lessons in the CSRB report (20 March 2024): automated key rotation, customer-accessible audit logs, public root-cause-analysis standard. <!-- Audited 2026-05-20: CSRB final-report date corrected to 20 March 2024. -->

Mitigations:

- Short token lifetimes (15 min – 1 hour).
- Refresh-token rotation with reuse detection.
- Audience-bound tokens.
- mTLS or DPoP token binding for high-sensitivity APIs.
- Detection on geographic anomalies, impossible travel, new device/browser signals.

For full Storm-0558 treatment, see `cloud-incident-case-studies.md` §5.

---

## 7. Confused deputy

The classic deputy pattern: service A (deputy) holds credentials that let it act on service B; service A is called by clients who specify what to do; a malicious client tricks A into acting against B on their behalf. Cloud-specific:

- **S3 cross-account bucket access.** Vendor's SaaS reaches into your S3 bucket. Vendor's other customers reach into the vendor's role, which reaches into your bucket. Mitigation: `sts:ExternalId` condition on the trust policy. The vendor passes the externalId; if a different vendor customer presents the wrong externalId, the trust fails.
- **AWS Service confused deputy.** AWS services calling other AWS services on your behalf (CloudWatch → SNS, Config → S3). Recent AWS guidance (2023) recommends `aws:SourceAccount` and `aws:SourceArn` conditions to bind the call to your own account. Without them, a service might be tricked by another tenant.
- **OAuth-flow confused deputy.** OAuth app with permissions to read user mail; the app reads any user's mail because the access-token validation is missing.

Always require ExternalId or SourceArn conditions on cross-tenant trust policies. AWS publishes the *Confused Deputy Prevention* guidance for each service that needs it.

---

## 8. STRIDE on IAM

The IAM system itself is a service that STRIDE applies to.

| STRIDE | Threats on the IAM control plane |
|---|---|
| **Spoofing** | Forged tokens; assumed roles; SAML/OIDC forgery; impersonation; password reuse |
| **Tampering** | Unauthorised policy modification; SCP bypass; permission boundary removal; trust-policy widening |
| **Repudiation** | Logging disabled (T1562.008); CloudTrail bypassed; sub-second log gaps; misattributed actions where many users share a role |
| **Information disclosure** | Listing permissions / policies / roles / users by an unauthorised viewer; reading SAML metadata; finding credentials in code / files |
| **Denial of service** | Account-takeover lockouts; quota exhaustion via key rotation; password-policy abuse |
| **Elevation of privilege** | Privilege escalation paths via `iam:PassRole`, `iam:CreatePolicyVersion`, `iam:AttachRolePolicy`, `sts:AssumeRole`, group membership manipulation, role chaining |

The well-known *AWS IAM privilege escalation paths* (catalogued by Rhino Security Labs in 2018; updated continuously) enumerate 20+ specific paths. Use them as an attack-tree under EoP.

---

## 9. Detection and continuous validation

IAM threats are continuous — every new role, every modified policy, every new SaaS integration introduces fresh risk. Detection must be continuous.

- **CloudTrail / Azure Activity Logs / Cloud Audit Logs.** Enable across all accounts, all regions, with multi-region trail, log-file-validation, log-file-integrity. Forward to a central SIEM.
- **AWS GuardDuty / Azure Defender for Cloud / GCP SCC.** Provider-native anomaly detection for IAM behaviour.
- **AWS Access Analyzer Unused Access, External Access, Custom Policy Checks.** Continuously identifies excessive, unused, or externally accessible permissions.
- **Azure Identity Governance + PIM.** Privileged Identity Management for just-in-time elevation.
- **GCP Recommender + Policy Intelligence.** Recommends least-privilege rewrites of existing policies.
- **Third-party CSPMs** (Wiz, Orca, Lacework, Prisma Cloud, Datadog CSM): cross-cloud IAM exposure analysis.
- **Open-source tools**: Cloudsplaining, Prowler, ScoutSuite, PMapper for IAM graph analysis.

Validate periodically that:

- No IAM user has a console password without MFA.
- No role has a trust policy with `Principal: "*"` without conditions.
- No production deployment uses an admin role.
- No long-lived keys exist for users that have OIDC federation available.
- All roles assumed in the last 90 days have valid business need; unused roles are deactivated.

For broader continuous validation (drift, baseline conformance), see `cloud-native-mitigations.md` §7.

---

## 10. Cross-references and live sources

- For STRIDE foundations, see `stride.md`.
- For Aucsmith personas extended with cloud-attack groups (UNC5537, Storm-0558, Scattered Spider), see `attackers-and-assets.md` and `mitre-attack-cloud-and-containers.md` §5.
- For cluster-internal identity (ServiceAccounts, RBAC), see `kubernetes-threats.md` §7.
- For data-side IAM threats (KMS key policies, bucket policies), see `cloud-data-network-mesh.md` §§1-2.
- For incidents: Capital One 2019, Storm-0558 2023, Snowflake 2024 — see `cloud-incident-case-studies.md`.
- For Zero Trust as the formal articulation of identity-as-perimeter, see `cloud-native-mitigations.md` §1.
- For compliance overlays (ISM, Essential Eight, CSA CCM, PCI v4), see `requirements-cookbook.md`.

Live sources to fetch:

- AWS IAM documentation and IAM Best Practices.
- Azure RBAC documentation and Entra ID Security documentation.
- Google Cloud IAM and Workload Identity Federation documentation.
- NIST SP 800-207 (Zero Trust Architecture) and SP 800-207A (Cloud-Native Zero Trust, September 2023).
- CSRB *Review of the Summer 2023 Microsoft Exchange Online Intrusion* (20 March 2024).
- ATT&CK Identity Provider sub-matrix.

[Gap — provider-internal cross-tenant CVEs (e.g. AWS confused-deputy issues fixed by AWS in 2022–2024, Azure Cosmos DB ChaosDB) are point-in-time and only partially public. For current state, monitor AWS Security Bulletins, Azure Security Advisories, GCP Security Bulletins; this skill does not enumerate them.]
