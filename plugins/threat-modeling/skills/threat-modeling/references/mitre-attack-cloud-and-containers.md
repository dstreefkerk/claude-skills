# MITRE ATT&CK for Cloud and Containers

> Source: MITRE ATT&CK Enterprise — Cloud matrix (`attack.mitre.org/matrices/enterprise/cloud/`) and Containers matrix (`attack.mitre.org/matrices/enterprise/containers/`). Retrieved May 2026; re-verified September 2026. Captured against the **v19 framework state** (v19 released 28 April 2026; current published release **v19.2**, an agile minor update to Groups and Software with no tactic or technique-structure changes; no v20 as of 16 September 2026). The v19 split of Defense Evasion into Stealth and Defense Impairment stands — Enterprise matrix has 15 tactics, Cloud sub-matrix 12. ATT&CK evolves continuously, so use this file to orient the reader and `attack.mitre.org` as the authoritative live source. Compare ATLAS (`mitre-atlas.md`) for the AI/ML equivalent and CAPEC / OWASP Top Ten (`attack-libraries.md`) for general application security. <!-- Audited 2026-05-20: updated framework version from v17.x to v19 per attack.mitre.org, retrieved 2026-05-20. --> <!-- Audited 2026-09-16: current release confirmed as v19.2 (agile release; tactic list unchanged) per attack.mitre.org/resources/versions/, retrieved 2026-09-16. -->

ATT&CK is an adversary-centric catalogue of tactics (the *why* — the attacker's goal at each stage) and techniques (the *how* — the way the goal is achieved), supported by sub-techniques, mitigations, detections, software, and groups. The Cloud and Containers matrices apply the ATT&CK structure to cloud-provider environments (IaaS, SaaS, Identity Provider, Office Suite) and to containerised workloads (typically orchestrated by Kubernetes). Use them as the **adversary lens** in cloud-native threat modelling — the equivalent of how `attack-libraries.md` recommends CAPEC for general application security.

**Sibling: ATT&CK for ICS.** For OT / industrial control / SCADA / plant / refinery / utility / substation / building automation systems, MITRE maintains a separate **ATT&CK for ICS matrix** with 12 tactics — including two unique to ICS: *Inhibit Response Function* (TA0107) and *Impair Process Control* (TA0106). The Cloud / Containers matrices below do not cover OT-specific adversary behaviour. Route OT engagements through `ot-ics-iot-threats.md` §4 first. <!-- Audited 2026-05-25: ICS matrix cross-reference added per GitHub feature request #3. -->

## Table of contents

1. ATT&CK structure recap and what's in each matrix
2. The Cloud matrix — full tactic list and major techniques
3. The Containers matrix — full tactic list and major techniques
4. Cloud platform sub-matrices (IaaS, Identity Provider, SaaS, Office Suite)
5. Named adversary groups relevant to cloud and containers
6. How to use ATT&CK in a threat-modelling session
7. ATT&CK Cloud vs Microsoft Threat Matrix for Kubernetes vs OWASP K8s Top Ten
8. Caveats and currency

---

## 1. ATT&CK structure recap and what's in each matrix

ATT&CK Enterprise is a family of matrices that share tactic columns but populate different techniques per platform. The Cloud matrix and the Containers matrix are two of those platforms; the structure is identical to ATT&CK for Windows, Linux, or macOS.

- **Tactics** = the adversary's goal at each stage (the matrix columns), each carrying a `TA0000` ID.
- **Techniques** = how the goal is achieved (the cells), each carrying a `T0000` ID.
- **Sub-techniques** = more specific variants of a technique, IDs like `T1078.004`.
- **Mitigations** and **Detections** = defensive countermeasures and indicators per technique.
- **Software** and **Groups** = real-world malware/tools and named threat actors that use the techniques.

Three uses for a threat modeller:

1. **As an elicitation lens.** Walk every tactic and ask *"how could an adversary achieve this against our system?"* (`§6`, Pattern A).
2. **As an attack-chain construction tool.** Pick an Impact and work backwards through tactics (`§6`, Pattern B).
3. **As a control-coverage map.** Map your existing defences to techniques; gaps fall out (`§6`, Pattern C).

For each technique on ATT&CK's website, the `Procedure Examples`, `Mitigations`, and `Detection` sections are particularly useful when writing your threat-model report.

---

## 2. The Cloud matrix — full tactic list and major techniques

Tactic IDs `TA*` in order. Numbers below the line are common technique counts retrieved May 2026; the canonical current numbers are on `attack.mitre.org`.

| ID | Tactic | What the adversary is trying to achieve |
|---|---|---|
| TA0001 | **Initial Access** | Get into the cloud environment (valid accounts, exploiting public-facing apps, drive-by, trusted relationship, supply chain) |
| TA0002 | **Execution** | Run adversary-controlled code or commands (cloud APIs, serverless functions, container deployment, scheduled tasks) |
| TA0003 | **Persistence** | Maintain access (account manipulation, additional credentials, additional roles, IAM persistence) |
| TA0004 | **Privilege Escalation** | Gain higher-level permissions (role chaining, policy modification, abuse of elevation control mechanisms) |
| TA0005 | **Stealth** | Avoid detection (new in ATT&CK v19, 28 April 2026; carved out of the former Defense Evasion tactic — disable logging, modify cloud audit configuration, hide artefacts) |
| TA0112 | **Defense Impairment** | Disable or modify defensive tools, audit logging, or alerting (new in ATT&CK v19, 28 April 2026; the other half of the former Defense Evasion tactic) |
| TA0006 | **Credential Access** | Obtain credentials (steal application tokens, brute force, password policy abuse, unsecured credentials) |
| TA0007 | **Discovery** | Learn about the environment (cloud service discovery, account discovery, permissions enumeration) |
| TA0008 | **Lateral Movement** | Move between resources, accounts, and services (alternate authentication material, remote services, internal spear-phishing) |
| TA0009 | **Collection** | Gather data of interest (data from information repositories, cloud storage, email, screen capture) |
| TA0010 | **Exfiltration** | Get data out (over web service, over cloud storage, scheduled transfer) |
| TA0040 | **Impact** | Achieve the goal (data destruction, encryption, defacement, resource hijacking, account access removal, financial theft) |

### Notable techniques to know by name

Recognition matters more than memorisation. ATT&CK numbers persist across framework versions; quote them in threat-model reports.

| ID | Technique | Tactic | Why it matters in cloud |
|---|---|---|---|
| T1078 | **Valid Accounts** (Cloud Accounts T1078.004; Default Accounts T1078.001) | Initial Access, Persistence, Privilege Escalation, Stealth | The dominant initial-access vector in 2024–2025 reports (Mandiant M-Trends, Verizon DBIR); the 2026 editions of both rank vulnerability exploitation first with stolen credentials a close second. Includes credentials phished, leaked, sold, infostealer-extracted. |
| T1190 | **Exploit Public-Facing Application** | Initial Access | Capital One 2019; Log4Shell 2021. SSRF, RCE, deserialisation. |
| T1199 | **Trusted Relationship** | Initial Access | Compromise of a third-party with access (SolarWinds 2020; Okta 2023). |
| T1195 | **Supply Chain Compromise** | Initial Access | XZ Utils 2024; CodeCov 2021. |
| T1098 | **Account Manipulation** (Additional Cloud Roles T1098.003; Additional Email Delegate Permissions T1098.002) | Persistence | Adding a role/policy to a compromised account so re-entry survives password rotation. |
| T1136 | **Create Account** (Cloud Account T1136.003) | Persistence | Adversary creates a new IAM user / service account with minimal scrutiny. |
| T1068 | **Exploitation for Privilege Escalation** | Privilege Escalation | Container escapes (CVE-2022-0185, CVE-2024-21626 "leaky vessels"), kernel exploits. |
| T1548 | **Abuse Elevation Control Mechanism** (e.g. Setuid/Setgid; sudo) | Privilege Escalation | Privileged-container abuse; `hostPath` mount-then-chroot. |
| T1562 | **Impair Defenses** (Disable Cloud Logs T1562.008; Disable or Modify Cloud Firewall T1562.007) | Stealth / Defense Impairment | Turn off CloudTrail, GuardDuty, or VPC Flow Logs to operate quietly. |
| T1552 | **Unsecured Credentials** (Cloud Instance Metadata API T1552.005; Credentials in Files T1552.001) | Credential Access | IMDS SSRF (Capital One); secrets in CI/CD; `~/.aws/credentials` exfil. |
| T1528 | **Steal Application Access Token** | Credential Access | OAuth token theft, Microsoft Graph token misuse, Storm-0558 token forgery. |
| T1606 | **Forge Web Credentials** (SAML Tokens T1606.002; Web Cookies T1606.001) | Credential Access | Golden SAML; Storm-0558 (signing-key forgery). |
| T1538 | **Cloud Service Dashboard** | Discovery | Console reconnaissance of services, identities, and configuration. |
| T1580 | **Cloud Infrastructure Discovery** | Discovery | Listing buckets, instances, databases, security groups. |
| T1087 | **Account Discovery** (Cloud Account T1087.004) | Discovery | Enumerating IAM users, roles, groups, service accounts. |
| T1069 | **Permission Groups Discovery** (Cloud Groups T1069.003) | Discovery | Enumerating policies, RBAC bindings. |
| T1550 | **Use Alternate Authentication Material** (Application Access Token T1550.001; Web Session Cookie T1550.004) | Lateral Movement, Stealth | Pass-the-token, session-cookie replay. <!-- Audited 2026-05-20: Defense Evasion → Stealth per ATT&CK v19. --> |
| T1530 | **Data from Cloud Storage** | Collection | S3/blob/object-storage data theft (most-common cloud-data exfiltration pattern). |
| T1213 | **Data from Information Repositories** (Confluence T1213.001; SharePoint T1213.002; Code Repositories T1213.003; Customer Relationship Management Software T1213.004) | Collection | Phished/credential-stuffed access into wikis, SCMs, CRMs. |
| T1567 | **Exfiltration Over Web Service** (Exfiltration to Cloud Storage T1567.002; Exfiltration to Code Repository T1567.001) | Exfiltration | Attacker-controlled cloud storage as exfil destination — looks like normal cloud traffic. |
| T1485 | **Data Destruction** | Impact | Bucket deletion, snapshot deletion, ransomware-on-cloud. |
| T1486 | **Data Encrypted for Impact** | Impact | Ransomware on cloud storage. |
| T1496 | **Resource Hijacking** (Compute Hijacking T1496.001) | Impact | Cryptojacking; the most common automated post-compromise impact in cloud. |
| T1531 | **Account Access Removal** | Impact | Adversary disables the legitimate admin to extend dwell time. |

ATT&CK structure note: tactics order on the matrix is a typical attack flow, not a strict sequence; many incidents skip stages or revisit them. Pattern B (`§6`) explicitly works backwards through tactics.

---

## 3. The Containers matrix — full tactic list and major techniques

Tactic IDs `TA*` in order. The Containers matrix is narrower than Cloud — many tactics have only a few container-specific techniques and rely on Linux/Cloud techniques for the rest of the kill chain.

| ID | Tactic | What the adversary is trying to achieve |
|---|---|---|
| TA0001 | **Initial Access** | Get into the containerised environment |
| TA0002 | **Execution** | Run adversary code in a container or cluster |
| TA0003 | **Persistence** | Survive image rebuilds, pod restarts, and node replacement |
| TA0004 | **Privilege Escalation** | Escape from a container, gain cluster-admin, gain node root |
| TA0005 | **Stealth** | Hide containers, manipulate logs, evade runtime detection |
| TA0112 | **Defense Impairment** | Disable runtime tooling (Falco, EDR, admission control) |
| TA0006 | **Credential Access** | Obtain service-account tokens, kubeconfigs, registry credentials |
| TA0007 | **Discovery** | Enumerate containers, namespaces, RBAC, network policies |
| TA0008 | **Lateral Movement** | Move pod-to-pod, pod-to-node, pod-to-cloud |
| TA0040 | **Impact** | Resource hijack, data destruction, denial of service in the cluster |

(There is no Containers tactic for *Collection* or *Exfiltration* — those come from Cloud or Linux matrices when the adversary continues the chain.)

### Notable techniques to know by name

| ID | Technique | Tactic | Why it matters in containers |
|---|---|---|---|
| T1190 | **Exploit Public-Facing Application** | Initial Access | The classic web-app-in-a-pod initial entry. |
| T1525 | **Implant Internal Image** | Persistence | Modify an internal base image so subsequent builds inherit the backdoor. |
| T1059 | **Command and Scripting Interpreter** | Execution | `kubectl exec`, shell in pod, container exec. |
| T1610 | **Deploy Container** | Execution | Adversary deploys their own pod (often `crictl run`, `docker run`, `kubectl run`) to execute payloads with desired privileges. |
| T1613 | **Container and Resource Discovery** | Discovery | `kubectl get` enumeration. |
| T1611 | **Escape to Host** | Privilege Escalation | Container-to-node breakout via `privileged`, `hostPID`, `hostNetwork`, `hostPath`, capabilities, CVE-2024-21626 ("leaky vessels"), CVE-2022-0492. |
| T1496 | **Resource Hijacking** | Impact | Cryptojacking in pods. |
| T1068 | **Exploitation for Privilege Escalation** | Privilege Escalation | Kernel and runtime exploits to escape. |
| T1133 | **External Remote Services** | Persistence, Initial Access | Exposed kubelet, dashboard, etcd, or Docker socket. |
| T1685 | **Disable or Modify Tools** | Defense Impairment | Falco/Tetragon termination, audit-log disablement. |
| T1552 | **Unsecured Credentials** | Credential Access | Service-account tokens in default mount; secrets in environment variables. |
| T1550 | **Use Alternate Authentication Material** | Lateral Movement | Mounted SA token → API server → cluster-wide actions. |
| T1485 | **Data Destruction** | Impact | Volume deletion, etcd corruption, PVC removal. |

The containers matrix should be read together with `kubernetes-threats.md` (Microsoft's Threat Matrix for Kubernetes), which is more granular for K8s-specific techniques (e.g. *Malicious admission controller*, *Writable hostPath mount*).

---

## 4. Cloud platform sub-matrices

ATT&CK's Cloud matrix is further partitioned by platform. Use whichever applies to your environment.

| Sub-matrix | Platform examples | What's distinctive |
|---|---|---|
| **IaaS** | AWS, Azure, GCP, Alibaba, OCI | Compute, storage, network, IAM at the infrastructure level. Most cross-platform IaaS techniques live here. |
| **Identity Provider** | Microsoft Entra ID (formerly Azure AD), Okta, Google Cloud Identity, AWS IAM Identity Center | Federation, SSO, MFA bypass, token forgery, SAML and OIDC flows. |
| **SaaS** | Salesforce, ServiceNow, Slack, Snowflake, Workday, Dropbox | API-driven app access, OAuth scope abuse, data residing in third-party SaaS. |
| **Office Suite** | Microsoft 365, Google Workspace | Email (TA0009 / TA0010), Teams/Drive collection, mailbox-rule persistence, delegated mailbox abuse. |

Plus several Linux/Windows-specific techniques that apply when the adversary lands on a managed VM or container — that part of the kill chain remains the Linux/Windows/macOS matrices, not Cloud.

---

## 5. Named adversary groups relevant to cloud and containers

ATT&CK's Groups database (`attack.mitre.org/groups/`) is the contemporary equivalent of Aucsmith's eight personas (`attackers-and-assets.md` App A). For cloud-native threat models, the following named groups are commonly referenced in 2023–2025 incident reporting. Use them as concrete realisations of attacker types when building attacker-centric narratives.

| Group / alias | Tracker | Notable cloud-native activity |
|---|---|---|
| **APT29** (Cozy Bear, UNC2452, Midnight Blizzard) | G0016 | SolarWinds 2020; Microsoft 2024 source-code theft via password spray to a legacy test account |
| **Storm-0558** (Microsoft tracking name) | n/a in ATT&CK as of v19.2 | MSA signing-key forgery; cross-tenant token forgery against M365; see `cloud-incident-case-studies.md` |
| **Scattered Spider** / **Octo Tempest** / **UNC3944** | G1015 | MGM 2023; Caesars 2023; social-engineering of help desks; Okta-targeting |
| **UNC5537** (Mandiant tracking) | n/a in ATT&CK | Snowflake customer-credential mass-exfiltration 2024 |
| **TeamTNT** | G0139 | Container cryptojacking, kubelet abuse, K8s API server abuse |
| **Hildegard** (TeamTNT-attributed campaign) | S0601 | Kubernetes attack with cryptojacking impact |
| **Kinsing** | S0599 | Container/cloud cryptojacking; opportunistic Log4Shell exploitation |
| **APT41** | G0096 | Cloud-aware espionage with supply-chain habits |
| **Lapsus$** | G1004 | Credential-driven SaaS/IdP intrusion (Okta 2022; Microsoft 2022) |

These should be cited in attacker-centric sections of a threat model the same way Aucsmith's *Vandal* or *Spy* are cited in software-centric work that needs an attacker dimension. The ATT&CK Groups page is updated more frequently than this skill — treat it as authoritative for current activity. *(See `attackers-and-assets.md` cross-reference.)*

---

## 6. How to use ATT&CK in a threat-modelling session

Three usage patterns map onto the patterns in `mitre-atlas.md` §4.

### Pattern A — Matrix walk

Walk every tactic column left to right. For each tactic, ask *"how could an adversary achieve this in our system?"* List 2–5 plausible techniques per tactic, by ID. Output: a threat list keyed by ATT&CK technique. Best for novel architectures and first-time cloud-native threat models. *(Compare STRIDE-per-Element in `stride.md` §3.)*

### Pattern B — Attack-chain construction

Pick a target Impact (e.g. T1485 *Data Destruction* of customer database). Work backwards: what Collection would precede it (T1530)? Which Lateral Movement (T1550)? Which Credential Access (T1552)? Which Initial Access (T1190 vs T1078 vs T1199)? Output: a sequence of techniques that translates directly to detection rules and prevention controls. Best for high-value flows. *(Closest analogue: `attack-trees.md`.)*

### Pattern C — Coverage assessment

For mature programmes. Map every existing control (preventive and detective) to ATT&CK technique IDs. Gaps become explicit. MITRE's ATT&CK Navigator (`mitre-attack.github.io/attack-navigator/`) supports exportable layers in JSON / Excel / SVG and is the canonical tool. Run this annually and against major architectural changes. *(See `processing-and-validation.md` §11 on validation.)*

For most teams new to cloud-native threat modelling, Pattern A first pass and Pattern B on follow-up is the same recommendation as `mitre-atlas.md`.

---

## 7. ATT&CK Cloud vs Microsoft Threat Matrix for Kubernetes vs OWASP K8s Top Ten

Three frameworks overlap; use them together rather than choosing one.

| Framework | Stance | Best for | This skill's reference |
|---|---|---|---|
| **ATT&CK Cloud / Containers** | Adversary-centric TTP catalogue, broad coverage | Threat modelling, detection engineering, red teaming, attack-chain narrative | This file |
| **Microsoft Threat Matrix for Kubernetes** | Adversary-centric TTPs, K8s-specific granularity | Kubernetes-specific design review, cluster hardening | `kubernetes-threats.md` §2 |
| **OWASP Kubernetes Top Ten** | Developer/operator-centric vulnerability list | Code review, K8s manifest review, training, awareness | `kubernetes-threats.md` §3 |

The same threat often appears in two or three frameworks under different framings — *"compromised image in registry"* (Microsoft) is *Supply Chain Compromise: Compromise Software Supply Chain* (ATT&CK T1195.002) is *K01: Insecure Workload Configurations* (OWASP, in part). Cite all the IDs in your threat-model report; downstream tools (SIEM rules, EDR detections, compliance mappings) often key off whichever framework is loaded.

For AI/ML-system threat modelling, use the same logic with ATLAS / OWASP LLM Top 10 / NIST AI RMF (`mitre-atlas.md` §6).

---

## 8. Caveats and currency

The framework evolves continuously. The Cloud matrix has been substantially reorganised since 2021 (split into IaaS, Identity Provider, SaaS, and Office Suite sub-matrices); the Containers matrix has had techniques added (T1611 *Escape to Host*, T1613 *Container and Resource Discovery*) at every major release. The largest recent change is the **v19 split of Defense Evasion into Stealth (TA0005) and Defense Impairment (TA0112)** on 28 April 2026; technique mappings have been redistributed across the two new tactics. Re-fetch `attack.mitre.org` quarterly when this file's content is being applied to a high-stakes threat model. <!-- Audited 2026-05-20: noted ATT&CK v19 tactic split. -->

Tactic IDs and technique IDs persist across framework versions even when names change — quote IDs in threat-model reports, not just titles. Sub-technique identifiers (`T0000.000`) are useful for precision but unstable in early releases of new content.

The matrices do not cover **AI/ML-system attacks** (see `mitre-atlas.md`), **physical attacks** (see ATT&CK ICS), or **mobile** (see ATT&CK Mobile). Pure data-only attacks against SaaS where no adversary code runs may not have a clean ATT&CK fit — fall back to STRIDE.

[Gap — ATT&CK tactic counts and technique counts retrieved from `attack.mitre.org` May 2026 are point-in-time. Recent additions covering container-runtime escapes from 2024 ("leaky vessels" family) and 2025 Kubernetes API-server CVEs may be in newer versions. Use the live matrix for authoritative current coverage.]
