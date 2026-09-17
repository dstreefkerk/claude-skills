# AI/ML Threat Modelling — Overview and Routing

> Source synthesis. Anchors back to: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014); Microsoft, *Threat Modeling AI/ML Systems and Dependencies* (Marshall, Parikh, Kiciman, Kumar, AETHER, 2019); MITRE ATLAS (`atlas.mitre.org`); OWASP GenAI Security Project, *Top 10 for LLM Applications 2026* and *Top 10 for Agentic Applications 2026*; NIST AI RMF 1.0 (2023); Biggio & Roli, *"Wild Patterns"* (2018); Papernot et al., *"SoK: Security and Privacy in Machine Learning"* (2018).

<!-- Audited 2026-09-16: OWASP LLM Top 10 references updated from the 2025 to the 2026 edition (LLM10:2025 Unbounded Consumption -> LLM06:2026; LLM03:2025 Supply Chain -> LLM04:2026; System Prompt Leakage -> LLM08:2026 Hidden Context Exposure) per genai.owasp.org/resource/owasp-genai-llm-top-10-2026/, retrieved 2026-09-16. ASI Top 10 2026 IDs re-verified unchanged. -->

The four-question framework from Shostack still applies to AI/ML systems. The framework does not change. What changes is what *"the system"* and *"what could go wrong"* mean. This file routes you into the other AI references.

## Table of contents

1. The four questions applied to AI/ML
2. What is "the system" for AI/ML — the pipeline view
3. Where STRIDE adapts cleanly and where it does not
4. AI-specific elements that do not map to standard STRIDE
5. Two universal heuristics for AI threat modelling
6. Decision tree — where to read next
7. The "prompt is untrusted input" mental model
8. The "pipeline is the system" mental model

---

## 1. The four questions applied to AI/ML

Shostack's four questions — what are we working on, what can go wrong, what are we going to do about it, did we do a good job — anchor AI/ML threat modelling just as they anchor general software (see `../SKILL.md`, *The Four Questions*).

| Question | AI/ML specifics |
|---|---|
| What are we working on? | Draw a **DFD of the full ML pipeline**, not just the deployed model. Data collection, labelling, training, model registry, deployment, serving, inference, monitoring, feedback. See `ai-pipeline-threats.md` §2. Trust boundaries cluster at: data ingress, training/serving boundary, model artefact storage, prompt/context boundary, tool-invocation boundary. |
| What can go wrong? | Standard STRIDE applies to the pipeline (`stride.md`), **plus** the AI-specific attack categories: evasion, poisoning, model extraction, model inversion, membership inference (`adversarial-ml-attacks.md`); for LLMs and generative AI, the OWASP LLM Top 10 2026 (`llm-and-generative-ai-threats.md`); for agents, the OWASP ASI Top 10 2026 (`agentic-ai-threats.md`). MITRE ATLAS (`mitre-atlas.md`) gives the ATT&CK-style adversary lens. |
| What are we going to do about it? | Per-attack-category mitigations plus pipeline-stage mitigations: adversarial training, input/output filtering, system-prompt defence, differential privacy, watermarking, model cards, content policies, red-teaming, sandboxing, allow-listing of tools. See `ai-mitigations.md`. |
| Did we do a good job? | Validation by red-teaming against the OWASP Top 10s and ATLAS tactics, plus pipeline-conformance checks. NIST AI RMF *Measure* function (`ai-governance-and-requirements.md` §1) gives the structure. |

A complete deliverable answers all four for the AI pipeline, not just the model. *(See `processing-and-validation.md` §1 for the general "where to start" structure.)*

---

## 2. What is "the system" for AI/ML — the pipeline view

Threat modelling beginners commonly draw a DFD that shows only the deployed model serving inferences. That misses where most AI/ML threats live. The system is the *whole pipeline*:

```
                                  (Trust boundary)
                                        |
[Data sources]──>[Collection]──>[Labelling]──>[Training]──>[Model registry]
                                        |
                                  (Trust boundary)
                                        |
                            [Deployment]──>[Serving / inference]
                                        |
                                  (Trust boundary)
                                        |
                            [Monitoring]──>[Feedback / re-training]
```

Each stage is a separate target. Microsoft's *Threat Modeling AI/ML Systems and Dependencies* (Marshall et al. 2019, §"Key New Considerations") makes the same point: *"Training Data stores and the systems that host them are part of your Threat Modeling scope. The greatest security threat in machine learning today is data poisoning."*

Detail by stage is in `ai-pipeline-threats.md`.

---

## 3. Where STRIDE adapts cleanly and where it does not

Standard STRIDE (`stride.md`) covers a substantial part of the AI threat surface — the parts that look like ordinary software. A summary:

| STRIDE letter | AI/ML manifestation |
|---|---|
| **S**poofing | Spoofing the training-data provider; spoofing the model-registry; spoofing user identity in a prompt context; impersonating one agent in a multi-agent system |
| **T**ampering | **Data poisoning** (training-set tampering — `adversarial-ml-attacks.md` §3); **model tampering** (registry compromise, backdoored weights); **prompt tampering** (indirect prompt injection — `llm-and-generative-ai-threats.md` §1); **memory poisoning** in agents (`agentic-ai-threats.md` §6) |
| **R**epudiation | Disputing whether a model output occurred or was authentic; deepfake/synthesised content denying its own origin; agent action repudiation when tool calls aren't logged |
| **I**nformation Disclosure | **Training-data extraction** (Carlini et al. 2021); **membership inference**; **model inversion**; **hidden-context exposure** (system-prompt leakage, LLM08:2026); sensitive-information disclosure via the inference path |
| **D**enial of Service | Classic DoS on inference endpoints; **unbounded consumption** (LLM06:2026); **denial of wallet** via expensive queries; **cascading failures** in agent systems (ASI08:2026) |
| **E**levation of Privilege | Excessive agency / over-privileged tools; **identity & privilege abuse** in agents (ASI03:2026); jailbreaks that bypass content policy; agent escapes via unexpected code execution (ASI05:2026) |

So STRIDE is not replaced — it is *extended*. The extensions are the categories below.

---

## 4. AI-specific elements that do not map to standard STRIDE

Four broad categories are AI-specific. Each has its own reference.

- **Adversarial perturbation at inference (evasion).** Crafted inputs cause misclassification. White-box, black-box, transfer. (Goodfellow et al. 2014; Madry et al. 2018; Carlini & Wagner 2017.) Closest STRIDE analogue: Tampering — but the *technique* and *defences* are different. See `adversarial-ml-attacks.md` §2.
- **Training-data poisoning.** Modifying the training set to corrupt the deployed model. Targeted (induce specific misclassification or backdoor) or untargeted (degrade accuracy). Closest STRIDE analogue: Tampering of a data store — but the *consequence* (a model that misbehaves on production data the attacker may not even touch) is unique. See `adversarial-ml-attacks.md` §3.
- **Model extraction, inversion, membership inference.** Privacy attacks against the *model itself*. Closest STRIDE analogue: Information Disclosure — but the *channel* (querying a deployed model to recover training data or model parameters) does not appear in classical STRIDE. See `adversarial-ml-attacks.md` §§4-6.
- **Prompt injection and jailbreaks (LLMs and generative AI).** Natural-language inputs that override the system prompt or safety training. Direct (user types it) or indirect (the model reads it from retrieved content). Closest STRIDE analogue: Spoofing of an instruction source plus EoP via the model itself — but the *substrate* (an LLM that cannot reliably distinguish data from instructions) is novel. See `llm-and-generative-ai-threats.md` §1; Greshake et al. 2023; Wei et al. 2023.

A useful mental shortcut: STRIDE asks *which security property is violated*. The AI-specific categories ask *which ML-pipeline invariant is violated* — training-data integrity, model integrity, model confidentiality, prompt-channel integrity, tool-invocation safety. The pipeline invariants are the additions.

---

## 5. Two universal heuristics for AI threat modelling

Add these to the twelve universal heuristics in `../SKILL.md`:

- **Threat model the training pipeline, not just the deployed model.** *(Marshall et al. 2019, "Key New Considerations": data poisoning is the greatest current threat, and detection is hard.)*
- **Treat the prompt as untrusted input.** The LLM cannot reliably distinguish between the system prompt, user input, retrieved content, and tool output. Any text the model sees can be an instruction, regardless of where it came from. *(Greshake et al. 2023.)*

Apply these to every AI threat-modelling exercise. They are the AI analogue of "draw the trust boundary" and "every flow crossing a boundary deserves attention" from the general skill.

---

## 6. Decision tree — where to read next

| Situation | Start here |
|---|---|
| First time threat-modelling any AI/ML system | This file, then `ai-pipeline-threats.md` and `adversarial-ml-attacks.md` |
| LLM-integrated app, RAG, chatbot, copilot | `llm-and-generative-ai-threats.md` (OWASP LLM Top 10 2026) |
| Agent that calls tools, browses, files tickets, sends emails | `agentic-ai-threats.md` (OWASP ASI Top 10 2026) |
| Classical ML pipeline (fraud detection, recommender, classifier) | `ai-pipeline-threats.md` + `adversarial-ml-attacks.md` |
| Need an ATT&CK-style adversary catalogue for AI | `mitre-atlas.md` |
| Choosing defences | `ai-mitigations.md` |
| Privacy in training data, model outputs, federated learning | `ai-privacy-techniques.md` (extends `privacy-techniques.md`) |
| Regulatory / governance frame (NIST AI RMF, EU AI Act, Australia Voluntary AI Safety Standard, ISO 42001) | `ai-governance-and-requirements.md` |
| Worked examples | `ai-case-studies.md` |

For the general (non-AI) decision tree see `../SKILL.md`, *Choosing a technique*. For domain-specific cross-cuts (web, cloud, accounts, crypto, human factors) the existing `domain-*.md` files apply unchanged.

---

## 7. The "prompt is untrusted input" mental model

LLMs and generative AI systems share one fundamental property: **they cannot reliably distinguish data from instructions**. The system prompt, the user's typed input, the retrieved document, the email an agent reads, the output of a tool call — to the model, they are all just tokens in the context window. *(Greshake et al. 2023; OWASP LLM01:2026.)*

The implication for threat modelling:

- Every source of text that reaches the model's context is a **trust boundary**.
- A retrieved web page is functionally equivalent to a user prompt as far as instruction-following goes — and the attacker controls the web page.
- The classic "validated input" pattern fails: there is no validator that reliably separates legitimate content from embedded instructions, because the model itself is the parser. *(See `processing-and-validation.md` §12 — "validated" is a red flag — which generalises here.)*
- Defences shift from *parsing the input* to *constraining the model's authority* (sandboxing tools, human approval, capability containment) and *separating untrusted content from instructions structurally* (delimiters, system-prompt design, output filtering). See `ai-mitigations.md` §3.

This mental model drives the LLM and agentic threat categories in `llm-and-generative-ai-threats.md` and `agentic-ai-threats.md`.

---

## 8. The "pipeline is the system" mental model

Classical software threat modelling treats *the running program* as the system. AI/ML threat modelling treats *the running program plus the pipeline that produced it* as the system, because the pipeline determines model behaviour as much as the runtime code does. *(Marshall et al. 2019.)*

Concretely:

- A **backdoor inserted at training time** is invisible at deployment time. Standard SDL practices for deployed code do not detect it. *(Microsoft #2a Targeted Data Poisoning.)*
- A **third-party pre-trained model** is supply-chain risk in the same way an OSS library is, but the failure mode (subtle behavioural compromise) is harder to detect than CVE-style flaws. *(OWASP LLM04:2026 Supply Chain.)*
- **Training-data provenance** matters for the same reason source-code provenance matters. Datasheets for Datasets (Gebru et al. 2018) and model cards (Mitchell et al. 2019) are the AI/ML equivalents of an SBOM. *(See `ai-mitigations.md` §6.)*
- **Re-training and feedback loops** make the pipeline a moving target. Nightly retrains create nightly opportunities for poisoning. *(See `ai-pipeline-threats.md` §10 on Monitoring and Feedback.)*

This is why every AI threat model must extend its DFD into the training side of the system — even when the deployment team has no operational control over training (e.g. using a third-party LLM). In the third-party case, the supply-chain trust boundary becomes the most important boundary in the diagram.

---

## Notes on coverage and currency

This file synthesises material from sources dated 2019 to 2026. The field moves quickly; check the specific references in each file for retrieval dates. Where the canonical taxonomy has shifted recently — for example, OWASP LLM Top 10 went through major revisions between 2023 and 2026 (2023, 2025 and 2026 editions), and ATLAS reached 16 tactics in v5.1.0 (November 2025), moved to calendar versioning with monthly releases from v2026.05 (May 2026), and is at v2026.09 (15 September 2026) at audit time — the file in question states the version it captures. <!-- Audited 2026-05-20: ATLAS 16-tactic expansion timeline corrected (v5.1.0 Nov 2024 added Lateral Movement; v5.4.0 Feb 2025 added Command and Control; v5.6.0 May 2025 current). --> <!-- Audited 2026-09-16: ATLAS timeline re-corrected against github.com/mitre-atlas/atlas-data/releases (retrieved 2026-09-16): Command and Control added in v4.9.0 (22 Apr 2025); Lateral Movement added in v5.1.0 (7 Nov 2025) making 16 tactics; v5.6.0 released 4 May 2026 (last semantic-versioned release); calendar versioning YYYY.MM from v2026.05 (27 May 2026); current v2026.09 (15 Sep 2026). The 2026-05-20 comment's years were off by one. -->
