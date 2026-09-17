# Serverless and Event-Driven Threats

> Sources: AWS Well-Architected Framework — Security Pillar (current); Azure Well-Architected Framework — Security (current); Google Cloud Architecture Framework — Security (current); AWS Lambda security best practices, Google Cloud Functions (marketed as *Cloud Run functions* since August 2024; this file keeps the older name), Azure Functions documentation; OWASP Serverless Top 10 (`owasp.org/www-project-serverless-top-10/`); OWASP Serverless FaaS Security Cheat Sheet; NIST SP 800-204 *Security Strategies for Microservices-based Application Systems* (NIST, August 2019); NIST SP 800-204A *Building Secure Microservices using Service-Mesh Architecture* (NIST, May 2020). MITRE ATT&CK Cloud (`mitre-attack-cloud-and-containers.md` §2). Retrieved May 2026; re-verified September 2026. <!-- Audited 2026-09-16: sources re-verified; OWASP Top Ten category IDs in §§2 and 4 corrected to 2025 numbering; §11 Wasm runtime names refreshed. -->

Serverless and event-driven architectures shift the threat surface significantly: there is no host to harden, the function runs only when triggered, the trigger itself becomes a primary attack vector, and the execution role is the principal asset. This file enumerates the threat surface for FaaS (AWS Lambda, Azure Functions, GCP Cloud Functions, Cloud Run) and the broader event-driven systems (queues, topics, event buses, orchestration).

## Table of contents

1. The serverless model — what changes for threat modelling
2. Event sources as the new front door
3. Function execution role — least-privilege at scale
4. Function-event injection
5. Cold start abuse and timing oracles
6. Layer / extension poisoning
7. Orchestration (Step Functions, Durable Functions, Workflows)
8. Queue, topic, and event-bus misconfigurations
9. Idempotency, retry storms, and Denial of Wallet
10. OWASP Serverless Top 10 mapping
11. WebAssembly at the edge — different sandbox, different threat model
12. Cross-references and live sources

---

## 1. The serverless model — what changes for threat modelling

Serverless platforms (AWS Lambda, Azure Functions, Google Cloud Functions, Cloud Run, IBM Cloud Code Engine, Cloudflare Workers, Fastly Compute) push host-level concerns to the provider. From the tenant's STRIDE perspective:

- **No host to patch.** The provider patches the execution environment. *(Provider-managed; threat is provider-side.)*
- **No long-running process to compromise**. Execution is per-event. Threats shift from *"compromise the process"* to *"compromise the role attached to the process"*.
- **The function is a microservice with no front-door of its own.** It runs in response to a trigger — an HTTP event, a queue message, a storage write, a stream record, a scheduled timer. The trigger is the front door.
- **Identity is the perimeter.** Every Lambda has an IAM execution role; every Azure Function has a managed identity; every Cloud Function has a service account. That identity grants the function permissions in the cloud account. STRIDE applies to the role.
- **Many small things instead of one big thing.** A typical serverless system has dozens to hundreds of functions, queues, topics, and event sources. Threat modelling has to handle scale; a per-function STRIDE walk doesn't scale beyond ~20 functions. Instead, threat-model patterns (the standard *S3 trigger → Lambda → DynamoDB* pattern, the *API Gateway → Lambda → DB* pattern) and verify each instance matches the pattern.

For an example threat model of an S3-triggered Lambda, see `cloud-native-overview.md` and the second eval in `evals/evals.json`.

---

## 2. Event sources as the new front door

A serverless function's threat surface is dominated by the **event source** that triggers it, not the function code. STRIDE on the event source:

| Event source | Spoofing | Tampering | Information disclosure | Denial of service / wallet |
|---|---|---|---|---|
| **API Gateway / HTTP** | Missing auth, broken JWT, missing or weak API key. Same as a classic web app — see `domain-web-cloud.md` §1 and OWASP API Security Top 10. | URL/path/query/body manipulation; oversized requests bypassing limits. | Verbose error responses leaking environment / stack trace; unauthenticated routes leaking data. | Unbounded concurrency triggers cost explosion. |
| **S3 / blob / object-storage events** | Bucket-event source spoofing rare on AWS (the trigger comes from the platform), but cross-account triggering possible with misconfigured bucket policy. | File contents inherited from upload — untrusted. Filename, content type all attacker-controlled. | Event payload may contain sensitive object keys. | An attacker who can upload anonymously can trigger the function repeatedly. |
| **SQS / SNS / Pub/Sub / Service Bus** | Cross-account publish if topic/queue policy allows; attacker pushes attacker-controlled messages. | Message body attacker-controlled. Attribute spoofing if not signed. | Messages may sit in dead-letter queues with sensitive data. | Burst publishing → autoscaling fan-out → cost. |
| **EventBridge / Event Grid / Eventarc** | Schema spoofing if the function does not validate the source; cross-account event rules. | Same as SNS-class. | Topic permissions can leak to consumers not intended to see events. | Same as SNS-class. |
| **Stream (Kinesis, DynamoDB Streams, EventHub)** | Stream-source spoofing rare; record content attacker-controlled. | Records contain user data — untrusted. | Stream encryption not enabled by default in some configurations. | Slow consumer → backlog → throttling. |
| **Scheduled trigger (EventBridge cron, Cloud Scheduler)** | Schedule itself rarely attacker-controlled; mis-set cron expressions cause overlapping runs. | Trigger payload constant. | – | Mis-set schedules can run far more frequently than intended. |

**Heuristic: every event source is untrusted input.** Treat the event the same way a web app treats an HTTP request: validate schema, validate bounds, treat content as hostile. OWASP A05:2025 *Injection* applies just as forcefully to a Lambda parsing a Pub/Sub message as to a web app parsing an HTTP body. <!-- Audited 2026-09-16: OWASP Top Ten category ID corrected from A03 (2021 numbering) to A05:2025 Injection per owasp.org/Top10/2025/, retrieved 2026-09-16. -->

Specific traps:

- **JSON event-body injection.** Lambda code that does `eval(event.body)` or `JSON.parse` followed by un-validated property access leads to SSRF, command injection, or NoSQL injection in DynamoDB queries.
- **Filename/key injection.** A Lambda triggered on `s3:ObjectCreated:*` that constructs a shell command from `event.Records[0].s3.object.key` is a textbook command injection — and the attacker controls the key by naming the upload.
- **Cross-account event source.** EventBridge buses with overly broad `Principal: "*"` resource policies can be triggered by any AWS account; mitigate with explicit account allow-lists in the event policy.

---

## 3. Function execution role — least-privilege at scale

The execution role attached to a function is the function's identity in the cloud account. A compromised function with an over-permissive role becomes a Capital-One-class incident (`cloud-incident-case-studies.md` §1).

Common anti-patterns (Datadog State of Cloud Security 2025; AWS, Azure, GCP guidance):

- **Wildcard policies.** `Action: "*"`, `Resource: "*"`. Common in development; carried to production by accident.
- **Role reuse across many functions.** A single role attached to 50 functions; the union of their permissions is excessive for any individual function.
- **Cross-resource permissions.** A Lambda whose role can read every S3 bucket because one function legitimately reads one. Scope by ARN, ideally by tag or path prefix.
- **Permissions on the function's own identity.** `iam:PassRole`, `lambda:UpdateFunctionConfiguration` on the function's own ARN → self-modification; `iam:CreatePolicyVersion` → policy escalation.
- **Cross-account trust.** Role trust policies that allow `Principal: "*"` (external account assumption) without a condition on `sts:ExternalId`.

Mitigations:

- One role per function, scoped to that function's data sources by ARN.
- Use AWS Access Analyzer, Azure Defender for Cloud IAM findings, or GCP Recommender to identify unused or excessive permissions.
- Periodically validate via "what could this function do if compromised?" — the answer should be a small list, not an infinity of services.
- Layer with **resource-based policies** (bucket policy, KMS key policy) so even a maximally permissive function role can't act on resources the resource policy hasn't granted.

For full IAM treatment see `cloud-iam-and-identity.md`.

---

## 4. Function-event injection

OWASP's *A05:2025 Injection* applies to serverless functions through every event source. <!-- Audited 2026-09-16: corrected mislabelled category ID to A05:2025 Injection per owasp.org/Top10/2025/. --> The pattern is identical to classic injection: untrusted data interpolated into a privileged context.

Common contexts:

- **Shell-out from a Lambda.** `exec(`convert ${input} ${output}`)` — input is attacker-controlled. Treat as command injection. Use language-native libraries or `execFile`/`spawn` with arg arrays.
- **Database query construction.** `SELECT * FROM users WHERE name = '${event.body.name}'`. Use parameterised queries; for DynamoDB use the `KeyConditionExpression` and attribute values; for serverless RDS use the Data API with parameters.
- **Cloud-API call construction.** `s3.getObject({ Bucket: event.bucket, Key: event.key })` where the event is cross-account-attacker-controlled. Validate that `bucket` is in an allow-list before calling.
- **NoSQL injection in DynamoDB scans.** Filter expressions with attacker-controlled values.
- **SSRF from Lambda.** `axios.get(event.url)` — internal targets like `169.254.169.254` (the IMDS) or VPC peer addresses become reachable. Some Lambdas now run with metadata-access blocking; verify.
- **Insecure deserialisation.** `pickle.loads(event.body)` (Python), `unserialize($event)` (PHP), Java deserialisation. The OWASP serverless guidance is strong: do not deserialise untrusted data.

**Mitigation pattern**: validate event schema with JSON Schema, Pydantic, Zod, or equivalent at the top of the function. Reject early. Treat anything past schema validation as still untrusted for command-injection purposes.

---

## 5. Cold start abuse and timing oracles

Serverless functions start cold (no warm container) or warm (reused container). The difference is observable from outside (latency ~10× slower on cold start). This enables a few subtler attacks:

- **Side-channel via cold-start latency.** An adversary can probe a function's cold-start behaviour to learn things about the platform's autoscaler — a low-bandwidth signal at best, but in a multi-tenant cold-start side-channel a tenant might learn about its neighbours' warm-instance counts.
- **State leak between invocations.** Function containers are reused; module-level variables persist across invocations. A function that writes user-specific state to a module-level variable and reads it on the next invocation may serve user A's data to user B. *Documented in OWASP Serverless Top 10 and AWS Lambda documentation.* Mitigate by initialising request-scoped state inside the handler, not at module scope.
- **Warm-instance credential persistence.** STS credentials in environment variables are refreshed by Lambda, but custom-cached credentials in module scope may outlast their TTL. Recompute per invocation.

Cold-start abuse alone rarely produces a high-impact breach but combines with other primitives.

---

## 6. Layer / extension poisoning

Lambda Layers, Azure Function Extensions, and similar mechanisms bundle reusable code (SDKs, runtime patches) into the function. They are a supply-chain element specific to serverless.

Threats:

- **Public-layer compromise.** Community Lambda Layers (or vendor-published) modified to include a backdoor. *Not common, but possible.*
- **Cross-account layer abuse.** A layer published as `Principal: "*"` allows any AWS account to use it. If the layer has a vulnerability or backdoor, every consumer is impacted.
- **Layer-overwrite via attacker-controlled CI.** Compromised pipeline pushes a new version of an internal layer; functions using `$LATEST` pick up the malicious version.
- **Extensions abusing log streams.** Telemetry extensions have access to the function's stdout/stderr; a malicious extension can exfiltrate logs.

Mitigations: pin layer versions explicitly; do not use cross-account public layers in production except from trusted vendors; sign internal layers (Sigstore can sign Lambda Layer artefacts); enforce admission policy via CI/CD on `UpdateFunctionConfiguration` calls.

---

## 7. Orchestration (Step Functions, Durable Functions, Workflows)

Multi-step serverless flows are orchestrated with AWS Step Functions (Amazon States Language), Azure Durable Functions, GCP Workflows. The orchestrator itself is a stateful microservice with its own STRIDE applicable.

Threats:

- **Workflow definition tampering.** If CI/CD can update the workflow JSON without review, an attacker who controls a PR can insert a step that exfiltrates data.
- **State-machine privilege escalation.** Step Functions has a *role* that the orchestrator assumes for each task; a misconfigured role grants the entire workflow more privileges than any single task needs.
- **Long-running state holding secrets.** Orchestrators store input/output of each step. If steps process PII or secrets, the orchestration history retains them — sometimes for years.
- **Cross-account invocation.** Workflows that invoke Lambdas in other accounts via cross-account role assumption are common; trust policies that allow blanket account assumption become escalation paths.

Mitigations: review workflow definitions like code; scope orchestrator role to per-task least privilege; enable history-encryption-at-rest with a customer-managed KMS key; restrict cross-account invocation with explicit ARN and `ExternalId` conditions.

---

## 8. Queue, topic, and event-bus misconfigurations

Queues (SQS, Service Bus, Pub/Sub), topics (SNS, EventGrid), and event buses (EventBridge, Eventarc) are the connective tissue of event-driven systems. Common misconfigurations and threats:

- **Public-readable topics.** SNS topics with `Principal: "*"` and no condition. Public subscribers receive every message. Mitigation: scope by account; use `aws:SourceArn` / `aws:PrincipalOrgID` conditions.
- **Cross-account publishable queues / topics.** Allows attacker-controlled messages into your queue. Mitigation: restrict to specific source ARNs.
- **Dead-letter queues full of sensitive data.** Failed messages accumulate; if the DLQ has weaker access controls than the main queue, this becomes an info-disclosure threat.
- **No encryption in transit on internal hops.** Default AWS encrypts in transit; verify Azure and GCP defaults.
- **No encryption at rest with customer-managed KMS.** Default keys are AWS-managed; for high-sensitivity workloads use a customer-managed key with KMS key-policy scoping.
- **Missing message-level signing.** A subscriber receiving an EventBridge / SNS event may need to verify it actually came from the expected source. Some platforms (SNS) sign messages; others rely on transport-level identity. Verify.

For the connection to mesh and service-level threats, see `cloud-data-network-mesh.md` §§4-5.

---

## 9. Idempotency, retry storms, and Denial of Wallet

Serverless platforms automatically retry failed invocations and autoscale on burst. Both create threats:

- **Idempotency failures.** If a function is not idempotent (e.g. writes a charge to a payment processor) and the platform retries, the customer is charged twice. AT-LEAST-ONCE delivery semantics on Kinesis, SQS, EventBridge mean retries are guaranteed under failures. Mitigation: idempotency tokens in function calls; idempotency tables (DynamoDB) keyed by event-source ID + sequence number; framework-provided idempotency (AWS Powertools, Azure Functions idempotency packages).
- **Retry storms.** A downstream failure causes upstream functions to retry; retries amplify load on the failing service. With autoscaling, this magnifies into a self-inflicted DoS. Mitigate with circuit breakers (e.g. AWS Lambda destination DLQ + alarms; Azure Function Resilience patterns).
- **Denial of Wallet** (also called *EDoS* — Economic Denial of Sustainability). An attacker triggers expensive functions repeatedly; the cloud bill is the impact, not service unavailability. Lambda has reserved concurrency caps; without them, a function can scale to whatever the account quota allows. Mitigations: reserved concurrency, account-level concurrency limits, CloudWatch / Azure Monitor / Cloud Billing alerts, throttling at API Gateway or front door, cost-anomaly detection.

`mitre-attack-cloud-and-containers.md` notes T1496 *Resource Hijacking* as the contemporary cryptojacking impact in serverless; Denial of Wallet is the dual — cost rather than compute capture.

---

## 10. OWASP Serverless Top 10 mapping

OWASP Serverless Top 10 — formally *"The OWASP Top 10: Serverless Interpretation"* (October 2018; incubator project, no new release since) — adapts the web Top Ten to serverless contexts. The risks remain familiar; the **manifestation** is different. As a checklist alongside STRIDE: <!-- Audited 2026-05-20: verified OWASP Serverless Top 10 remains the 2018 interpretation document; project is still active incubator status per owasp.org/www-project-serverless-top-10/, retrieved 2026-05-20. -->

| Risk | Manifestation in serverless |
|---|---|
| Injection | Across every event-source type (`§4`). |
| Broken authentication | Often the API Gateway authoriser, not the function; misconfigured Cognito / Auth0 / Entra ID. |
| Sensitive data exposure | In function logs, environment variables, orchestration history, DLQs. |
| XXE | Rare in modern serverless; relevant only where XML parsers are used. |
| Broken access control | Function execution role too broad (`§3`); IAM not scoped per data path. |
| Security misconfiguration | Public topics/queues; cross-account trust without conditions; verbose error responses. |
| XSS | Function returns user-controlled data to a browser front-end without escaping. |
| Insecure deserialisation | `pickle`/`unserialize` on event body. |
| Vulnerable dependencies | Layer dependencies and `requirements.txt`/`package.json` ageing without scanning. |
| Insufficient logging & monitoring | No CloudTrail / Activity Logs on the function; no metric on invocation errors or duration anomalies. |

OWASP's Serverless FaaS Security Cheat Sheet supplements with prescriptive guidance. The deeper structural model (event-source-as-front-door, role-as-identity, idempotency, Denial of Wallet) is captured above.

---

## 11. WebAssembly at the edge — different sandbox, different threat model

<!-- Audited 2026-05-26: §11 added per GitHub feature request #11 (Disposition 1B in the issue #8 triage). Sources: WASI Preview 2 / WebAssembly Component Model (Bytecode Alliance); Cloudflare Workers, Fastly Compute@Edge, Fermyon Spin, WasmEdge, Wasmtime project docs — all retrieved 2026-05-26. -->

WebAssembly (Wasm) at the edge is in production at scale: Cloudflare Workers serves millions of requests per second on a Wasm runtime; Fastly Compute (formerly Compute@Edge), Spin (originally Fermyon Spin; now the CNCF `spinframework` project), WasmEdge, and Wasmtime dominate the server-side Wasm space. <!-- Audited 2026-09-16: first audit of §11 — Fastly product name is now "Compute" (docs at fastly.com/documentation/guides/compute/); Spin has moved to github.com/spinframework/spin and spinframework.dev. Retrieved 2026-09-16. --> The threat model differs materially from containers. **Do not assume container-trained TM patterns transfer.**

### 11.1 Capability-based sandbox vs syscall-based

A container shares the host kernel; Linux capabilities, seccomp, AppArmor / SELinux profiles, and namespaces are the isolation layers. A Wasm module **has no host syscalls by default** — the module's only interface to the outside world is the imports the host runtime explicitly grants. This is a *capability-based* sandbox: every file handle, network connection, clock, and source of randomness must be passed in. WASI (WebAssembly System Interface) is the standard for those capability grants.

Consequence for TM: the Wasm trust boundary is *every import the host grants the module*. List them, not the syscalls.

### 11.2 The WebAssembly Component Model

WASI Preview 2 / the Component Model (Bytecode Alliance, 2024 onwards) lets modules define typed interfaces and compose. A Rust component can import a Go component, which imports a Python component, all running in one process. Each component is independently sandboxed; capability grants flow through the import graph.

Consequence for TM: a Wasm application is a *graph of independently-sandboxed components* with explicit capability flows. The TM's DFD trust boundaries map to component boundaries within the graph — finer-grained than the container-or-not boundary.

### 11.3 Vendor edge-runtime comparison

| Runtime | Position | Capability model | Notes |
|---|---|---|---|
| **Cloudflare Workers** | Edge CDN-integrated; V8 isolates for JS, Wasm for compiled languages | Fetch + bindings (KV, R2, Durable Objects, D1, Queues) | Largest production deployment; ~millions req/s |
| **Fastly Compute** (formerly Compute@Edge) | Edge CDN-integrated; Lucet → Wasmtime | xqd / Fastly host calls | Capability-strict; module signing planned |
| **Spin** (`github.com/spinframework/spin`; originally Fermyon Spin) | Server-side microservices; CNCF Sandbox | WASI Preview 2 + custom triggers | SpinKube — Kubernetes operator for Wasm |
| **WasmEdge** | Edge + AI inference + Kubernetes integration | WASI; supports CNCF runtimes | Kubernetes Operator pattern for Wasm workloads |
| **Wasmtime** | Bytecode Alliance reference runtime | WASI native | General-purpose; embedded in many other runtimes |

### 11.4 Wasm-specific threats

- **Capability over-grant.** Granting `wasi:filesystem/preopens` for the whole filesystem when the module only needs one directory; granting `wasi:sockets/network` for arbitrary egress when one upstream service is required. The capability-model benefit is lost.
- **Component-confusion attacks.** A malicious component is loaded into a graph where it should not appear (typosquatted component name, dependency-confusion at the Wasm-component-registry layer). Apply `dependency-and-registry-threats.md` patterns to the component supply chain.
- **Cold-start cost abuse.** Wasm cold-start is fast (single-digit ms), but at edge scale a *successful* cold-start storm still costs the operator. Denial-of-Wallet patterns from §9 apply.
- **Host-binding API abuse.** Cloudflare's Durable Objects, R2 buckets, KV stores; Fastly's edge dictionaries; Fermyon's key-value services — each is a stateful surface the module can reach via the binding. Threat model each binding as a data flow with its own auth, quota, and integrity guarantees.
- **WASI capability drift on update.** A module update can quietly request more capabilities than the previous version; the host runtime grants them based on the manifest. Pin manifest reviews into the release process (cross-reference `cicd-overview.md`).
- **Module supply chain.** Wasm modules ship via OCI registries (since 2023+), via vendor-specific registries (Cloudflare Workers, Fastly Viceroy), or via wasm32-unknown-unknown binaries. Apply `supply-chain-frameworks.md` patterns (signing, SBOM, attestation) to the module supply chain; the Wasm-OCI integration makes Sigstore signing of Wasm modules straightforward where the registry supports it.

### 11.5 When to choose Wasm over containers from a TM perspective

- Choose Wasm when the threat model values **fine-grained, per-component capability isolation** and the team can accept the capability-grant discipline at design time.
- Choose Wasm when the workload pattern is **request/response at edge latency budgets** that containers cannot meet.
- Choose containers when the workload needs unrestricted system calls, broad library compatibility, or persistent runtime state that does not map cleanly to Wasm's request-scoped execution.
- Choose containers when the team's CI/CD, signing, SBOM and registry tooling is container-centric and the migration cost outweighs the security benefit.

The sandbox model is genuinely better-by-default; the operational maturity is genuinely behind containers in 2026. Match the choice to the team's maturity, not to the headline claim.

---

## 12. Cross-references and live sources

- For execution-role / IAM treatment in depth, see `cloud-iam-and-identity.md` §§2–4.
- For supply-chain threats on function layers and dependencies, see `container-supply-chain.md`.
- For pipeline-side threats deploying functions, see `cicd-overview.md` and `iac-threats.md`.
- For data-store, queue, and storage misconfiguration patterns beyond serverless, see `cloud-data-network-mesh.md` §§1–2.
- For mitigations (least privilege, encryption, observability), see `cloud-native-mitigations.md`.
- For ATT&CK Cloud techniques (especially T1190, T1496, T1567), see `mitre-attack-cloud-and-containers.md` §2.
- For classic web threats reaching serverless via API Gateway, see `domain-web-cloud.md` and `attack-libraries.md`.

Live sources to fetch when applying this file:

- AWS Lambda Security Best Practices (`docs.aws.amazon.com/lambda/latest/dg/lambda-security.html`).
- Azure Functions security baseline.
- Google Cloud Functions security overview.
- OWASP Serverless Top 10 (`owasp.org/www-project-serverless-top-10/`).
- OWASP Serverless FaaS Security Cheat Sheet.
- NIST SP 800-204 / 800-204A.

[Gap — provider-specific cold-start side-channel research is ongoing; this file captures the general pattern but does not enumerate specific Lambda or Azure Functions findings from 2024–2026 research conferences. Consult academic literature (USENIX Security, S&P) for the current state.]
