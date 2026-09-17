# Cloud Data, Network, and Service-Mesh Threats

> Sources: AWS S3 / Azure Blob / GCS documentation (current); AWS KMS / Azure Key Vault / GCP KMS documentation; AWS VPC / Azure Virtual Network / GCP VPC documentation; Istio documentation (`istio.io`); Linkerd documentation (`linkerd.io`); Cilium documentation (`cilium.io`); SPIFFE / SPIRE (`spiffe.io`); NIST SP 800-204A *Building Secure Microservices using Service-Mesh Architecture* (NIST, May 2020); NIST SP 800-204B *Attribute-Based Access Control for Microservices using Service Mesh* (NIST, August 2021); OWASP API Security Top 10 (2023); OWASP GraphQL Cheat Sheet. Retrieved May 2026.

This file covers the data and network plane for cloud-native systems — storage misconfiguration, KMS key policies, VPC design, service-mesh threats (Istio, Linkerd, Cilium), API gateways, WAF evasion, and DNS-based cloud attacks. It complements `kubernetes-threats.md` (intra-cluster) and `cloud-iam-and-identity.md` (identity boundary).

## Table of contents

1. Storage misconfiguration — buckets, blobs, queues, databases
2. KMS key policies and envelope encryption
3. VPC, security groups, and network ACLs
4. Service mesh — mTLS, identity, sidecar threats
5. API gateways and WAFs
6. GraphQL-specific threats
7. DNS-based cloud attacks
8. Cross-references and live sources

---

## 1. Storage misconfiguration — buckets, blobs, queues, databases

Misconfigured object storage remains a leading cause of cloud data exposure in every annual report (Datadog State of Cloud Security 2025; Sysdig 2026; Wiz Cloud Threats Retrospective 2026; Verizon DBIR 2026). The pattern is short: <!-- Audited 2026-05-20: refreshed report editions. --> <!-- Audited 2026-09-16: Sysdig → 2026 edition (16 April 2026); Datadog 2025 (October 2025) confirmed still latest; Wiz and DBIR 2026 unchanged. Retrieved 2026-09-16. -->

**Public S3 / Blob / GCS bucket** → public list and read of contents → mass data exfiltration. ATT&CK T1530 (*Data from Cloud Storage*) and T1567.002 (*Exfiltration to Cloud Storage*).

For STRIDE coverage on storage:

| Threat | Common cause |
|---|---|
| **Spoofing** | Bucket name predictable / squatted; trust policy with `Principal: "*"` allowing any account to write |
| **Tampering** | Public writable bucket; KMS key permissive write; object lock disabled allowing version overwrite |
| **Repudiation** | Bucket access logging disabled; CloudTrail Data Events not enabled; object versioning off so deletions silent |
| **Information disclosure** | The big one — public ACL, public bucket policy, IAM policy granting `s3:GetObject` more broadly than intended, cross-account access without conditions, query-string-authenticated URLs that get leaked |
| **Denial of service** | Lifecycle rule deletes data; ransomware-on-cloud encrypts/deletes versions; bucket-deletion attack |
| **Elevation of privilege** | Object containing credentials read by an attacker → identity pivot |

Specific patterns:

- **`Block Public Access` disabled.** S3 has account-level and bucket-level public-access blocks; both must be set for true private-by-default. Default since 2023 for new buckets, but legacy buckets remain.
- **Bucket policy `Principal: "*"`.** Public-readable; sometimes intended (static-website hosting), sometimes accidental.
- **ACL grants to `AllUsers` or `AuthenticatedUsers`.** Legacy ACL model; AWS recommends migration to bucket policies.
- **Cross-account access without `aws:SourceOrgID`.** Confused-deputy susceptibility; see `cloud-iam-and-identity.md` §7.
- **Pre-signed URLs leaked.** A pre-signed URL is a bearer credential; leaking it in logs, screenshots, support tickets, or Slack is functionally a data leak.
- **Versioning + MFA Delete.** Without versioning, deletions are immediate and irreversible. With versioning but no MFA-delete, ransomware-on-cloud can delete all versions.
- **Replication targets in the wrong region/account.** S3 Cross-Region Replication sends data to another bucket; if the destination is misconfigured, data leaves the intended jurisdiction.
- **Snapshot sharing.** EBS snapshots, RDS snapshots, AMIs marked public — frequent finding, frequently used by attackers for reconnaissance and data theft.

Equivalent threats apply to:

- **Database services** (RDS, Aurora, DynamoDB, Cosmos DB, Cloud SQL, Spanner, Firestore): public endpoints (publicly accessible RDS instances are still common); weak passwords; missing TLS-in-transit; missing encryption-at-rest; oversharing of read replicas.
- **Queue / topic services** (SQS, SNS, Service Bus, Event Grid, Pub/Sub): public read/write — see `serverless-and-event-driven.md` §8.
- **Cache services** (ElastiCache, Memorystore, Cosmos for Redis): publicly accessible Redis with no auth; same pattern as MongoDB-on-cloud.
- **Search services** (Elasticsearch, OpenSearch, Cognitive Search): unauthenticated Elasticsearch on public IP, a classic 2017–2022 exposure pattern that still recurs.
- **Snowflake / BigQuery / Synapse**: account-level credentials with no MFA; share grants that include external accounts — see Snowflake 2024 in `cloud-incident-case-studies.md` §7.

Mitigations: organisation-level service-control policies / Azure Policy / GCP Org Policies that deny creation of public buckets; AWS Config Rules / Azure Defender for Cloud / GCP SCC detective controls; quarterly external-exposure review.

---

## 2. KMS key policies and envelope encryption

Cloud key-management services (AWS KMS, Azure Key Vault, GCP KMS) are the trust root for at-rest encryption. Their access policies are an IAM threat surface in their own right.

Threats:

- **Key policy too permissive.** AWS KMS key policy with broad `kms:*` to many principals → anyone in those principals can decrypt anything the key encrypts. Decoupling encryption-at-rest from access-control fails when this happens.
- **Cross-account key sharing without conditions.** Cross-account access to keys without `aws:SourceAccount` or specific role ARNs leads to confused-deputy exposure.
- **Key deletion.** AWS KMS key deletion is irreversible after a configurable waiting period; an attacker who deletes the key effectively deletes the data. Mitigation: short waiting periods are dangerous (data lost); long waiting periods enable detection; require multi-party approval for delete.
- **Cleartext data outside KMS.** Envelope encryption protects data with a data key encrypted by a KMS key. If the data key is logged, persisted, or leaked, the protection is undone.
- **Cross-region replication of keys with weaker policies.** Multi-region KMS keys can have different access policies in different regions; check both.
- **Customer-managed vs AWS-managed keys.** AWS-managed keys (`alias/aws/s3`) are owned by AWS and cannot have their policies modified. For high-sensitivity workloads, use customer-managed keys with tightly scoped policies.

For HSM-backed keys (CloudHSM, Azure Dedicated HSM, GCP Cloud HSM), the same access-control threats apply with additional concerns around hardware-token loss and quorum operations.

**Attestation-gated key release (confidential computing).** A separate threat class: *the principal accessing the key is a workload, and the requirement is that the workload's identity is cryptographically proved, not merely IAM-asserted*. The pattern: AWS KMS exposes `kms:RecipientAttestation:ImageSha384` and `kms:RecipientAttestation:PCR<id>` condition keys that gate KMS operations on the SHA-384 image digest (PCR0) or arbitrary PCR values from a Nitro Enclave's signed attestation document. Azure Key Vault and GCP KMS have equivalent patterns via Azure Attestation and Confidential Space respectively. Use when the IAM-asserted identity is not enough — the key should release *only* to the named workload running inside a TEE. See `confidential-computing-and-tees.md` §§3-4. <!-- Audited 2026-05-25: attestation-gated KMS pattern added per GitHub feature request #4. -->

---

## 3. VPC, security groups, and network ACLs

Cloud network controls layer differently from on-prem:

- **VPCs (or Virtual Networks / GCP VPCs)** — logical isolation; one tenant's traffic does not see another's by default.
- **Subnets** — IP-range partitions within a VPC; public subnets carry routes to Internet gateways.
- **Security groups (AWS) / NSGs (Azure) / Firewall rules (GCP)** — stateful, instance-attached.
- **Network ACLs** — stateless, subnet-attached. Often deprecated in favour of security groups; can introduce subtle ordering bugs.
- **Route tables** — what traffic goes where; misconfiguration can send traffic to the Internet that should stay private, or to a wrong peer VPC.
- **VPC peering and Transit Gateway** — inter-VPC connections; peering is non-transitive; transit gateway can introduce routing complexity.
- **Endpoints (VPC Endpoints / Private Endpoints / Private Service Connect)** — let cloud-API calls stay on the internal network rather than traverse the public Internet. Avoids data-exfiltration via cloud-storage exfil paths (T1567.002) if endpoint policies are scoped.

Common threats and findings:

| Pattern | Why it's a threat |
|---|---|
| **Security group allowing 0.0.0.0/0 on management ports** (22, 3389, 5432, 27017, 6379) | Most exploited cloud misconfiguration historically; combine with weak credentials for trivial entry |
| **NSG rule precedence bug** | Rule 100 *Allow Internet* before Rule 200 *Deny Production* makes the deny inert |
| **Default VPC used in production** | Default VPC has overly permissive defaults; AWS now recommends explicit VPC per workload |
| **Public subnet for resources that should be private** | RDS or EKS workloads in public subnets — directly Internet-accessible |
| **VPC endpoint policy too broad** | `aws:*` on the endpoint means cross-account API calls can transit through your endpoint |
| **No egress filtering** | Traffic to attacker-controlled IPs unconstrained; data-exfiltration paths unrestricted |
| **Direct Connect / ExpressRoute / Interconnect bypass** | Private connectivity to on-prem inherits on-prem trust assumptions in cloud — often more than intended |

Egress filtering matters. By default, cloud security groups allow all outbound traffic. Adversaries who land inside use this to exfiltrate via T1567 *Exfiltration Over Web Service*. Mitigations: explicit egress allow-lists; VPC endpoints for cloud-service traffic so it doesn't traverse public Internet; egress proxies (AWS Network Firewall, Azure Firewall, GCP Cloud NGFW); FQDN-based egress on the cluster via Cilium / Calico Enterprise.

---

## 4. Service mesh — mTLS, identity, sidecar threats

Service meshes (Istio, Linkerd, Cilium with mesh capabilities) provide identity-based service-to-service communication, typically with mTLS, observability, and policy.

NIST SP 800-204A and 800-204B describe the canonical model:

- **Workload identity** — each service has a cryptographic identity (SPIFFE ID, X.509 certificate, JWT) issued by the mesh control plane.
- **mTLS** between services — both ends authenticate; encryption in transit always.
- **Policy enforcement at the sidecar** (Envoy in Istio; linkerd-proxy in Linkerd; Cilium with eBPF; Ambient mode in Istio without sidecars).
- **Control plane** (Istiod, Linkerd's controller, Cilium's operator) — manages config and identities.

Threat surface specific to service meshes:

| Threat | Where it lands |
|---|---|
| **mTLS in `PERMISSIVE` mode for too long** | Istio allows mTLS-or-plaintext during migration; if left, an unauthenticated peer can talk to services |
| **Mesh policy bypass via host network** | Pods in `hostNetwork: true` skip the sidecar — apply NetworkPolicy to compensate |
| **Sidecar injection failure / removal** | Workload runs without a sidecar (intentional or via admission bypass); no mTLS, no policy |
| **Mesh control-plane compromise** | Compromise of Istiod or linkerd-controller-plane = forged identities; treat as cluster-admin equivalent |
| **Egress gateway as choke point** | Centralised egress gateways become the highest-value target for traffic interception |
| **Service identity collision** | Multiple services with overlapping SPIFFE IDs (e.g. namespace re-use after deletion) |
| **Wildcard authorisation policies** | `AuthorizationPolicy` with `from: { source: { principals: [ "*" ] } }` defeats identity-based authz |
| **Sidecar resource exhaustion** | Sidecar OOM/CPU starvation creates traffic-pass-through or denial-of-service |
| **Sidecar log / config exposure** | Envoy admin interface (port 15000) accessible from inside pod can dump config and secrets |
| **JWT validation bypass** | Mesh JWT auth misconfigured to accept any issuer or any audience |

For ATLAS/agentic mesh-context threats specifically, also see `agentic-ai-threats.md`. For SPIFFE/SPIRE workload identity, see `cloud-iam-and-identity.md` §3.

---

## 5. API gateways and WAFs

API gateways (AWS API Gateway, Azure API Management, Google Cloud API Gateway, Apigee, Kong, Ambassador, Tyk) sit at the front of cloud-native apps. WAFs (AWS WAF, Azure WAF, Google Cloud Armor, Cloudflare, Akamai, Imperva, F5) layer in attack detection.

Threats specific to the gateway / WAF layer:

- **Authentication bypass.** API Gateway routes mistakenly configured as `auth: NONE` for a single endpoint; the rest of the API is authenticated, this one route is not.
- **Authoriser logic bug.** Lambda authoriser (or equivalent) returns an `Allow` for invalid tokens; or wildcard-resource grants in the IAM policy returned.
- **JWT validation bug.** Algorithm confusion (HS256 vs RS256), `none` algorithm acceptance, missing `aud`/`iss` validation. *(Cf. OWASP API Security Top 10 API2:2023 *Broken Authentication*.)*
- **Authorisation bypass via path manipulation.** Encoded slashes, double-URL encoding, alternate path representations bypassing rules.
- **WAF evasion.** Encoding, fragmentation, charset trickery, request smuggling — adversaries study the specific WAF and craft bypasses. The presence of a WAF is not a substitute for input validation in code.
- **Origin bypass.** WAF in front of the gateway; if the origin is directly Internet-reachable, attackers skip the WAF. Restrict origin to WAF or CDN IPs.
- **Rate-limit bypass via distributed sources.** Layer-7 rate limiting tied to a single header (e.g. API key) is bypassable by rotating sources. Use behavioural and structural rate-limits.
- **Verbose error pages bypassing WAF.** WAF blocks request bodies; verbose errors leak architecture details.
- **CORS misconfiguration on the gateway.** Wildcard `Access-Control-Allow-Origin` with `Allow-Credentials: true` is a known bad combination.

For HTTP-layer attack libraries, see `attack-libraries.md` and OWASP Top Ten (2025 edition). OWASP API Security Top 10 (latest: 2023) is the dedicated list for APIs and applies in front-end gateway threat models. <!-- Audited 2026-05-20: OWASP Top Ten 2025 noted; OWASP API Top 10 2023 verified current. -->

WAF bypass research is a continuous arms race; periodically test the WAF against current evasion techniques (e.g. *PayloadsAllTheThings*, BurpSuite intruder lists, OWASP CRS test corpora).

---

## 6. GraphQL-specific threats

GraphQL is now common as a façade for cloud-native APIs. Its threat surface differs from REST in important ways. OWASP's GraphQL Cheat Sheet enumerates the patterns.

- **Introspection enabled in production.** Lets adversaries enumerate the entire schema — fields, mutations, types — for free.
- **Query complexity / depth attacks.** Nested queries can fan out exponentially (`user → friends → friends → friends → …`). Without depth and complexity limits, a single query consumes massive backend resources. Mitigation: depth limiting (`graphql-depth-limit`), cost analysis (`graphql-cost-analysis`), persistent queries (server-allow-listed query IDs).
- **Batching abuse.** GraphQL `batch` API combines many queries into one HTTP request, defeating per-request rate limits.
- **Authorisation enforcement gaps.** GraphQL resolvers must each enforce authorisation; missing checks on a single field = data leakage. *Unlike REST, where endpoints are coarse.*
- **Aliasing abuse.** A single query can request the same field with different aliases to bypass rate-limit-per-field controls.
- **Field suggestion error messages.** GraphQL servers helpfully suggest similar fields on typos, easing enumeration.

GraphQL behind an authenticated API gateway is still vulnerable to all the above; the gateway doesn't model GraphQL semantics. Use GraphQL-aware proxies (Apollo Router, Hasura, etc.) for depth/complexity enforcement.

---

## 7. DNS-based cloud attacks

DNS is often the weakest link in a cloud architecture because it crosses provider, tenant, and network boundaries.

- **Dangling DNS records.** A CNAME pointing at a cloud resource (S3 bucket, Azure App Service, GCS bucket, Cloudfront distribution) that has been deleted. An attacker registers the same resource name → controls the subdomain. *Subdomain takeover.* Detect with tools like `subjack`, `nuclei`, regular DNS-audit jobs.
- **Route 53 / Azure DNS / Cloud DNS hijack.** Compromised cloud account modifies authoritative DNS records → traffic redirection. AWS DNSSEC adoption is partial; Azure / GCP also.
- **NS record drift.** Domain delegated to a name server that no longer exists or is now attacker-controlled.
- **Internal DNS poisoning.** Inside a VPC, attacker on a peer subnet can poison resolver caches if DNSSEC validation isn't enforced. Less common in cloud but possible with hybrid setups.
- **Public DNS provider compromise.** Cloudflare / AWS Route 53 / Akamai have been targets; rare but high-impact.
- **DNS used for exfiltration.** Adversary tunnels data through DNS queries to an attacker-controlled domain. Mitigation: VPC DNS query logs forwarded to SIEM; anomaly detection on query volume and length.
- **DNS rebinding.** Browser-side technique where attacker-controlled domain alternates IP between the attacker's IP and 169.254.169.254 to bypass same-origin policy and reach IMDS. Modern browsers and CSP help; servers should validate Host header.

For DNS-related OWASP findings on cloud, see CIS / CSA control families on DNS and the CIS Benchmark for cloud providers.

---

## 8. Cross-references and live sources

- For IAM threats (workload identity, KMS key policy as IAM), see `cloud-iam-and-identity.md`.
- For NetworkPolicy and intra-cluster east-west controls, see `kubernetes-threats.md` §9.
- For IaC patterns deploying these controls correctly, see `iac-threats.md` §2.
- For mitigations (mesh + Zero Trust + policy engines), see `cloud-native-mitigations.md`.
- For incidents (Snowflake data theft via storage-class identity), see `cloud-incident-case-studies.md` §7.
- For STRIDE foundations, see `stride.md`.
- For Shostack-era cloud threats, see `domain-web-cloud.md`.
- For ATT&CK Cloud techniques T1530 (Data from Cloud Storage), T1567.002 (Exfiltration to Cloud Storage), T1190 (Exploit Public-Facing Application), see `mitre-attack-cloud-and-containers.md`.

Live sources to fetch:

- AWS Well-Architected Security Pillar (latest).
- Azure Well-Architected Framework — Security.
- Google Cloud Architecture Framework — Security.
- Istio Security documentation; Linkerd security model; Cilium documentation.
- NIST SP 800-204A / 800-204B.
- OWASP API Security Top 10 (latest); OWASP GraphQL Cheat Sheet.
- Cloud-provider security bulletins for current CVEs in managed services.

[Gap — service-mesh and API-gateway threat coverage focuses on Istio, Linkerd, Cilium, and the major cloud-native gateways. AWS App Mesh, Azure Service Fabric, Consul Connect, and other meshes are not enumerated specifically; the patterns above (mTLS posture, identity, sidecar threats) translate but verify against vendor documentation. Retrieval date: May 2026. Audit note 2026-09-16: AWS App Mesh reaches end of support on 30 September 2026 per AWS's 2024 announcement — treat it as a legacy mesh and route new designs to Istio, Linkerd, Cilium, or a managed equivalent.]
