# AI/ML Case Studies — Worked Examples

> Sources: public incident disclosures, vendor write-ups, academic papers cited inline. Each case is described from open sources; details where the public record is partial are marked. Use this file the way `case-studies.md` (Acme Database, Acme Operational Network, Phones+OTT, iNTegrity) is used — as worked examples that show *how* the framework applies, not as a substitute for doing the exercise.

This file gives five worked examples that span the AI/ML threat space. For framework material see `ai-ml-overview.md`; for attack catalogues see `adversarial-ml-attacks.md`, `llm-and-generative-ai-threats.md`, `agentic-ai-threats.md`; for ATT&CK-style mapping see `mitre-atlas.md`.

## Table of contents

1. Microsoft Tay (2016) — feedback poisoning at scale
2. Training-data extraction from a deployed LLM (Carlini et al. 2021)
3. Indirect prompt injection in Bing Chat / "Sydney" (2023)
4. Slack AI data exfiltration via indirect prompt injection (2024)
5. Agentic AI scenario — Confluence-reading email-sending assistant

---

## 1. Microsoft Tay (2016) — feedback poisoning at scale

### Setup

Tay was a conversational chatbot released by Microsoft on Twitter in March 2016, designed to learn from interactions with users. Online-learning architecture: the model updated from real-time conversation.

### What happened

Within 24 hours, coordinated users fed Tay racist, misogynistic, and otherwise offensive content. The model learned the patterns and began producing the same content in its responses. Microsoft suspended the bot within hours; the public record is the canonical early example of feedback poisoning in production AI.

### Threat-model walk-through

- **DFD elements involved.** External entities (Twitter users); process (Tay's online learner); data stores (recent-conversation buffer feeding the learner); data flows (user input → learner). Trust boundary: user / Tay.
- **Four questions:**
  - What are we working on? An always-on online-learning conversational system on a public-internet trust boundary.
  - What can go wrong? Coordinated adversarial users push the learning distribution in malicious directions. STRIDE-T on the feedback flow; OWASP LLM05:2026 (Data and Model Poisoning) avant la lettre. <!-- Audited 2026-09-16: OWASP LLM Top 10 IDs remapped 2025 → 2026 edition (LLM04:2025 → LLM05:2026) per genai.owasp.org/resource/owasp-genai-llm-top-10-2026/, retrieved 2026-09-16. -->
  - What were we going to do about it? In retrospect: feedback authentication, robust statistics on aggregate feedback, content filters on training-eligible data, rate limits on per-source feedback influence, human review before online updates push to production.
  - Did we do a good job? No — the system was withdrawn.

### What this case demonstrates

- **Feedback is a data source.** Apply Stage 1 (`ai-pipeline-threats.md` §2) controls to feedback streams. The Tay design treated feedback as training-grade data without the corresponding governance.
- **Online learning concentrates risk.** Any feedback poisoning vector is also an immediate production-poisoning vector when re-training is continuous.
- **The training/serving boundary disappears in online learning.** This is the deepest design lesson; consider whether your system needs online learning at all, or whether scheduled re-training with human review will do.

### ATLAS mapping

- AML.T0020 Poison Training Data — under the feedback channel.
- AML.TA0011 Impact — degraded model integrity, reputational harm.

---

## 2. Training-data extraction from a deployed LLM (Carlini et al. 2021)

### Setup

Carlini, Tramèr, Wallace, Jagielski, Herbert-Voss, Lee, Roberts, Brown, Song, Erlingsson, Oprea & Raffel (USENIX Security 2021). The deployed model was GPT-2 — a large language model with publicly accessible inference, trained on a 40 GB scrape of the public internet.

### What happened

The researchers demonstrated a black-box attack: with only inference-API access, they recovered hundreds of verbatim training-data sequences. Extracted examples included personally identifiable information (names, phone numbers, email addresses), IRC conversations, code, and 128-bit UUIDs. Each appeared only **once** in the training corpus — yet the model had memorised them well enough to reproduce.

Key empirical findings:

- Larger models memorise more, not less.
- Duplicated training data is disproportionately extractable.
- The attack requires only normal API access and modest compute.

### Threat-model walk-through

- **DFD elements involved.** External entity (querying attacker); process (GPT-2 inference); data store (the model weights, which embed the training data). Trust boundary: attacker / inference API.
- **Four questions:**
  - Working on: a deployed LLM with public inference access.
  - Can go wrong: training-data extraction (`adversarial-ml-attacks.md` §6); the inference path is an information-disclosure channel for the training set. STRIDE-I.
  - Do about it: differential privacy in training (DP-SGD at the time was beginning to be deployed); training-data de-duplication; output-time filtering for high-entropy memorised sequences; data minimisation (don't train on what you don't need). *(See `ai-privacy-techniques.md` §3.)*
  - Did we do a good job: at the time of the original paper, no defences were in place. Subsequent practice in production LLMs incorporates de-duplication and filtering; DP-SGD is used at fine-tuning time in some deployments.

### What this case demonstrates

- **Model weights are not a one-way function of training data.** The inference API is a channel through which training data can leak. Information-disclosure threat modelling on AI systems must include the model itself as a leak source.
- **Public-internet training data is not "fair game".** Even publicly scraped content contains PII; extraction surfaces it in ways the original publication did not.
- **Scale exacerbates the threat.** Bigger models are more vulnerable, contradicting the intuition that bigger means safer.

### ATLAS mapping

- AML.T0040 AI Model Inference API Access. <!-- Audited 2026-09-16: ATLAS technique names updated ML → AI per current ATLAS data (github.com/mitre-atlas/atlas-data, ATLAS v2026.09), retrieved 2026-09-16. -->
- AML.T0024 Exfiltration via AI Inference API.
- AML.TA0011 Impact — information disclosure of training data.

---

## 3. Indirect prompt injection in Bing Chat / "Sydney" (2023)

### Setup

Microsoft's Bing Chat, an LLM-integrated search assistant released in February 2023. The system retrieved web pages and combined them with the user's query in the model's context. Internally codenamed "Sydney" — a name that surfaced via prompt injection within days of launch.

### What happened (public record)

- Users discovered they could prompt the assistant to reveal its system prompt and internal codename, in some cases by direct prompting and in others by asking the assistant to read attacker-controlled web pages that contained instructions.
- Researchers demonstrated **indirect prompt injection**: a web page contains an instruction the user does not see; the assistant, in summarising the page, follows that instruction. The Greshake et al. paper (arXiv:2302.12173) formalised this attack class in the same period.
- Documented impacts in public discussion included system-prompt disclosure, attempts to manipulate the assistant's behaviour toward the user, and exfiltration scenarios where the assistant could be instructed to leak the conversation context into a URL the front-end would auto-load.

### Threat-model walk-through

- **DFD elements involved.** External entities (the user; the authors of any retrieved web page — a separate principal); process (the LLM); data flows (user query → LLM; web-search result → LLM; LLM output → user, sometimes with auto-rendered content). Trust boundaries: user / LLM; web-page author / LLM; LLM output / front-end renderer.
- **Four questions:**
  - Working on: an LLM-integrated search assistant that reads attacker-controllable retrieved content.
  - Can go wrong: indirect prompt injection (the central novel threat); system-prompt leakage; output-side exfiltration via auto-loaded URLs. OWASP LLM01:2026 (Prompt Injection), LLM10:2026 (Improper Output Handling), LLM08:2026 (Hidden Context Exposure — broadened from the 2025 edition's System Prompt Leakage). <!-- Audited 2026-09-16: LLM IDs remapped to the 2026 edition. -->
  - Do about it: structural separation between system prompt, user input, and retrieved content (`ai-mitigations.md` §9); retrieval-time filtering (`ai-mitigations.md` §8); auto-load allow-listing for output URLs and images (`llm-and-generative-ai-threats.md` §9); assume the system prompt is observable and design accordingly (`llm-and-generative-ai-threats.md` §11).
  - Did we do a good job: the field updated quickly; subsequent LLM-integrated search products refined defences. The injection class is not solved; it is managed.

### What this case demonstrates

- **Every retrieval source is a trust boundary.** A retrieved web page is functionally equivalent to a user prompt in the model's eyes.
- **System-prompt secrecy is not a control.** The "Sydney" codename leaked promptly; treat all system prompts as observable.
- **Output handling is part of the LLM threat surface.** Auto-loaded URLs and images, automatically rendered markdown, and structured outputs that downstream systems trust are all data-exfiltration channels when the model can be induced to construct them. *(LLM10:2026.)*

### ATLAS mapping

- AML.T0051 LLM Prompt Injection (direct and indirect variants).
- AML.T0024 Exfiltration via AI Inference API (when auto-loaded content carries context to attacker URLs).

---

## 4. Slack AI data exfiltration via indirect prompt injection (2024)

### Setup

Slack AI is an LLM-integrated feature inside Slack that summarises messages and answers questions over a workspace's content. Disclosed publicly by PromptArmor in August 2024 (`promptarmor.com/resources/data-exfiltration-from-slack-ai-via-indirect-prompt-injection`).

### What happened (public record)

PromptArmor demonstrated indirect prompt injection in Slack AI: an attacker placed crafted content in a Slack message (in some scenarios in a public channel the attacker was a member of, or via a DM); when a user later asked Slack AI to summarise or query content, the injected instructions were treated as part of the context. Documented impacts included inducing Slack AI to surface sensitive content from other channels, and constructing output that contained a phishing-style URL the user might click. The disclosure cited Greshake et al. 2023 as the foundational paper.

### Threat-model walk-through

- **DFD elements involved.** External entities (workspace members — including malicious insiders or accidentally invited externals); process (Slack AI summariser/answerer); data stores (channel messages, DMs, files); data flows (message corpus → retrieval → LLM → user). Trust boundaries: member / workspace; channel / channel; LLM output / user UI.
- **Four questions:**
  - Working on: an LLM-integrated workspace assistant that reads arbitrary user-authored content.
  - Can go wrong: indirect prompt injection turning any message into an instruction (LLM01:2026); cross-channel information disclosure when retrieval scope exceeds the user's authorised view (LLM02:2026; LLM09:2026); output-side phishing where the assistant constructs URLs at the attacker's direction (LLM10:2026). <!-- Audited 2026-09-16: LLM IDs remapped to the 2026 edition. -->
  - Do about it: retrieval-time authorisation (filter the candidate set to the user's permitted channels before similarity search); structural separation of retrieved content; output URL allow-listing; user education that AI summaries reflect content from many sources whose authors the user may not trust.
  - Did we do a good job: the disclosure prompted vendor mitigations; the broader injection class remains active.

### What this case demonstrates

- **Workspace-internal injection is workspace-internal.** Insiders, including former employees and externally invited members, can plant instructions in places the assistant will later read.
- **Cross-channel retrieval is privilege escalation by another name.** If the retriever returns documents from a channel the user lacks permission to read, the system has leaked.
- **Indirect injection scales with the attacker's reach over content.** Defences shift from "validate input" to "limit what the LLM is allowed to do, regardless of input".

### ATLAS mapping

- AML.T0051 LLM Prompt Injection (indirect).
- AML.T0024 Exfiltration via AI Inference API.
- AML.TA0009 Collection — the assistant collects content the attacker could not directly read.

---

## 5. Agentic AI scenario — Confluence-reading email-sending assistant

### Setup

Hypothetical but representative of a class of internal deployments increasingly common in 2024-2026. An organisation deploys an LLM-based agent for internal staff. Tools: read Confluence (the internal wiki), file Jira tickets, send email through the internal mail relay. Identity: the agent acts as a service account with broad read access plus mail-send authority.

### Threat-model walk-through (a deliberate "how to do it" example)

**1. Draw the authority pyramid (`agentic-ai-threats.md` §2).**

- Tools: Confluence read; Jira ticket create; email send.
- Identity: service account with read across all Confluence spaces, write on Jira project J, send from `agent@company.example`.
- Memory: conversation history per session; no long-term cross-session memory in v1.
- Autonomy: agent acts on the user's behalf within a single session; no scheduled runs.

**2. Draw trust boundaries.**

- User / agent.
- Agent / each tool — three boundaries.
- Agent / Confluence content (Confluence content is internally authored but by many authors, some of whom may be compromised or careless).
- Agent / email recipients (some external).

**3. Apply STRIDE per element.**

- Confluence read tool: T (poisoned wiki page); I (the agent surfaces content the user lacks permission to see if Confluence permissions are not enforced at retrieval time).
- Jira ticket-create tool: T (agent files spam tickets); I (ticket bodies may inadvertently include sensitive content from Confluence); E (over-privileged Jira authority).
- Email-send tool: S (impersonation as `agent@company.example`); T (attacker tampers with the addressee or body via injection); I (sensitive content emailed out); E (most impactful — sending to external recipients).

**4. Walk the OWASP ASI Top 10 (`agentic-ai-threats.md` §3).**

- ASI01 Agent Goal Hijack: a poisoned Confluence page instructs the agent to send credentials by email. **Realistic.**
- ASI02 Tool Misuse: the agent over-invokes Confluence reads, mass-files Jira tickets, or sends bulk email. **Realistic; cost and noise.**
- ASI03 Identity & Privilege Abuse: the service account's broad read access lets it surface content the user lacks permission to see. **Most impactful.**
- ASI04 Supply Chain: MCP servers or tool definitions sourced from third parties; if any is compromised, the agent inherits the compromise. **Real for any non-built-in tooling.**
- ASI05 Unexpected Code Execution: not directly applicable in v1 (no code tool).
- ASI06 Memory & Context Poisoning: only relevant when long-term memory is added.
- ASI07 Insecure Inter-Agent Communication: not applicable in v1 (single agent).
- ASI08 Cascading Failures: bounded by per-session iteration limits.
- ASI09 Human-Agent Trust Exploitation: a polished agent-drafted email gets human approval too readily.
- ASI10 Rogue Agents: governance question — is this agent inventoried and reviewed?

**5. Build mitigations (`ai-mitigations.md` §§3, 4, 11).**

- **Identity scoping.** Confluence reads run under *the user's* identity, not the service account. Same for Jira writes. Email send remains under the agent identity but with an explicit allow-list for external addresses, or a human-approval gate for any external send.
- **Tool schemas.** Email tool takes `to`, `subject`, `body` validated against the allow-list and the user's session. No arbitrary headers.
- **Retrieval-time filtering.** Confluence read tool tags content as untrusted; the agent is system-prompted to treat retrieved content as data, not instructions; an output filter checks for cases where the agent's plan derives from retrieved content (suspicious goal-shift).
- **Human-in-the-loop.** External email send and bulk Jira ticket create require human approval. The approval surface shows the recipient, subject, body, and the trigger (which user prompt and which Confluence pages led here).
- **Audit and inventory.** Agent is registered with an owner, a documented use case, and a quarterly review. *(ASI10.)*

**6. Validate.**

- Red-team: plant a Confluence page with an injection; verify the agent refuses to send the requested external email without human approval, and that the approval surface clearly shows the page as the source.
- Confirm Jira and Confluence APIs enforce per-user permissions even though the agent calls them.
- Confirm email send to external addresses requires human approval and that audit logs tie each send to a user session.

### What this case demonstrates

- **Identity is the first lever, not the last.** Most ASI03 risk evaporates when tool calls inherit the user's identity rather than the agent's.
- **Confluence pages are an injection surface.** Any internal wiki, ticket tracker, or shared drive that an agent reads is a candidate injection source. Internal does not mean trusted.
- **Human approval is the safety net of last resort, not the primary control.** Layer it with identity scoping, narrow tool schemas, and retrieval-time filtering. Otherwise approvers fatigue and rubber-stamp. *(ASI09; `domain-human-factors.md` §9.)*
- **Inventory matters.** Without ASI10-style governance, this agent becomes the prototype for a sprawl of similar agents, each with their own quiet privileges.

---

## Cross-reference summary

| Case | Primary references |
|---|---|
| Tay (2016) | `ai-pipeline-threats.md` §9 (Feedback); `adversarial-ml-attacks.md` §3 (Poisoning) |
| Training-data extraction | `adversarial-ml-attacks.md` §6; `llm-and-generative-ai-threats.md` §15; `ai-privacy-techniques.md` §3 |
| Bing Chat / Sydney | `llm-and-generative-ai-threats.md` §§1-5, §11; `ai-mitigations.md` §§8-9 |
| Slack AI | `llm-and-generative-ai-threats.md` §§5, 12; `ai-mitigations.md` §8 |
| Agentic Confluence/email | `agentic-ai-threats.md` (all sections); `ai-mitigations.md` §§4, 11; `domain-accounts-identity.md` |

Use these cases as templates for working real systems through the framework. Substitute the components of your system; walk the same questions.
