# Adversarial Machine Learning — Attack Taxonomy

> Sources: Biggio & Roli, *"Wild Patterns: Ten Years After the Rise of Adversarial Machine Learning"* (Pattern Recognition 2018); Papernot et al., *"SoK: Security and Privacy in Machine Learning"* (EuroS&P 2018); Goodfellow, Shlens, Szegedy, *"Explaining and Harnessing Adversarial Examples"* (ICLR 2015); Madry et al., *"Towards Deep Learning Models Resistant to Adversarial Attacks"* (ICLR 2018); Carlini & Wagner, *"Towards Evaluating the Robustness of Neural Networks"* (IEEE S&P 2017); Athalye, Carlini, Wagner, *"Obfuscated Gradients Give a False Sense of Security"* (ICML 2018); Shokri et al., *"Membership Inference Attacks Against Machine Learning Models"* (IEEE S&P 2017); Fredrikson, Jha, Ristenpart, *"Model Inversion Attacks That Exploit Confidence Information"* (CCS 2015); Tramèr et al., *"Stealing Machine Learning Models via Prediction APIs"* (USENIX Security 2016); Gu, Dolan-Gavitt, Garg, *"BadNets: Identifying Vulnerabilities in the Machine Learning Model Supply Chain"* (MLCSW 2017).

This file is the design-time reference for the canonical adversarial-ML attack taxonomy. For LLM-specific threats see `llm-and-generative-ai-threats.md`. For agents see `agentic-ai-threats.md`. For ATT&CK-style adversary lens see `mitre-atlas.md`. For defences see `ai-mitigations.md`.

## Table of contents

1. The threat-model taxonomy — five dimensions
2. Evasion (adversarial examples at inference time)
3. Poisoning (training-time attacks)
4. Backdoor / trojan attacks
5. Model extraction (model stealing)
6. Model inversion (training-data reconstruction)
7. Membership inference
8. Transferability — why black-box attacks succeed
9. Obfuscated gradients — why ad-hoc defences fail
10. STRIDE mapping

---

## 1. The threat-model taxonomy — five dimensions

Biggio & Roli (2018, §3) and Papernot et al. (2018, §III) classify adversarial-ML attacks along five dimensions. Use this as your elicitation checklist:

| Dimension | Values | What to elicit |
|---|---|---|
| **Goal** | Targeted (induce a specific wrong output) vs untargeted (any wrong output) | What does the attacker want the model to do? |
| **Knowledge** | White-box (model architecture, weights, training data known) vs black-box (only query access) vs grey-box (partial) | What does the attacker know about the model? |
| **Capability** | Influence training data, influence inputs, influence model parameters | What can the attacker actually touch? |
| **Stage** | Training-time (poisoning) vs inference-time (evasion) vs deployment-time (extraction, inversion) | When does the attack happen? |
| **Specificity** | Sample-specific (one input) vs universal (any input) | One target or many? |

Apply this to every AI threat model. *(Biggio & Roli 2018, "Threat Model" §3.)*

---

## 2. Evasion (adversarial examples at inference time)

### Definition

Crafted input that causes a deployed model to produce an attacker-chosen output (targeted) or any wrong output (untargeted). The training pipeline is untouched; only the inference path is exploited. *(Biggio et al. 2013; Goodfellow et al. 2015.)*

### Canonical attacks

| Attack | Knowledge | Method | Reference |
|---|---|---|---|
| **FGSM** (Fast Gradient Sign Method) | White-box | Single gradient step in the sign-of-gradient direction, scaled by ε | Goodfellow et al. 2015 |
| **PGD** (Projected Gradient Descent) | White-box | Iterated FGSM with projection onto ε-ball; the canonical first-order adversary | Madry et al. 2018 |
| **C&W** (Carlini-Wagner) | White-box | Optimisation-based attack minimising perturbation under a re-formulated objective; breaks many ad-hoc defences | Carlini & Wagner 2017 |
| **Transfer attack** | Black-box | Craft on a substitute model, transfer to the target | Papernot et al. 2017 |
| **Query-based black-box** | Black-box (queries only) | Estimate gradients from query/response (e.g. ZOO, NES, SPSA) | Chen et al. 2017 |
| **Physical-world attack** | Varies | Adversarial patches, glasses, stop-sign stickers; perturbation survives camera, printing, lighting | Sharif et al. 2016; Eykholt et al. 2018 |

### Variants from Microsoft taxonomy

Microsoft's *Threat Modeling AI/ML Systems and Dependencies* (Marshall et al. 2019, §1) catalogues four variants of "Adversarial Perturbation":

- **1a Targeted misclassification.** Attacker generates a sample classified as a specific attacker-chosen class.
- **1b Source/target misclassification.** Force a specific source class to be classified as a specific target class. Used in model evasion / mimicry attacks (e.g. spam evading filters).
- **1c Random misclassification.** Attacker wants *any* wrong classification.
- **1d Confidence reduction.** Lower the model's confidence in correct classifications to overwhelm downstream systems with false-positive alerts.

### Defences

- **Adversarial training** with PGD as the inner adversary. Madry et al. 2018 frame this as min-max optimisation; the empirical state of the art for robustness against first-order white-box attackers. Cost: training time multiplied by attack iterations; some accuracy degradation on clean data.
- **Certified defences** (e.g. randomised smoothing, interval bound propagation) provide provable robustness for a given perturbation radius — but the radius is typically small. *(Cohen, Rosenfeld, Kolter 2019.)*
- **Detection-based defences** (feature squeezing, input transformations) — useful as a layer but not sufficient. Athalye et al. 2018 show many ad-hoc defences merely *obfuscate gradients* without providing real robustness; see §9.

### Limits

Robustness to one attack class does not imply robustness to others. Madry et al. (2018, §6) note that PGD-trained models are robust to PGD attacks of similar ε but vulnerable to adaptive attacks designed against them. Treat adversarial robustness as an arms race rather than a solvable problem. *(Biggio & Roli 2018, §5 — "the arms race".)*

### Cross-references

- `mitigations.md` §T (Tampering) for the closest STRIDE analogue.
- `risk-and-tradeoffs.md` §"Fuzzing is not a mitigation" — adversarial robustness is similar: training on adversarial examples is helpful but not a complete defence.
- `mitre-atlas.md` for Evade AI Model (AML.T0015). <!-- Audited 2026-09-16: technique name updated from "Evade ML Model" to canonical "Evade AI Model" per ATLAS v2026.09 (github.com/mitre-atlas/atlas-data dist/v6/ATLAS-2026.09.yaml, retrieved 2026-09-16). -->

---

## 3. Poisoning (training-time attacks)

### Definition

Modifying the training data — or the training process — so the resulting model misbehaves. Two main goals: degrade overall accuracy (availability attack) or induce specific misclassifications on attacker-chosen inputs (integrity attack). *(Biggio, Nelson, Laskov 2012; Papernot et al. 2018, §IV.B.)*

### Threat-model conditions

Poisoning requires capability to influence training data. This is realistic when:

- The pipeline trains on user-supplied content (chatbots learning from conversations, spam filters, recommender systems).
- The pipeline ingests public data (web scrapes, public datasets).
- A third party provides labelled data, pre-trained models, or fine-tuning.
- The attacker compromises the data-collection or labelling infrastructure.

*(Marshall et al. 2019, "Key New Considerations": "Assume compromise/poisoning of the data you train from as well as the data provider.")*

### Categories

| Category | What the attacker does | Microsoft reference |
|---|---|---|
| **Targeted poisoning** | Inject samples to induce specific misclassifications of specific examples — e.g. submit "malware-as-AV" samples to force AV → malicious misclassification | Marshall et al. 2019 §2a |
| **Indiscriminate (availability) poisoning** | Inject samples to degrade overall model quality | Marshall et al. 2019 §2b |
| **Backdoor / trojan** | Embed a trigger pattern so the model behaves normally except when the trigger appears | See §4 below |
| **Label-flipping** | Mislabel a subset of samples; cheap and effective on low-capacity models | Biggio et al. 2012 |
| **Clean-label** | Perturb features so the sample still looks correctly labelled to a human but moves the decision boundary | Shafahi et al. 2018 |

### Defences

- **Data sanitisation.** Anomaly detection, outlier removal, RONI (Reject On Negative Impact — Nelson et al. 2009). Limits: clean-label poisons evade outlier detection.
- **Robust learning algorithms.** Algorithms designed to tolerate a fraction of poisoned samples (e.g. robust matrix factorisation, robust PCA). *(Microsoft cites Liu et al. 2017.)*
- **Provenance and lineage tracking.** Know what data went into the model and when. Datasheets for Datasets (Gebru et al. 2018) document this. *(See `ai-mitigations.md` §6.)*
- **Anomaly sensors on training data distribution.** Daily skew/drift telemetry; alert on variations. *(Marshall et al. 2019 §2a mitigations.)*
- **Differential privacy in training** bounds the influence of any single training sample — therefore bounds poisoning influence. Trade-off: accuracy cost. *(See `ai-privacy-techniques.md` §1.)*

### Limits

Poisoning detection is generally hard: a poisoned dataset and a clean dataset can look statistically identical at the feature level. *(Biggio & Roli 2018, §4.2.)* The deployed model is the only artefact that reveals the compromise, and only when the trigger or target sample is queried.

### Cross-references

- `attackers-and-assets.md` §"Supply-chain attackers" — training-data providers and labelling vendors are supply-chain risk.
- `mitre-atlas.md` for AML.T0020 (Training Data Poisoning) and AML.T0018 (Manipulate AI Model; sub-technique AML.T0018.000 Poison AI Model covers backdoors). <!-- Audited 2026-09-16: technique names updated to canonical ATLAS v2026.09 wording ("Poison Training Data" -> "Training Data Poisoning"; "Backdoor ML Model" -> "Manipulate AI Model" / "Poison AI Model"), retrieved 2026-09-16 from github.com/mitre-atlas/atlas-data. IDs unchanged. -->
- `experimental-approaches.md` §4 — the previous brief treatment.

---

## 4. Backdoor / trojan attacks

### Definition

A specific subclass of poisoning: the attacker embeds a **trigger pattern** in the training data such that the model behaves normally on clean inputs but produces an attacker-chosen output whenever the trigger appears at inference. *(Gu, Dolan-Gavitt, Garg, "BadNets" 2017.)*

### Why it deserves its own section

A backdoored model passes standard validation: clean-test accuracy is unchanged. The compromise is invisible until the trigger is presented. This makes backdoors the *highest-impact* poisoning subclass and the canonical example of why "test accuracy" is not a security metric.

### Realistic threat scenarios

- **Pre-trained model supply chain.** The team downloads a popular open-source model from a hub. The hub or a malicious uploader has trained in a trigger. *(BadNets 2017; matches Microsoft "Malicious ML Providers Recovering Training Data" and "Backdoored Model".)*
- **Fine-tuning outsourced to a third party.** The third party returns a model that passes accuracy tests but contains a trigger. *(Marshall et al. 2019 §"Tampering through 3rd party MLaaS".)*
- **Labelling vendor.** A vendor inserts a small number of trigger-bearing labelled samples.

### Defences

- **Neural Cleanse** and similar trigger-reverse-engineering techniques. *(Wang et al. 2019.)* Useful but not exhaustive.
- **STRIP** — Strong Intentional Perturbation. *(Gao et al. 2019.)* Detects inputs whose prediction is unusually invariant under perturbation.
- **Fine-pruning** — prune neurons that activate on clean data but not poisoned data, then fine-tune. *(Liu et al. 2018.)*
- **Vetting the model supply chain.** Same principle as software supply chain: vendor due diligence, model cards, reproducible training when feasible.

[Gap — no canonical method as of 2024 can reliably detect arbitrary backdoors in a black-box model with high precision. Treat trusted-but-unverifiable third-party models as a residual risk, not a solved problem.] [Audit note 2026-09-16: still true; no canonical black-box backdoor-detection method has emerged. ATLAS mitigations AML.M0016 Vulnerability Scanning and AML.M0014 Verify AI Artifacts remain the closest catalogued controls.]

---

## 5. Model extraction (model stealing)

### Definition

Querying a deployed model — typically via a public API — to **reconstruct an approximation** of the model. The reconstructed model can then be used to mount white-box evasion attacks against the original, or simply to deprive the model owner of competitive advantage. *(Tramèr et al., "Stealing Machine Learning Models via Prediction APIs", USENIX Security 2016.)*

### Threat-model conditions

- Query access to the target model (typical for any deployed inference API).
- Sufficient query budget. Tramèr et al. 2016 show that for many model classes (logistic regression, decision trees, simple neural networks) extraction is *exact* with a number of queries linear in the model's parameters.

### Variants

- **Functionally equivalent extraction.** The stolen model behaves identically on test inputs.
- **High-fidelity extraction.** The stolen model agrees with the target on the decision boundary, used as a substitute for transfer attacks.
- **Hyperparameter extraction.** Recover training hyperparameters from the model's responses. *(Wang & Gong 2018.)*

### Defences

- **Rate limiting and query quotas.** Slows extraction; does not prevent it for determined attackers. *(`mitigations.md` §D for the DoS analogue.)*
- **Confidence rounding / truncation.** Return only the top-k labels, not full softmax outputs. Tramèr et al. 2016 show this raises extraction cost meaningfully.
- **Adding noise to confidence scores.** Trade-off: hurts legitimate users who consume confidences.
- **PRADA** and similar detection of extraction-pattern queries. *(Juuti et al. 2019.)*
- **Watermarking.** Embed a verifiable signature in model behaviour to prove ownership of a stolen model. Does not prevent extraction; supports IP enforcement. *(Adi et al. 2018; `ai-mitigations.md` §7.)*

### Cross-references

- `mitre-atlas.md` for AML.TA0000 (AI Model Access) and AML.T0040 (AI Model Inference API Access), AML.T0044 (Full AI Model Access).
<!-- Audited 2026-05-20: AML.TA0000 tactic name updated to canonical "AI Model Access" per ATLAS v5.6.0 (retrieved 2026-05-20). Technique names AML.T0040 and AML.T0044 retain "ML Model" terminology in canonical ATLAS data. -->
<!-- Audited 2026-09-16: AML.T0040 and AML.T0044 technique names updated from "ML Model" to canonical "AI Model" wording per ATLAS v2026.09 (github.com/mitre-atlas/atlas-data dist/v6/ATLAS-2026.09.yaml, retrieved 2026-09-16). IDs unchanged. -->
- `mitigations.md` §I (Information Disclosure) for the closest STRIDE analogue.

---

## 6. Model inversion (training-data reconstruction)

### Definition

Recovering **training data** (or aggregate properties of training data) by querying the deployed model. Differs from extraction (which targets the *model*); inversion targets the *data*. *(Fredrikson, Jha, Ristenpart 2015.)*

### Canonical examples

- Fredrikson et al. 2015: reconstruct recognisable face images from a face-recognition model using only the model's output confidences.
- Carlini et al. 2021 ("Extracting Training Data from Large Language Models"): extract hundreds of verbatim sequences from GPT-2 — including personally identifiable information (names, phone numbers, email addresses), code, and 128-bit UUIDs — by prompting and ranking samples. Worryingly, **larger models are more vulnerable than smaller models**.
- Carlini et al. 2023: scaling extraction to production-scale LLMs.

### Threat-model conditions

- Query access to the model (usually black-box).
- Some prior knowledge of the data domain (e.g. for face inversion, knowing this is a face-recognition model).
- For LLMs: simple text-completion access is often sufficient.

### Defences

- **Differential privacy in training (DP-SGD).** The strongest formal defence. Bounds the influence of any single training sample on the model and therefore bounds what an attacker can recover. *(Abadi et al. 2016; see `ai-privacy-techniques.md` §1.)* Accuracy cost can be material.
- **Output filtering.** Detect and block outputs that reproduce training-data sequences verbatim. Useful for memorised personal data.
- **Data minimisation.** Don't train on data you don't need to. *(See `ai-privacy-techniques.md` §2 — Solove and FIPs apply directly.)*
- **De-duplication of training data.** Reduces memorisation; Carlini et al. 2021 show that duplicated training data is disproportionately extractable.

### Limits

Differential privacy is the only formal defence, and the privacy-utility trade-off matters in practice. Output filtering catches verbatim leaks but not paraphrased ones. *(Carlini et al. 2021, §"Mitigations".)*

### Cross-references

- `ai-privacy-techniques.md` §§1-3 for full treatment.
- `privacy-techniques.md` §6 (LINDDUN) for the broader privacy taxonomy.
- `mitre-atlas.md` for AML.T0024 (Exfiltration via AI Inference API). <!-- Audited 2026-09-16: technique name updated to canonical ATLAS v2026.09 wording, retrieved 2026-09-16. -->

---

## 7. Membership inference

### Definition

Determining whether a **specific record was in the training set** of a deployed model. Weaker than inversion (you don't reconstruct the record; you confirm its inclusion) but more practical. *(Shokri, Stronati, Song, Shmatikov, "Membership Inference Attacks Against Machine Learning Models", IEEE S&P 2017.)*

### Why it matters

Membership in a training set can itself be sensitive: training a model on records of patients with a particular diagnosis means that confirming membership confirms diagnosis. *(See `ai-privacy-techniques.md` §2.)*

### Threat-model conditions

- Black-box query access to the model.
- The candidate record (the thing you want to test membership of).
- Some auxiliary data from the same distribution (for shadow-model training).

### Method (sketch)

Shokri et al. 2017 train **shadow models** on auxiliary data to learn the distinction between "this record was in training" and "this record was not in training" based on the target model's output confidences. The shadow-trained classifier is then applied to the target model's output on the candidate.

### Defences

- **Differential privacy.** Direct formal defence.
- **Regularisation** (dropout, weight decay). Reduces memorisation; partial mitigation.
- **Confidence masking** (return only top-k, hide softmax distribution). Raises cost.
- **Adversarial regularisation.** Train against a shadow-attack classifier. *(Nasr, Shokri, Houmansadr 2018.)*

### Cross-references

- `ai-privacy-techniques.md` §3 for the full privacy framing.
- `mitre-atlas.md` for AML.T0044 (Full AI Model Access) and AML.T0024 (Exfiltration via AI Inference API). <!-- Audited 2026-09-16: technique names updated to canonical ATLAS v2026.09 wording, retrieved 2026-09-16. -->

---

## 8. Transferability — why black-box attacks succeed

A property repeatedly observed across the adversarial-ML literature: **adversarial examples crafted against one model often fool other models trained for the same task**, even when the architectures differ. *(Szegedy et al. 2014; Papernot et al. 2016.)*

Implications for threat modelling:

- "Our model is private" is not a defence. A motivated attacker can train a substitute on public data and craft transferable attacks.
- Black-box query access is sufficient for adversarial-example attacks even without query budget for direct gradient estimation.
- Defences must assume the attacker can construct an arbitrarily close proxy model.

*(Papernot et al. 2017, "Practical Black-Box Attacks Against Machine Learning".)*

---

## 9. Obfuscated gradients — why ad-hoc defences fail

Athalye, Carlini & Wagner (ICML 2018, "Obfuscated Gradients Give a False Sense of Security") show that many defences proposed against adversarial examples between 2017 and 2018 — including thermometer encoding, input transformations, randomised activations, and others — work by **obfuscating gradients** rather than by genuinely making the model robust. They demonstrate that adaptive attacks designed against these defences reduce them to near-zero robustness.

The lesson for threat modelling: **a defence that has not been broken under adaptive attack is not yet a defence**. Treat published robustness claims with the same scepticism Shostack applies to "validated" in `processing-and-validation.md` §12.

The two defences from this era that have held up under adaptive attack are:

- Adversarial training with strong inner attacks (Madry et al. 2018).
- Certified defences with formal guarantees (randomised smoothing, interval bound propagation).

Everything else has historically been broken. *(Athalye et al. 2018; subsequent work in Carlini et al. 2019 "On Evaluating Adversarial Robustness".)*

---

## 10. STRIDE mapping

For teams who want to weave these attacks into a STRIDE-driven exercise:

| AI attack | STRIDE letter | Notes |
|---|---|---|
| Evasion | T (Tampering) and partially S (Spoofing — the input claims to be benign) | Input tampering at inference time |
| Poisoning (targeted/untargeted) | T (Tampering) of training data | Long-running tampering of the model itself, mediated by the training pipeline |
| Backdoor | T + E | Tampering of the model that creates a privileged trigger path |
| Model extraction | I (Information Disclosure) of model | API outputs are the channel |
| Model inversion | I of training data | Sensitive data leaks through the inference API |
| Membership inference | I (specifically, information about set membership) | Weaker than inversion; same channel |

Use STRIDE-per-element on the pipeline DFD (`ai-pipeline-threats.md` §2) and apply this mapping at each element. *(See `stride.md` §3 for STRIDE-per-Element generally.)*
