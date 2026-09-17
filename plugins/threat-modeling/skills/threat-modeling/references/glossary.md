# Glossary

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Glossary.

Practical definitions of terms as used in the book and in threat modelling generally. Where multiple meanings exist, the book aims for clarity in context rather than declaring one "correct".

## A

**ACL (access control list).** Allows or denies access to files. Often used interchangeably with *permissions*, though Windows or other ACLs differ technically from unix permissions — particularly in the flexibility of a list of rules, rather than a fixed set of permission bytes.

**Administrator.** The most privileged account on a system; the name of the most privileged account on Windows. Often used in the book interchangeably with *root* (the unix equivalent).

**AINCAA.** The properties violated by the STRIDE threats: **A**uthentication, **I**ntegrity, **N**on-repudiation, **C**onfidentiality, **A**vailability, **A**uthorisation.

**AJAX (Asynchronous JavaScript and XML).** Generally refers to a style of programming websites and the relevant back-end design that produces a more fluid and interactive experience than pushing the Submit button.

**Alice and Bob.** Protagonists in cryptographic protocols since time immemorial, or perhaps since Rivest, Shamir, and Adleman used them when introducing the RSA cryptosystem. See `domain-cryptosystems.md` §2.

**API (application programming interface).** A way for programmers to control a piece of technology.

**Archetype.** A kind of model of a personality or behaviour pattern. See also *persona*. See `attackers-and-assets.md` §11.

**ASLR (Address Space Layout Randomisation).** Randomising the address space of a process makes writing effective stack-smashing attacks more difficult. Used in the book as an exemplar of a set of defensive techniques to prevent memory corruption or control-flow attacks.

**ASN (Autonomous System Number).** Used in Internet routing. Refers to a complete set of Internet addresses that should be routed to the same place.

**Asset.** An object of value, possibly intangible (in the sense that goodwill is an asset on a company's books). In threat modelling, two particular meanings:
1. A thing an attacker will pursue, or someone wants to protect, or that is a stepping-stone to either.
2. A computer or other piece of technology — a synonym for a more common word.

See `attackers-and-assets.md` §9 and `architecting-for-success.md` §5.

**Attack surface.** Places where a trust boundary can be traversed, whether by design or by accident.

**Authentication.** The process of increasing another's confidence in an identification. *"Alice Smith authenticated herself by showing her company badge."* See `domain-accounts-identity.md` §2.

**AuthN, AuthZ.** Abbreviations for authentication and authorisation respectively — shorter to write, easily skimmed.

**Authorisation.** The process of checking whether an identified entity is allowed to take some action. The entity can be a person or a technological system. *"Alice is not authorised to view the contents of the layoffs directory."*

**Availability.** The property of being available for intended service. DoS attacks reduce, impair, or eliminate availability.

## B

**Bell-LaPadula.** A classic model of confidentiality based on military classification schemes. Systems at higher privilege can read from lower-privilege systems but not write to them. (A system running as *"secret"* can read unclassified systems but not write to them, since that could reveal secret information.)

**Belt-and-suspenders.** An approach with multiple controls — using both a belt and suspenders to hold your pants up.

**Best practice.** A term used aspirationally (*"we should use best practices for securing this system"*) or to stifle debate (*"you need to enforce password changes, it's on our best-practices list"*). It is a best practice to apply *"five whys"* (Toyota — ask why, then ask why of the answer five times, to find a root cause) when told something is a best practice.

**Biba.** Another classic security model, based on integrity. Systems at a lower integrity level cannot write to a higher integrity level. See `requirements-cookbook.md` §8.6.

**Bob.** See *Alice and Bob*.

## C

**CAPTCHA (Completely Automated Public Turing test to tell Computers and Humans Apart).** Irritating and often unreadable words/numbers presented online before submitting something. Designed to be easy for humans and hard for computers; end up easy for computers and hard for everyone except those paid a dollar or two to solve them all day.

**Ceremony.** A protocol defined to include the people involved in the protocol. Useful for analysing usability and human-factors issues. See `domain-human-factors.md` §4.

**Ciphertext.** The encrypted version of a message. If *e* means encrypt, *k* is a key, and *p* is plaintext, a ciphertext message is *e_k(p)*.

**Ciphertext, known.** See *known ciphertext*.

**Confidentiality.** The security property describing information restricted to a set of authorised people and only disclosed to them.

**Control-flow attack.** An attack on a program that alters the control flow. Stack-smashing attacks are an example — attacker-supplied data overwrites the program's stack.

**CSA (Cloud Security Alliance).** *"A not-for-profit organisation with a mission to promote the use of best practices for providing security assurance within Cloud Computing, and to provide education on the uses of Cloud Computing to help secure all other forms of computing."* See `requirements-cookbook.md` §6.1.

**CSC (Conditioned-Safe Ceremony).** A ceremony involving a step designed to result in people engaging in that step by rote. See `domain-human-factors.md` §7.2.

**CSRF (Cross-Site Request Forgery).** A web attack whereby an attacker convinces your browser to request one or more web pages using your cookies, without your participation.

## D

**Dark pattern.** A user-interface design that manipulates a user into a choice they would not otherwise make — pre-ticked consent boxes, hidden "reject" buttons, fake urgency. The legitimate-organisation form of scamicry; treated as a threat to your own users in human-factors review. See `domain-human-factors.md` §8.3. <!-- Audited 2026-05-20: term added per topic-additions.md §5. -->

**DBA (Database Administrator).** The privileged person or set of people with administrative rights to a database.

**DDoS (Distributed Denial of Service).** A DoS attack carried out by more than one machine.

**Defence in depth.** Layered controls so that the failure of one does not compromise the whole. See *belt-and-suspenders*.

**DFD (Data Flow Diagram).** Shows the data flow of a system. Sometimes called threat model diagrams because they're so useful in threat modelling. The default diagramming notation in this book. See `stride.md` §3.

**DoS (Denial of Service).** The class of attack that violates availability.

**DREAD (Damage, Reproducibility, Exploitability, Affected Users, Discoverability).** Developed and then retired by Microsoft (2010). See `risk-and-tradeoffs.md`.

**DRM (Digital Rights Management).** Schemes that treat the purchaser of a digital object as a threat and attempt to prevent them from accessing the file except via certain programmes. Also called *digital restrictions management*.

## E

**EAL (Evaluation Assurance Level).** An element of the Common Criteria for security evaluation promulgated by major Western governments and Japan.

**EoP (Elevation of Privilege).** Both a category of threat and (capitalised) the name of the threat-modelling card game. As a threat: a way in which people can exceed their authorisation, including gaining code-execution on a computer (breaking in) or moving from a restricted account to a more privileged one. See `eop-card-deck.md`.

**Escalation of privilege.** A synonym for elevation of privilege.

**Exploit.** Traditionally: taking advantage of, or unfairly benefitting from, the work of another. Technically: taking advantage of a programme flaw such that an attacker gains some benefit. *"The document contains an exploit"* means a flaw in the programme has been identified, and the document has been constructed to take advantage of that flaw.

## F

**Femtocell.** A small computer with integrated radios and networking, designed to augment cellular phone service. A natural place to execute man-in-the-middle attacks.

**Formal.** Either a structured approach (often with pre- and post-conditions) or a mathematical structuring. Used in both ways in the book.

**FQDN (Fully Qualified Domain Name).** A domain name ending in a recognised top-level domain (such as `.com`) or, more precisely, ending with `.` — the root of domain trust. (Thus, `microsoft.com.` is an FQDN.)

**Friendly fraud.** Term used by payments processors to refer to when a family member, roommate, or other person uses a credit card, and the owner of the card denies knowing anything about the charges.

## G

**GEMS (Generic Error Modeling System).** James Reason's model describing how people make mistakes. See `domain-human-factors.md` §1.

**Global passive adversary.** An entity that can eavesdrop around the world. Used to specify a precise capability when judging the security of a design, or to avoid political discussion that comes from naming a particular country's spies. Snowden's revelations should lead to scepticism over the euphemistic variant.

**GOMS (Goals, Operators, Methods, and Selection).** Rules to an early model of how people process information.

## H

**Heap overflow.** An exploitable condition whereby attackers can write data to the dynamically allocated heap to influence or replace normal operation of a programme.

## I

**IaaS (Infrastructure as a Service).** A cloud offering in which clients buy power, network, and CPU cycles and run their own systems on top, often as complete VMs. See *PaaS*, *SaaS*. See `domain-web-cloud.md` §3.

**IC (Individual Contributor).** Someone whose work does not involve managing others.

**IETF (Internet Engineering Task Force).** The folks who define how computers on the Internet talk to each other.

**IETF threat modelling.** Shostack's shorthand for his interpretation of RFC 3552 as an approach to threat modelling. The IETF does not endorse a methodology for, or a structured approach to, threat modelling. See `attackers-and-assets.md` §8.

**Information disclosure.** A threat that violates confidentiality.

**IOI (Item of Interest).** In privacy threat modelling, an aspect of the system of interest to attackers. See "A Terminology for Talking About Privacy by Data Minimization" (Pfitzman, 2010).

**Integrity.** The property that an object is whole, undivided, and of the form its creators intended and its reliant parties expect. Violated by tampering.

## K

**Kerckhoffs's Principle.** Cryptosystem secrecy must rest in the *key*, not in the design. See `domain-cryptosystems.md` §6.

**Known ciphertext.** An attack where only the encrypted version of a message is available to the adversary.

## M

**Meaningful ID.** An identifier meaningful to the human using it, bringing to mind exactly one entity. See `domain-accounts-identity.md` §4 and `domain-human-factors.md`.

**MITM (Man-in-the-Middle).** An attack in which someone interjects between protocol participants, spoofing Alice to Bob (so Bob believes someone else is Alice) and Bob to Alice (so Alice believes that same someone else is Bob). Cryptographers often call this MITM *Mallory*. Hijinks, as they say, tend to ensue.

**Model.** As a noun, a simplified or abstracted description of a thing, system, or process. As a verb, the act of devising, creating, or using such an abstracted description.

**Mukhabarat.** The Arabic term for an intelligence or state security agency. Sometimes invoked as an alternative to talking about the U.S. National Security Agency or other passive adversaries — though Arab Spring events exposed a willingness to engage in active attacks.

## N

**NIST.** The U.S. National Institutes of Standards and Technology.

**Non-repudiation.** The security property that people cannot falsely repudiate (deny) their actions.

**NSA (National Security Agency, United States).** Often invoked because of its powerful capabilities to listen to a wide swath of traffic, or its skills in making or breaking cryptographic algorithms. Generally used as an example of a global passive adversary.

## O

**OECD.** Organisation for Economic Cooperation and Development.

## P

**PaaS (Platform as a Service).** A cloud offering whereby the client buys a system (e.g. a web stack on a given OS) and runs their own applications on top. Google App Engine is a PaaS example. See `domain-web-cloud.md` §3.

**Passkey.** A discoverable FIDO2 credential — a public/private key pair bound to a relying-party origin. Replaces passwords for consumer authentication with a phishing-resistant, replay-resistant mechanism. May be device-bound (hardware key) or cloud-synced (iCloud Keychain, Google Password Manager). See `domain-accounts-identity.md` §2.6. <!-- Audited 2026-05-20: term added; passkeys are mainstream consumer authentication since 2023–2024. -->

**Permissions.** See *ACL*.

**Persistence.** Keeping track of cryptographic keys you receive to detect changes. Also called *TOFU*.

**PKI (Public Key Infrastructure).** An approach to key authentication in which a trusted third party authenticates keys. Subject to a variety of threats.

**PQC (Post-Quantum Cryptography).** Cryptographic algorithms designed to resist attack by quantum computers. NIST finalised the first three post-quantum standards on 13 August 2024: FIPS 203 ML-KEM (key encapsulation), FIPS 204 ML-DSA (digital signatures), FIPS 205 SLH-DSA (hash-based signatures). See `domain-cryptosystems.md` §7. <!-- Audited 2026-05-20: term added per topic-additions.md §1. -->

**PM.** Programme Manager or programme management. At Microsoft, programme managers are engineers responsible for non-code, non-test deliverables — vision, specs, timelines, delivery.

## R

**Race conditions.** A class of security incidents in which there's a delay and a possibility of changing things between checking a condition (such as the target of a symbolic link) and using that check's results. Also called *TOCTOU* (time of check, time of use).

**Reference monitor.** The software that enforces security policies, such as access to objects. Acting as a reference monitor for OS objects is one function an OS kernel provides.

**Repudiation.** The act of denying responsibility for an action.

**RFC (Request for Comments).** The standards documents issued by the IETF.

**Root.** The most privileged account on a unix system. Often used in the book interchangeably with *administrator*.

## S

**SaaS (Software as a Service).** A cloud offering in which the client buys a business package (e.g. CRM) operated by a company (e.g. Salesforce.com). Contrast with *PaaS* and *IaaS*.

**Scamicry.** Behaviour hard to distinguish from behaviour by scammers. For example, obscure domains used to accept e-mail click-through are used by attackers (leading to advice to check URLs) and by legitimate organisations (rendering that advice less valuable and confusing people). Scamicry prevents people's natural pattern recognition from working well around information security. See `domain-human-factors.md` §8.1.

**SDL (Security Development Lifecycle).** The set of activities undertaken by an organisation to prevent the introduction of security issues in software development.

**SIPRNet (Secret Internet Protocol Router Network).** The air-gapped IP network operated by the U.S. defence department.

**Social proof.** A phenomenon where people believe that what others are doing is acceptable (or safe) behaviour. Sometimes exploited by attackers whose collaborators act the way they want you to act.

**Sockpuppet.** The account used in a sockpuppet attack.

**Sockpuppet attack.** An attack whereby someone creates a set of accounts to create the impression that their position has more support than it otherwise might. Also called *Sybils* or *tentacles*. Offline versions include social proof and, in politics, *astroturfing*.

**Spoofing.** The category of threats that violate authentication by pretending to be someone or something else.

**SQL injection.** A category of attack whereby a SQL command is "injected" into a query by an attacker.

**SSDL (Secure Software Development Lifecycle).** A synonym for SDL.

**SSN (Social Security Number).** See `domain-accounts-identity.md` §4.3.

**Stack smashing.** A subset of buffer overflow in which the attacker overwrites the programme stack, leading to a change in control flow.

**Steganography.** The art of secret writing. Invisible inks; altering least-significant bits of an image to carry a message. See `domain-cryptosystems.md` §1.2.

**Stepping-stone asset.** Something an attacker wants to take over to gain access to some further target. See *things attackers want asset*, *things you protect asset*. See `attackers-and-assets.md` §9.5.

**STRIDE.** **S**poofing, **T**ampering, **R**epudiation, **I**nformation Disclosure, **D**enial of Service, **E**levation of Privilege. A mnemonic for finding threats. Often incorrectly (and sometimes frustratingly) called a classification system or taxonomy. See `stride.md`.

**Sybil, Sybil attack.** See *sockpuppet*, *sockpuppet attack*.

**System 1, System 2.** Psychological terms describing two approaches to thinking and decision-making — a fast automatic system (System 1), and a slower deliberative system (System 2). See `domain-human-factors.md` §1.2 or Kahneman's *Thinking, Fast and Slow*.

## T

**Tampering.** Attacks that violate the integrity of a system, file, or data flow.

**Tentacles.** See *sockpuppet attack*.

**Things attackers want asset.** An asset that an attacker wants to copy, delete, tamper with, or otherwise attack for gain. Contrast with *stepping-stone asset*.

**Things you protect asset.** An asset you protect because it's important to you, rather than because you expect an attacker to go after it.

**Threat discovery.** Synonym for *threat enumeration*.

**Threat elicitation.** Synonym for *threat enumeration*.

**Threat modeling.** The use of abstractions to aid in thinking about risk. See the book's introduction for explicit discussion of how the term is used.

**Time of check / Time of use issue.** Sometimes abbreviated TOCTOU. See *race condition*.

**TM (Threat Modeling).** Not to be confused with trademark or ™.

**TMA (Threat Model Analysis).** Either an activity to look for threats or the written output of such a process. Used in the early days of threat modelling at Microsoft; sometimes crops up elsewhere.

**TOCTOU (Time of Check / Time of Use).** See *race condition*.

**TOFU (Trust on First Use).** Keeping track of cryptographic keys you've seen to avoid asking people repeated questions about trusting those keys. Also called *persistence*.

**Transitive asset.** A phrase used in Swiderski and Snyder's *Threat Modeling* (Microsoft Press, 2004) to refer to what Shostack calls a *stepping-stone asset*.

**Trojan horse.** Malicious software disguised as legitimate; named for the Trojan horse of Greek myth. Distinct from a *virus* (self-replicating, attaches to other code) and a *worm* (self-replicating, network-propagating).

**Trust boundary.** The place where more than one principal interacts — thus where threats are most clearly visible. Threats are not restricted to trust boundaries but almost always involve actions across them.

**Trust levels.** A description of the security context in which an entity works. Things at the same level are isomorphic — no advantage to going from one to another. Different privileges = different trust levels.

**Trusted.** A way of describing an entity that can violate your security rules and is trusted not to do so. See `domain-cryptosystems.md` §2 for the subtle distinction between *trusted* and *trustworthy* in cryptographic literature.

**Trusted third party.** A party who, by mutual agreement, can screw other participants. Seriously, that's what *trusted* means. You expect them to perform reliably, and if they don't, you're out of luck.

**Tunneling.** A networking approach whereby one protocol is encapsulated in another to gain some advantage. Common examples: SSH, SSL.

**TTL (Time to Live).** A value set in a network protocol with the intent of decrementing at each network hop. Not all tunnelling systems reduce TTL as they move packets.

## U

**UX (User Experience).** A superset of UI elements, including how the person experiences them and expectations about the skills, experiences, and training the person may have.

## V

**Vendor.** The person or people who create software. Used because it's less verbose than *"the people who make your software"*; no disrespect intended to the creators of open-source or free/libre software.

## W

**WYSIATI (What You See Is All There Is).** Term coined by Daniel Kahneman to refer to a set of ways human perception and recollection diverge from what we might hope.

**WebAuthn.** W3C standard for public-key authentication on the web. Level 3 is the current W3C Recommendation (published 25 August 2026), superseding Level 2; it adds PRF-based encryption-key derivation, Related Origin Requests, the Signal API, and conditional create. The protocol layer beneath passkeys. <!-- Audited 2026-09-16: WebAuthn Level 3 advanced from Candidate Recommendation to W3C Recommendation on 25 August 2026 per www.w3.org/TR/webauthn-3/, retrieved 2026-09-16. --> See `domain-accounts-identity.md` §2.6. <!-- Audited 2026-05-20: term added; current W3C status verified per www.w3.org/TR/webauthn-3/, retrieved 2026-05-20. -->

**WYTM.** What's Your Threat Model? A question asked to clarify understanding of risks. The answer is generally a few words — *"global passive adversary"* or *"someone who can run code as a different account on the machine"*. See `attackers-and-assets.md` §1.

## Y

**YAGNI (You Ain't Gonna Need It).** A saying from the extreme programming (XP) movement, emphasising building only the product you're shipping and as little else as you can get away with. Security requirements and threat models are often viewed as things you ain't gonna need — which is often incorrect. See `organisational-adoption.md` §2.
