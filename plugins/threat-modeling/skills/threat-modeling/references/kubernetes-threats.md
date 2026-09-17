# Kubernetes Threats

> Sources: Microsoft Threat Matrix for Kubernetes (Microsoft Defender for Cloud, current version at `microsoft.github.io/Threat-Matrix-for-Kubernetes/`, retrieved May 2026); OWASP Kubernetes Top Ten (2025 edition, `kubernetes-top10.owasp.org`); CIS Kubernetes Benchmark v2.0.1 (CIS, retrieved 2026-09-16); NIST SP 800-190 *Application Container Security Guide* (NIST, September 2017); Kubernetes documentation (`kubernetes.io/docs`, current); MITRE ATT&CK Containers matrix v19.2 (`mitre-attack-cloud-and-containers.md` §3). <!-- Audited 2026-05-20: CIS Kubernetes Benchmark updated v1.10 → v2.0.0 per cisecurity.org/benchmark/kubernetes, retrieved 2026-05-20. ATT&CK version noted as v19. --> <!-- Audited 2026-09-16: CIS Kubernetes Benchmark v2.0.0 → v2.0.1 (generic vendor-neutral benchmark; the distribution-specific EKS/AKS/GKE/OKE/OpenShift benchmarks are separately at v2.0.0) per cisecurity.org/benchmark/kubernetes, retrieved 2026-09-16. OWASP Kubernetes Top Ten 2025 edition confirmed current and verbatim list aligned to canonical wording at kubernetes-top10.owasp.org (owasp.org/www-project-kubernetes-top-ten/ now redirects there). ATT&CK v19.2. -->

Kubernetes earns its own reference because the cluster has a control plane, a data plane, a policy plane (RBAC, NetworkPolicy, admission), and an identity plane (service accounts, workload identity) — and threats route differently through each. This file enumerates the threat surface, names the controls, and connects to the relevant adversary frameworks.

## Table of contents

1. Why Kubernetes needs its own threat model
2. Microsoft Threat Matrix for Kubernetes — verbatim
3. OWASP Kubernetes Top Ten — verbatim
4. CIS Kubernetes Benchmark — control families
5. NIST SP 800-190 — control categories for containers
6. Cluster components as DFD elements
7. RBAC — the most-misused control in Kubernetes
8. Pod-level threats (privileged, hostPath, hostNetwork, capabilities, securityContext)
9. Network policy, admission control, secrets
10. Cluster-to-cloud lateral movement
11. Cross-references and live sources

---

## 1. Why Kubernetes needs its own threat model

Kubernetes is the dominant container orchestrator in cloud environments. A single cluster typically has:

- **A control plane** of one or more API servers, an etcd cluster, a scheduler, a controller manager, a cloud-controller manager. Compromise of any of these reaches every workload.
- **A data plane** of nodes (each running a kubelet, a container runtime, kube-proxy) and pods (each potentially running multiple containers and sidecars).
- **A policy plane** of RBAC, NetworkPolicy, PodSecurity, admission webhooks, OPA/Gatekeeper or Kyverno policies.
- **An identity plane** of ServiceAccounts (with mounted tokens by default), workload-identity bindings to cloud IAM, and impersonation chains.

The Shostack-era `domain-web-cloud.md` covers tenant-vs-provider trust boundaries but pre-dates Kubernetes as a production-default. Apply STRIDE per component (`§6` below) and use the Microsoft Threat Matrix as the elicitation lens.

The CNCF Cloud Native Security Whitepaper v2 (2022) divides the K8s lifecycle into *Develop → Distribute → Deploy → Runtime*. Many K8s threats reach back to the *Distribute* phase — see `container-supply-chain.md` for image and registry threats; this file focuses on the cluster.

---

## 2. Microsoft Threat Matrix for Kubernetes — verbatim

Microsoft maintains an ATT&CK-styled matrix specifically for Kubernetes (originally published 2020, refactored under `microsoft.github.io/Threat-Matrix-for-Kubernetes/` and the GitHub repository `microsoft/Threat-Matrix-for-Kubernetes`). It is the most-granular K8s-specific adversary catalogue and is referenced in Microsoft Defender for Cloud's K8s alerts. Capture the techniques *verbatim* in a threat-model report so detection-engineering teams can pivot directly.

### Initial Access
- Using cloud credentials
- Compromised image in registry
- Kubeconfig file
- Application vulnerability
- Exposed sensitive interfaces

### Execution
- Exec into container
- Bash/cmd inside container
- New container
- Application exploit (RCE)
- SSH server running inside container
- Sidecar injection

### Persistence
- Backdoor container
- Writable hostPath mount
- Kubernetes CronJob
- Malicious admission controller
- Container service account
- Static pods

### Privilege Escalation
- Privileged container
- Cluster-admin binding
- Writable hostPath mount
- Access cloud resources

### Defense Evasion
- Clear container logs
- Delete Kubernetes events
- Pod or container name similarity
- Connect from proxy server

### Credential Access
- List Kubernetes secrets
- Mount service principal
- Container service account
- Application credentials in configuration files
- Access managed identity credentials
- Malicious admission controller

### Discovery
- Access Kubernetes API server
- Access kubelet API
- Network mapping
- Exposed sensitive interfaces
- Instance Metadata API

### Lateral Movement
- Access cloud resources
- Container service account
- Cluster internal networking
- Application credentials in configuration files
- Writable hostPath mount
- CoreDNS poisoning
- ARP poisoning and IP spoofing

### Collection
- Images from a private registry
- Collecting data from pod

### Impact
- Data destruction
- Resource hijacking
- Denial of service

Use this matrix as the **adversary lens** for K8s threat modelling — analogous to MITRE ATT&CK for general cloud (`mitre-attack-cloud-and-containers.md`). For elicitation, walk every column and ask *"could this happen here, and how would we know?"*. Each cell is a candidate threat for the threat-model report.

---

## 3. OWASP Kubernetes Top Ten — verbatim

OWASP's Kubernetes Top Ten is developer- and operator-centric. Use it as a checklist alongside the threat matrix.

| ID | Risk |
|---|---|
| **K01** | Insecure Workload Configurations |
| **K02** | Overly Permissive Authorization Configurations |
| **K03** | Secrets Management Failures |
| **K04** | Lack Of Cluster Level Policy Enforcement |
| **K05** | Missing Network Segmentation Controls |
| **K06** | Overly Exposed Kubernetes Components |
| **K07** | Misconfigured And Vulnerable Cluster Components |
| **K08** | Cluster To Cloud Lateral Movement |
| **K09** | Broken Authentication Mechanisms |
| **K10** | Inadequate Logging And Monitoring |

<!-- Audited 2026-09-16: 2025 edition confirmed current; risk titles aligned verbatim to canonical capitalisation and wording (no hyphens in K04/K08) per kubernetes-top10.owasp.org, retrieved 2026-09-16. -->

For full per-risk treatment, see `kubernetes-top10.owasp.org` (the former `owasp.org/www-project-kubernetes-top-ten/` URL redirects there). Each maps to one or more Microsoft Threat Matrix cells; cross-reference both in your threat-model report.

---

## 4. CIS Kubernetes Benchmark — control families

The CIS Kubernetes Benchmark provides specific configuration recommendations for hardening a cluster. v2.0.1 (CIS, current as of retrieval 2026-09-16) covers recent Kubernetes versions with five control families: <!-- Audited 2026-05-20: updated from v1.10 to v2.0.0. --> <!-- Audited 2026-09-16: v2.0.0 → v2.0.1 per cisecurity.org/benchmark/kubernetes, retrieved 2026-09-16. -->

| § | Family | Scope |
|---|---|---|
| 1 | **Control Plane Components** | API server, scheduler, controller manager flags and certificates |
| 2 | **etcd** | etcd authentication, TLS, file permissions, peer auth |
| 3 | **Control Plane Configuration** | Authentication and authorisation policies for the control plane |
| 4 | **Worker Nodes** | kubelet configuration, node OS, configuration file permissions |
| 5 | **Policies** | RBAC, ServiceAccount, NetworkPolicy, PodSecurity, Secrets management, general policies |

Use a benchmark scanner (kube-bench, Prowler, ScoutSuite, ARMO, Wiz) for run-time evidence; CIS lines fold cleanly into a `requirements-cookbook.md` style compliance overlay.

Important: **CIS compliance is not a threat model.** It is a defence baseline. Some genuinely useful K8s controls (admission policies, OPA/Kyverno, runtime security) live outside CIS or only partially. Use CIS as one input; STRIDE + Microsoft Threat Matrix as the elicitation method.

---

## 5. NIST SP 800-190 — control categories for containers

NIST's *Application Container Security Guide* (SP 800-190, September 2017) organises container-platform threats into five categories that pre-date Kubernetes specifically and still apply. Use them to structure a top-down threat narrative:

1. **Image risks** — image vulnerabilities, configuration defects, embedded malware, embedded clear-text secrets, untrusted images, image provenance. *(Covered also in `container-supply-chain.md`.)*
2. **Registry risks** — insecure connections, stale images, insufficient authentication/authorisation. *(Covered in `container-supply-chain.md` §3.)*
3. **Orchestrator risks** — unbounded administrative access, unauthorised access, poorly separated inter-container traffic, mixing of workloads of different sensitivity, orchestrator-node trust. *(Covered in this file.)*
4. **Container risks** — vulnerabilities within the runtime software, unbounded network access from containers, insecure container runtime configurations, app vulnerabilities, rogue containers.
5. **Host OS risks** — large attack surface, shared kernel, host OS component vulnerabilities, improper user access rights, host OS file-system tampering.

SP 800-190's recommendations include: minimal host OSes, image scanning and signing, runtime defence, vulnerability management at every layer, secrets management, hardened orchestrator configuration. Most of these are now mainstreamed by CIS benchmarks and the CNCF whitepaper, but SP 800-190 remains a clean way to organise a top-down threat narrative for a stakeholder unfamiliar with K8s specifics.

---

## 6. Cluster components as DFD elements

Mark each of these on the cluster DFD. STRIDE applies to each; trust boundaries cluster around the control plane and around node breakout.

| Component | STRIDE relevant | Threats clustering here |
|---|---|---|
| **API server** | S/T/R/I/D/E | Unauthenticated `/healthz` info disclosure; over-permissive `--anonymous-auth=true`; RBAC bypass via wildcards; admission-controller bypass; CVE-class API server bugs |
| **etcd** | T/I/D/E | Unauthenticated access on port 2379; cleartext storage of Secrets (without encryption-at-rest); compromise = cluster ownership; backup-file exposure |
| **kubelet** | S/T/I/E | Anonymous kubelet API on port 10250; `--authorization-mode=AlwaysAllow`; logs/exec/run endpoints abused for code execution; cAdvisor info disclosure |
| **kube-proxy** | T/D | iptables/IPVS misconfiguration; ARP/CoreDNS poisoning on the node network |
| **Scheduler / controller manager** | T/E | Compromise rare but high-impact; scheduler-affinity abuse for placement on attacker-controlled nodes |
| **Container runtime** (containerd, CRI-O, Docker) | T/E | Privileged container; runtime CVEs (CVE-2024-21626 "leaky vessels" family; CVE-2022-0185); `--privileged` flag |
| **Pods / containers** | S/T/R/I/D/E | The full application STRIDE list applies inside the container; the boundary is the container namespace + cgroup |
| **ServiceAccounts and projected tokens** | S/I/E | Default-mounted tokens; tokens with no audience binding; long-lived tokens (legacy SA tokens pre-v1.24) |
| **Secrets** | T/I | Cleartext in etcd by default until Encryption at Rest configured; mounted as files or env; visible to anyone with `get secrets` |
| **Admission controllers** (built-in + webhooks) | T/E/R | Bypass via direct etcd write; webhook compromise (TLS, hostname); ordering bugs in policy evaluation |
| **Ingress / Service / LoadBalancer** | S/T/I/D | Expose-by-accident (LoadBalancer creates public IP); TLS misconfiguration; path-based routing abuse |

For each, apply Microsoft Threat Matrix techniques (`§2`) and confirm OWASP K8s mapping (`§3`).

---

## 7. RBAC — the most-misused control in Kubernetes

Kubernetes RBAC binds **subjects** (users, groups, ServiceAccounts) to **verbs** (get, list, watch, create, update, patch, delete, exec, …) on **resources** in **namespaces** (or cluster-wide).

Common misconfigurations that show up in real clusters (Datadog State of Cloud Security 2025; Sysdig 2025):

- **`cluster-admin` granted broadly.** Service accounts, CI/CD users, and observability platforms commonly bound to `cluster-admin`. Equivalent to root on every node, on every namespace.
- **Wildcards in verbs and resources.** `verbs: ["*"]` or `resources: ["*"]` defeats the principle of least privilege.
- **`create pods`, `create deployments`, or `update`-on-Pods.** Any of these in any namespace implies the ability to run arbitrary code with the namespace's privileged ServiceAccounts. Functionally equivalent to `exec`. *(Documented in `kubectl-who-can` and `kubescape`.)*
- **`escalate` and `bind` on roles.** `escalate` allows creating Roles/ClusterRoles with permissions you don't have; `bind` allows binding them to anyone. Either, on its own, is a path to cluster-admin.
- **`patch nodes/status`.** Permits marking a node as schedulable for attacker-controlled workloads or unschedulable to deny service.
- **`get secrets` everywhere.** Defeats Secrets isolation. Common because operators add it for "convenience".
- **Service accounts mounted in pods that don't need them.** Default behaviour pre-v1.6 (and still default if `automountServiceAccountToken` not set to `false`) — every pod gets a token that may read cluster state.
- **Service-account token impersonation.** If `impersonate` is granted, the holder can act as any other subject — including `cluster-admin`.

**Heuristic**: model RBAC as part of the DFD by annotating ServiceAccounts with the verbs/resources they hold. If a verb crosses a trust boundary (e.g. into the `kube-system` namespace or onto Secrets resources), it's a threat to enumerate.

Detection: `kubectl-who-can`, `audit2rbac`, kube-bench `4.x` lines, ARMO RBAC checks, CNCF kubescape. Microsoft Defender for Cloud's K8s RBAC findings map to the Microsoft matrix's *Cluster-admin binding* technique.

---

## 8. Pod-level threats — the breakout surface

Several pod-spec fields and securityContext settings together determine whether a compromised container can escape to the node, the cluster, or the cloud.

| Setting | Risk if true / set | Mitigation |
|---|---|---|
| `privileged: true` | Effectively root on the node; all capabilities; access to all host devices | Forbid by PodSecurity Restricted; enforce via Gatekeeper/Kyverno |
| `hostPID: true` | Visibility into all host processes; PID-namespace breakout vectors | Forbid by PodSecurity Restricted |
| `hostNetwork: true` | Pod uses the node's network namespace; sees all traffic; can bind privileged ports | Forbid by PodSecurity Restricted |
| `hostIPC: true` | Shared IPC namespace with host | Forbid by PodSecurity Restricted |
| `hostPath` volume mount | Container reads/writes node filesystem; classic node-breakout path | Forbid by PodSecurity Restricted; allow-list specific paths only if essential |
| `runAsNonRoot: false` or `runAsUser: 0` | Container runs as root; combined with mounts, escalates impact | Enforce `runAsNonRoot: true` |
| `allowPrivilegeEscalation: true` | `setuid` and capability addition possible | Set false; PodSecurity Restricted forbids |
| Linux capabilities (e.g. `SYS_ADMIN`, `NET_RAW`) | Capability-based escapes | Drop ALL; add only specific capabilities; PodSecurity Restricted forbids most |
| Missing `readOnlyRootFilesystem` | Adversary persists by writing into the container's root FS | Set `readOnlyRootFilesystem: true` |
| Default `seccompProfile` | All syscalls allowed; greater kernel attack surface | Set `RuntimeDefault` or a custom profile |
| Default AppArmor / SELinux | No MAC enforcement | Apply per-pod profile |
| `automountServiceAccountToken: true` (default) | Token mounted even when unused | Set false unless the pod calls the API |

PodSecurity admission (built-in since v1.25, GA) enforces three levels: **Privileged** (no restrictions), **Baseline** (prevents known privilege escalations), **Restricted** (heavily restricted; minimal permission). Apply at the namespace level. Workloads that genuinely need privileges go into their own namespace with `enforce: privileged` and stricter compensating controls.

For policy-as-code beyond PodSecurity, see `cloud-native-mitigations.md` §3 (OPA/Gatekeeper, Kyverno).

---

## 9. Network policy, admission control, and secrets

### NetworkPolicy

By default, every pod in every namespace can talk to every other pod. NetworkPolicy is a Kubernetes-native firewall expressed in YAML, enforced by the CNI (Calico, Cilium, kube-router). Without it, the *east-west* attack surface is "the whole cluster".

- Default-deny ingress and egress per namespace, then permit specific flows.
- Egress policy is more critical than ingress in cloud-native (data exfiltration paths run outbound to attacker-controlled cloud storage — see ATT&CK T1567.002).
- NetworkPolicy alone does not enforce identity or mTLS — for those, layer in a service mesh (`cloud-data-network-mesh.md` §3).
- Cilium and Calico extend NetworkPolicy with FQDN-based egress (e.g. allow `*.s3.amazonaws.com` only), L7 (HTTP path / method) enforcement.

OWASP K05 (*Missing Network Segmentation Controls*) and Microsoft *Cluster internal networking* technique both point here.

### Admission control

Admission controllers run on every API-server write. Built-in (e.g. `NodeRestriction`, `PodSecurity`, `ResourceQuota`) and webhook-based (OPA/Gatekeeper, Kyverno, validating/mutating webhooks). Common attack patterns:

- **Bypass via direct etcd write.** If an attacker can reach etcd, admission controllers are not consulted — etcd writes go straight through. Lock down etcd network access and TLS auth (CIS §2).
- **Malicious admission controller.** Adversary deploys a webhook that intercepts and mutates pods cluster-wide — e.g. adds a sidecar container that mounts a token and forwards traffic. Microsoft *Malicious admission controller* technique.
- **Webhook TLS misconfiguration.** If the webhook's TLS certificate isn't validated, an in-cluster attacker can MITM admission decisions.
- **Webhook ordering.** Two competing policies, ordering matters; misordering can let a denied resource slip through.

Run mutating webhooks before validating ones; pin the certificate; default-deny if the webhook is unreachable (`failurePolicy: Fail`).

### Secrets

K8s Secrets are by default base64-encoded (not encrypted) and stored in etcd. Without **Encryption at Rest** configured (KMS provider), etcd backups carry cleartext secrets. With it, the KMS key becomes the new trust boundary.

- Use external secret stores (Vault, AWS Secrets Manager, GCP Secret Manager, Azure Key Vault) with the **External Secrets Operator** or **CSI Secrets Store Driver** to pull at runtime — secrets never live in etcd.
- Avoid `env` for secrets in pod specs — environment variables are visible to anyone with `get pods` and end up in crash dumps.
- Avoid baking secrets into container images (`container-supply-chain.md` §4).
- Rotate. Secrets that haven't rotated in years (Snowflake 2024) are dominant breach contributors.

---

## 10. Cluster-to-cloud lateral movement

OWASP K08 calls this out as a category in its own right; Microsoft *Access cloud resources* technique covers it. The pattern:

1. Adversary lands in a pod (initial access via T1190 or T1078).
2. Pod has either (a) a mounted ServiceAccount token bound to a cloud IAM role via IRSA / Workload Identity / Managed Identity, or (b) network access to the node IMDS endpoint (169.254.169.254), or (c) both.
3. Pod calls cloud APIs as the bound role — listing buckets, reading data, modifying resources.

Mitigations:

- **Bind workload identity to the minimum cloud permissions.** Default policies of "this cluster has full S3" are extraordinarily common and amplify any single-pod compromise into account-wide data exposure.
- **Block IMDSv1 on the node; require IMDSv2 with session tokens** (or equivalent on Azure/GCP). On AWS, this prevents SSRF-only attacks from harvesting credentials. *(Capital One 2019 used IMDSv1.)*
- **NetworkPolicy egress that denies pod traffic to `169.254.169.254`** for pods that should not call IMDS. Cilium FQDN-based egress is sometimes simpler.
- **Audit ServiceAccount-to-IAM-role bindings.** Don't bind broadly; bind per-deployment.

This boundary is one of the most consequential in cloud-native and is the connecting path from `kubernetes-threats.md` to `cloud-iam-and-identity.md`.

---

## 11. Cross-references and live sources

- For supply-chain threats reaching back to image/registry, see `container-supply-chain.md`.
- For IAM and workload identity (the cluster's identity edge into cloud), see `cloud-iam-and-identity.md` §3.
- For network, mesh, and storage threats around the cluster, see `cloud-data-network-mesh.md`.
- For pod-level runtime security (Falco, Tetragon), policy engines (OPA/Gatekeeper, Kyverno), and admission patterns, see `cloud-native-mitigations.md` §§3–4.
- For ATT&CK adversary mapping, see `mitre-attack-cloud-and-containers.md` §3 (Containers matrix) and §2 (Cloud matrix).
- For STRIDE foundations and per-element applicability, see `stride.md`.

Live sources to fetch when this file's content is being applied to a high-stakes design:

- Microsoft Threat Matrix for Kubernetes (`microsoft.github.io/Threat-Matrix-for-Kubernetes/`) — actively updated.
- OWASP Kubernetes Top Ten (`kubernetes-top10.owasp.org`; 2025 edition).
- CIS Kubernetes Benchmark (`cisecurity.org/benchmark/kubernetes`) — major version per K8s minor release.
- Kubernetes documentation, *Security* section (`kubernetes.io/docs/concepts/security/`).
- CNCF TAG-Security publications (`github.com/cncf/tag-security`) — Cloud Native Security Whitepaper v2 is the foundational synthesis.

[Gap — Microsoft Threat Matrix for Kubernetes has been continuously revised since 2020; the categories captured here reflect retrieval May 2026, re-verified unchanged against `microsoft.github.io/Threat-Matrix-for-Kubernetes/` on 2026-09-16. If a specific incident or technique is being investigated, consult the live matrix and `kubernetes.io` security pages.]
