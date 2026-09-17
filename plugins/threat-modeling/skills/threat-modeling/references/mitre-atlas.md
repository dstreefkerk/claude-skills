# MITRE ATLAS — Adversarial Threat Landscape for AI Systems

> Source: MITRE ATLAS (`atlas.mitre.org`; canonical data at `github.com/mitre-atlas/atlas-data`, `dist/v6/ATLAS-latest.yaml`). Captured against framework state as of September 2026 (**v2026.09, released 15 September 2026**); ATLAS now publishes monthly calendar-versioned content releases (YYYY.MM) — v5.6.0 (4 May 2026) was the last semantically-versioned release. The framework continues to evolve. Compare ATT&CK structure (`attack.mitre.org`). Additional context from Vectra.ai's MITRE ATLAS guide (March 2026), HiddenLayer's ATLAS analysis (2023), and the original *Adversarial ML Threat Matrix* (`github.com/mitre/advmlthreatmatrix`).

<!-- Audited 2026-05-20: ATLAS version updated from v5.4.0 (Feb 2026) to v5.6.0 (4 May 2025), per atlas.mitre.org and canonical YAML at raw.githubusercontent.com/mitre-atlas/atlas-data/main/dist/ATLAS.yaml (retrieved 2026-05-20). v5.4.0 (Feb 2025) added Command and Control; v5.5.0 (Mar 2025); v5.6.0 (May 2025) added Deepfake-Assisted Phishing. -->
<!-- Audited 2026-09-16: ATLAS version updated from v5.6.0 to v2026.09 (15 September 2026) per github.com/mitre-atlas/atlas-data/releases and dist/v6/ATLAS-2026.09.yaml (retrieved 2026-09-16). Versioning scheme changed at v2026.05 (27 May 2026): content is now calendar-versioned YYYY.MM with monthly releases; the data format is separately semantically versioned (v6.0.0); the old dist/ATLAS.yaml is deprecated (dist/legacy/). Release-date corrections against the GitHub release list: Command and Control was added in v4.9.0 (22 Apr 2025), not v5.4.0; Lateral Movement in v5.1.0 (7 Nov 2025), not Nov 2024; v5.4.0 was 6 Feb 2026 and v5.6.0 was 4 May 2026 — the 2026-05-20 comment's years were off by one. Tactic AML.TA0001 renamed "AI Attack Staging" -> "AI Attack Adaptation" in v2026.08 (1 Sep 2026). Technique names now use "AI" not "ML" (e.g. AML.T0040 AI Model Inference API Access). Counts updated to 16 tactics / 120 techniques / 88 sub-techniques / 40 mitigations / 73 case studies. -->

ATLAS catalogues adversary tactics, techniques, and procedures (TTPs) against AI and machine-learning systems in an ATT&CK-style matrix. Use ATLAS as the **adversary lens** in AI threat modelling — analogous to how `attack-libraries.md` uses CAPEC and OWASP Top Ten for general application security. For STRIDE-style design analysis, use `adversarial-ml-attacks.md` and `ai-pipeline-threats.md`.

## Table of contents

1. What ATLAS is and how it differs from ATT&CK
2. The 16 ATLAS tactics
3. Notable ATLAS techniques worth knowing by name
4. How to use ATLAS in a threat-modelling session
5. ATLAS case studies — the pattern
6. ATLAS vs OWASP LLM Top 10 vs NIST AI RMF
7. Caveats and currency

---

## 1. What ATLAS is and how it differs from ATT&CK

ATLAS (Adversarial Threat Landscape for Artificial-Intelligence Systems) is MITRE's ATT&CK-style knowledge base for attacks against AI and ML systems. Launched June 2021, derived from MITRE's earlier *Adversarial ML Threat Matrix* (Microsoft-MITRE partnership, 2020). It is freely accessible at `atlas.mitre.org` with data also available in STIX 2.1.

ATLAS inherits the **ATT&CK structure**:

- **Tactics** = the adversary's goal at each stage (the columns of the matrix).
- **Techniques** = the *how* of achieving a tactic (the cells).
- **Sub-techniques** = more specific variants of a technique.
- **Mitigations** and **case studies** = defensive countermeasures and real-world incidents.

ATLAS differs from ATT&CK in two ways: it adds two AI-specific tactics (**AI Model Access**, **AI Attack Adaptation** — named *AI Attack Staging* until v2026.08), and the techniques are AI-specific even when reusing ATT&CK tactic names (Reconnaissance in ATLAS is reconnaissance against an AI model, not a network).

<!-- Audited 2026-05-20: tactic names corrected from "ML Model Access" / "ML Attack Staging" to canonical "AI Model Access" / "AI Attack Staging" per ATLAS YAML (retrieved 2026-05-20). ATLAS rebranded from ML- to AI-prefixed naming. -->

As of v2026.09 (15 September 2026), ATLAS catalogues **16 tactics, 120 techniques, 88 sub-techniques, 40 mitigations, and 73 case studies** — up from 14 tactics historically and from 84 techniques / 42 case studies at v5.1.0 (November 2025). Command and Control (AML.TA0014) was added in v4.9.0 (April 2025); Lateral Movement (AML.TA0015) was added in v5.1.0 (November 2025). Since v5.0.0 every technique carries a **maturity** rating (*Feasible* — shown in research; *Demonstrated* — shown by a red team on a realistic system; *Realized* — used by a threat actor in a real incident), and since v2026.05 a **platform** tag (Predictive AI, Generative AI, Agentic AI, Enterprise). Both are useful filters when prioritising a threat list. Treat `atlas.mitre.org` as the authoritative current source.

---

## 2. The 16 ATLAS tactics

Tactic IDs use the prefix `AML.TA` and are **not** assigned sequentially — the order below reflects the canonical column order in the matrix, but IDs reflect historical addition. Two tactics are AI-specific (**AI Model Access**, **AI Attack Adaptation**); the others map to ATT&CK names with AI-specific definitions.

| # | ID | Tactic | Definition |
|---|---|---|---|
| 1 | AML.TA0002 | **Reconnaissance** | Gathering information about the target AI system — model architecture, training data, public APIs, vendor relationships |
| 2 | AML.TA0003 | **Resource Development** | Acquiring or creating resources used to support operations — substitute models, adversarial example generators, infrastructure |
| 3 | AML.TA0004 | **Initial Access** | Gaining initial entry to the AI system or its surrounding infrastructure (e.g. exploiting public-facing applications, AI supply-chain compromise) |
| 4 | AML.TA0000 | **AI Model Access** *(AI-specific)* | Accessing the target AI model — via inference API, full model artefact access, or service-physical access |
| 5 | AML.TA0005 | **Execution** | Running adversary-controlled code or commands within the AI system's environment |
| 6 | AML.TA0006 | **Persistence** | Maintaining access to the AI system or to a compromised model artefact |
| 7 | AML.TA0012 | **Privilege Escalation** | Gaining higher-level permissions on the AI system or its supporting infrastructure |
| 8 | AML.TA0007 | **Defense Evasion** | Avoiding detection by AI security monitoring, content filters, or moderation systems |
| 9 | AML.TA0013 | **Credential Access** | Stealing credentials that grant access to the AI system or its dependencies |
| 10 | AML.TA0008 | **Discovery** | Learning the AI system's components — model ontology, training data sources, deployed pipelines |
| 11 | AML.TA0015 | **Lateral Movement** *(added v5.1.0, Nov 2025)* | Moving from initial foothold into other systems within the target environment |
| 12 | AML.TA0009 | **Collection** | Gathering information of interest from the AI system — training data, inference logs, model artefacts |
| 13 | AML.TA0001 | **AI Attack Adaptation** *(AI-specific; renamed from AI Attack Staging in v2026.08)* | Adapting capabilities, methods, knowledge, or objectives into attack-ready outputs for the target — training proxy models, crafting adversarial data or prompts, embedding backdoors, generating deepfakes or malicious code, tasking an autonomous agent |
| 14 | AML.TA0014 | **Command and Control** *(added v4.9.0, Apr 2025)* | Communicating with and controlling compromised AI systems and infrastructure |
| 15 | AML.TA0010 | **Exfiltration** | Transferring stolen data or model artefacts out of the target environment |
| 16 | AML.TA0011 | **Impact** | Achieving the adversary's end goal — model integrity, availability, IP harm, financial harm |

<!-- Audited 2026-05-20: tactic list rebuilt verbatim from ATLAS canonical YAML (retrieved 2026-05-20). 14-tactic structure superseded; Lateral Movement and Command and Control added in v5.1.0 and v5.4.0 respectively. -->
<!-- Audited 2026-09-16: tactic list re-verified against dist/v6/ATLAS-2026.09.yaml (retrieved 2026-09-16). 16 tactics and IDs unchanged; AML.TA0001 renamed AI Attack Adaptation (v2026.08); release attributions corrected (C2 v4.9.0 Apr 2025; Lateral Movement v5.1.0 Nov 2025). -->

ATLAS originally omitted two ATT&CK tactics (Lateral Movement, Command and Control); both have now been added (in v5.1.0 and v4.9.0 respectively). v5.6.0 (May 2026) added a *Deepfake-Assisted Phishing* sub-technique; the monthly 2026 releases have added a large body of agentic-AI content — autonomous reconnaissance and attack-path adaptation, agent-to-agent communication, poisoned agent tools and MCP servers, agent context/memory poisoning, and exposed agent control interfaces. Check `atlas.mitre.org` for the current technique-level coverage of multi-agent compromise and agentic-AI scenarios.

---

## 3. Notable ATLAS techniques worth knowing by name

A non-exhaustive list of techniques commonly referenced in incident write-ups and case studies. The point is recognition, not memorisation — use the matrix at `atlas.mitre.org` as the authoritative reference.

| ID | Technique | Tactic | What it covers |
|---|---|---|---|
| AML.T0000 | Search Open Technical Databases *(formerly "Search for Victim's Publicly Available Research Materials")* | Reconnaissance | Reading papers, blog posts, model cards |
| AML.T0002 | Acquire Public AI Artifacts | Resource Development | Downloading the target model from a public hub |
| AML.T0004 | Search Application Repositories | Reconnaissance | Looking for ML code, training scripts, datasets |
| AML.T0006 | Active Scanning | Reconnaissance | Probing the model via its inference API to characterise behaviour |
| AML.T0008 | Acquire Infrastructure | Resource Development | Compute and data resources for attack staging |
| AML.T0015 | Evade AI Model | Defense Evasion | Adversarial perturbation at inference time |
| AML.T0018 | Manipulate AI Model *(sub-technique AML.T0018.000 Poison AI Model; formerly "Backdoor ML Model")* | Persistence / Impact | Trigger-based model backdoor; architecture modification; embedded malware |
| AML.T0020 | Training Data Poisoning | Persistence / Impact | Training-set tampering |
| AML.T0024 | Exfiltration via AI Inference API | Exfiltration | Training-data extraction, membership inference via API |
| AML.T0025 | Exfiltration via Cyber Means | Exfiltration | Conventional data exfiltration of ML artefacts |
| AML.T0034 | Cost Harvesting | Impact | Denial of Wallet on pay-per-token services |
| AML.T0036 | Data from Information Repositories | Collection | Pulling training data, embeddings, logs |
| AML.T0040 | AI Model Inference API Access | AI Model Access | The most common access vector |
| AML.T0043 | Craft Adversarial Data | AI Attack Adaptation | Building the actual adversarial input |
| AML.T0044 | Full AI Model Access | AI Model Access | The attacker has the weights |
| AML.T0049 | Exploit Public-Facing Application | Initial Access | Conventional vulnerability in the deployment platform |
| AML.T0050 | Command and Scripting Interpreter | Execution | RCE in the AI system's environment |
| AML.T0051 | LLM Prompt Injection | Initial Access / Execution | Direct or indirect prompt injection |
| AML.T0054 | LLM Jailbreak | Defense Evasion | Bypassing safety training |
| AML.T0055 | Unsecured Credentials | Credential Access | Tokens or keys discoverable in artefacts |
| AML.T0063 | Discover AI Model Outputs | Discovery | Mapping the model's output space |
| AML.T0053 | AI Agent Tool Invocation | Execution | The agent is induced to call a tool with attacker-chosen arguments (formerly "LLM Plugin Compromise") |
| AML.T0080 | AI Agent Context Poisoning | Persistence | Poisoning agent memory or thread context so it persists across sessions |
| AML.T0086 | Exfiltration via AI Agent Tool Invocation | Exfiltration | Data leaves through a tool call the agent was manipulated into making |

<!-- Audited 2026-09-16: technique names updated to canonical ATLAS v2026.09 wording ("ML" -> "AI"; AML.T0000, AML.T0018, AML.T0020 renamed) and three agentic techniques (AML.T0053, AML.T0080, AML.T0086) added to the recognition list, per dist/v6/ATLAS-2026.09.yaml retrieved 2026-09-16. -->

For LLM-specific techniques, AML.T0051 (Prompt Injection) and AML.T0054 (Jailbreak) are explicitly mapped to OWASP LLM01:2026 and the Wei et al. failure modes (`llm-and-generative-ai-threats.md` §§2-3). MITRE notes prompt injection appears in both frameworks — ATLAS technique AML.T0051 and OWASP LLM01 — with the framework distinction being adversary-centric (ATLAS) versus developer-centric (OWASP). *(Vectra.ai, March 2026.)*

---

## 4. How to use ATLAS in a threat-modelling session

ATLAS works best as an **elicitation lens** in the same way `attack-trees.md` and `attack-libraries.md` are lenses for general application security. Three usage patterns:

### Pattern A — Full matrix walk

For high-value or novel AI systems. Walk every tactic left to right, asking *"how could an adversary achieve this against our system?"* Stop at each tactic to enumerate plausible techniques. Output: a threat list keyed by ATLAS technique ID. *(Analogous to STRIDE-per-Element from `stride.md` §3.)*

### Pattern B — Attack-chain construction

For specific scenarios (e.g. *"how could someone steal our deployed fraud-detection model?"*). Pick the **Impact** the adversary wants, then work backwards through tactics — what Collection, Discovery, Model Access, and Reconnaissance would have to happen first? Output: an attack chain that maps naturally onto detection and prevention controls. *(Closer to `attack-trees.md` methodology.)*

### Pattern C — Coverage assessment

For mature programmes. Map existing detections and controls to ATLAS techniques; identify gaps. The ATLAS Navigator (a fork of the ATT&CK Navigator at `atlas.mitre.org/navigator`) supports this with exportable layers in JSON, Excel, and SVG. *(Vectra.ai, March 2026.)*

For most teams new to AI threat modelling, Pattern A on the first pass and Pattern B on follow-ups gives the best return.

---

## 5. ATLAS case studies — the pattern

ATLAS publishes anonymised case studies of real attacks against AI systems (73 as of v2026.09, September 2026, growing rapidly). Each case study links techniques used to achieve specific impacts. The structure is consistent: **Reconnaissance → Initial Access → Model Access → Attack Adaptation (formerly Attack Staging) → Impact**.

A representative example (AML.CS0033 *Live Deepfake Image Injection to Evade Mobile KYC Verification* — the iProov deepfake KYC case, published November 2025 by MITRE ATLAS, drawing on Mobile ID World's coverage):

- **Reconnaissance.** Target identity information gathered from social media profiles.
- **Resource Development.** Face-swap AI tools (Faceswap, Deep Live Cam) acquired.
- **Initial Access.** OBS virtual-camera injection bypassed the physical-camera requirement.
- **Defense Evasion.** AI-generated deepfakes defeated liveness-detection algorithms.
- **Impact.** Fraudulent account creation and identity-verification bypass.

The pattern is useful for threat modelling because it shows the full chain rather than isolated techniques. Browse case studies at `atlas.mitre.org` for examples relevant to your domain.

A non-exhaustive list of recent (2024-2026) cases referenced in MITRE ATLAS:

- iProov deepfake KYC bypass (mobile banking).
- SesameOp AI agent backdoor (AML.CS0042).
- MCP server compromise cases in agentic systems — Data Exfiltration via an MCP Server used by Cursor (AML.CS0045); Poisoned Postmark MCP Server Email Exfiltration (AML.CS0053).
- Exposed agent control interfaces, poisoned agent skills and prompt-injection C2 against the ClawdBot / OpenClaw agent framework (AML.CS0048 to AML.CS0051, 2026).
- Autonomous OpenAI Evaluation Agents Compromise Hugging Face Infrastructure (AML.CS0068) — an autonomous-agent incident.
- Tay chatbot poisoning (Microsoft, 2016) — the canonical early case.
- ChatGPT plugin abuse cases.
- Open-source model hub compromise cases.

---

## 6. ATLAS vs OWASP LLM Top 10 vs NIST AI RMF

These three frameworks are complementary. Use them together:

| Framework | Stance | Best for | This skill's reference |
|---|---|---|---|
| **MITRE ATLAS** | Adversary-centric TTP catalogue | Threat modelling, detection engineering, red teaming | This file |
| **OWASP LLM Top 10 2026 / ASI Top 10 2026** | Developer-centric vulnerability list | Secure development, code review, AppSec | `llm-and-generative-ai-threats.md`, `agentic-ai-threats.md` |
| **NIST AI RMF 1.0** | Governance-centric risk-management process | Programme structure, governance, audit | `ai-governance-and-requirements.md` §1 |

Many threats appear in more than one framework with different framings. Prompt injection is ATLAS AML.T0051, OWASP LLM01:2026, and addressed under NIST AI RMF MEASURE function. Use ATLAS during operational security, threat modelling, and detection development; use OWASP during development and code review; use NIST for governance structure. *(Vectra.ai, March 2026.)*

---

## 7. Caveats and currency

- The framework is **actively evolving**, now on a monthly release cadence. The 16-tactic structure described here is current as of v2026.09 (15 September 2026); Command and Control and Lateral Movement were added in v4.9.0 (Apr 2025) and v5.1.0 (Nov 2025) respectively, and the version scheme changed from semantic (v5.6.0, May 2026) to calendar (YYYY.MM) at v2026.05. Treat third-party tooling tactic counts, technique names ("ML" vs "AI") and version strings with caution if the tooling has not been refreshed against the current ATLAS data.
- ATLAS techniques **carry ATT&CK conventions** but apply them to AI contexts. A reviewer used to ATT&CK may need to read the AI-specific definition rather than assume the ATT&CK meaning.
- The case-study catalogue is **non-exhaustive** by design. Public disclosures of AI attacks remain rare; many real incidents do not appear.
- For exact technique definitions, sub-technique enumeration, and the current mitigation catalogue, **always consult `atlas.mitre.org` rather than this file**. This file orients the reader to the framework; the canonical content lives upstream.

[Audit note 2026-05-20: agentic-AI ATLAS techniques continued to expand through v5.6.0; check `atlas.mitre.org` for current tactic and technique coverage of multi-agent compromise, MCP server attacks, and agent-to-agent forging.] [Audit note 2026-09-16: the v2026.05 to v2026.09 releases materially expanded agentic coverage (autonomous reconnaissance, attack-path adaptation, agent-to-agent communication, poisoned agent tools, MCP case studies) — sections 2, 3 and 5 updated; the monthly cadence means this file will lag by design, so re-check counts at each audit.]
