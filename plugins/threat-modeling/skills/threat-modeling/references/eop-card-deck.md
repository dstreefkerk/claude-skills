# Elevation of Privilege — The Card Deck

> Source: Shostack, *Threat Modeling: Designing for Security* (Wiley, 2014), Appendix D ("Elevation of Privilege: The Cards").

The Elevation of Privilege (EoP) card game turns STRIDE into a tractable, even fun, group activity. Six suits (one per STRIDE letter); cards numbered 2 through King. The 2 is the most basic / common threat in the suit; the King is the most subtle. Higher-numbered cards win tricks within a suit. **Aces** are wild — each says *"you've invented a new type of attack"* (meaning *new* in the sense of *not clearly covered by another card*, not *never before seen*). Use Aces to encourage non-security-expert players, or set a high bar for experts — it depends on the tone you want.

This file lists **every card** with a brief discussion. Use this as a reference during gameplay or as a STRIDE prompt list independent of the cards.

For the design rationale of EoP, see Shostack, "Elevation of Privilege: Drawing Developers into Threat Modeling" (2012). For organisational adoption of EoP, see `organisational-adoption.md` §2.

The card deck remains available from Microsoft (`microsoft.com/en-us/download/details.aspx?id=20303`). Open-source variants exist — OWASP *Cornucopia* (website and mobile app editions; no AI deck as of audit) is the OWASP-maintained equivalent, and *Elevation of MLsec* (Kantega, CC BY-SA 4.0, `github.com/kantega/elevation-of-mlsec`) extends EoP to ML security — see `tools-catalogue.md` for the current tooling catalogue. <!-- Audited 2026-09-16: corrected prior reference to an OWASP Cornucopia AI deck — none exists per owasp.org/www-project-cornucopia/ and cornucopia.owasp.org (v3.5; web and mobile editions only), retrieved 2026-09-16; Elevation of MLsec verified at github.com/kantega/elevation-of-mlsec. Microsoft EoP download page (id=20303) confirmed live, no retirement notice, retrieved 2026-09-16. --> <!-- Audited 2026-05-20: EoP card deck confirmed available from Microsoft download centre; printable PDF still distributed; no successor announced. -->


## Table of contents

1. Spoofing (12 cards)
2. Tampering (no 2; 12 cards total including K)
3. Repudiation
4. Information Disclosure
5. Denial of Service
6. Elevation of Privilege (no 2, 3, 4 — starts at 5)

The 2 of Tampering and 2-4 of EoP are missing — Shostack's note: *"we were unable to find threats we thought would be common enough to warrant a card."*

---

## 1. Spoofing

Many concepts here are detailed in `domain-accounts-identity.md` (Ch. 14).

**2 of Spoofing.** *An attacker could squat on the random port or socket that the server normally uses.* Squatting = a program occupies the resource before your program starts. Mitigations: ACLs to restrict the named object to your code; ensure it's not transient (exists regardless of whether your code runs); use an object in a private directory rather than `/tmp`. If you use a port, authenticate after connection because other programs can start listening on it. Unix reserved ports require root or SUID root.

**3 of Spoofing.** *An attacker could try one credential after another and there's nothing to slow them down (online or offline).* Brute force. **Online** = an attacker uses your authentication code, which has a chance to intercede. **Offline** = the attacker has a copy of your authentication datastore. Resist online with back-off and possibly lockout; resist offline with salts and iterated hashes (see `domain-accounts-identity.md` §2.5).

**4 of Spoofing.** *An attacker can anonymously connect because we expect authentication to be done at a higher level.* Maybe a reasonable assumption — have you validated it?

**5 of Spoofing.** *An attacker can confuse a client because there are too many ways to identify a server.* Refers to human or software clients. If your systems have several names (WINS name, DNS name, branding name), ensure the client always sees the same one.

**6 of Spoofing.** *An attacker can spoof a server because identifiers aren't stored on the client and checked for consistency upon reconnection* — i.e. no key persistence. The Trust On First Use (TOFU) pattern in SSH and similar protocols.

**7 of Spoofing.** *An attacker can connect to a server or peer over a link that isn't authenticated (and encrypted).* Can result in spoofing of server, peer, or client.

**8 of Spoofing.** *An attacker could steal credentials stored on the server and reuse them* (for example, a key in a world-readable file). Even keys readable by a few principals are vulnerable to theft. Consider hardware designed to hold high-value keys.

**9 of Spoofing.** *An attacker who obtains a password can reuse it (use stronger authenticators).* Always worth asking: can passwords be removed entirely? See `domain-accounts-identity.md` §2.

**10 of Spoofing.** *An attacker can choose to use weaker or no authentication.* Many systems negotiate authentication, sometimes including no authentication. Consider what options you want or need.

**Jack of Spoofing.** *An attacker could steal credentials stored on the client and reuse them.* You can't directly prevent client-side credential theft. Consider additional mechanisms — IP, device fingerprinting — without breaking the user's mental model. Remember people delete cookies.

**Queen of Spoofing.** *An attacker could go after the way credentials are updated or recovered (account recovery doesn't require disclosing the old password).* Backup authentication is hard — see `domain-accounts-identity.md` §3.

**King of Spoofing.** *Your system ships with a default admin password and doesn't force a change.* If all systems share a default, it lands on the web for unskilled attackers. Algorithmic defaults (MAC-based, hash-based) will also become known.

---

## 2. Tampering

Largely addressed with cryptography — see `domain-cryptosystems.md`.

**2 of Tampering.** *No card.* Suggestions welcome.

**3 of Tampering.** *An attacker can take advantage of your custom key exchange or integrity control that you built instead of using standard crypto.* Creating your own cryptosystem can be fun; putting it into production is foolhardy.

**4 of Tampering.** *Your code makes access control decisions all over the place, rather than with a security kernel.* A security kernel (or reference monitor) is one place where all access-control decisions are made. Advantages: consistency, and the forcing function of considering the API.

**5 of Tampering.** *An attacker can replay data without detection because your code doesn't provide timestamps or sequence numbers.* Generally timestamps are harder — they require synchronised clocks, larger attack surface, and someone might attack your clock for unrelated reasons. Sequence numbers used only for your purposes are safer.

**6 of Tampering.** *An attacker can write to a datastore on which your code relies.* If you like it, put an ACL on it.

**7 of Tampering.** *An attacker can bypass permissions because you don't make names canonical before checking access permissions.* If your code checks `./rules` and attackers can make `./rules` a symlink, they add whatever permissions they want. Expand to a full and canonical path.

**8 of Tampering.** *An attacker can manipulate data because there's no integrity protection for data on the network.* Generally fix with SSL, SSH, or IPsec.

**9 of Tampering.** *An attacker can provide or control state information.* If your system relies on something an attacker can change (a URL parameter like `authenticated=true` or `username=admin`), redesign.

**10 of Tampering.** *An attacker can alter information in a datastore because it has weak ACLs or includes a group equivalent to everyone* ("all Live ID holders"). Change the permissions.

**Jack of Tampering.** *An attacker can write to some resource because permissions are granted to the world or there are no ACLs.* A more general version of the 10.

**Queen of Tampering.** *An attacker can change parameters over a trust boundary and after validation* (e.g. important parameters in a hidden HTML field, or passing a pointer to critical memory). Address with pass-by-value rather than pass-by-reference. Validate and use the values you're passed.

**King of Tampering.** *An attacker can load code inside your process via an extension point.* Extension points are great. It's very hard to load someone else's code in-process without exposing yourself to security (and reliability) risks.

---

## 3. Repudiation

Most are threats to logging. Repudiation threats are also a useful foil for requirements.

**2 of Repudiation.** *An attacker can pass data through the log to attack a log reader, and there's no documentation regarding what sorts of validation are done.* Attackers can be distinguished by what data they can insert. Any web user can insert a URL into your HTTP logs by requesting it. The timestamp field is under the (possibly subverted) web server's control. Distinguish in your logs who can write what.

**3 of Repudiation.** *A low privilege attacker can read interesting security information in the logs.* Store interesting security information in protected logs.

**4 of Repudiation.** *An attacker can alter digital signatures because the digital signature system you're implementing is weak, or uses MACs where it should use a signature.* MACs are symmetric crypto and provide integrity, not non-repudiation with respect to the other end of a connection.

**5 of Repudiation.** *An attacker can alter log messages on a network because they lack strong integrity controls.* Over a network, a MAC can provide integrity for non-repudiation if both ends are trustworthy (unlike the 4).

**6 of Repudiation.** *An attacker can create a log entry without a timestamp (or no log entry is timestamped).* If you trust the other end of a connection to provide timestamps, what happens when they don't?

**7 of Repudiation.** *An attacker can make the logs wrap around and lose data.* Choose between losing data or losing availability (by shutting down when you can't log).

**8 of Repudiation.** *An attacker can make a log lose or confuse security information.* For example, log compression *("previous message repeated a gajillion times")* — does it work only on identical messages?

**9 of Repudiation.** *An attacker can use a shared key to authenticate as different principals, confusing the information in the logs.* Showcases asymmetric vs shared keys.

**10 of Repudiation.** *An attacker can get arbitrary data into logs from unauthenticated (or weakly authenticated) outsiders without validation.* If you have a centralised logging point, what does it record about where data comes from, and how does it authenticate those systems?

**Jack of Repudiation.** *An attacker can edit logs, and there's no way to tell* (no heartbeat option for the logging system). Heartbeats give some indication logs were working; more robust systems use cryptography (hash chains or trees).

**Queen of Repudiation.** *An attacker can say, "I didn't do that," and you would have no way to prove them wrong.* Business-requirement threat. Logs must capture the sorts of things customers might deny doing.

**King of Repudiation.** *The system has no logs.* Logs help with debugging, operations, attack detection, attack reconstruction, and dispute settlement. Design logs to address each scenario.

---

## 4. Information Disclosure

Best addressed with cryptography.

**2 of Information Disclosure.** *An attacker can brute-force file encryption because no defence is in place (example defence: password stretching).* Password stretching = iterate over a password thousands of times to make a better cryptographic key, used to encrypt the document.

**3 of Information Disclosure.** *An attacker can see error messages with security-sensitive content.* For example, *"Cannot connect to database with password foobar1"*. Use a unique error code and possibly point to the relevant logs. Related to 3 of Repudiation.

**4 of Information Disclosure.** *An attacker can read content because messages (e.g. an e-mail or HTTP cookie) aren't encrypted even if the channel is encrypted.* The distinction between channel and message encryption is important. Encrypting an SMTP connection doesn't protect data at endpoints.

**5 of Information Disclosure.** *An attacker might be able to read a document or data because it's encrypted with a non-standard algorithm.* Use standard cryptographic algorithms — see `domain-cryptosystems.md`.

**6 of Information Disclosure.** *An attacker can read data because it's hidden or occluded (for undo or change tracking) and the user might forget that it's there.* Change tracking is a great feature; modern Microsoft products include a *"prepare for sharing"* function. If your data formats have similar issues, provide similar functionality.

**7 of Information Disclosure.** *An attacker can act as a "man in the middle" because you don't authenticate endpoints of a network connection.* Failures to authenticate lead to failures of confidentiality. You'll generally need both.

**8 of Information Disclosure.** *An attacker can access information through a search indexer, logger, or other such mechanism.* Local (macOS Spotlight) or web (Google) indexers.

**9 of Information Disclosure.** *An attacker can read sensitive information in a file with bad ACLs.* *"Bad ACLs! No biscuit!"* The fix is more restrictive permissions.

**10 of Information Disclosure.** *An attacker can read information in files with no ACLs.* Therefore, add some.

**Jack of Information Disclosure.** *An attacker can discover the fixed key being used to encrypt.* You likely don't use the same physical key to unlock every door you're authorised to open — so why use the same cryptographic key?

**Queen of Information Disclosure.** *An attacker can read the entire channel because the channel (e.g. HTTP or SMTP) isn't encrypted.* As more data passes over untrustworthy networks, the need for encryption grows.

**King of Information Disclosure.** *An attacker can read network information because there's no cryptography used.*

---

## 5. Denial of Service

Threats 3-10 are built from three properties:

- **Client or server?** Threats to servers affect more people.
- **Authenticated or anonymous?** Authenticated attackers are a smaller pool and may be deterrable.
- **Temporary or persistent?** Persistent issues that require manual intervention or destroy data are worse.

**2 of Denial of Service.** *An attacker can make your authentication system unusable or unavailable.* Refers to authentication systems using back-off or account lockout to resist brute force. Fixing 3 of Tampering can lead here.

**3 of DoS.** *Client, authenticated, temporary.*

**4 of DoS.** *Server, authenticated, temporary.*

**5 of DoS.** *Client, anonymous, temporary.*

**6 of DoS.** *Server, anonymous, temporary.*

**7 of DoS.** *Client, authenticated, persistent.*

**8 of DoS.** *Server, authenticated, persistent.*

**9 of DoS.** *Client, anonymous, persistent.*

**10 of DoS.** *Server, anonymous, persistent.*

**Jack of Denial of Service.** *An attacker can cause the logging subsystem to stop working.* Attacks then become harder to understand and remediate.

**Queen of Denial of Service.** *An attacker can amplify a denial-of-service attack through this component with amplification on the order of 10:1.* Amplification = defender's resource consumption versus attacker's. A DNS request for a public key sends dozens of bytes and receives hundreds — ~10:1.

**King of Denial of Service.** *An attacker can amplify a denial-of-service attack through this component with amplification on the order of 100:1.* As per Queen, tenfold worse.

---

## 6. Elevation of Privilege

**2-4 of Elevation of Privilege.** *No cards.* Suggestions welcome.

**5 of Elevation of Privilege.** *An attacker can force data through different validation paths which give different results.* If different code performs similar validation, it's hard for other functions to know what will be checked. Refactor.

**6 of Elevation of Privilege.** *An attacker could take advantage of .NET permissions you ask for but don't use.* Frameworks with permissions have become quite trendy on mobile and desktop. Asking for permissions you don't need reduces the security value.

**7 of Elevation of Privilege.** *An attacker can provide a pointer across a trust boundary, rather than data that can be validated.* The pass-by-reference vs pass-by-value issue again. If you're making trust decisions, ensure the resources you act on are outside the control of a potential attacker. Often appears when pointers speed up kernel/userland or IPC.

**8 of Elevation of Privilege.** *An attacker can enter data that is checked while still under the attacker's control and used later on the other side of a trust boundary.* The more open variant of the 7, using any data rather than a pointer.

**9 of Elevation of Privilege.** *There's no reasonable way for callers to figure out what validation of tainted data you perform before passing it to them.* Solve by API design — mark fields as "trustworthy" or not — or by documentation, which people are unlikely to read.

**10 of Elevation of Privilege.** *There's no reasonable way for a caller to figure out what security assumptions you make.* Should perhaps read *"what security requirements you impose on them"* but it's late for that. Variant of the 9.

**Jack of Elevation of Privilege.** *An attacker can reflect input back to a user, such as cross-site scripting.* An attacker makes data that came from them appear to come from you, leveraging your user's trust. Input and output validation help.

**Queen of Elevation of Privilege.** *You include user-generated content within your page, possibly including the content of random URLs.* Read broadly, not just web pages. If what you think came from Alice came from Bob, what are the security implications of sending it back to Alice?

**King of Elevation of Privilege.** *An attacker can inject a command that the system will run at a higher privilege level.* Command injection — control characters like apostrophe or semicolon inserted into dynamic code can let an attacker run code of their choosing. Transform your input into a canonical form. Loop until the input doesn't transform anymore, then check it.

---

## Cross-references

- For STRIDE letter-by-letter detail, see `stride.md`.
- For mitigations to each card category, see `mitigations.md`.
- For the account-flow threats heavy in the Spoofing suit, see `domain-accounts-identity.md`.
- For the crypto basis for Tampering and Information Disclosure mitigations, see `domain-cryptosystems.md`.
- For the case for using EoP as an organisational adoption lever, see `organisational-adoption.md` §2.
- For the EoP design philosophy in the context of flow, see `architecting-for-success.md` §1.
- **For the privacy-side parallel to EoP — a card-deck-driven workshop methodology with the same gamified, cross-functional shape — see LINDDUN GO (2020, card deck redesigned 2024) in `privacy-techniques.md` §6.3.** When a system has both security and privacy stakes, running EoP and LINDDUN GO as paired workshops covers each lens with consistent tempo. <!-- Audited 2026-05-25: added LINDDUN GO cross-reference per GitHub feature request #1. -->
