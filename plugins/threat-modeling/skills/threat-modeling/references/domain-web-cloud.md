# Domain — Web, Cloud, and Mobile Threats

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Ch. 13 ("Web and Cloud Threats").

Web, cloud, and mobile are like other software — STRIDE and attack trees work fine — but each has recurring threat classes worth knowing. This file is a quick reference of those classes. For the underlying elicitation techniques, see `stride.md` and `attack-trees.md`. For cloud-native depth (Kubernetes, serverless, IaC, CI/CD as production infrastructure) see `cloud-native-overview.md` and `cicd-overview.md`.

## Table of contents

1. Website threats
2. Web browser and plugin threats — security model, privacy model, auto-update
3. Cloud tenant threats — insiders, co-tenants, compliance, legal, forensic response, miscellaneous
4. Cloud provider threats — direct from tenants, caused by tenant behaviour
5. Mobile threats

---

## 1. Website threats

For systems that expose a REST or GraphQL API alongside (or instead of) the UI, see `api-security-overview.md` — the API is the system to threat-model; the UI is one client among several. For OAuth 2.0 / OIDC threats and the current security BCP (RFC 9700, January 2025) see `oauth2-and-oidc-threats.md`. <!-- Audited 2026-05-20: added cross-reference to oauth2-and-oidc-threats.md and RFC 9700 (OAuth 2.0 Security BCP, BCP 240, January 2025) per datatracker.ietf.org/doc/rfc9700/, retrieved 2026-05-20. -->

The classic STRIDE threats apply. Plus the well-known web-specific attacks (XSS, SQL injection, CSRF, SSRF, etc.) — typically managed via:

- Frameworks and libraries that make each class less likely.
- Testing tools that catch problems pre-release.
- Log monitoring post-deployment.

**You're not done after picking a framework.** Threat-model to find the threats unique to *your* site:

- Your ad provider.
- Your analytics code.
- The third-party authentication database you adopted.
- Any embedded `<script>` from a CDN.
- Federation partners and SaaS dependencies.

A standard data-flow diagram showing data inbound to your server is essential. A *client-side* DFD is also a good idea — useful for test-suite scope and for tracking when client-loaded dependencies issue security updates.

---

## 2. Web browser and plugin threats

The browser has become people's primary portal onto the Internet — and occasionally their last automated line of defence. Building a browser requires at least one expert with deep knowledge of the history of browser security issues.

Browser companies could help by being super-diligent about their security goals and how those goals manifest between tabs, websites, and the host OS. Clarity from browser creators on how to write a plugin that doesn't violate security would be most welcome.

Web plugins / add-ons that extend browser security are becoming less common — Java and Flash, the two best-known, both had serious ongoing problems; Apple's exclusion of Flash from iPhone accelerated decline.

The contemporary equivalent of the plugin surface is the **browser extension** (Chrome Manifest V3; Manifest V2 sunset completed in 2025). For extensions as a dependency and supply-chain surface — the extension store as a trust boundary, developer-account takeover (Cyberhaven, December 2024), and enterprise allow-listing patterns — see `dependency-and-registry-threats.md` §11. <!-- Audited 2026-09-16: cross-reference added to the browser-extension section (§11) in dependency-and-registry-threats.md, which post-dates the May 2026 audit of this file. -->

All STRIDE letters apply to browsers: spoofing (phishing), tampering (cross-tab tampering and tampering with files included from other servers), information disclosure (browser history via CSS sniffing), and equivalents for each letter.

### 2.1 Browser security model

Deeply understand the browser's security model and don't accidentally break it:

- Same-origin policy.
- Boundaries between pages.
- What can and can't open a new window, resize a window, etc.

Treat the other end of every connection as malicious *with respect to the browser*. From the browser's view, your server-side component could be under attacker control and may send malicious content to your plugin. Conversely, your plugin may be modified or proxied to attack server components.

Browser security models are now sufficiently complex that some experts argue browser plugins, like cryptography, require expertise plus penetration testing. For history, see Mark Pilgrim's "Avoid Common Pitfalls in Greasemonkey" (2005). For book-length treatment, Michal Zalewski's *The Tangled Web* (No Starch Press, 2011).

### 2.2 Browser privacy model

Respect the browser's privacy model:

- Don't allow tracking or surveillance in any way the browser does not.
- Privacy controls in your plugin should be at least as accessible as those offered by the browser.

### 2.3 Auto-update

Your plugin will have security issues. Plan for:

- Easy bug reporting to you.
- Auto-updater that works well with the browser's mechanism.
- Security update process that delivers updates **without** new or changed UI, new licences, or other impediments to upgrading.

---

## 3. Cloud tenant threats

Moving an IT system to the cloud adds two new attacker classes — **insiders at the cloud operator** and **fellow tenants**. There are new availability threats from connectivity complexity, two sets of legal threats, and a hybrid forensic-response category.

Terminology: *cloud provider* = the organisation offering IaaS / PaaS / SaaS; *tenant* = customer.

### 3.1 Insider threats

Cloud-provider employees and contractors are inside your new trust boundary, with your data. They may attack you intentionally, be victims of an attack, misconfigure software accidentally, or fail to wipe disks between re-allocations.

Two mitigation approaches:

- **Contractual** — easier, dominant in practice. Often sufficient. But contracts may not be negotiable unless you spend a lot. Companies often use contracts to protect personal information, where much of the risk is external to the signatories — a misalignment.
- **Cryptographic** — encrypt (and possibly obfuscate code) before sending. Easier with cloud storage than SaaS. Well-encrypted, integrity-protected, authenticated data can be stored anywhere with very low loss of safety. Encryption choice influences processing on encrypted data (homomorphic schemes are research, not standard library). Key management must be secure or you trade confidentiality and integrity for availability.

A third approach has matured since 2014: **confidential computing** — running the workload inside a hardware Trusted Execution Environment (Intel TDX, AMD SEV-SNP, Arm CCA, AWS Nitro Enclaves) so that the cloud operator's insiders are moved *outside* the trust boundary for data in use, with remote attestation (IETF RATS, RFC 9334) as the proof. It shrinks rather than eliminates the insider threat — see `confidential-computing-and-tees.md` §§1, 7 for the trust-boundary shift and the TEE limitations to read before recommending it. <!-- Audited 2026-09-16: cross-reference added to confidential-computing-and-tees.md, which post-dates the May 2026 audit of this file. -->

### 3.2 Co-tenant threats

Significant at IaaS, less at PaaS, minimal at SaaS — because the provider/tenant trust boundary in IaaS lets tenants execute arbitrary code inside the data centre. Few platforms were built with a threat model that *the most important attacker is already on the system*; expect platform vulnerabilities that allow rule violation, which cascades to second-order threats against tenants.

The threat catalogue from "trivial" to "movie plot":

- Behind the same single firewall as your competitor or someone without an IT department.
- On the same domain as them (`cloudapp.net`, `s3.amazonaws.com`).
- Some defences (firewalls) need explicit cloud-deployment management.
- Your systems as stepping-stones to other tenants.
- VM escape — another tenant breaks out of their VM and takes over the host, gaining access to your machine.
- Network or storage access (local cache or cloud-specific storage).
- Another tenant taken over to DoS you, or an attacker signs up specifically to DoS you.

### 3.3 Threats to compliance

Three typical issues:

- **End-to-end compliance.** For PCI and HIPAA in particular, the entire stack including physical security must be compliant — so a PCI-assessed app requires a PCI-assessed cloud provider.
- **Auditing and logging.** Not all cloud operators provide logs of access to their APIs or web consoles. Cannot see who added or changed accounts — a technical issue cascading to a compliance issue.
- **Higher-stack crypto loss.** In PaaS and SaaS, you often lose filesystem- or database-level cryptography, and any concept of end-to-end encryption.

### 3.4 Legal threats

The primary new legal threat in the U.S.: laws that substantially reduce your ability to know about or challenge legal requests for your information (subpoenas, warrants). Data on your own systems is often more legally protected than data on someone else's. Demands served on your cloud provider may forbid them from telling you, or you're informed only after data has been provided.

Secondary: negotiate agreements covering privacy, security, reliability. Both business and compliance needs. Privacy is a hodge-podge of U.S. regulations. EU and safe-harbour jurisdictions impose data-custodian roles with specific responsibilities.

(*This section is not a substitute for legal advice. Australian Privacy Principles, GDPR, and U.S. state laws each impose different requirements — verify current obligations.*)

### 3.5 Threats to forensic response

After an intrusion, the cloud provider may shut down your VM. Performing a complete snapshot or memory dump may be time-consuming. Most importantly: you may not have a defensible chain of custody.

### 3.6 Miscellaneous threats

Some providers let kind strangers upload virtual-machine images for your convenience. Sometimes the strangers really are kind. Other times the images are not safe. **Trusting community-uploaded VM images for anything serious is probably foolish.**

---

## 4. Cloud provider threats

Threats from or caused by tenants — relevant to providers, but tenants should also understand them.

### 4.1 Threats directly from tenants

Biggest: tenant escapes the sandbox.
- Code running on raw hardware, tampering with billing or other tenants.
- Connection to networks that should be firewalled off — US-CERT specifically warned about threats to IPMI (Intelligent Platform Management Interface) (US-CERT, 2013), often managed by isolating IPMI on its own network. Sandbox escape may give access to that management network.

Sandbox escape becomes harder up the SaaS/PaaS/IaaS stack — SaaS clients have more barriers than IaaS clients.

**Fraud / repudiation:** a new tenant signs up with someone else's personal data and/or credit card, prepping for fraud, botnet operation, or game-server DDoS. Partial mitigations: charge the card immediately for first portion of service; charge a sign-up fee. Both inhibit new-business velocity. Tying throttles (e.g. e-mail send caps) to length of tenancy helps. Many of these defences conflict with the low-friction value proposition.

### 4.2 Threats caused by tenant behaviour

Spamming, piracy, etc. Less clear-cut than spoofing/tampering/info-disclosure — perhaps all those e-mails are to an authorised list; perhaps the song uploader is the artist or licensee; perhaps the image use is fair-use. Lack of clarity makes them harder to manage.

The U.S. has a relatively clear notice-and-take-down regime giving providers a defence against copyright claims until they receive a formal notice. Following the process is prudent — jumping to judgement on a notice can erode protections.

**Indirect threats to the provider and other tenants:**
- Visits or calls from law enforcement.
- Reports requiring investigation or response.
- Blacklisting (after spam, botnet participation, etc.) of IP, subnet, or ASN.
- Getting de-listed is typically manual and time-consuming.

---

## 5. Mobile threats

Mobile devices are similar to other computers — code execution lets attackers read files, use auth data, etc. — with three additional threats.

For mobile application security verification, the canonical reference is **OWASP MASVS 2.1.0** (Mobile Application Security Verification Standard, January 2024) with eight control groups: MASVS-STORAGE, MASVS-CRYPTO, MASVS-AUTH, MASVS-NETWORK, MASVS-PLATFORM, MASVS-CODE, MASVS-RESILIENCE, MASVS-PRIVACY (MASVS-PRIVACY added in v2.1.0). The companion testing guide is **OWASP MASTG v2.0.0** (Mobile Application Security Testing Guide, 30 June 2026 — the completed modular refactor), and the companion weakness catalogue is **OWASP MASWE v1.0.0** (Mobile Application Security Weakness Enumeration, 17 August 2026; 78 weaknesses mapped to the MASVS control groups). See `attack-libraries.md` for routing. <!-- Audited 2026-05-20: added OWASP MASVS 2.1.0 / MASTG cross-reference per mas.owasp.org/MASVS/, retrieved 2026-05-20. --> <!-- Audited 2026-09-16: MASVS v2.1.0 confirmed current; MASTG v2.0.0 (30 June 2026) and MASWE v1.0.0 (17 August 2026) added per github.com/OWASP/owasp-mastg/releases and github.com/OWASP/maswe/releases, retrieved 2026-09-16. -->

### 5.1 Device loss

Frequency is much higher than for servers. Two mitigations:

- **Device wipe** — conflicts with BYOD reality. Wiping employee-owned devices deletes data that is not yours to delete.
- **Data wipe** — keep data encrypted; send the key only when needed. When access is revoked, withhold the key.

### 5.2 Difficulty managing the devices

Many mobile devices are locked to specific software providers and constrain which software can be loaded. This may threaten a compliance team's ability to load compliance tooling. When the device is locked, **you define the person holding the device as a threat**, and the device + physical shell become a trust boundary subject to tampering, DoS, and information disclosure.

### 5.3 Business models conflicting with security updates

Many wireless carriers claim arbitrary patching threatens them with bricked devices and support costs, and resist letting software makers deliver patches directly. Fielded devices stay vulnerable to security problems already fixed in newer software.

---

## Cross-references

- **For cloud-native depth — Kubernetes, containers, serverless, IaC, CI/CD, cloud IAM, supply chain, and contemporary incident analysis (Capital One, SolarWinds, CodeCov, Log4Shell, Storm-0558, XZ Utils, Snowflake, Medibank) — start with `cloud-native-overview.md` and route into the other cloud-native references.** This file (Shostack 2014) predates Kubernetes, SLSA, IRSA, IMDSv2, OIDC federation, and contemporary supply-chain frameworks; the cloud-native extension covers them. <!-- Audited 2026-05-20: added explicit cross-references to cloud-iam-and-identity.md, kubernetes-threats.md, serverless-and-event-driven.md, and the CI/CD extension below. -->
- For cloud IAM, OIDC federation, IMDSv2, and identity-perimeter threats see `cloud-iam-and-identity.md`. For Kubernetes-specific threats see `kubernetes-threats.md`. For serverless and event-driven architectures see `serverless-and-event-driven.md`.
- For CI/CD pipelines as production infrastructure (build environment, source control, dependencies, IaC, GitOps, SLSA v1.2, in-toto, Sigstore) see `cicd-overview.md`.
- For API security (REST, GraphQL, OAuth 2.0 / OIDC including RFC 9700, webhooks, multi-tenant API threats) see `api-security-overview.md`.
- For Ch. 17's organisational adoption (introducing TM to dev teams that ship web/cloud/mobile), see `organisational-adoption.md`.
- For account life-cycle and identity questions central to web/cloud apps, see `domain-accounts-identity.md`.
- For per-tree mitigation detail (web is a prolific source of spoofing/tampering/IDs), see `attack-trees.md`.
- For requirements (PCI v4.0.1, CSA CCM v4.1, GDPR analogues), see `requirements-cookbook.md`. <!-- Audited 2026-05-20: PCI v4.0.1 (June 2024) is the current version; CSA CCM v4.1 (January 2026) supersedes v4.0. -->
- For mobile-specific human-factors, see `domain-human-factors.md`.
