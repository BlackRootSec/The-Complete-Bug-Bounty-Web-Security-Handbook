# Chapter 2: Ethical Hacking, Authorization and Legal Boundaries

**Part I — Cybersecurity Fundamentals**
**Book:** *The Complete Bug Bounty & Web Security Handbook*
**Brand:** BlackRootSec
**Audience:** Absolute beginners, system administrators, web developers, application security engineers
**Status:** Draft

---

## 1. Chapter Introduction

Chapter 1 established what security is and what it protects. Chapter 2 establishes *who* may act, *what* they may act upon, and *under what legal authority*. The single most important distinction in this entire book is between authorized security research and unauthorized access. That distinction is not a matter of intent — a researcher with good intentions who tests an asset without written permission is still engaging in unauthorized access.

This chapter defines ethical hacking as a disciplined, authorized practice. It explains the legal frameworks that govern security research, the components of written authorization, the responsibilities researchers owe to asset owners, and the boundaries that separate responsible disclosure from public exposure. It also gives practical command-line exercises for confirming authorization status and documenting testing boundaries — all performed locally and read-only, against systems the reader owns or controls.

By the end of this chapter, you will be able to define ethical hacking, explain the legal consequences of unauthorized access, draft the elements of a rules-of-engagement document, distinguish responsible from irresponsible disclosure, and verify that your testing environment is scoped to systems you are authorized to assess.

---

## 2. Learning Objectives

After completing this chapter, you will be able to:

1. Define ethical hacking and explain how it differs from malicious hacking in terms of authorization, intent, and reporting.
2. Summarize the key legal frameworks governing unauthorized computer access, including the U.S. Computer Fraud and Abuse Act, the UK Computer Misuse Act, and the EU General Data Protection Regulation.
3. Describe the elements of written authorization: scope, rules of engagement, exclusions, reporting channels, and safe-harbor commitments.
4. Differentiate responsible disclosure from full disclosure, including the role of disclosure timelines and vendor remediation windows.
5. Identify the researcher's obligations to an asset owner: confidentiality, non-disruption, data minimization, and prompt reporting.
6. Use read-only commands on Kali and Windows to confirm the identity and ownership of systems in a local lab environment.
7. Document a personal lab boundary specifying which systems may be tested and which techniques are prohibited.
8. Explain why bug bounty programs require written terms of service and why verbal authorization is insufficient.

---

## 3. Required Prerequisites

Before beginning this chapter, you should have:

- Completed Chapter 1 and its exercises, including the installation of Kali Linux, PowerShell 7.x, and WSL2 Ubuntu.
- A local lab environment consisting of systems you own or control (for example, a virtual machine, a WSL2 distribution, or a dedicated spare computer).
- Administrative access to your lab systems so you can inspect ownership and configuration.
- A text editor for documenting authorization and lab boundaries.
- No prior legal training is required; this chapter introduces legal concepts at an educational level and is not legal advice.

---

## 4. Detailed Conceptual Explanation

### 4.1 What Is Ethical Hacking?

Ethical hacking is the practice of assessing the security of systems, applications, or networks with the explicit permission of the owner, for the purpose of identifying and remediating weaknesses. The three defining attributes are:

1. **Authorization** — The owner has granted written permission defining what may be tested and how.
2. **Intent** — The goal is to improve security, not to cause harm, steal data, or gain unauthorized benefit.
3. **Reporting** — Findings are disclosed privately to the owner so they can be remediated.

Malicious hacking shares the same technical methods but lacks authorization, acts with harmful intent, and either conceals findings or exploits them for gain. The technical action may look identical; the legal and ethical context is entirely different.

### 4.2 Legal Frameworks Governing Computer Access

Security researchers must understand that accessing a computer system without authorization is illegal in most jurisdictions. The following are representative frameworks; researchers should consult the laws of their own jurisdiction and the jurisdiction where the target system is located.

- **Computer Fraud and Abuse Act (CFAA), 18 U.S.C. § 1030 (United States)** — Criminalizes accessing a computer without authorization or exceeding authorized access, and obtaining information from a protected computer. Civil and criminal penalties apply.
- **Computer Misuse Act 1990 (United Kingdom)** — Creates offenses for unauthorized access to computer material, unauthorized access with intent to commit further offenses, and unauthorized modification of computer material.
- **EU General Data Protection Regulation (GDPR)** — While primarily a data-protection regulation, GDPR imposes obligations on organizations regarding the security of personal data and the reporting of personal-data breaches. Security research involving personal data must respect GDPR principles.

This book is not legal advice. Researchers should seek qualified legal counsel before engaging in any security testing activity and should always operate under written authorization.

### 4.3 Written Authorization and Rules of Engagement

Verbal permission is insufficient for security testing. Written authorization should include:

- **Asset scope** — The specific domains, IP addresses, applications, or systems that may be tested.
- **Technique scope** — The techniques that are permitted (for example, read-only inspection, source-code review) and those that are prohibited (for example, denial of service, social engineering, data exfiltration).
- **Testing window** — The dates and times during which testing is permitted.
- **Reporting channel** — The designated email, portal, or contact through which findings must be submitted.
- **Confidentiality terms** — Whether findings may be discussed publicly and under what conditions.
- **Safe-harbor statement** — A commitment by the owner not to pursue legal action against the researcher for testing conducted within the authorized scope.
- **Exclusions** — Assets, data, or techniques that are expressly off-limits even within the broader scope.

A rules-of-engagement (RoE) document operationalizes this authorization. Both the researcher and the owner should sign it before testing begins.

### 4.4 Responsible Disclosure vs. Full Disclosure

**Responsible disclosure** (also called coordinated disclosure) is the practice of reporting a vulnerability privately to the affected organization, giving them a reasonable window to remediate before details are made public. The typical sequence is:

1. Researcher discovers a vulnerability within authorized scope.
2. Researcher submits a private report through the organization's designated channel.
3. Organization acknowledges receipt, triages, and validates the finding.
4. Organization develops and deploys a fix.
5. After the fix is deployed (or after an agreed-upon deadline), details may be published.

**Full disclosure** is the practice of publishing vulnerability details publicly without first notifying the vendor or allowing a remediation window. Full disclosure exposes users to risk before they can protect themselves and is generally discouraged in the security community.

Bug bounty programs formalize responsible disclosure by defining disclosure timelines, reward structures, and safe-harbor commitments.

### 4.5 Researcher Obligations to Asset Owners

A researcher authorized to test a system owes the owner several duties:

- **Confidentiality** — Do not disclose findings to third parties except through the authorized reporting channel.
- **Non-disruption** — Do not perform testing that degrades service availability or interferes with legitimate users.
- **Data minimization** — Access only the data necessary to confirm a finding; do not copy, extract, or retain user data.
- **Prompt reporting** — Report findings as soon as they are confirmed; do not hold them for leverage.
- **No lateral movement** — Do not use access to one system to pivot to another system outside the authorized scope.

Violating these obligations converts authorized research into unauthorized access, regardless of the original permission.

---

## 5. Technical Architecture

Figure 2.1 illustrates the authorization boundary — the intersection of what the researcher may technically do, what the owner has authorized, and what the law permits.

```mermaid
flowchart LR
    subgraph Legal["What the Law Permits"]
        A[Authorized access only]
        B[No unauthorized intrusion]
    end
    subgraph Owner["Owner Authorization (Written)"]
        C[Defined asset scope]
        D[Permitted techniques]
        E[Reporting channel]
    end
    subgraph Researcher["Researcher Capability"]
        F[Technical skill to test]
        G[Tools to assess]
    end
    A --> H[Ethical Security Research]
    C --> H
    F --> H
    style Legal fill:#9c6,stroke:#333
    style Owner fill:#9c6,stroke:#333
    style Researcher fill:#9c6,stroke:#333
```

**Figure 2.1.** The authorization boundary: ethical research exists only at the intersection of legal permission, owner authorization, and researcher capability.

**Components labeled:**
- `A`, `B` — Legal permission: only authorized access is lawful; unauthorized intrusion is prohibited.
- `C`, `D`, `E` — Owner authorization: written scope, permitted techniques, and reporting channel.
- `F`, `G` — Researcher capability: the technical skill and tooling to perform assessments.
- `H` — Ethical security research: possible only where all three domains overlap.

**Interpretation:** Possessing technical skill (F, G) does not confer authorization. Research is ethical only when it is simultaneously lawful, owner-authorized, and within the researcher's disclosed scope.

---

## 6. Internal Working Mechanism

### How Authorization Flows Through a Security Assessment

A sanctioned security assessment follows this sequence:

1. **Engagement initiation** — The researcher contacts the organization or joins a bug bounty program and reviews the published scope and rules of engagement.
2. **Written authorization** — The researcher obtains or accepts written terms defining the authorized assets, techniques, testing window, and reporting channel.
3. **Reconnaissance within scope** — The researcher enumerates only in-scope assets, using read-only or non-invasive techniques permitted by the RoE.
4. **Assessment** — The researcher applies permitted techniques (source-code review, configuration inspection, static analysis) to identify weaknesses.
5. **Verification** — Each suspected weakness is confirmed in a controlled manner without disrupting service or accessing unauthorized data.
6. **Private reporting** — Findings are submitted through the designated channel with reproduction steps, impact, and remediation suggestions.
7. **Remediation and verification** — The organization fixes the issue; the researcher may verify the fix if authorized to do so.
8. **Disclosure** — After remediation (or an agreed deadline), details may be published with the organization's consent.

Each step is gated by authorization. Stepping outside the authorized scope at any point converts the activity into unauthorized access.

---

## 7. Important Terminology

| Term | Definition |
|------|------------|
| **Ethical hacking** | Security assessment performed with the explicit written permission of the system owner, to identify and remediate weaknesses. |
| **Authorization** | Written permission from an asset owner defining what may be tested and how. |
| **Rules of engagement (RoE)** | A document defining the scope, techniques, timing, and reporting channel for a security assessment. |
| **Scope** | The set of assets, systems, and techniques explicitly authorized for testing. |
| **Exclusion** | An asset, data set, or technique expressly prohibited from testing. |
| **Responsible disclosure** | Privately reporting a vulnerability to the owner and allowing a remediation window before public disclosure. |
| **Full disclosure** | Publishing vulnerability details publicly without prior vendor notification or remediation window. |
| **Safe harbor** | A commitment by the asset owner not to pursue legal action against a researcher who tests within authorized scope. |
| **Unauthorized access** | Accessing a computer system without the owner's permission; illegal in most jurisdictions. |
| **Researcher obligation** | Duties owed by a researcher to an asset owner, including confidentiality, non-disruption, and data minimization. |

---

## 8. Relevant Protocols and Standards

- **Computer Fraud and Abuse Act, 18 U.S.C. § 1030** — U.S. federal law criminalizing unauthorized computer access. (U.S. Department of Justice)
- **Computer Misuse Act 1990** — UK legislation creating offenses for unauthorized access to computer material. (UK Legislation)
- **EU General Data Protection Regulation (GDPR), Regulation (EU) 2016/679** — EU data-protection regulation with security and breach-notification requirements. (European Commission)
- **ISO/IEC 27001** — Information security management systems standard, including requirements for authorized access control. (ISO)
- **NIST SP 800-53 Rev. 5** — Security and privacy controls, including access control and system monitoring controls relevant to authorized assessment. (NIST)

All references point to genuine, traceable sources. This chapter is educational and does not constitute legal advice.

---

## 9. Security Implications

- **Authorization is the legal boundary.** The same technical action performed with and without authorization has entirely different legal consequences.
- **Scope drift is a common error.** Researchers who begin in-scope and drift into adjacent assets violate authorization and may lose safe-harbor protection.
- **Verbal permission is not enough.** Without written terms, a researcher has no enforceable protection and no documented scope.
- **Disclosure timing affects risk.** Publishing before remediation exposes users; withholding findings too long leaves them unpatched.
- **Researcher conduct reflects on the community.** Unauthorized or careless testing harms the reputation of security research and invites stricter legal constraints.

---

## 10. Real-World Industry Context

Bug bounty platforms such as HackerOne and Bugcrowd mediate thousands of programs, handling scope publication, intake, triage, validation, and reward distribution. These platforms require researchers to accept terms of service before testing, creating a contractual authorization layer on top of the program's published scope.

Mature organizations publish a security policy — often at a path such as `/security` or via a `security.txt` file — explaining how researchers can report findings, what is in scope, and what safe-harbor protections apply. Researchers should always consult these policies before testing.

Professional security consulting engagements are governed by signed contracts and rules-of-engagement documents that explicitly allocate liability, define authorization, and establish reporting obligations. Internal red-team exercises operate under similar written authorization from senior leadership.

---

## 11. Technical Diagrams (Mermaid)

Figure 2.2 illustrates the responsible-disclosure timeline.

```mermaid
flowchart TD
    A[Discovery<br/>vulnerability found within scope] --> B[Private report<br/>submitted to vendor]
    B --> C[Triage<br/>vendor acknowledges and validates]
    C --> D[Remediation<br/>fix developed and deployed]
    D --> E[Verification<br/>fix confirmed effective]
    E --> F[Public disclosure<br/>details published after fix]
    B -.->|Agreed deadline passes<br/>without fix| F
    style A fill:#9cf,stroke:#333
    style D fill:#9c6,stroke:#333
    style F fill:#9c6,stroke:#333
```

**Figure 2.2.** Responsible-disclosure timeline with remediation gate before public disclosure.

**Components labeled:**
- `A` — Discovery: the vulnerability is found within authorized scope.
- `B` — Private report: findings submitted through the vendor's designated channel.
- `C` — Triage: the vendor acknowledges receipt and validates the finding.
- `D` — Remediation: a fix is developed, tested, and deployed.
- `E` — Verification: the fix is confirmed effective.
- `F` — Public disclosure: details published only after a fix is available, or after an agreed deadline passes without remediation.

**Interpretation:** The disclosure timeline is gated by remediation. The dashed line from `B` to `F` represents the safety valve: if the vendor does not remediate within an agreed period, limited public disclosure may be justified to protect users, but only after good-faith notification.

---

## 12. Source-Code Examples Where Appropriate

This chapter does not contain exploitable code. It contains a defensive example: a local authorization checker that verifies whether a target host is within a researcher's authorized scope before any assessment begins. This pattern is a guardrail, not an attack tool.

### Example 2.1: Local Scope Authorization Checker (Python)

```python
# Defensive scope guard: verify a target is within authorized scope before assessment
from ipaddress import ip_network, ip_address, AddressValueError
from typing import Set

AUTHORIZED_SCOPE: Set[str] = {
    "127.0.0.1/32",      # localhost
    "192.168.56.0/24",   # local lab subnet
}

def is_target_authorized(target: str) -> bool:
    """Return True if target is within the authorized scope, False otherwise."""
    try:
        target_ip = ip_address(target)
    except AddressValueError:
        # Treat hostnames as not authorized without explicit DNS resolution
        return False

    for cidr in AUTHORIZED_SCOPE:
        network = ip_network(cidr, strict=False)
        if target_ip in network:
            return True
    return False

# Example usage
if __name__ == "__main__":
    targets = ["127.0.0.1", "192.168.56.10", "8.8.8.8", "example.com"]
    for t in targets:
        print(f"{t}: authorized={is_target_authorized(t)}")
```

**Defensive rationale:** This script refuses to assess any target that is not explicitly listed in `AUTHORIZED_SCOPE`. It is a guardrail that prevents accidental out-of-scope testing. The scope set should be populated from the researcher's written authorization document, not guessed. This pattern is referenced in later chapters on reconnaissance (Chapter 18) and testing methodology (Chapter 21).

---

## 13. Defensive Tool Installation and Configuration

This section covers read-only inspection commands for confirming system identity and ownership on Kali, Windows PowerShell, and WSL2 Ubuntu. None of these commands scan, probe, or interact with third-party systems.

### 13.1 Kali Linux (Bash)

**Step 1 — Confirm hostname and local identity**

```bash
hostname
```

**Expected output:** The system hostname, e.g., `kali`.

**Explanation:** `hostname` prints the system's network name. Read-only.

**Step 2 — Confirm the current user**

```bash
whoami
```

**Expected output:** The current username, e.g., `kali`.

**Explanation:** `whoami` prints the effective user ID. Read-only.

**Step 3 — List local network interfaces (read-only)**

```bash
ip addr show
```

**Expected output:** A list of network interfaces with assigned IP addresses.

**Explanation:** `ip addr show` displays interface configuration without modifying it. Use this to confirm which local addresses belong to your lab environment.

**Cleanup:** No cleanup required for read-only commands.

### 13.2 Windows PowerShell 7.x

**Step 1 — Confirm computer name**

```powershell
hostname
```

**Expected output:** The computer name, e.g., `DESKTOP-ABC123`.

**Explanation:** `hostname` is an alias for a .NET call that returns the local machine name. Read-only.

**Step 2 — Confirm the current user**

```powershell
whoami
```

**Expected output:** The current user in `DOMAIN\user` format.

**Explanation:** `whoami` prints the current security principal. Read-only.

**Step 3 — List local network adapters and IP addresses**

```powershell
Get-NetIPAddress | Format-Table InterfaceAlias, IPAddress, PrefixLength
```

**Expected output:** A table of network adapters with their assigned IPv4/IPv6 addresses.

**Explanation:** `Get-NetIPAddress` enumerates local IP configuration without modifying it. Requires the NetTCPIP module, included with Windows.

**Cleanup:** No cleanup required.

### 13.3 WSL2 Ubuntu

**Step 1 — Confirm WSL distribution and version**

From PowerShell:

```powershell
wsl --list --verbose
```

**Expected output:** A table showing installed distributions, state, and WSL version.

**Step 2 — Confirm identity inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu whoami
```

**Expected output:** The current user inside Ubuntu, e.g., `ubuntu`.

**Step 3 — Confirm network configuration inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu ip addr show
```

**Expected output:** Network interface configuration inside the WSL2 distribution.

**Cleanup:** No cleanup required.

---

## 14. Safe Practical Exercises

All exercises are read-only and performed against local systems you own or control. None scan or probe third-party systems.

### Exercise 2.1: Document Your Lab Inventory

**Objective:** Create an inventory of systems you own or control, forming the basis of your personal authorization scope.

1. On Kali, run `hostname`, `whoami`, and `ip addr show`. Record the outputs.
2. On Windows PowerShell, run `hostname`, `whoami`, and `Get-NetIPAddress`. Record the outputs.
3. On WSL2 Ubuntu, run `wsl --list --verbose` and `wsl -d Ubuntu whoami`. Record the outputs.
4. In a text editor, create a file `lab-scope.md` listing each system, its hostname, IP addresses, and your statement of ownership.

**Safety note:** All commands are read-only. No system state is modified.

### Exercise 2.2: Draft a Personal Rules-of-Engagement Document

**Objective:** Practice writing an authorization document for your own lab.

1. Open your `lab-scope.md` file.
2. Add a section titled "Rules of Engagement" with the following subsections:
   - Authorized systems (hostnames and IP ranges from Exercise 2.1)
   - Permitted techniques (read-only inspection, source-code review, static analysis)
   - Prohibited techniques (denial of service, social engineering, data exfiltration, testing any system not listed above)
   - Reporting channel (your own email or a local file)
   - Testing window (dates and times when you will perform lab exercises)
3. Save the file.

**Safety note:** This is a documentation exercise. No systems are tested.

### Exercise 2.3: Test the Local Scope Guard

**Objective:** Verify that the Example 2.1 scope checker correctly authorizes local targets and rejects external ones.

1. Save Example 2.1 as `scope-guard.py` on Kali or WSL2 Ubuntu.
2. Run `python3 scope-guard.py`.
3. Confirm that `127.0.0.1` and `192.168.56.10` report `authorized=True`, while `8.8.8.8` reports `authorized=False`.
4. Edit `AUTHORIZED_SCOPE` to add your own lab subnet from Exercise 2.1, then re-run and confirm your local addresses are authorized.

**Safety note:** This script performs no network access; it only compares addresses against a local list.

### Exercise 2.4: Locate a Responsible-Disclosure Policy

**Objective:** Practice finding genuine disclosure policies without interacting with any target.

1. Navigate to a major technology company's public security policy page (for example, search for the company's name plus "security policy" or "bug bounty").
2. Identify the published scope, reporting channel, and any safe-harbor statement.
3. Record the URL and the policy elements in your research notebook.

**Safety note:** This is a web research exercise. Do not test any system mentioned in the policy unless it is within your own authorized scope.

---

## 15. Expected Results

After completing this chapter and its exercises, you should observe:

- `hostname`, `whoami`, and network commands return local system information without errors.
- Your `lab-scope.md` file lists systems you own or control, with hostnames and addresses.
- Your rules-of-engagement document lists permitted techniques, prohibited techniques, and a reporting channel.
- The scope-guard script authorizes local addresses (127.0.0.1, your lab subnet) and rejects external addresses (8.8.8.8, example.com).
- You can locate and summarize a public security policy without interacting with any target system.

If any result differs, see Troubleshooting below.

---

## 16. Common Mistakes

| Mistake | Why It Matters | Correction |
|---------|---------------|------------|
| Assuming good intent makes unauthorized testing legal | Intent does not replace authorization; accessing without permission is illegal regardless of motive | Always obtain written authorization before testing any system |
| Testing assets just outside published scope | Adjacent assets are not authorized by proximity; scope drift voids safe-harbor protection | Review scope before each test; add new assets only after written authorization |
| Relying on verbal permission | Verbal authorization is not enforceable and leaves no documented scope | Require written terms defining assets, techniques, and reporting channel |
| Publishing findings before vendor remediation | Pre-fix public disclosure exposes users and undermines coordinated disclosure | Follow responsible disclosure: private report, remediation window, then publication |
| Copying user data during testing | Accessing data beyond what is needed to confirm a finding violates data minimization | Access only the data necessary; do not extract or retain user data |

---

## 17. Troubleshooting

| Problem | Likely Cause | Resolution |
|---------|--------------|------------|
| `hostname: command not found` | Minimal installation without net-tools | Use `cat /etc/hostname` on Linux; the command is present by default on most Kali and WSL images |
| `Get-NetIPAddress: command not found` | PowerShell 5.1 without NetTCPIP module, or typo | Upgrade to PowerShell 7.x; verify spelling `Get-NetIPAddress` |
| `wsl` command not recognized | WSL not enabled or Windows version too old | Enable WSL via Windows Features or `wsl --install`; restart if required |
| Scope-guard script rejects a known-local address | Address not in `AUTHORIZED_SCOPE` or CIDR mismatch | Add the address or its subnet to `AUTHORIZED_SCOPE` and re-run |
| Cannot reach a company's security policy page | Network issue or page located at an uncommon path | Try common paths (`/security`, `/security.txt`); check network connectivity |

---

## 18. Defensive Implementation

Defensive implementation in authorization and ethics means building guardrails that prevent accidental violations:

- **Scope validation before testing** — Use a scope-checking function (Example 2.1) to confirm any target is authorized before assessing it.
- **Written authorization repository** — Maintain signed authorization documents, scope documents, and rules of engagement in a version-controlled repository with restricted access.
- **Testing windows** — Schedule testing during agreed periods and avoid testing during production peak hours.
- **Data-handling policy** — Define how evidence and findings are stored, who can access them, and when they are destroyed after remediation.
- **Escalation path** — Define what to do if a researcher accidentally accesses out-of-scope data (stop immediately, do not copy, notify the owner, document the incident).

---

## 19. Remediation Techniques

When an authorization or ethics violation is identified or suspected:

1. **Stop testing immediately** — Cease all assessment activity.
2. **Preserve evidence** — Document what was accessed, when, and under what authorization; do not alter logs or data.
3. **Notify the asset owner** — Report the incident through the owner's designated channel, including scope of the unintended access.
4. **Suspend researcher access** — Temporarily revoke the researcher's authorization pending review.
5. **Assess impact** — Determine what data or systems were affected.
6. **Remediate authorization gaps** — Update scope documents, retrain researchers, and add technical scope guards to prevent recurrence.
7. **Review legal obligations** — Consult legal counsel regarding any notification or reporting requirements.

---

## 20. Security Verification

For this chapter, verification consists of:

- Confirming each lab system is one you own or control, recorded in `lab-scope.md`.
- Confirming every command used in exercises is read-only and produces no system changes.
- Confirming the scope-guard script correctly authorizes local targets and rejects external targets.
- Confirming all referenced legal frameworks point to genuine, traceable sources.
- Confirming no exercise scans, probes, or interacts with any third-party system.

---

## 21. Chapter Summary

This chapter established the ethical and legal foundations of security research:

- Ethical hacking is defined by authorization, intent, and reporting — not by technical method.
- Unauthorized computer access is illegal under frameworks including the CFAA (US), Computer Misuse Act (UK), and GDPR (EU).
- Written authorization must define scope, rules of engagement, exclusions, reporting channels, and safe-harbor commitments.
- Responsible disclosure gives vendors a remediation window before public disclosure; full disclosure publishes without notice.
- Researchers owe asset owners confidentiality, non-disruption, data minimization, and prompt reporting.
- A personal lab inventory and rules-of-engagement document provide a written boundary for all future exercises.
- The scope-guard script demonstrates a technical guardrail that prevents accidental out-of-scope testing.

Chapter 3 builds on these foundations with computer networking fundamentals — the technical mechanism that underlies every vulnerability class discussed later in this book.

---

## 22. Review Questions (with Answers/Explanations)

**Q1.** Which of the following is NOT a defining attribute of ethical hacking?
A) Authorization  
B) Intent to improve security  
C) Private reporting of findings  
D) Profit from selling exploit details

**A1.** D) Profit from selling exploit details. Ethical hacking is not motivated by selling exploit details; bug bounty rewards are for responsibly reported findings, not for weaponized exploits.

**Q2.** True or false: Verbal permission from a system owner is sufficient written authorization for security testing.

**A2.** False. Verbal permission is not written authorization and leaves no documented scope, techniques, or reporting channel.

**Q3.** What is responsible disclosure?

**A3.** Responsible disclosure is privately reporting a vulnerability to the affected organization and allowing a reasonable remediation window before details are made public.

**Q4.** Name one element that written authorization should include.

**A4.** Any of: asset scope, technique scope, testing window, reporting channel, confidentiality terms, safe-harbor statement, or exclusions.

**Q5.** Which command shows the current username on both Kali and Windows?

**A5.** `whoami`

**Q6.** What should a researcher do if they accidentally access out-of-scope data?

**A6.** Stop immediately, do not copy or retain the data, notify the asset owner through the designated channel, and document the incident.

**Q7.** Why is full disclosure generally discouraged?

**A7.** Full disclosure publishes vulnerability details without vendor notification or a remediation window, exposing users to risk before they can protect themselves.

**Q8.** What is a safe-harbor statement?

**A8.** A safe-harbor statement is a commitment by the asset owner not to pursue legal action against a researcher who tests within the authorized scope.

---

## 23. Practical Assignments

**Assignment 2.1: Complete Your Lab Inventory and RoE Document**

Finalize your `lab-scope.md` inventory and rules-of-engagement document from Exercises 2.1 and 2.2. Store them in a dedicated research folder. Review and update them before beginning each new chapter's lab work.

**Assignment 2.2: Extend the Scope Guard**

Modify Example 2.1 to read the authorized scope from a text file (`authorized-scope.txt`) instead of a hardcoded set. Add one entry per line (CIDR or IP). Test that the script authorizes addresses listed in the file and rejects all others.

**Assignment 2.3: Compare Two Disclosure Policies**

Locate the public security policies of two different organizations. Compare their scope definitions, reporting channels, safe-harbor statements, and disclosure timelines. Record the similarities and differences in your research notebook.

**Assignment 2.4: Research Your Jurisdiction**

Identify the primary law governing unauthorized computer access in your country of residence. Record the law's name, the behavior it prohibits, and the penalties it prescribes. (This is educational research, not legal advice.)

---

## 24. References

- Computer Fraud and Abuse Act, 18 U.S.C. § 1030. U.S. Department of Justice. https://www.justice.gov/criminal-fraud
- Computer Misuse Act 1990. UK Legislation. https://www.legislation.gov.uk/ukpga/1990/18/contents
- Regulation (EU) 2016/679 (General Data Protection Regulation). European Commission. https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32016R0679
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations. https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final
- ISO/IEC 27001, Information security management systems. https://www.iso.org/standard/27001
- Kali Linux Documentation. https://www.kali.org/docs/
- Microsoft Learn, PowerShell Documentation. https://learn.microsoft.com/powershell/
- Microsoft Learn, WSL2 Documentation. https://learn.microsoft.com/windows/wsl/

---

*End of Chapter 2. Next: Chapter 3 — Computer Networking Fundamentals.*