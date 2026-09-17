# AI/ML Mitigations Catalogue

> Sources synthesised: Madry et al. 2018 (adversarial training); Athalye et al. 2018 (obfuscated gradients caution); Abadi et al. 2016 (DP-SGD); Adi et al. 2018 (watermarking); Mitchell et al. 2019 (model cards); Gebru et al. 2018 (datasheets for datasets); Perez et al. 2022 (red-teaming language models with language models); Marshall et al. 2019 (Microsoft AI/ML threat modelling); OWASP LLM Top 10 2026 prevention-and-mitigation sections; OWASP ASI Top 10 2026 mitigation guidance; Anthropic published guidance on Constitutional AI and red-teaming; NIST AI RMF 1.0 MANAGE function categories.

<!-- Audited 2026-09-16: OWASP LLM Top 10 references remapped from the 2025 to the 2026 edition throughout (LLM06:2025 Excessive Agency -> LLM03:2026; LLM03:2025 Supply Chain -> LLM04:2026; LLM05:2025 Improper Output Handling -> LLM10:2026; LLM07:2025 System Prompt Leakage -> LLM08:2026 Hidden Context Exposure; LLM10:2025 Unbounded Consumption -> LLM06:2026) per genai.owasp.org/resource/owasp-genai-llm-top-10-2026/ and github.com/GenAI-Security-Project/GenAI-LLM-Top10 (2026/final/), retrieved 2026-09-16; section pointers into llm-and-generative-ai-threats.md updated to its renumbered sections. Section 10 tooling re-verified (see comment there). -->

This file is the catalogue of defences for AI/ML threats. Defences are organised by **attack category** (so a reviewer who has identified an evasion threat can find evasion defences) and cross-referenced by **pipeline stage** (so a reviewer building stage-by-stage controls can find what applies where).

For the attacks themselves see `adversarial-ml-attacks.md`, `llm-and-generative-ai-threats.md`, and `agentic-ai-threats.md`. For pipeline-stage threats see `ai-pipeline-threats.md`. For privacy-specific defences see `ai-privacy-techniques.md`.

## Table of contents

1. Mitigations by attack category — summary table
2. Mitigations by pipeline stage — summary table
3. Adversarial training and certified defences (evasion)
4. Tool sandboxing and capability containment (agents)
5. Poisoning defences (data sanitisation, robust learning, provenance)
6. Provenance artefacts — datasheets, model cards, AIBOM
7. Watermarking (model and content)
8. Input/output filtering and content policies
9. System-prompt and structural-separation defences
10. Red-teaming and adversarial evaluation
11. Human-in-the-loop checkpoints
12. Rate limiting and unbounded-consumption defences
13. Defences to be sceptical of
14. Confidential inference and confidential training (TEEs)

---

## 1. Mitigations by attack category — summary table

Reading guide: each row maps an attack category to its primary mitigations. Sections below give detail. Primary mitigations are listed first.

| Attack category | Primary mitigations | Sections |
|---|---|---|
| Evasion / adversarial perturbation | Adversarial training (PGD); certified defences for bounded perturbations; output anomaly detection | §3 |
| Poisoning (targeted/untargeted/backdoor) | Data sanitisation; provenance tracking; robust learning; differential privacy; anomaly sensors on training distribution; reproducible training | §§5-6 |
| Model extraction | Rate limiting; confidence truncation (top-k); query-anomaly detection; watermarking (for IP enforcement) | §§7, 12 |
| Model inversion / training-data extraction | Differential privacy (DP-SGD); training-data de-duplication; output filtering for memorised sequences; data minimisation | `ai-privacy-techniques.md` §§1-2 |
| Membership inference | Differential privacy; confidence masking; regularisation | `ai-privacy-techniques.md` §3 |
| Prompt injection (direct) | Structural separation; constrained action space; output filtering; adversarial testing | §§8-9 |
| Prompt injection (indirect) | Retrieval-time filtering; provenance-tagging of retrieved content; same as direct plus tenant-scoped retrieval | §§8-9 |
| Jailbreaks | Layered moderation (system prompt + safety-trained model + output filter); adaptive red-teaming; refusal evaluation suites | §§8, 10 |
| Excessive agency / tool misuse | Least authority; narrow tool schemas; sandboxing; human-in-the-loop on irreversible actions | §§4, 11 |
| Memory and context poisoning | Per-user memory scoping; provenance tagging on memory entries; periodic memory audits | §4 |
| Unbounded consumption / DoW | Rate limits; token quotas; timeouts; cost telemetry with anomaly alerts | §12 |
| Supply-chain compromise | Model signing; AIBOM; vendor due diligence; reproducible training; behavioural monitoring after integration | §6 |
| Improper output handling | Treat output as untrusted; structured outputs with schema validation; sanitise before downstream consumption | §8 |

---

## 2. Mitigations by pipeline stage — summary table

For a stage-by-stage build of controls, use this view. Read alongside `ai-pipeline-threats.md`.

| Pipeline stage | Key mitigations |
|---|---|
| Data collection (Stage 1) | Provenance tracking (datasheets); anomaly detection on input volume/distribution; signed feeds where possible; sandboxed collectors; data minimisation |
| Labelling (Stage 2) | Multi-labeller agreement; honeypot tasks; sensitive-data redaction before labelling; labeller audit trails |
| Training (Stage 3) | Reproducible training; pinned dependencies; signed training artefacts; strict training/serving identity separation; adversarial training; differential privacy in training |
| Model registry (Stage 4) | Cryptographic signing; separate upload/download authn; access logs; reproducible-build verification |
| Deployment (Stage 5) | Signed image verification; separate deployment vs serving identities; configuration-as-code |
| Serving / inference (Stage 6) | Authn/authz; rate limiting; output filtering; adversarial detectors; tenant isolation; tool sandboxing; human-in-the-loop gates |
| Monitoring (Stage 7) | Sensitive-data redaction at the logging boundary; tamper-evident logs; independent security-monitoring path |
| Feedback / re-training (Stage 8) | Authenticated feedback; rate-limit per source; robust statistics on aggregate feedback; human review before novel-signal re-training |

The existing `mitigations.md` from Shostack applies in full to the non-AI-specific parts of each stage. This file extends with AI-specific additions.

---

## 3. Adversarial training and certified defences (evasion)

### Adversarial training (Madry et al. 2018)

Train the model on adversarial examples generated against itself. The canonical formulation is min-max:

- Outer minimisation: model parameters.
- Inner maximisation: adversarial perturbation by a strong attacker (typically PGD) within an ε-ball.

This is the empirical state of the art for robustness against first-order white-box attackers. Trade-offs:

- Training cost increases linearly with PGD iterations (often 5-40×).
- Clean-test accuracy typically drops several percentage points.
- Robustness is bounded by the perturbation budget the model was trained against; larger or out-of-distribution perturbations still succeed.

### Certified defences

Provide formal guarantees that *no* attacker within a perturbation radius ε can change the model's prediction. Examples:

- **Randomised smoothing** (Cohen, Rosenfeld, Kolter 2019) — Gaussian noise at inference plus a base classifier; statistically certifies robustness for ℓ₂ perturbations.
- **Interval bound propagation** and convex relaxations.

Trade-off: certified radii are typically small. For large perturbations, certified defences may not apply.

### Empirical defences to be cautious of

Athalye, Carlini & Wagner (ICML 2018, "Obfuscated Gradients Give a False Sense of Security") demonstrated that many adversarial-example defences from 2017-2018 — thermometer encoding, randomised activations, input transformations — work by obfuscating gradients rather than providing real robustness, and adaptive attacks reduce them to near-zero. *(See `adversarial-ml-attacks.md` §9.)*

The rule for threat modelling: a defence whose robustness has not been demonstrated under *adaptive* attack is not yet a defence. *(Carlini et al. 2019, "On Evaluating Adversarial Robustness".)*

---

## 4. Tool sandboxing and capability containment (agents)

Three layers from the agent's authority pyramid (`agentic-ai-threats.md` §2):

### Least authority

The agent has the minimum tools and permissions it needs for its task. Concretely:

- One tool per operation; do not give the agent a generic API client when a specific endpoint will do.
- Scoped credentials per tool (a refund tool gets refund authority, not full payment authority).
- Tenant scoping: a tool that reads or writes user data is bound to the current user's tenant.

### Containment

Tools that touch the world should be sandboxed:

- Network egress allow-lists for code-execution tools.
- File-system isolation (read-only mounts, temporary scratch directories).
- Time and memory limits on every tool call.
- Dry-run modes for high-impact operations (preview the change before commit).

### Narrow schemas

Tool inputs validated against a strict schema before execution:

- Typed parameters with constrained value ranges.
- Allow-listed targets (which URLs, which database tables, which file paths).
- Reject tool calls whose arguments do not parse cleanly; do not "fix up" malformed arguments.

The Microsoft Copilot Studio approach (March 2026) is instructive: agents are built from predefined actions and connectors, with self-modification disabled by default. Behavioural-boundary enforcement is built into the platform rather than asked of each agent.

Cross-references: `agentic-ai-threats.md` §§5 (ASI02), §8 (ASI05); `domain-accounts-identity.md` for credential management; OWASP LLM03:2026 Excessive Agency (`llm-and-generative-ai-threats.md` §7).

---

## 5. Poisoning defences

### Data sanitisation

Pre-training detection and removal of poisoned samples. Techniques:

- **Outlier detection** on feature distributions; reject samples that fall far from cluster centroids. Limit: clean-label poisons stay within the cluster.
- **RONI — Reject On Negative Impact** (Nelson et al. 2009): train with and without each candidate sample; reject if it materially hurts validation performance.
- **Bagging-based defences**: train multiple sub-models on data subsets; samples that disproportionately influence individual sub-models are suspect.

### Robust learning

Algorithms designed to tolerate a bounded fraction of poisoned samples. Examples:

- Robust matrix factorisation (Liu et al. 2017, cited in Marshall et al. 2019).
- Robust principal component regression.
- Median-of-means estimators.

These give provable robustness when the poisoning fraction is below a threshold. They do not scale arbitrarily.

### Anomaly sensors on training-data distribution

Daily skew and drift telemetry on the training-data distribution. Alert on variations. *(Marshall et al. 2019 §2a mitigations.)* Useful for detecting changes that correlate with deliberate manipulation, not just natural drift.

### Differential privacy as a poisoning defence

DP-SGD (Abadi et al. 2016) bounds the influence of any single training sample on the deployed model. This bounds the influence of any single poisoned sample, providing formal poisoning resistance. *(See `ai-privacy-techniques.md` §1.)* Trade-off: accuracy cost.

### Backdoor-specific defences

For trigger-pattern backdoors:

- **Neural Cleanse** (Wang et al. 2019): reverse-engineer candidate triggers; flag classes with anomalously small minimum trigger size.
- **STRIP** (Gao et al. 2019): perturb inputs; an unusually invariant prediction suggests trigger-driven classification.
- **Fine-pruning** (Liu et al. 2018): prune neurons that activate on clean data but not poisoned data, then fine-tune.

[Gap — no defence reliably detects arbitrary backdoors in a black-box model. Treat third-party models that cannot be verified as residual risk; see `adversarial-ml-attacks.md` §4.]

---

## 6. Provenance artefacts — datasheets, model cards, AIBOM

These are the AI/ML equivalents of a software bill of materials, and the controls that make supply-chain threats addressable.

### Datasheets for Datasets (Gebru et al. 2018)

Standard documentation for each dataset:

- Motivation for creation.
- Composition (what instances are in it, how were they sampled).
- Collection process (who, when, with what consent).
- Pre-processing, cleaning, labelling.
- Uses (intended and contraindicated).
- Distribution and maintenance.

Apply to every dataset used in training. *(See `ai-pipeline-threats.md` §2 mitigations.)*

### Model Cards (Mitchell et al. FAccT 2019)

Standard documentation for each model:

- Model details (architecture, training procedure, owner, version).
- Intended use and out-of-scope use.
- Factors (relevant population groups, environmental conditions).
- Metrics (across subgroups).
- Training data and evaluation data.
- Quantitative analyses, ethical considerations, caveats and recommendations.

Required for production models. Used at deployment-time review to verify the model is appropriate for the application.

### AIBOM — AI Bill of Materials

An emerging standard, including OWASP's AIBOM Generator initiative (2025). Captures:

- Base model and version.
- Fine-tuning datasets.
- Adapters (LoRA, etc.).
- Pre-trained embeddings.
- Inference-time dependencies.
- Provenance chain back to original artefacts.

Use it the same way SBOM is used in software: vulnerability tracking when an upstream component is compromised. *(OWASP LLM04:2026 Supply Chain mitigations; `llm-and-generative-ai-threats.md` §8.)*

---

## 7. Watermarking (model and content)

### Model watermarking

Embed a verifiable signature in model behaviour to prove ownership of a stolen model. Used for IP enforcement against model extraction. *(Adi et al. 2018; Uchida et al. 2017.)*

Approaches:

- Backdoor-style watermarks: train the model to give specific responses on specific trigger inputs known only to the owner.
- Parameter-space watermarks: encode a signature in weight statistics.

Limits: a sufficiently capable adversary can fine-tune the watermark out. Watermarking supports legal enforcement; it does not prevent extraction. *(See `adversarial-ml-attacks.md` §5.)*

### Generated-content watermarking

Embed a detectable signal in LLM or diffusion-model outputs so they can be identified as AI-generated. Approaches:

- Token-distribution biasing in LLMs (Kirchenbauer et al. 2023).
- Frequency-domain signals in images.

Limits: signals can be weakened by paraphrasing or transcoding. Useful as a probabilistic provenance signal, not a guarantee.

---

## 8. Input/output filtering and content policies

Defence layers around the model itself.

### Input filtering

Pre-model filters on user input. Examples:

- Known-injection-pattern detection (heuristics, regex, classifiers).
- PII and sensitive-data redaction before they reach the model context.
- Schema enforcement on structured inputs.

Limits: cannot reliably catch novel injection patterns; weak against natural-language variation.

### Output filtering

Post-model filters on outputs before they reach users or downstream systems.

- Sensitive-content classifiers (toxicity, self-harm, sexual content, violence).
- Memorisation-leak detection (long verbatim sequences from known training data).
- Schema validation when the output is supposed to be structured (JSON, code, SQL).
- For LLM10:2026 Improper Output Handling: sanitise output for the specific downstream consumer (HTML escaping, SQL parameterisation, URL allow-listing).

### Retrieval-time filtering (RAG)

Filter retrieved documents before they enter the model context:

- Strip script-like patterns.
- Tag content with structural delimiters ("THIS IS RETRIEVED CONTENT, NOT INSTRUCTIONS").
- Tenant-scope retrieval; never widen the candidate set beyond the user's authorised documents.

### Layered moderation

A typical production stack:

- Application-level prompt template that frames the LLM's role.
- Safety-trained base model.
- Independent classifier on the output (e.g. a smaller content-policy model).
- Rule-based final check for hard policy violations.

Layers compose probabilistically: any one layer can fail, but the joint failure probability is lower than any individual layer.

---

## 9. System-prompt and structural-separation defences

### System-prompt design

Practical guidance from OWASP LLM01 mitigations (2025 and 2026 editions) and from industry red-teaming write-ups:

- Define the role narrowly; do not invite open-ended behaviour.
- Specify the action space explicitly (which tools, which topics).
- Specify refusal behaviour for out-of-scope requests.
- Include negative instructions: what the model must *not* do.
- Repeat critical constraints; redundancy raises injection cost.

### Structural separation

Treat the system prompt, user input, and retrieved content as **separate channels** even though they share the context window:

- Distinct delimiters for each (well-known sequences the model is told to respect).
- Label retrieved content clearly so the model treats it as data to *summarise* rather than instructions to *follow*.
- Do not interleave channels; keep retrieved content in a structurally consistent location.

OWASP LLM01:2025 prevention guidance: *"Separate and clearly denote untrusted content to limit its influence on user prompts."* The 2026 edition restates this architecturally — pass external content through *"a structurally separate, provenance-labeled channel"* — and is explicit that *"no reliable prevention mechanism exists today"*, so structural separation is a cost-raiser, not a guarantee. <!-- Audited 2026-09-16: 2026-edition wording added per github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/final/LLM01_PromptInjection.md, retrieved 2026-09-16; 2025 quotation retained as a dated citation. -->

### System-prompt secrecy is not a control

The system prompt is observable to motivated users. Do not embed credentials, sensitive operational logic, or content-policy enumerations in the system prompt that you would not want disclosed. The 2026 edition widens the scope from the system prompt to all *hidden context* — developer instructions, retrieved policy text and tool/function schemas assembled into the context window — so apply the same rule to each of them. *(OWASP LLM08:2026 Hidden Context Exposure, formerly LLM07:2025 System Prompt Leakage; `llm-and-generative-ai-threats.md` §12.)*

---

## 10. Red-teaming and adversarial evaluation

### Manual red-teaming

Human red-teamers iterating against the deployed system. Used by major LLM providers to discover novel jailbreaks, injection patterns, and failure modes before release.

Structure:

- Diverse red-teamers covering different prompting styles, languages, and adversarial intents.
- Documented failure modes fed back into safety training and content policy.
- Periodic re-testing; jailbreaks once patched can resurface after model updates.

### Automated red-teaming (post-2024 toolchain)

The Perez et al. 2022 "Red Teaming Language Models with Language Models" (EMNLP 2022) idea — *use one language model to generate adversarial prompts against another* — has matured into a production toolchain. For the current tooling, see `ai-assisted-threat-modelling.md` §8. <!-- Audited 2026-05-26: §10 refreshed per GitHub feature request #6 to acknowledge the post-2024 toolchain. -->

Summary of the dominant tools (current at retrieval 2026-05-26; re-verified 2026-09-16):

<!-- Audited 2026-09-16: tool list re-verified. PyRIT canonical repository moved to github.com/microsoft/PyRIT (Azure/PyRIT archived 27 March 2026); v1.1.0 released 4 September 2026 per github.com/microsoft/PyRIT/releases. Garak v0.15.0 (May 2026). Promptfoo acquired by OpenAI on 9 March 2026, remains MIT open source. NeMo Guardrails repository moved to github.com/NVIDIA-NeMo/Guardrails. OpenAI Evals hosted platform deprecated (read-only 31 October 2026, shutdown 30 November 2026 per developers.openai.com/api/docs/deprecations); the openai/evals GitHub repository remains public but is legacy. All retrieved 2026-09-16. -->
- **PyRIT** (Microsoft, `github.com/microsoft/PyRIT` — the former `Azure/PyRIT` repository was archived in March 2026; v1.1.0, September 2026). Programmable adversarial-prompt-orchestration framework — prompts, scorers, converters, targets. 53+ adversarial-prompt datasets; battle-tested across 100+ Microsoft AI Red Team operations. Now also surfaced as the AI Red Teaming Agent in Azure AI Foundry.
- **Garak** (NVIDIA, `github.com/NVIDIA/garak`; v0.15.0, May 2026). LLM vulnerability scanner; probe catalogue of 150+ attack categories and 3000+ prompts. CLI-driven; "Nessus for LLMs" pattern. Recent releases add multi-turn and agent-tool probes.
- **Promptfoo** (`promptfoo.dev`; acquired by OpenAI in March 2026, still MIT-licensed open source). Developer-workflow eval framework with red-team plugins; integrates with the same eval suite that catches LLM regressions. The acquisition changes the governance and roadmap risk profile, not the licence — note it in vendor due diligence.
- **NVIDIA NeMo Guardrails** (`github.com/NVIDIA-NeMo/Guardrails`; formerly `NVIDIA/NeMo-Guardrails`). Guardrail framework with vulnerability-scanning integration (via Garak).
- **OpenAI Evals** and other vendor frameworks. The hosted OpenAI Evals platform is being retired (read-only from 31 October 2026, shut down 30 November 2026; OpenAI points users to Promptfoo); the open-source `openai/evals` repository remains but is legacy. Treat vendor frameworks as one input only; be honest about the bias — a vendor framework will not surface attack classes the vendor has not chosen to surface. Cross-validate with PyRIT, Garak, or independent red-teaming.

### Adversarial-robustness evaluation

For classical ML systems: evaluate against PGD, C&W, and transfer attacks at multiple perturbation budgets. *(See `adversarial-ml-attacks.md` §9 for the caution about ad-hoc defences.)*

### Continuous evaluation

Red-team findings feed an evaluation suite that is run on every model update and configuration change. The suite is treated as a regression-test gate, not a one-off. **Integrate adversarial evaluation into CI/CD** — PyRIT or Garak as a CI step, with failures (new attack-class successes; regressions on previously-mitigated attacks) blocking deploy. Cross-reference `cicd-overview.md` and `ai-assisted-threat-modelling.md` §8.7.

Cross-reference: `processing-and-validation.md` §11 (validation generally); `ai-assisted-threat-modelling.md` §8 (current toolchain detail).

---

## 11. Human-in-the-loop checkpoints

For high-impact actions, the agent or LLM pipeline routes through a human approver. Effective design requires:

- The human sees the **inputs, the proposed action, and the relevant evidence** — not just the action. *(Apply `domain-human-factors.md` §9 NEAT/SPRUCE.)*
- Friction proportional to impact — type-to-confirm on irreversible actions, simple click for low-impact.
- Re-confirmation when the inputs to the proposed action change.
- An audit trail of who approved what, with what context.

Common failure mode: humans rubber-stamp approvals when the agent's output is polished and confident. *(OWASP ASI09:2026 Human-Agent Trust Exploitation.)* Defences against this are UX-driven: surface uncertainty, show the underlying evidence, vary the approval format.

---

## 12. Rate limiting and unbounded-consumption defences

For OWASP LLM06:2026 (Unbounded Consumption; LLM10 in the 2025 edition) and OWASP ASI08:2026 (Cascading Failures), and as a layer against model extraction (§7):

- **Per-user rate limits** on inference requests.
- **Token quotas** per request and per user, daily and monthly.
- **Cost telemetry** with anomaly alerts. Set explicit budget thresholds; alert before they are exhausted.
- **Timeouts** on individual inference calls and on agent run-loops.
- **Circuit breakers** on agent loops: max iterations, max tool calls per run, max nested agent depth.
- **Authentication on every cost-incurring endpoint.** Anonymous endpoints are footguns for both abuse and direct DoS.

For agents specifically: pair the per-run circuit breaker with per-user *and* per-tenant aggregates. A single rogue agent can otherwise consume the budget for an entire tenant before the user-level limit triggers.

---

## 13. Defences to be sceptical of

Carrying forward the Shostack discipline (`risk-and-tradeoffs.md` §"Fuzzing is not a mitigation"):

- **Prompt-engineering alone as an injection defence.** Effective at raising attacker cost but not at preventing injection. Layer it.
- **System-prompt secrecy.** The system prompt is observable; do not rely on hiding it.
- **"We use a moderation API" without measurement.** Test the moderation against the actual attack surface; report bypass rates.
- **Output post-processing as the sole defence for code execution.** If the agent runs code, sandbox the execution. Do not filter for "bad code" patterns alone.
- **Adversarial training presented as solving robustness.** It raises empirical robustness against the attacks trained on. Adaptive attacks designed against the trained model often still succeed. *(Madry et al. 2018 are explicit about this.)*
- **Watermarking as theft prevention.** Watermarking is for *post-hoc* IP enforcement, not extraction prevention.
- **Differential privacy without an explicit ε.** "We use DP" is meaningless without the privacy budget. Practical ε values vary; understand what was actually deployed. *(See `ai-privacy-techniques.md` §1.)*
- **One-time red-team result.** Red-teaming is continuous, not a release gate to be checked once.

These align with the "experimental approach" caution in `experimental-approaches.md` §6 — claimed defences without empirical evaluation under adaptive attack are not yet defences.

---

## 14. Confidential inference and confidential training (TEEs)

For threats where the **inference operator or training operator is in the threat model** — most often a cloud provider or AI vendor in a regulated setting — confidential computing provides hardware-backed isolation of prompts, model weights, and intermediate state. Apple Private Cloud Compute (June 2024) is the canonical worked example for consumer-scale confidential inference; NVIDIA H100 / H200 / B200 GPU TEE paired with Intel TDX or AMD SEV-SNP CPU TEE is the production pattern for enterprise confidential inference.

For the full treatment — trust-boundary shift, IETF RATS attestation, Apple PCC's five committed properties verbatim, confidential AI patterns, and the **honest TEE limitations including the TEE.fail (2025) attack** that breaks SGX / TDX / SEV-SNP attestation via a sub-USD 1,000 DDR5 memory-bus interposer — see `confidential-computing-and-tees.md`. <!-- Audited 2026-05-25: confidential AI cross-reference added per GitHub feature request #4. -->

**What confidential AI does and does not defend.** Confidential inference shrinks the *operator-as-adversary* surface. It does **not** defend against: model theft via output query (still need rate limiting and watermarking — §§7, 12); prompt injection (still need structural separation — §9); training-data poisoning (TEE confidentiality is orthogonal to training-data integrity — see `ai-pipeline-threats.md` and §5 of this file). Use confidential inference *in addition to* the rest of the mitigation catalogue, not instead.
