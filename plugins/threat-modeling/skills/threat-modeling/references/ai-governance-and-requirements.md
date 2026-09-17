# AI Governance and Requirements

> Sources: NIST, *Artificial Intelligence Risk Management Framework (AI RMF 1.0)*, NIST AI 100-1 (January 2023; retrieved May 2026 from `nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf` and `airc.nist.gov/airmf-resources/airmf/`); European Parliament and Council, *Regulation (EU) 2024/1689 (Artificial Intelligence Act)*, entered into force 1 August 2024 (retrieved from `eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202401689`), as amended by *Regulation (EU) 2026/1744* (the AI "Digital Omnibus", in force 27 July 2026; retrieved 2026-09-16 from `eur-lex.europa.eu/eli/reg/2026/1744/oj`); ISO/IEC 42001:2023 (AI management systems) and ISO/IEC 23894:2023 (AI risk management) — outlines from published standard summaries; Department of Industry, Science and Resources (DISR), *Voluntary AI Safety Standard*, published 5 September 2024 (retrieved from `industry.gov.au/publications/voluntary-ai-safety-standard`); National AI Centre / DISR, *Guidance for AI Adoption* (first published 21 October 2025; "foundations" and "implementation guidance" editions, the latter updated 5 May 2026; retrieved 2026-09-16 from `industry.gov.au/publications/guidance-for-ai-adoption`); DISR, *Australia's AI Ethics Principles* (November 2019; retrieved from `industry.gov.au/publications/australias-ai-ethics-principles`); OECD, *Recommendation of the Council on Artificial Intelligence* (May 2019, updated May 2024; retrieved from `oecd.ai/en/ai-principles`).

This file is the design-time governance and requirements reference for AI/ML systems. It captures the canonical frameworks verbatim where structure is normative (the Top 10s in `llm-and-generative-ai-threats.md` and `agentic-ai-threats.md` complement this for technical risk lists). For the broader requirements cookbook see `requirements-cookbook.md`; this file extends that for AI-specific patterns. For privacy specifics see `ai-privacy-techniques.md`.

## Table of contents

1. NIST AI RMF 1.0 — Govern, Map, Measure, Manage
2. EU AI Act (Regulation (EU) 2024/1689) — risk tiers
3. ISO/IEC 42001:2023 and ISO/IEC 23894:2023
4. Australia's Voluntary AI Safety Standard — 10 guardrails
5. Australia's 8 AI Ethics Principles
6. OECD AI Principles — 5 values-based principles
7. Requirements cookbook patterns adapted for AI
8. Non-requirements for AI

---

## 1. NIST AI RMF 1.0 — Govern, Map, Measure, Manage

NIST AI RMF 1.0 (NIST AI 100-1, January 2023) is voluntary, sector-agnostic guidance for managing AI risks across the lifecycle. The Framework is structured around four core **functions**, each broken into categories and subcategories in Tables 1-4 of the standard.

### The four functions (verbatim)

> "These functions – GOVERN, MAP, MEASURE, and MANAGE – are broken down further into categories and subcategories. While GOVERN applies to all stages of organisations' AI risk management processes and procedures, the MAP, MEASURE, and MANAGE functions can be applied in AI system-specific contexts and at specific stages of the AI lifecycle."

| Function | Purpose | Apply to |
|---|---|---|
| **GOVERN** | Cultivate a culture of AI risk management; establish accountability, policies, processes, oversight | Cross-cutting; applies at all stages |
| **MAP** | Establish context; identify AI system characteristics, capabilities, intended use, impacts | AI-system-specific scoping |
| **MEASURE** | Evaluate AI system performance, trustworthiness, risks via analysis and testing | AI-system-specific evaluation |
| **MANAGE** | Allocate risk-response resources; treat, monitor, communicate risks | AI-system-specific treatment and monitoring |

GOVERN is the cross-cutting function — it sits above the other three and makes them repeatable. Most users start with GOVERN, then enter the MAP-MEASURE-MANAGE cycle, re-entering GOVERN whenever circumstances change. *(NIST AI RMF 1.0, §5 "Core".)*

### Categories under each function

NIST publishes 19 subcategories under GOVERN, and parallel structures under MAP, MEASURE, and MANAGE. For exact subcategory IDs (GOVERN 1.1 through GOVERN 6.x, etc.) consult the NIST AI 100-1 document tables and the AI RMF Playbook at `airc.nist.gov`. Representative examples:

- GOVERN 1.1 — Legal and regulatory requirements involving AI are understood, managed, and documented.
- MAP 5.1 — Likelihood and magnitude of each identified impact are documented.
- MEASURE 2.11 — Fairness and bias are evaluated.
- MANAGE 4.1 — Post-deployment AI system monitoring plans are implemented.

### Trustworthiness characteristics

NIST AI RMF 1.0 §3 enumerates the **trustworthy AI characteristics** that the framework operates against:

- Valid and reliable.
- Safe.
- Secure and resilient.
- Accountable and transparent.
- Explainable and interpretable.
- Privacy-enhanced.
- Fair — with harmful bias managed.

Use these as the target properties when applying MEASURE. Each maps onto one or more existing categories in this skill: secure/resilient → STRIDE; privacy-enhanced → `ai-privacy-techniques.md`; safe → `agentic-ai-threats.md`; fair → ethics-and-governance overlay below.

### How to use the AI RMF in a threat-modelling programme

- **GOVERN** sets the programme: who is accountable, what policies, what oversight, what training. Use it to position the threat-modelling activity within the organisation.
- **MAP** is where you draw the pipeline DFD (`ai-pipeline-threats.md` §1), identify trust boundaries, characterise the system. This is the four-questions question 1 in AI RMF language.
- **MEASURE** is where you find threats and test mitigations — STRIDE, the OWASP Top 10s, ATLAS, adversarial evaluation, red-teaming. Four-questions questions 2 and 4.
- **MANAGE** is where you treat and monitor — five risk strategies from `risk-and-tradeoffs.md` apply; bug tracking from `tools-catalogue.md` §1.3 applies.

### Generative AI Profile (NIST AI 600-1)

NIST released the *AI Risk Management Framework: Generative Artificial Intelligence Profile* (NIST AI 600-1, 26 July 2024; DOI 10.6028/NIST.AI.600-1) as a cross-sectoral companion to AI RMF 1.0. It extends the four functions with GenAI-specific subcategories across **12 risk categories** and **200+ suggested actions**. Risk categories include: CBRN information; confabulation; dangerous, violent, or hateful content; data privacy; environmental impacts; harmful bias and homogenisation; human-AI configuration; information integrity; information security; intellectual property; obscene, degrading, and abusive content; and value chain and component integration. Treat NIST AI 600-1 as the canonical companion when the system is generative; this skill's `llm-and-generative-ai-threats.md` and `agentic-ai-threats.md` cover the technical risk side.

<!-- Audited 2026-05-20: NIST AI 600-1 reference expanded with publication metadata (26 July 2024; DOI 10.6028/NIST.AI.600-1; 12 risk categories; 200+ actions), per nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence (retrieved 2026-05-20). -->

### Notes on currency

NIST is expected to issue revisions through 2026; the White House AI Action Plan (July 2025) tasked NIST with revising AI RMF 1.0. As of September 2026 AI RMF 1.0 and AI 600-1 remain the current published versions; NIST has issued a concept note (April 2026) for an AI RMF profile on trustworthy AI in critical infrastructure and has signalled an AI-agent profile for late 2026 — neither is yet published. Consult `airc.nist.gov` for the current version when programme alignment matters.

<!-- Audited 2026-09-16: NIST AI RMF 1.0 and AI 600-1 re-verified as current, no revision published; concept-note status noted per nist.gov/itl/ai-risk-management-framework (retrieved 2026-09-16). -->

---

## 2. EU AI Act (Regulation (EU) 2024/1689) — risk tiers

Regulation (EU) 2024/1689 entered into force on 1 August 2024 and is the first comprehensive AI legal framework. It applies to organisations placing AI systems on the EU market or whose outputs are used in the EU, regardless of where the provider is headquartered. *(`eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=OJ:L_202401689`.)* The AI "Digital Omnibus", Regulation (EU) 2026/1744 (in force 27 July 2026), amended the phase-in timetable: the high-risk obligations that were due on 2 August 2026 and 2 August 2027 were deferred (see *Key dates*); the Article 5 prohibitions, the GPAI rules and the Article 50 transparency obligations were not.

### The four risk tiers (verbatim)

| Tier | Treatment | Examples |
|---|---|---|
| **Unacceptable risk** | Prohibited under Article 5 | Social scoring by public authorities; subliminal manipulation; emotion recognition in workplace and education; real-time biometric identification in public spaces (with limited law-enforcement exceptions); creation of biometric databases by indiscriminate scraping |
| **High risk** | Permitted subject to conformity assessment, technical documentation, transparency, human oversight, accuracy/robustness/cybersecurity, registration in EU database, post-market monitoring | Annex III categories: biometric identification; critical infrastructure; education and vocational training; employment and worker management; access to essential private and public services; law enforcement; migration, asylum and border control; administration of justice and democratic processes |
| **Limited risk** | Transparency obligations only | AI systems interacting with humans (must disclose); content generation systems (must label deepfakes); emotion recognition (must inform) |
| **Minimal risk** | Unregulated | Most AI applications — spam filters, AI in video games, recommendation engines outside the above categories |

A fifth category, **general-purpose AI models** (GPAI), is subject to transparency requirements with reduced obligations for open-source models, and additional evaluations for high-capability models. *(EU AI Act, Articles 51-55 on GPAI.)*

### Key dates

- **2 February 2025** — prohibited AI practices (Chapter II) apply; AI literacy obligations apply.
- **2 August 2025** — General-Purpose AI (GPAI) model rules apply; AI governance bodies (AI Board, Scientific Panel, Advisory Forum) established; national competent authorities designated.
- **2 August 2026** — transparency obligations (Article 50) apply; Member States must have at least one AI regulatory sandbox. *(Commenced as scheduled. The Annex III high-risk obligations originally due on this date were deferred by the Digital Omnibus — see next entry.)*
- **2 December 2027** — high-risk AI systems in Annex III (stand-alone high-risk uses) enter application. *(Deferred from 2 August 2026 by Regulation (EU) 2026/1744.)*
- **2 August 2027** — GPAI providers with pre-August 2025 models must comply. *(Unchanged.)*
- **2 August 2028** — Article 6(1) (high-risk AI as safety components of products regulated under Annex I) enters application. *(Deferred from 2 August 2027 by Regulation (EU) 2026/1744.)*
- **31 December 2030** — large-scale IT systems listed in Annex X that were placed on market before 2 August 2027 must comply.

<!-- Audited 2026-05-20: EU AI Act phase-in dates updated verbatim per source-verification.md §EU AI Act (retrieved 2026-05-20). Imminent 2 August 2026 high-risk obligations highlighted. -->
<!-- Audited 2026-09-16: phase-in table updated for the AI Digital Omnibus, Regulation (EU) 2026/1744 (OJ 24 July 2026, in force 27 July 2026): Annex III high-risk deferred 2 Aug 2026 to 2 Dec 2027; Annex I embedded high-risk deferred 2 Aug 2027 to 2 Aug 2028; Article 5, GPAI and Article 50 dates unchanged. Retrieved 2026-09-16 from eur-lex.europa.eu/eli/reg/2026/1744/oj. "Imminent" language removed. -->

### Penalties

Fines up to **€35 million or 7% of global annual turnover**, whichever is higher, for prohibited-AI violations. Lower bands for other obligations. *(EU AI Act, Article 99.)*

### How to use in threat modelling

- At MAP time, classify the system into a tier. Document the rationale.
- For high-risk systems, the obligations themselves become requirements: technical documentation, conformity assessment, post-market monitoring. Bring these to `requirements-cookbook.md` formatting. The deferral to December 2027 / August 2028 moves the enforcement date, not the design obligation — a system being designed now will be in service when the obligations apply, so treat them as current requirements.
- For limited-risk systems, transparency is the requirement: design the UI to disclose AI use and AI-generated content.
- For GPAI: documentation and evaluation requirements apply even without a specific application context.

---

## 3. ISO/IEC 42001:2023 and ISO/IEC 23894:2023

Two ISO standards relevant to AI governance, released 2023.

### ISO/IEC 42001:2023 — AI management systems

The "ISO 27001 for AI". A management-system standard that organisations can be certified against. Specifies requirements for establishing, implementing, maintaining, and continually improving an AI management system.

Structure follows the Annex SL high-level structure familiar from ISO 27001 and ISO 9001: context, leadership, planning, support, operation, performance evaluation, improvement. Specific AI controls in Annex A.

Use when: the organisation wants third-party certification of its AI governance posture, or when contracts require ISO 42001 alignment.

### ISO/IEC 23894:2023 — AI risk management

Guidance on integrating risk management into AI activities. Builds on ISO 31000 (general risk management) with AI-specific extension. Not certifiable on its own (it is guidance, not a management-system standard) but pairs with ISO 42001.

Use when: structuring the risk-management process for AI within a broader ISO-aligned programme.

[Gap — the precise control catalogues in ISO 42001 Annex A and the detailed methodology of ISO 23894 are paywalled standards. Consult the published documents when programme-level alignment is required. The high-level structure described here is consistent with vendor summaries; the binding text is in the standards themselves.]

---

## 4. Australia's Voluntary AI Safety Standard — 10 guardrails

For Australian regulated-industry-specific application of the Voluntary AI Safety Standard to consequential AI (lending, insurance, employment, credit, fraud, AML monitoring) — including the 2024 Privacy Act ADM transparency provisions, APRA CPS 230 model-risk expectations, NCCP / RG 209 responsible lending, and sectoral overlays — see `regulated-ai-decisioning.md`.

Published by the Department of Industry, Science and Resources (DISR) on 5 September 2024. Voluntary; it was aligned with the mandatory guardrails for high-risk AI proposed in the September 2024 Proposals Paper, which the Government subsequently decided not to legislate (see *Notes on currency* below). *(`industry.gov.au/publications/voluntary-ai-safety-standard`.)*

The standard remains published and remains the source of the 10-guardrail structure; the National AI Centre's *Guidance for AI Adoption* (October 2025) is now the Government's primary practical guidance and condenses the guardrails into six essential practices (listed below). The first 9 voluntary guardrails replicated the first 9 proposed mandatory guardrails; the 10th differed (the voluntary 10th is stakeholder engagement; the proposed mandatory 10th was conformity assessment). *(Corrs Chambers Westgarth analysis, October 2024.)*

<!-- Audited 2026-09-16: Australian AI policy position corrected — mandatory high-risk guardrails were not legislated (National AI Plan, December 2025); Guidance for AI Adoption six essential practices added; VAISS 10-guardrail verbatim list retained. Retrieved 2026-09-16 from industry.gov.au/publications/guidance-for-ai-adoption. -->

### The 10 guardrails (verbatim from DISR)

1. **Establish, implement and publish an accountability process** including governance, internal capability and a strategy for regulatory compliance.
2. **Establish and implement a risk management process** to identify and mitigate risks.
3. **Protect AI systems**, and implement data governance measures to manage data quality and provenance.
4. **Test AI models and systems** to evaluate model performance and monitor the system once deployed.
5. **Enable human control or intervention** in an AI system to achieve meaningful human oversight.
6. **Inform end-users** regarding AI-enabled decisions, interactions with AI and AI-generated content.
7. **Establish processes for people impacted by AI systems to challenge use or outcomes.**
8. **Be transparent with other organisations across the AI supply chain** about data, models and systems to help them effectively address risks.
9. **Keep and maintain records** to allow third parties to assess compliance with the above guardrails.
10. **Engage your stakeholders** and evaluate their needs and circumstances, with a focus on safety, diversity, inclusion and fairness.

<!-- Audited 2026-05-20: 10 guardrails verified against industry.gov.au/publications/voluntary-ai-safety-standard (retrieved 2026-05-20). Guardrail 9 minor wording aligned to canonical text ("to assess compliance with the above guardrails"). -->

### How the guardrails map onto this skill

| Guardrail | This skill |
|---|---|
| 1 Accountability | `organisational-adoption.md`; NIST AI RMF GOVERN |
| 2 Risk management | `risk-and-tradeoffs.md`; NIST AI RMF MANAGE |
| 3 Protect AI systems and data governance | `ai-pipeline-threats.md`; `mitigations.md`; `ai-privacy-techniques.md` |
| 4 Test models and monitor | `ai-mitigations.md` §10 (red-teaming); `processing-and-validation.md` §11 |
| 5 Human control | `agentic-ai-threats.md` §12 (ASI09); `domain-human-factors.md`; `ai-mitigations.md` §11 |
| 6 Inform end-users | EU AI Act limited-risk transparency; `domain-human-factors.md` §9 (NEAT) |
| 7 Challenge processes | Australia AI Ethics Principles — Contestability (§5 below) |
| 8 Supply-chain transparency | `attackers-and-assets.md` §"Supply-chain attackers"; `ai-mitigations.md` §6 (AIBOM) |
| 9 Records | `processing-and-validation.md` §5.4 (assumption tracking); `tools-catalogue.md` §1.3 (bug-tracking) |
| 10 Stakeholder engagement | Beyond this skill; consult ethics-and-responsible-AI frameworks |

### Guidance for AI Adoption — the 6 essential practices (verbatim from the National AI Centre)

The National AI Centre (DISR) published *Guidance for AI Adoption* on 21 October 2025 in two editions — *foundations* (for organisations starting with lower-risk AI use) and *implementation guidance* (for governance, risk and technical practitioners); both editions were re-issued on 5 May 2026. Both are structured around the same six essential practices, which condense the 10 guardrails above for general use. The list below follows the *foundations* wording; the *implementation guidance* edition extends the third heading to "Measure and manage risks: implement AI-specific risk management". *(Retrieved 2026-09-16 from `industry.gov.au/publications/guidance-for-ai-adoption` and `ai.gov.au/staying-safe-and-responsible/essential-ai-practices/guidance-ai-adoption-foundations`.)*

1. **Decide who is accountable**
2. **Understand impacts and plan accordingly**
3. **Measure and manage risks**
4. **Share essential information**
5. **Test and monitor**
6. **Maintain human control**

Approximate mapping to the guardrails: practice 1 covers guardrail 1; practice 2 covers guardrails 2 and 10 (impact and stakeholder assessment); practice 3 covers guardrails 2 and 3; practice 4 covers guardrails 6, 7, 8 and 9 (transparency, contestability, supply-chain disclosure and records); practice 5 covers guardrail 4; practice 6 covers guardrail 5. When an Australian organisation cites the six practices rather than the ten guardrails, use the guardrail mapping table above to reach the same parts of this skill.

### Notes on currency

The 10-guardrail Standard remains published and is still a valid verbatim citation, but the *Guidance for AI Adoption* is now the Government's primary guidance for organisations. Treat both as live documents and check `industry.gov.au` and `ai.gov.au` for current state.

Australia's proposed mandatory guardrail regime for high-risk AI (Proposals Paper, September–October 2024) was **not legislated**. The National AI Plan (December 2025) confirmed the Government would not proceed with economy-wide mandatory guardrails "at this time", relying instead on existing laws applied by existing sector regulators (OAIC, ASIC, APRA, ACCC, eSafety, AHRC), the voluntary guidance above, and a new Australian AI Safety Institute (established early 2026). Commonwealth agencies are separately bound by the Government's own mandatory AI policy for the public sector (from 15 June 2026). On 15 July 2026 the Prime Minister announced an intention to legislate "Australian Standards for AI" and established an Office of AI within PM&C; this is a stated legislative intent, not law, and the content of any such standards is not yet published. Re-check at the next audit. *(Per source-verification.md §Voluntary AI Safety Standard, retrieved 2026-09-16.)*

---

## 5. Australia's 8 AI Ethics Principles

Published by DISR in November 2019. Voluntary; the basis for Australia's 2024 Voluntary AI Safety Standard and the assurance framework for AI in government. *(`industry.gov.au/publications/australias-ai-ethics-principles`.)*

### The 8 principles (verbatim)

1. **Human, societal and environmental wellbeing** — AI systems should benefit individuals, society and the environment.
2. **Human-centred values** — AI systems should respect human rights, diversity, and the autonomy of individuals.
3. **Fairness** — AI systems should be inclusive and accessible, and should not involve or result in unfair discrimination against individuals, communities or groups.
4. **Privacy protection and security** — AI systems should respect and uphold privacy rights and data protection, and ensure the security of data.
5. **Reliability and safety** — AI systems should reliably operate in accordance with their intended purpose.
6. **Transparency and explainability** — there should be transparency and responsible disclosure so people can understand when they are being significantly impacted by AI.
7. **Contestability** — when an AI system significantly impacts a person, there should be a timely process to allow that person to challenge the use or output of the AI system.
8. **Accountability** — people responsible for the different phases of the AI system lifecycle should be identifiable and accountable for the outcomes of the AI systems, and human oversight of AI systems should be enabled.

<!-- Audited 2026-05-20: 8 AI Ethics Principles verified against industry.gov.au/publications/australias-ai-ethics-principles (retrieved 2026-05-20). Principles 6 and 7 wording aligned to canonical DISR text. -->

The principles are aligned with the OECD AI Principles (§6 below). Implementation guidance is published by DISR; ethics-in-practice work by CSIRO (Sanderson et al. 2021, arXiv:2112.07467) catalogues practical tensions between principles and how Australian engineers approach them.

---

## 6. OECD AI Principles — 5 values-based principles

Originally adopted May 2019; updated May 2024. The first intergovernmental AI standard; endorsed by 47 jurisdictions including the EU as of 2024. *(`oecd.ai/en/ai-principles`.)*

### The 5 values-based principles (verbatim, 2024 update)

1. **Inclusive growth, sustainable development and well-being** — AI should benefit people and the planet by driving inclusive growth, sustainable development and well-being.
2. **Respect for the rule of law, human rights and democratic values, including fairness and privacy** — AI actors should respect the rule of law, human rights, democratic and human-centred values throughout the AI system lifecycle. This includes non-discrimination and equality, freedom, dignity, autonomy of individuals, privacy and data protection, diversity, fairness, social justice, and internationally recognised labour rights. The 2024 update added attention to addressing misinformation and disinformation amplified by AI while respecting freedom of expression.
3. **Transparency and explainability** — AI actors should commit to transparency and responsible disclosure regarding AI systems. The 2024 update relates this to *challenging* (rather than only *understanding*) AI outcomes.
4. **Robustness, security and safety** — AI systems should be robust, secure and safe throughout their entire lifecycle. The 2024 update added provisions on information integrity and on mechanisms to override, repair, or decommission AI systems exhibiting undesired behaviour.
5. **Accountability** — AI actors should be accountable for the proper functioning of AI systems and for respect of the above principles, based on their roles, the context, and consistent with the state of the art. The 2024 update emphasises cooperation between AI stakeholders and a systematic risk-management approach.

### The 5 recommendations for policymakers

The OECD framework also includes five recommendations for governments:

- Investing in AI research and development.
- Fostering a digital ecosystem for AI.
- Shaping an enabling policy environment for AI.
- Building human capacity and preparing for labour-market transformation.
- International co-operation for trustworthy AI.

These guide policymakers rather than design-time threat modelling, but they appear in due-diligence checklists for AI-procuring organisations.

---

## 7. Requirements cookbook patterns adapted for AI

Extending `requirements-cookbook.md` for AI systems. Reuse the existing patterns (Business; Prevent/Detect/Respond; People/Process/Technology; Compliance frames; STRIDE-by-AINCAA) and add:

### AI-system requirements pattern

For any AI feature, the requirements set should include:

- **Intended use and out-of-scope use** (Model Card pattern; Mitchell et al. 2019).
- **Training-data provenance** — what data, from where, with what consent, with what cleaning (Datasheets pattern; Gebru et al. 2018).
- **Performance metrics overall and across subgroups** (NIST AI RMF MEASURE 2.x; Australia AI Ethics Principle 3 Fairness).
- **Robustness budget** — what perturbations the system is expected to tolerate, and the residual risk above that budget.
- **Privacy posture** — ε and δ if DP is in use; data-minimisation commitments; retention timelines.
- **Human-oversight design** — where humans approve, how they receive evidence, what training they require.
- **Transparency to users** — when the system discloses AI use, how it labels AI-generated content (EU AI Act limited-risk; Australia Guardrail 6).
- **Contestability and challenge** — how impacted people can challenge use or outcomes (Australia AI Ethics Principle 7; Australia Guardrail 7).
- **Monitoring plan** — what is monitored, what triggers re-evaluation, what triggers withdrawal.
- **Withdrawal criteria** — under what circumstances will the AI feature be turned off or rolled back.

### Adapting STRIDE-by-AINCAA

`requirements-cookbook.md` §6 enumerates STRIDE requirements by AINCAA. For AI systems add:

- **Authentication** — of training data provenance and of model artefacts (signatures).
- **Integrity** — of the training pipeline (reproducibility), of the model registry (signing), of the prompt/retrieval channel (structural separation), of the memory store (per-user scoping, provenance tagging).
- **Non-repudiation** — of model outputs (tying outputs to inputs, models, versions); of agent actions (tool-call audit trails).
- **Confidentiality** — of training data (DP; minimisation); of system prompts (assume observable; redesign rather than rely on secrecy); of context across tenants.
- **Availability** — of inference under load; bounded cost (rate limits, quotas, circuit breakers).
- **Authorisation** — agent authority (least authority; narrow tool schemas; human gates on irreversible actions); tenant-scoped retrieval and memory.

---

## 8. Non-requirements for AI

`requirements-cookbook.md` §8 introduces explicit non-requirements as a discipline. For AI systems, common non-requirements that should be stated up front to avoid scope creep and over-promise:

- *"We do not defend against nation-state adversaries with full white-box access to model weights and unlimited compute."* (Sets the threat model.)
- *"We do not guarantee zero hallucination."* Hallucination is intrinsic to generative models; mitigation reduces frequency, does not eliminate.
- *"We do not guarantee that prompt injection cannot succeed."* Layered defences raise cost; they do not provide a guarantee. *(OWASP LLM01:2026 prevention section is explicit.)*
- *"We do not provide differential-privacy guarantees on user-supplied data at inference time."* DP applies to training; the inference path is governed by separate confidentiality controls.
- *"We do not defend against attackers who compromise the underlying foundation model provider."* Supply-chain risk at the model-provider tier is residual unless mitigated by AIBOM, vendor due diligence, and behavioural monitoring.
- *"This is not a medical, legal, or financial advice service."* If the system produces such advice in operation, escalate to human review; do not let the disclaimer substitute for safety.

State non-requirements before deployment review. They are easier to justify when the threat model is fresh and harder to introduce after an incident.

---

## Cross-reference summary

| Topic | Reference |
|---|---|
| Cross-framework comparison (ATLAS vs OWASP vs NIST) | `mitre-atlas.md` §6 |
| OWASP LLM Top 10 2026 | `llm-and-generative-ai-threats.md` §4 |
| OWASP ASI Top 10 2026 | `agentic-ai-threats.md` §3 |
| Privacy techniques (DP, FL, PLOT4AI) | `ai-privacy-techniques.md` |
| Pipeline-stage requirements | `ai-pipeline-threats.md` §11 |
| General requirements frame | `requirements-cookbook.md` |
| Risk strategies (avoid/address/accept/transfer/ignore) | `risk-and-tradeoffs.md` |

---

## Adjacent but out of scope

**Frontier-AI catastrophic-risk evaluation** is adjacent to but distinct from the design-time AI threat-modelling this file covers. Dominant lab-published frameworks:

- **Anthropic Responsible Scaling Policy** (`anthropic.com/news/anthropics-responsible-scaling-policy`)
- **OpenAI Preparedness Framework** (`openai.com/index/openai-preparedness-framework`)
- **Google DeepMind Frontier Safety Framework** (`deepmind.google/discover/blog/introducing-the-frontier-safety-framework`)
- **UK AISI** (AI Security Institute) and **US CAISI** (Center for AI Standards and Innovation — the renamed US AI Safety Institute, within NIST) evaluations (`aisi.gov.uk` and `nist.gov/caisi`) <!-- Audited 2026-09-16: US AISI renamed CAISI in 2025; URL updated per nist.gov/caisi (retrieved 2026-09-16). -->
- **METR** model-capability evaluations (`metr.org`)

These frameworks evaluate dangerous-capability emergence in frontier models (autonomous replication, weapon-relevant uplift, cyber-offense capability, deceptive alignment). The work is **capability evaluation against acceptable-risk thresholds**, not architecture-level threat modelling — different methodology, different audience, different threat surface. Most AU practitioners doing AI work need the NIST AI RMF / EU AI Act / VAISS coverage above, not frontier-risk evaluation; consult the lab and AISI material directly when the engagement is genuinely frontier-scale.

**Disinformation / influence-operations TM** — see `agentic-ai-threats.md` §17 for the DISARM-framework pointer. The agentic-AI extension is the closer host for that concern.

<!-- Audited 2026-05-26: frontier-AI catastrophic-risk and disinformation out-of-scope pointers added per GitHub feature request #8 triage (Disposition C). -->
