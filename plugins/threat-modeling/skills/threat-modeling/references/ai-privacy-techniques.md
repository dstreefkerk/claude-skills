# AI Privacy Techniques

> Sources: Dwork & Roth, *The Algorithmic Foundations of Differential Privacy* (FnT 2014); Abadi et al., *"Deep Learning with Differential Privacy"* (CCS 2016, DP-SGD); Kairouz et al., *"Advances and Open Problems in Federated Learning"* (Foundations and Trends 2021); McMahan et al., *"Communication-Efficient Learning of Deep Networks from Decentralized Data"* (AISTATS 2017, federated averaging); Carlini et al., *"Extracting Training Data from Large Language Models"* (USENIX Security 2021); Shokri et al., *"Membership Inference Attacks Against Machine Learning Models"* (IEEE S&P 2017); Fredrikson et al., *"Model Inversion Attacks That Exploit Confidence Information"* (CCS 2015); PLOT4AI library (`plot4.ai`, Isabel Barberá; 138 threats across 8 categories as of 2026 — re-verified 2026-09-16).

<!-- Audited 2026-09-16: OWASP LLM Top 10 IDs remapped to the 2026 edition (LLM02 unchanged; LLM03:2025 Supply Chain -> LLM04:2026) per genai.owasp.org/resource/owasp-genai-llm-top-10-2026/; ATLAS AML.T0020 name updated to "Training Data Poisoning" per ATLAS v2026.09; PLOT4AI re-verified at 138 threats / 8 categories with two category names corrected to the canonical wording on plot4.ai/library; closing cross-reference section numbers corrected. All retrieved 2026-09-16. -->

This file extends `privacy-techniques.md` (Solove, LINDDUN, Contextual Integrity, FIPs) for AI/ML systems. The earlier file's frameworks apply unchanged to AI; this file adds the AI-specific privacy mechanics: differential privacy, federated learning, training-data extraction defences, and the PLOT4AI threat library.

For the canonical privacy-attack catalogue (inversion, membership inference, extraction) see `adversarial-ml-attacks.md` §§5-7. For the policy and governance frame see `ai-governance-and-requirements.md`.

## Table of contents

1. Differential privacy fundamentals
2. Data minimisation for AI
3. Defences against membership inference and training-data extraction
4. Federated learning and its privacy concerns
5. PLOT4AI — privacy-oriented threat library for AI
6. Mapping to Solove and LINDDUN
7. Practical guidance for AI privacy threat modelling

---

## 1. Differential privacy fundamentals

### Definition

A randomised mechanism *M* is **(ε, δ)-differentially private** if for all neighbouring datasets *D* and *D'* (differing in one record), and all outputs *S*:

> Pr[M(D) ∈ S] ≤ exp(ε) · Pr[M(D') ∈ S] + δ

Intuitively: the presence or absence of any single record changes the output distribution by at most a factor of exp(ε), plus a small additive δ. ε is the **privacy budget**; smaller ε means stronger privacy. *(Dwork & Roth 2014, §2.)*

### Why it matters for AI

DP bounds what any attacker can learn about a single training record from the model output. This is the strongest formal defence against:

- Membership inference (`adversarial-ml-attacks.md` §7).
- Model inversion (§6).
- Training-data extraction (§§6 and 15 of `llm-and-generative-ai-threats.md`).

It also bounds the influence of a single poisoning sample, providing formal poisoning resistance. *(See `ai-mitigations.md` §5.)*

### DP-SGD (Abadi et al. 2016)

The canonical mechanism for DP training of neural networks:

- Clip per-sample gradients to a bound *C*.
- Add Gaussian noise calibrated to *C* and to (ε, δ).
- Track cumulative privacy loss across training steps (the privacy accountant).

Trade-off: noise reduces accuracy. The practical sweet-spot ε depends on dataset size, model architecture, and downstream task; values in the single digits are common for usable utility but provide moderate (not strong) formal privacy.

### Operational discipline

- **"We use DP" is not a claim — state ε and δ.** *(See `ai-mitigations.md` §13 cautions.)*
- **Group privacy.** DP guarantees apply to single records; if multiple records refer to the same individual, the effective ε for that individual scales linearly.
- **Composition.** Repeated DP queries against the same data degrade the cumulative guarantee. The privacy budget is a finite resource.
- **Local DP** (noise added at the data source before the curator sees anything) vs **central DP** (noise added by a trusted curator). Local DP is stronger but typically requires much higher ε for the same utility.

### Limits

- DP at usable ε is not airtight. It bounds the *rate* of information leak per record, not the absolute prevention of it.
- DP does not address aggregate properties of the population (a DP-trained model can still reveal that, say, most users of a service have a particular attribute).
- DP does not defend against everything: it does not address fairness, hallucination, or unsafe outputs — only the privacy of training records.

---

## 2. Data minimisation for AI

Data minimisation is the simplest and most effective privacy control for AI/ML. The Fair Information Practices (FIPs, see `privacy-techniques.md` §7.3) and Solove's Taxonomy (§1 of that file) both put data minimisation first.

Practical applications:

- **Don't train on what you don't need.** A model that only needs sentiment doesn't need PII; redact before training.
- **De-duplicate.** Carlini et al. 2021 show that duplicated training records are disproportionately extractable. De-duplication reduces both memorisation and dataset size.
- **Aggregate before training where possible.** If the task is population-level, train on aggregates rather than individual records.
- **Time-bound retention.** Drop training data after the model is trained and the data is no longer needed for re-training or evaluation.
- **Tenant-scoped fine-tuning.** Customer data used for fine-tuning should produce tenant-specific weights when possible, not be baked into shared models. *(OWASP LLM02:2026 Sensitive Information Disclosure and LLM04:2026 Supply Chain mitigations.)*

The Holly Towle 10 PII principles from `mitigations.md` §"Mitigating Privacy Threats" apply directly. So do the Seven Laws of Identity from `requirements-cookbook.md` §7.

---

## 3. Defences against membership inference and training-data extraction

The canonical attacks are in `adversarial-ml-attacks.md` §§6-7 and `llm-and-generative-ai-threats.md` §15. Defences in approximate order of formal strength:

### Differential privacy (DP-SGD)

The strongest formal defence. See §1 above. Trade-off: accuracy cost; demands engineering investment.

### Training-data de-duplication

Reduces memorisation rate. Carlini et al. 2021 show duplicates are disproportionately extractable; de-duplication is straightforward and high-value.

### Output-time filtering for memorised sequences

Detect and block outputs that match long verbatim sequences in known training data. Effective for high-entropy data (UUIDs, API keys, code), less effective for natural-language paraphrase. Useful as a layer.

### Regularisation

Dropout, weight decay, early stopping. Reduce overfitting and therefore memorisation. Partial defence; well-tuned attackers still succeed.

### Confidence masking

For membership-inference defence specifically: return only top-k labels rather than the full softmax distribution. Raises attack cost. *(Shokri et al. 2017 evaluate this; useful but not airtight.)*

### Adversarial regularisation

Train against a shadow-attack classifier. The model is encouraged to produce outputs that an attack classifier cannot distinguish into "in-training" vs "not-in-training". *(Nasr, Shokri, Houmansadr 2018.)*

### Limits

For LLMs and very large models, the practical state of the art is: aggressive de-duplication, DP-SGD at fine-tuning time when feasible, output filtering for high-entropy sequences, and the assumption that *some* memorisation is residual. *(Carlini et al. 2021 conclusion.)*

---

## 4. Federated learning and its privacy concerns

### Definition

A training paradigm in which the data stays on user devices (or in client silos) and only model updates are shared with a central aggregator. *(McMahan et al. 2017, federated averaging; Kairouz et al. 2021 survey.)*

Federated learning is **not automatically private**. It is a *paradigm* that creates different privacy trade-offs, not a privacy mechanism.

### Privacy properties

- Data never leaves the device. Reduces some attack surfaces (a central data breach cannot leak raw user data because the central party never sees it).
- Model updates *can* leak information about the training data. Gradient-leakage attacks (Zhu et al. 2019, "Deep Leakage from Gradients") show that raw gradients from a single batch can reveal the underlying inputs.

### Defences within federated learning

- **Secure aggregation** (Bonawitz et al. 2017): cryptographic protocol so the central aggregator sees only the *sum* of client updates, not any individual update.
- **Differential privacy on client updates** (DP-FedAvg, Geyer et al. 2017): each client adds noise to its update before sending.
- **Local DP**: noise added on-device before transmission.

### Threats specific to federated learning

- **Malicious clients can poison the global model** by sending crafted updates. Robust aggregation rules (median, trimmed mean, Krum) partially defend. *(Blanchard et al. 2017.)*
- **Backdoor attacks via federated learning** (Bagdasaryan et al. 2020): malicious clients embed a backdoor that survives federated aggregation.
- **Central aggregator compromise** exposes whatever the aggregator sees. If updates are not encrypted, gradient leakage applies.

### When to consider federated learning

Useful when raw data cannot leave a trust boundary (regulatory or user-trust reasons) and the aggregate model is still useful. Not useful when the dataset is small (the aggregation noise dominates) or when individual records are themselves the analysis target.

Cross-references: `mitre-atlas.md` AML.T0020 (Training Data Poisoning) applies in federated settings via malicious clients; `ai-pipeline-threats.md` §4 (Training) applies stage by stage to the federated case.

---

## 5. PLOT4AI — privacy-oriented threat library for AI

PLOT4AI ("Practical Library Of Threats 4 Artificial Intelligence") is Isabel Barberá's threat-modelling library for AI systems. It contains 138 threats across 8 categories (as of 2026) presented as elicitation cards. *(`plot4.ai`; PLOT4AI is licensed CC-BY-SA 4.0.)*

### The 8 categories (current PLOT4AI taxonomy, retrieved 2026-05-20; re-verified 2026-09-16)

| Category | Scope |
|---|---|
| Data & Data Governance | Data quality, provenance, methodology, training procedure |
| Privacy & Data Protection | Privacy classes; identifiability, linkability (LINDDUN-style coverage) |
| Bias, Fairness & Discrimination | Algorithmic bias, fairness across populations, discrimination harms |
| Safety & Environmental Impact | Physical and psychological safety; environmental impact |
| Cybersecurity | Cybersecurity threats to AI systems |
| Ethics & Human Rights | Human rights, autonomy, dignity, ethical considerations |
| Transparency & Accessibility | User awareness, inclusive access, explainability |
| Accountability & Human Oversight | Governance, human oversight, audit, legal/regulatory compliance |

The Privacy & Data Protection and Transparency categories overlap with the LINDDUN privacy framework (`privacy-techniques.md` §6); the others extend the coverage. The library is a complement to LINDDUN for AI-specific concerns rather than a replacement for it.

<!-- Audited 2026-05-20: PLOT4AI categories updated from prior 8-category taxonomy to current taxonomy per plot4.ai (retrieved 2026-05-20). PLOT4AI was restructured between original 2022/2023 publication and 2026. -->
<!-- Audited 2026-09-16: two category names corrected to the canonical labels used on plot4.ai/library ("Ethics & Fundamental Rights" -> "Ethics & Human Rights"; "Accountability & Oversight" -> "Accountability & Human Oversight"); 138 threats / 8 categories confirmed; cards are multi-tagged so per-category counts sum to more than 138. Retrieved 2026-09-16. -->


### How to use it in a session

PLOT4AI presents each threat as a card with an elicitation question on the front and recommended mitigations on the back. Workflow:

1. Gather stakeholders.
2. Select cards by category — or sample at random for breadth.
3. For each card, reach group consensus on the question.
4. The card indicates whether the answer is a threat indicator.
5. Optionally read the mitigation side.
6. Record findings; classify by risk; feed into the project's threat-tracking machinery.

The methodology pairs well with PLOT4AI's online assessment tool. The card-deck format makes it suitable for the same kind of team session that the Elevation of Privilege card game supports for STRIDE (`eop-card-deck.md`).

### Relationship to this skill

PLOT4AI's *Cybersecurity* category overlaps with `adversarial-ml-attacks.md` and `llm-and-generative-ai-threats.md`. Its *Privacy & Data Protection* and *Transparency & Accessibility* categories extend `privacy-techniques.md`. Its *Ethics & Human Rights*, *Safety & Environmental Impact*, *Bias, Fairness & Discrimination*, and *Accountability & Human Oversight* categories take the framework beyond what this skill covers — useful when the threat model needs to reach into non-security harms.

[Audit note 2026-05-20: PLOT4AI's Ethics & Fundamental Rights and Bias categories cover terrain (bias, fairness, dignity) where this skill defers to ethics and responsible-AI frameworks rather than threat modelling. For coverage, see Australia's AI Ethics Principles in `ai-governance-and-requirements.md` §5.]

---

## 6. Mapping to Solove and LINDDUN

The existing `privacy-techniques.md` covers Solove's Taxonomy (§1) and LINDDUN (§6). AI-specific manifestations of those categories:

### Solove → AI

| Solove harm | AI manifestation |
|---|---|
| Identifier creation | Embeddings as stable user identifiers (vector representations may identify users across sessions) |
| Surveillance | Continuous AI-powered monitoring; ML-driven inference of user attributes from behaviour |
| Interrogation | LLM-driven elicitation that extracts information through conversational pressure |
| Aggregation | Combining inferred attributes from multiple ML systems into a richer profile than any single system holds |
| Identification | Re-identifying individuals from de-identified data using ML |
| Insecurity | Training-data extraction; model inversion; membership inference |
| Secondary use | Training models on data collected for a different purpose |
| Exclusion | Users cannot inspect or contest model decisions affecting them |
| Breach of confidentiality | The model leaks information it learned in confidence (system-prompt leakage; cross-tenant leakage) |
| Disclosure | The model outputs sensitive content directly |
| Increased accessibility | Searchable AI-driven indexes make previously obscure information easy to find |
| Distortion | Hallucinated or biased outputs about individuals |
| Appropriation | Generative models reproducing an individual's style or likeness without consent |

### LINDDUN → AI

Original LINDDUN letters (Linking, Identifying, Non-repudiation, Detecting, Data disclosure, Unawareness, Non-compliance) all apply to AI systems. AI-specific extensions:

- **Linking** via embeddings: distinct user records in different services have similar embeddings, enabling cross-service linking.
- **Identifying** via inference: the model's outputs allow attribute inference (gender, age, location) from neutral inputs.
- **Detecting**: log analysis reveals which queries were made to a model, which is itself sensitive (medical-symptom queries, legal-question queries).
- **Unawareness**: users are unaware they are interacting with AI; unaware their data trains future models.

PLOT4AI (§5 above) operationalises LINDDUN-style elicitation for AI; use it for structured walks.

---

## 7. Practical guidance for AI privacy threat modelling

A short procedural guide for design-time AI privacy review:

1. **Draw the pipeline DFD** (see `ai-pipeline-threats.md` §1). Mark every store containing user data and every flow that crosses a trust boundary.
2. **Inventory the personal data.** What is collected, what is retained, what is in the training set, what is in the deployed model's behaviour. Apply Datasheets for Datasets discipline.
3. **Apply LINDDUN per element** (`privacy-techniques.md` §6) to each data store and data flow. Capture the threats.
4. **Apply the AI-specific extensions** (§6 of this file).
5. **For each threat, place the defence** (§§1-4 of this file). DP for extraction-class; data minimisation throughout; federated learning where the data cannot move; PLOT4AI for breadth.
6. **Document the privacy budget where DP is used.** State ε, δ, and the rationale.
7. **Validate.** Membership-inference and extraction tests on the trained model before deployment. The same red-teaming discipline as `ai-mitigations.md` §10 applies to privacy.

For deeper privacy frames see `privacy-techniques.md`; for the governance overlay (FIPs, GDPR-style obligations) see `ai-governance-and-requirements.md` §2 (EU AI Act) and `australian-privacy-landscape.md` (Privacy Act 1988 / APP context for Australian deployments). For Australian deployments where a PIA is required, integrate this AI privacy work into the PIA process described in `oaic-pia-process.md` (AU extension) — the OAIC's 10-step process accommodates AI-specific risks when paired with the techniques in §§1–4 of this file. <!-- Audited 2026-05-20: added cross-reference to oaic-pia-process.md (AU extension) so AI privacy modelling integrates with the canonical AU PIA discipline. -->
