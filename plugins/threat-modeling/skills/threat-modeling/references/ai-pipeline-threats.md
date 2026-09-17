# AI/ML Pipeline Threats — STRIDE Across the Lifecycle

> Sources: Microsoft, *Threat Modeling AI/ML Systems and Dependencies* (Marshall, Parikh, Kiciman, Kumar, AETHER, 2019; retrieved May 2026 from `learn.microsoft.com/en-us/security/engineering/threat-modeling-aiml`); Kumar, O'Brien, Albert, Viljoen, Snover, *Failure Modes in Machine Learning* (Microsoft, 2019, arXiv:1911.11034); ENISA, *AI Cybersecurity Challenges — Threat Landscape for Artificial Intelligence* (2020) and *Securing Machine Learning Algorithms* (2021); Trail of Bits research on ML security; NCC Group's *Practical Attacks on Machine Learning Systems*; Gebru et al., *Datasheets for Datasets* (2018); Mitchell et al., *Model Cards for Model Reporting* (FAccT 2019).

<!-- Audited 2026-09-16: OWASP LLM Top 10 references remapped from the 2025 to the 2026 edition (LLM03:2025 Supply Chain -> LLM04:2026; LLM05:2025 Improper Output Handling -> LLM10:2026; LLM06:2025 Excessive Agency -> LLM03:2026; LLM07:2025 System Prompt Leakage -> LLM08:2026 Hidden Context Exposure; LLM10:2025 Unbounded Consumption -> LLM06:2026) per genai.owasp.org/resource/owasp-genai-llm-top-10-2026/, retrieved 2026-09-16. ATLAS technique and tactic names updated to v2026.09 wording per github.com/mitre-atlas/atlas-data (retrieved 2026-09-16). Stage 4 gains a model-serialisation mitigation line. -->

This file applies STRIDE (`stride.md`) across the AI/ML pipeline stage by stage. The premise from `ai-ml-overview.md` §8 — **the pipeline is the system** — drives this analysis. Each stage is a separate target; threats and mitigations at each stage compose into the overall posture. For the attack taxonomy that motivates several entries here see `adversarial-ml-attacks.md`; for LLM specifics see `llm-and-generative-ai-threats.md`; for defences in detail see `ai-mitigations.md`.

## Table of contents

1. The canonical pipeline DFD
2. Stage 1 — Data sources and collection
3. Stage 2 — Data labelling
4. Stage 3 — Training
5. Stage 4 — Model registry / artefact storage
6. Stage 5 — Deployment
7. Stage 6 — Serving and inference
8. Stage 7 — Monitoring
9. Stage 8 — Feedback and re-training
10. Cross-stage threats
11. Microsoft's three "Key New Considerations"

---

## 1. The canonical pipeline DFD

The DFD elements for an AI/ML system, drawn at the level of granularity needed for design-time threat modelling:

| Element type | Specific elements in an ML pipeline |
|---|---|
| External entities | Data providers, labellers, end-users, model consumers, third-party ML services |
| Processes | Collection job, labelling tooling, training job, evaluation job, deployment pipeline, serving runtime, monitoring/logging service, feedback aggregator |
| Data stores | Raw-data store, labelled-data store, feature store, model registry, prediction log, monitoring datastore, feedback store |
| Data flows | Data flow at every arrow above, particularly: data ingest → collection; collected → labelling; labelled → training; training → model; model → registry; registry → serving; user query → serving → user response; serving → monitoring; monitoring → feedback → re-training |
| Trust boundaries | Around: data provider/collection; labeller/labelled store; training/serving (often *the* most important boundary in ML systems); user/serving; tenant/tenant in multi-tenant deployments |

A useful convention: draw the trust boundary between **training and serving** prominently. This boundary is where data-poisoning impact crosses into deployed-system impact, and where most ML-specific threat modelling tension lives.

The rest of this file walks each stage and applies STRIDE letters.

---

## 2. Stage 1 — Data sources and collection

### What it does

Acquires raw data from sources — user behaviour logs, public datasets, third-party providers, sensors, scraped web content. Often the most weakly controlled stage.

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | A malicious party impersonates a trusted data provider; spoofed sensors | Data provenance lacks attestation |
| **T** Tampering | **Data poisoning at source.** Public datasets that anyone can edit. Sensor data manipulation. *(See `adversarial-ml-attacks.md` §3.)* | Greatest current ML threat (Marshall et al. 2019) |
| **R** Repudiation | A provider denies supplying poisoned data | Provenance logging not standard |
| **I** Information Disclosure | The collection job exposes PII or confidential data to operators | Data minimisation often skipped |
| **D** Denial of Service | Provider blocks future access; data feeds disabled | Particularly bad for online-learning systems |
| **E** Elevation of Privilege | Compromised collection job becomes a vector to write into downstream stores | If the collection job has write access to the data lake |

### Mitigations

- Provenance tracking. Datasheets for Datasets (Gebru et al. 2018) document where data came from, how it was collected, known biases, consent basis. *(See `ai-mitigations.md` §6.)*
- Cryptographic signing of feed contents where the provider supports it.
- Data minimisation. *(See `privacy-techniques.md` §7.1; `ai-privacy-techniques.md` §2.)*
- Anomaly detection on input volume and distribution.
- Sandboxed collection workers with narrow write scopes.

### Cross-references

- `attackers-and-assets.md` §"Supply-chain attackers".
- `mitre-atlas.md` AML.TA0003 (Resource Development).
- `domain-web-cloud.md` for cloud-stored data lakes.

---

## 3. Stage 2 — Data labelling

### What it does

Adds ground-truth labels to collected data. Often outsourced to crowdsourcing platforms, BPO vendors, or annotation services. Can also be derived (weak supervision, semi-supervised labelling).

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | Sybils on crowdsourcing platforms; one worker masquerading as many | Affects label quality and label-poisoning resistance |
| **T** Tampering | **Label-flipping attacks** — a single malicious labeller can flip labels for many samples. *(Biggio et al. 2012.)* | Cheap and effective |
| **R** Repudiation | A labeller denies producing certain labels | Audit trails often weak |
| **I** Information Disclosure | The labelling task surfaces sensitive data to external workers | PHI, financial records, trade secrets |
| **D** Denial of Service | Labellers withhold work; provider collapses | Concentration risk |
| **E** Elevation of Privilege | Compromised labelling tool reaches the labelled-data store | Privilege-bridging across stages |

### Mitigations

- Multi-labeller agreement (e.g. require 3 labellers; reject when disagreement is high).
- Honeypot tasks — tasks with known correct answers — to detect malicious or sloppy labellers.
- Sensitive-data redaction before labelling; route only the minimum necessary to external workers.
- Audit logs that tie each label to a worker identity and a timestamp.
- Same provenance-tracking discipline as Stage 1 (datasheets) applied to labels.

### Cross-references

- `domain-accounts-identity.md` §"Account life cycle" for managing labeller identities.
- `mitre-atlas.md` AML.T0020 (Training Data Poisoning) for the downstream impact.

---

## 4. Stage 3 — Training

### What it does

Trains a model on the labelled data. Includes feature engineering, model selection, hyperparameter tuning, fine-tuning of pre-trained models, RLHF for language models.

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | Spoofed pre-trained checkpoint downloaded as a base; spoofed gradients in distributed training | Hub-account compromise is a recurring real-world pattern |
| **T** Tampering | **Backdoor insertion** during training — particularly when training is outsourced. *(Marshall et al. 2019, "Tampering through 3rd party MLaaS".)* Tampering with hyperparameters or training code | Backdoors invisible at test time |
| **R** Repudiation | Cannot reproduce training to verify what was done | Reproducibility is a security control |
| **I** Information Disclosure | Training logs reveal sensitive features; gradient leaks in federated learning. *(See `ai-privacy-techniques.md` §4.)* | |
| **D** Denial of Service | Training runs sabotaged; non-convergence forced via poisoning | |
| **E** Elevation of Privilege | Training infrastructure reachable from the inference path; compromise crosses the training/serving boundary | The most consequential EoP in ML systems |

### Mitigations

- Reproducible training — pinned dependencies, deterministic seeds where feasible, signed training artefacts.
- Strict trust boundary between training infrastructure and serving infrastructure. Training credentials do not deploy. Serving credentials do not train.
- Code review for training code with the same rigour as production code.
- Adversarial training as a defence against evasion. *(Madry et al. 2018; see `adversarial-ml-attacks.md` §2.)*
- Differential privacy in training to bound poisoning influence and to defend against extraction. *(See `ai-privacy-techniques.md` §1.)*
- When using third-party MLaaS, treat the provider as an attacker for threat-modelling purposes. *(Marshall et al. 2019, "Key New Considerations" §3.)*

### Cross-references

- `adversarial-ml-attacks.md` §§3-4 for poisoning and backdoor detail.
- `mitre-atlas.md` AML.TA0001 (AI Attack Adaptation — named AI Attack Staging until ATLAS v2026.08) for the attacker's training-side activity.
<!-- Audited 2026-05-20: tactic name updated from "ML Attack Staging" to canonical "AI Attack Staging" per ATLAS v5.6.0 (retrieved 2026-05-20). -->
<!-- Audited 2026-09-16: AML.TA0001 renamed "AI Attack Adaptation" in ATLAS v2026.08 (1 Sep 2026) per github.com/mitre-atlas/atlas-data/releases, retrieved 2026-09-16. -->

---

## 5. Stage 4 — Model registry / artefact storage

### What it does

Stores the trained model. Versions, signs, distributes to deployment pipelines. Frequently a hub (internal artefact registry, MLflow, Hugging Face, vendor model registry).

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | A malicious actor uploads a model named like a trusted one (typo-squatting in model hubs) | Documented in public hubs |
| **T** Tampering | Model weights modified after training; embedded backdoor inserted into the artefact | Detection difficult without reproducible training |
| **R** Repudiation | Cannot verify which user uploaded a given model version | |
| **I** Information Disclosure | Model artefacts available to unauthorised consumers; trained-in PII recoverable from weights | *(See `adversarial-ml-attacks.md` §6.)* |
| **D** Denial of Service | Registry unavailable; deployment pipeline blocked | |
| **E** Elevation of Privilege | Registry compromise gives the attacker effective control of every deployed model | High-blast-radius target |

### Mitigations

- Cryptographic signing of model artefacts. Verify at deployment. *(Apply existing `domain-cryptosystems.md` guidance.)*
- Authentication and authorisation for upload and download, separately.
- Access logs with the same retention as code-repository logs.
- Reproducible builds for sensitive models, so deployment can verify by re-deriving the hash.
- Treat the registry as critical infrastructure for the AI programme.
- Treat **loading a model file as executing code**. Pickle-based formats (`.pkl`, `.pt`/`.bin` via `torch.load`, joblib) run arbitrary code on deserialisation; prefer safe formats (safetensors, GGUF, ONNX) for distribution, scan or reject pickle artefacts at the registry boundary, and load untrusted models only in a sandbox. *(ATLAS AML.T0010.003 AI Supply Chain Compromise: Model; case study AML.CS0030 Malicious Models on Hugging Face.)* <!-- Audited 2026-09-16: model-serialisation line added — identified as a coverage gap; ATLAS IDs per dist/v6/ATLAS-2026.09.yaml, retrieved 2026-09-16. -->

### Cross-references

- `attackers-and-assets.md` §"Supply-chain attackers".
- `mitre-atlas.md` AML.T0002 (Acquire Public AI Artifacts) — the attacker side of artefact compromise.
- OWASP LLM04:2026 Supply Chain (`llm-and-generative-ai-threats.md` §8).
- `container-supply-chain.md` (cloud-native extension) for the image-signing, attestation, and SBOM disciplines that model registries should inherit. *(See also `cicd-overview.md` for pipeline-side controls.)* <!-- Audited 2026-05-20: added cross-references to container-supply-chain.md and cicd-overview.md — model registries inherit the same supply-chain disciplines. -->

---

## 6. Stage 5 — Deployment

### What it does

Moves the model from registry into serving infrastructure. Containerisation, orchestration, environment configuration, secrets binding.

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | A spoofed deployment job pushes a malicious model | CI/CD identity matters |
| **T** Tampering | Configuration tampering at deployment (e.g. disabling rate limits, swapping the system prompt) | |
| **R** Repudiation | Cannot determine which engineer or pipeline made a deployment | |
| **I** Information Disclosure | Secrets injected at deployment leak into model context, logs, or metadata | System-prompt credential leakage (`llm-and-generative-ai-threats.md` §11) starts here |
| **D** Denial of Service | Deployment blocks production traffic; bad rollout takes down serving | |
| **E** Elevation of Privilege | Deployment job has broader permissions than necessary | |

### Mitigations

- Standard deployment-pipeline hardening (signed images, branch protection, deploy-time verification). The existing `domain-web-cloud.md` guidance applies; for cloud-native deployments see `cicd-overview.md`, `container-supply-chain.md`, and `kubernetes-threats.md` in the cloud-native and CI/CD extensions. <!-- Audited 2026-05-20: added cross-references to cicd-overview.md, container-supply-chain.md, and kubernetes-threats.md so deployment-stage controls inherit the cloud-native and CI/CD baseline disciplines. -->
- Separate identities for the deployment job vs the serving runtime.
- Validate model signature against registry record at deploy time.
- Configuration as code, reviewed before rollout.

---

## 7. Stage 6 — Serving and inference

### What it does

Receives user queries, runs them through the deployed model, returns predictions. The user-facing surface. For LLMs and agents, the prompt-context-tool-response loop sits here.

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | User-identity spoofing on the serving API; spoofed prompts inside a multi-tenant context | |
| **T** Tampering | **Evasion / adversarial perturbation** of inputs (`adversarial-ml-attacks.md` §2); **prompt injection** for LLMs (`llm-and-generative-ai-threats.md` §§1-5); RAG context tampering | The most query-able threat surface |
| **R** Repudiation | Cannot tie a model output to a specific request, especially under async or batched serving | Affects accountability for harmful outputs |
| **I** Information Disclosure | **Training-data extraction** (`adversarial-ml-attacks.md` §6; Carlini et al. 2021); **model inversion**; **membership inference**; **hidden-context exposure** (LLM08:2026; system-prompt leakage in the 2025 edition); cross-tenant RAG leakage (LLM08:2025) | All extraction attacks live here |
| **D** Denial of Service | Inference compute exhaustion; **Denial of Wallet** on pay-per-token services; long-context attacks; cascading agent failures (ASI08:2026) | OWASP LLM06:2026 Unbounded Consumption |
| **E** Elevation of Privilege | Tool-calling agents elevate via excessive agency (LLM03:2026); jailbreaks bypassing safety policy; sandbox escape in code-execution tools (ASI05:2026) | All agent EoP lives here |

This stage takes most of the LLM/agent Top 10 risks. Read this row alongside `llm-and-generative-ai-threats.md` and `agentic-ai-threats.md`.

### Mitigations

- Authentication and authorisation on every inference endpoint.
- Rate limits, token quotas, cost telemetry.
- Output filtering — block known-sensitive sequences, validate output schema, sanitise before downstream consumption (LLM10:2026 Improper Output Handling).
- Adversarial detectors as a layer (feature squeezing, input transformations, anomaly detection on input distribution).
- Tenant isolation in the prompt-and-retrieval path.
- For agents: tool sandboxing, narrow tool schemas, human-in-the-loop gates on irreversible actions.

### Cross-references

- `llm-and-generative-ai-threats.md` §§5-14 for LLM-specific.
- `agentic-ai-threats.md` §§4-13 for agent-specific.
- `adversarial-ml-attacks.md` §2 for evasion; §§5-7 for extraction-class attacks.
- `mitre-atlas.md` AML.TA0000 (AI Model Access) and AML.TA0007 (Defense Evasion).
<!-- Audited 2026-05-20: tactic name updated from "ML Model Access" to canonical "AI Model Access" per ATLAS v5.6.0 (retrieved 2026-05-20). -->
- `mitigations.md` per STRIDE letter for general mitigations.

---

## 8. Stage 7 — Monitoring

### What it does

Captures inference logs, performance metrics, drift signals, feedback signals. Feeds into re-training and into incident response.

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | Spoofed feedback (artificial up/down votes) | Affects re-training |
| **T** Tampering | Tampering with logs or drift signals to hide an attack in progress | |
| **R** Repudiation | Insufficient logging to attribute an output to its inputs and model version | Hampers post-incident analysis |
| **I** Information Disclosure | Logs contain prompts, retrieved documents, user PII; over-broad access to monitoring data | A common real-world leak path |
| **D** Denial of Service | Log pipeline overrun; monitoring blind during attack | |
| **E** Elevation of Privilege | Monitoring credentials reach into serving or training infrastructure | Apply the same separation as in §4 |

### Mitigations

- Log retention and access scoped to incident-response need, not to broad analytics use.
- Sensitive-data redaction at the logging boundary (prompts and outputs are often the most sensitive content the system handles).
- Independent monitoring path for security-relevant events — do not co-locate with operational logs the application owners can mute.
- Tamper-evident logs for the inference path.

---

## 9. Stage 8 — Feedback and re-training

### What it does

Aggregates user feedback, drift signals, fresh data; triggers re-training (continuous learning) or scheduled re-training. The loop that turns the pipeline into a closed system.

### STRIDE applied

| Letter | Threat | Notes |
|---|---|---|
| **S** Spoofing | Spoofed feedback flooding from one attacker to look like many users | |
| **T** Tampering | **Feedback poisoning** — a special case of training-data poisoning where the attacker drives the labels through fake feedback. *(The Tay chatbot pattern.)* | |
| **R** Repudiation | Cannot trace re-training back to specific feedback events | |
| **I** Information Disclosure | Re-training pipelines that send raw user inputs back to training infrastructure leak information across the training/serving boundary | |
| **D** Denial of Service | Feedback DDoS overwhelms aggregator | |
| **E** Elevation of Privilege | Feedback aggregator that can directly write to the training-data store bypasses normal data-governance | |

### Mitigations

- Authenticate feedback sources; rate-limit per source.
- Apply Stage 1 (data collection) controls to feedback streams — they are a data source.
- Robust statistics on feedback (median over mean; outlier filtering).
- Human review before re-training on novel or sparse feedback signals.

### Cross-references

- The Tay chatbot incident (Microsoft, 2016) is the canonical real-world example; see `ai-case-studies.md`.
- `experimental-approaches.md` §4 — the existing brief treatment of adversarial ML connects here.

---

## 10. Cross-stage threats

Some threats cross stages and are best modelled by looking at the pipeline as a whole rather than stage by stage.

- **Training/serving boundary compromise.** An attacker who reaches one side often eventually reaches the other. Defence in depth via separate identities, credentials, networks, and reviews.
- **Data provenance loss.** When data flows through multiple stages without provenance, attribution after an incident is impossible. Datasheets-for-Datasets discipline at every stage.
- **Concept drift exploitation.** Attackers monitor for drift-driven re-training events and time poisoning to coincide.
- **Multi-tenant cross-contamination.** A poisoned tenant's training data, feedback, or context affects another tenant's outputs. Tenant isolation needs to extend through the pipeline, not just at serving.

---

## 11. Microsoft's three "Key New Considerations"

Marshall, Parikh, Kiciman & Kumar (2019) frame the AI threat-modelling shift as three changes to how you draw trust boundaries. They are worth memorising — these are the prompts a security review should always raise:

- **"Assume compromise/poisoning of the data you train from as well as the data provider."** Training data and its provider are inside your threat-modelling scope. Data poisoning is the greatest current ML threat because detection and mitigation standards are immature and dependence on uncurated public data is high.
- **"Identify actions your model(s) or product/service could take which can cause customer harm online or in the physical domain."** Attacks on AI/ML systems can spill into the physical world. Any path from a model output to a physical or psychological harm to users is a critical risk.
- **"Identify all sources of AI/ML dependencies as well as frontend presentation layers in your data/model supply chain."** The supply chain — pre-built models, datasets, MLaaS providers, API consumers acting as façades — is part of the threat surface even when those parties are authenticated.

Each of those questions yields several sub-questions in the Microsoft document. Bring them all to design reviews of AI systems. The full enumeration is at `learn.microsoft.com/en-us/security/engineering/threat-modeling-aiml`; treat that page as the canonical companion to this file.
