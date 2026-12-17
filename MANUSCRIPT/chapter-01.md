# Chapter 1: Introduction to Cybersecurity and Bug Bounty

**Part I — Cybersecurity Fundamentals**
**Book:** *The Complete Bug Bounty & Web Security Handbook*
**Brand:** BlackRootSec
**Audience:** Absolute beginners, system administrators, web developers, application security engineers
**Status:** Draft

---

## 1. Chapter Introduction

Cybersecurity is the practice of protecting systems, networks, applications, and data from digital threats. It sits at the intersection of technology, human behavior, and organizational policy. For anyone entering the field — whether as a developer, system administrator, or security researcher — the starting point is not a tool or a technique. It is a mindset grounded in three questions: what are we protecting, what are the threats, and what controls reduce those threats to an acceptable level?

This chapter establishes that foundation. It introduces the core goals of information security, explains how vulnerabilities arise, and defines the role of bug bounty programs within a broader defensive security strategy. Most importantly, it draws a clear line between authorized defensive research and unauthorized activity. Every subsequent chapter in this book builds on the principles introduced here, and every practical exercise in this book operates strictly within authorized lab environments.

By the end of this chapter, you will understand the CIA triad, the difference between a vulnerability and a threat, the vulnerability lifecycle, the scope and limitations of bug bounty programs, and the legal and ethical obligations that govern security research. You will also set up your first working environment using Kali Linux, Windows PowerShell, and WSL2 — the three platforms used consistently throughout this book.

---

## 2. Learning Objectives

After completing this chapter, you will be able to:

1. Define the CIA triad (Confidentiality, Integrity, Availability) and give a concrete example of each in a web application context.
2. Distinguish between a vulnerability, a threat, and a risk using precise definitions.
3. Describe the six stages of the vulnerability lifecycle and explain the defender's role at each stage.
4. Explain what a bug bounty program is, including its scope, rules of engagement, and disclosure timeline.
5. Differentiate authorized security research from unauthorized activity, with specific examples of each.
6. Install and verify Kali Linux, Windows PowerShell 7.x, and WSL2 Ubuntu as a dual-platform research workstation.
7. Run basic navigation and inspection commands on both Kali (Bash) and Windows (PowerShell) without causing system changes.
8. Identify authoritative sources for security guidance (OWASP, NIST, RFCs, Microsoft Learn) and explain why invented or unverified citations are unacceptable in security documentation.

---

## 3. Required Prerequisites

Before beginning this chapter, you should have:

- A computer capable of running virtualization (Intel VT-x or AMD-V enabled in BIOS/UEFI).
- At least 8 GB of RAM (16 GB recommended) and 60 GB of free disk space.
- Administrative privileges on the host operating system to install virtualization software.
- A web browser and a text editor (such as Visual Studio Code, Notepad++, or Vim).
- An internet connection for downloading operating system images and documentation.
- No prior security experience is required; this chapter assumes only basic computer literacy.

---

## 4. Detailed Conceptual Explanation

### 4.1 The CIA Triad

The CIA triad is the foundational model of information security. It defines three properties that security controls exist to preserve:

| Property | Definition | Web Application Example |
|----------|------------|-------------------------|
| **Confidentiality** | Ensuring that information is accessible only to authorized individuals. | A user's profile data is visible only to that user and authorized administrators, not to other unauthenticated users. |
| **Integrity** | Ensuring that information is not modified in an unauthorized or undetected manner. | A user cannot alter another user's order total by changing a hidden form field. |
| **Availability** | Ensuring that systems and data are accessible when needed by authorized users. | A web application remains responsive under expected load, with mitigations in place to minimize disruption. |

These three properties are not independent. Strengthening one can sometimes weaken another — for example, aggressive encryption may increase processing time and affect availability. Security engineering is the practice of balancing these trade-offs for a given context.

### 4.2 Vulnerability, Threat, and Risk

Security professionals use these terms precisely, and they are not interchangeable:

- **Vulnerability** — A weakness in a system, application, or process that can be violated by a threat source. Examples include an unpatched server, a missing input validation routine, or a hardcoded credential in source code.
- **Threat** — Any circumstance or event with the potential to adversely impact organizational operations or assets. Examples include a malicious actor, a misconfigured service exposed to the internet, or an insider with excessive privileges.
- **Risk** — The likelihood that a threat will exploit a vulnerability, combined with the resulting impact. Risk = Likelihood × Impact. A vulnerability with no plausible threat path poses little risk; a critical vulnerability with an easy exploit path and high impact poses significant risk.

### 4.3 The Vulnerability Lifecycle

Vulnerabilities do not appear and disappear in isolation. They pass through a predictable lifecycle, and defenders can intervene at multiple points:

1. **Introduction** — A vulnerability is introduced into code or configuration during development, deployment, or maintenance.
2. **Discovery** — The vulnerability is discovered, either by the vendor's own testing, by an external researcher, or by an adversary.
3. **Disclosure** — The discoverer reports the vulnerability to the affected party, often through a bug bounty program or coordinated disclosure process.
4. **Remediation** — The affected party develops, tests, and deploys a fix.
5. **Verification** — The fix is confirmed to resolve the vulnerability without introducing new issues.
6. **Disclosure (public)** — After a fix is available, the vulnerability details may be published so that other organizations can assess their exposure.

The defender's objective is to minimize the window between discovery and remediation, ideally finding and fixing vulnerabilities before adversaries discover them.

### 4.4 Bug Bounty Programs

A bug bounty program is a formal agreement in which an organization offers rewards to security researchers who responsibly report vulnerabilities in the organization's in-scope assets. These programs operate under explicit rules:

- **Scope** — Defines which assets (domains, subdomains, IP ranges, applications) may be tested.
- **Rules of engagement** — Define which techniques are permitted and which are prohibited (for example, denial of service testing is usually prohibited).
- **Disclosure timeline** — Researchers agree not to publish details publicly until the organization has had an opportunity to remediate.
- **Reward** — Compensation varies by severity, impact, and the organization's bounty policy.

Bug bounty programs are a supplement to — not a replacement for — an organization's internal security program. They provide an external perspective, but they cannot substitute for secure development practices, threat modeling, or continuous monitoring.

### 4.5 Authorized vs. Unauthorized Research

The difference between security research and unauthorized access is authorization — written permission from the asset owner, defining what may be tested and how.

| Authorized Research | Unauthorized Activity |
|---------------------|----------------------|
| Testing an asset listed in a bug bounty program's scope, following its rules of engagement. | Testing an asset not listed in any program's scope, or testing assets you do not own. |
| Using techniques explicitly permitted by the program's rules. | Using techniques explicitly prohibited (DoS, social engineering, data exfiltration). |
| Reporting findings privately to the organization through its designated channel. | Publicly disclosing details before the organization has been notified or patched. |
| Conducting tests in a local lab environment with deliberately vulnerable code. | Accessing or extracting data from production systems without permission. |

Unauthorized access to computer systems is illegal in most jurisdictions and can result in civil and criminal penalties. This book teaches defensive security research only. All practical exercises are conducted in local lab environments or on systems you own and control.

---

## 5. Technical Architecture

Figure 1.1 illustrates the vulnerability lifecycle from code introduction through public disclosure, showing where defensive controls and researcher activity intersect.

```mermaid
flowchart TD
    A[Code introduced<br/>vulnerability created] --> B[Discovery<br/>internal testing or researcher]
    B --> C[Disclosure<br/>reported to vendor via bug bounty]
    C --> D[Remediation<br/>fix developed and deployed]
    D --> E[Verification<br/>fix confirmed effective]
    E --> F[Public disclosure<br/>details published after fix]
    B --> G[Defensive control<br/>prevents introduction]
    D --> H[Defensive control<br/>verification testing]
    style A fill:#f96,stroke:#333
    style C fill:#9cf,stroke:#333
    style D fill:#9c6,stroke:#333
```

**Figure 1.1.** The vulnerability lifecycle, with defensive intervention points highlighted.

**Components labeled:**
- `A` — Introduction: the vulnerability enters the codebase.
- `B` — Discovery: the flaw is found through testing, code review, or researcher activity.
- `C` — Disclosure: the finding is reported to the vendor through an authorized channel.
- `D` — Remediation: a fix is developed, reviewed, and deployed.
- `E` — Verification: the fix is tested to confirm it resolves the issue.
- `F` — Public disclosure: details are published only after a fix is available.
- `G`, `H` — Defensive controls that act at introduction and remediation stages.

**Interpretation:** The lifecycle shows that defenders have multiple opportunities to act. The most cost-effective intervention is preventing vulnerabilities at introduction (G), but detection and rapid remediation (C, D, E) are essential for flaws that do reach production. Bug bounty programs formalize the disclosure step (C) so that researchers and vendors coordinate rather than disclose adversarially.

---

## 6. Internal Working Mechanism

### How a Web Request Reaches an Application

Before discussing vulnerabilities, it is necessary to understand the normal mechanism of a web request. This book explains mechanisms before discussing how they can be misused, so that defenses are grounded in how systems actually work.

When a user enters a URL in a browser, the following sequence occurs:

1. **DNS resolution** — The browser resolves the hostname to an IP address using the Domain Name System.
2. **TCP connection** — The browser establishes a TCP connection to the server, typically on port 443 for HTTPS.
3. **TLS handshake** — The client and server negotiate encryption parameters and authenticate the server's certificate.
4. **HTTP request** — The client sends an HTTP request (method, path, headers, optional body) over the encrypted channel.
5. **Application processing** — The web server forwards the request to the application, which reads input, executes logic, queries databases if needed, and produces a response.
6. **HTTP response** — The application returns a status code, headers, and a body.
7. **Rendering** — The browser renders the response, executing any embedded scripts according to the same-origin policy.

Each step in this chain is a potential location for security controls (firewalls, WAFs, authentication middleware, input validation, output encoding) and each step can contain vulnerabilities if implemented incorrectly. Later chapters examine individual steps in depth (Chapters 3–7 cover networking, HTTP, HTML/JS, and application architecture; Chapters 22–43 cover specific vulnerability classes).

---

## 7. Important Terminology

The following terms are introduced in this chapter and used throughout the book. Definitions are consistent with the Glossary (Appendix A).

| Term | Definition |
|------|------------|
| **Asset** | Any data, device, system, or service that has value to an organization and requires protection. |
| **Authentication** | The process of verifying the identity of a user, system, or service. |
| **Authorization** | The process of determining what an authenticated entity is permitted to do. |
| **CIA triad** | Confidentiality, Integrity, Availability — the three core goals of information security. |
| **Defensive security** | Security practices focused on protection, detection, and remediation rather than exploitation. |
| **Rule of engagement** | A defined boundary specifying which assets and techniques are authorized for testing. |
| **Scope** | In bug bounty, the set of assets and techniques authorized for testing. |
| **Threat** | Any circumstance or event with potential to adversely impact operations or assets. |
| **Vulnerability** | A weakness that can be violated by a threat source. |
| **Risk** | The combination of the likelihood a threat exploits a vulnerability and the resulting impact. |

---

## 8. Relevant Protocols and Standards

This chapter references the following authoritative standards, which are cited in full in Section 24:

- **NIST SP 800-53 Rev. 5** — Security and Privacy Controls for Information Systems and Organizations. Provides the control catalog from which defensive practices are derived. (NIST)
- **OWASP Web Security Testing Guide (WSTG) v4.2** — A comprehensive guide to web application security testing methodology. (OWASP)
- **OWASP Application Security Verification Standard (ASVS) 5.0.0** — A basis for testing web application technical security controls and for developing secure applications. (OWASP)
- **RFC 9110** — HTTP Semantics. Defines the core semantics of HTTP requests and responses. (IETF)
- **RFC 5246** — The TLS Protocol Version 1.2. Defines the transport-layer security handshake and record protocol. (IETF)
- **Microsoft Learn — Windows Security Baseline** — Guidance on securing Windows workstations and configuring security features. (Microsoft)

No invented citations, URLs, CVE numbers, or statistics are used in this book. All references point to genuine, traceable sources.

---

## 9. Security Implications

Understanding the vulnerability lifecycle has direct defensive implications:

- **Early detection is cheaper than late response.** A flaw found during code review costs orders of magnitude less to fix than the same flaw found in production after exploitation.
- **Authorization is the legal boundary.** Security research without explicit written permission is unauthorized access, regardless of intent.
- **Scope creep is a real risk.** Researchers who test out-of-scope assets violate program rules and may lose standing in the community or face legal consequences.
- **Public disclosure timing matters.** Publishing vulnerability details before a fix is available puts users at risk and undermines coordinated disclosure.

---

## 10. Real-World Industry Context

Bug bounty programs are now standard practice among technology companies, governments, and financial institutions. Platforms such as HackerOne and Bugcrowd mediate thousands of programs, handling intake, triage, validation, and reward distribution. Organizations run bug bounty programs to supplement internal security testing, not to replace it. A mature security program combines secure development, threat modeling, automated scanning, penetration testing, and external researcher collaboration.

For researchers, bug bounty participation builds practical skills, professional reputation, and in some cases significant income. However, success depends on discipline: following scope, documenting findings reproducibly, communicating professionally with triage teams, and respecting disclosure timelines.

---

## 11. Technical Diagrams (Mermaid)

Figure 1.1 (above) shows the vulnerability lifecycle. Figure 1.2 shows the authorized testing boundary for bug bounty research.

```mermaid
flowchart LR
    subgraph Authorized["Authorized Testing Boundary"]
        A[In-scope asset per program rules]
        B[Permitted techniques per rules of engagement]
        C[Private report to vendor]
        D[Lab environment you own or control]
    end
    subgraph Prohibited["Prohibited Activity"]
        E[Out-of-scope assets]
        F[Denial of service testing]
        G[Data exfiltration]
        H[Public pre-fix disclosure]
    end
    Authorized -->|Allowed| C
    Authorized -->|Allowed| D
    Prohibited -.->|Never| C
    style Authorized fill:#9c6,stroke:#333
    style Prohibited fill:#f96,stroke:#333
```

**Figure 1.2.** Authorized versus prohibited activity in security research.

**Components labeled:**
- `A` — In-scope asset: an asset explicitly listed in a program's scope.
- `B` — Permitted techniques: techniques allowed under the program's rules of engagement.
- `C` — Private report: findings submitted through the vendor's designated channel.
- `D` — Lab environment: local systems you own or control, suitable for safe experimentation.
- `E` — Out-of-scope assets: assets not covered by any authorization.
- `F` — Denial of service: testing that disrupts service availability.
- `G` — Data exfiltration: copying or extracting data without authorization.
- `H` — Public pre-fix disclosure: publishing details before remediation.

**Interpretation:** Research is authorized only when it stays within the intersection of in-scope assets, permitted techniques, private reporting, and controlled environments. Anything outside that boundary is prohibited.

---

## 12. Source-Code Examples Where Appropriate

This chapter does not contain exploitable code. It does contain a simple defensive example demonstrating input validation — the first line of defense against many vulnerability classes covered later in this book.

### Example 1.1: Basic Input Validation (Python)

```python
# Defensive input validation: allow only expected characters in a username
import re

def validate_username(value):
    """Return True if the username contains only alphanumeric characters,
    underscores, or hyphens, and is between 3 and 32 characters long."""
    if not isinstance(value, str):
        return False
    if len(value) < 3 or len(value) > 32:
        return False
    if not re.fullmatch(r'^[A-Za-z0-9_-]+$', value):
        return False
    return True

# Usage
user_input = "alice_123"
if validate_username(user_input):
    print("Accepted")
else:
    print("Rejected: invalid username format")
```

**Defensive rationale:** This example validates input against an allow-list pattern before accepting it. Allow-list validation (accept only known-good values) is more secure than deny-list validation (reject known-bad values), because attackers can always find new ways to bypass deny lists. This pattern is referenced in later chapters on input validation (Chapter 63) and injection vulnerabilities (Chapters 27–33).

---

## 13. Defensive Tool Installation and Configuration

This section walks through installing and verifying the three platforms used throughout this book: Kali Linux, Windows PowerShell 7.x, and WSL2 Ubuntu. All commands are defensive inspection commands only — they read system state and do not modify, scan, or attack any system.

### 13.1 Kali Linux (Bash)

Kali Linux is a Debian-based distribution maintained by Offensive Security, preloaded with security testing tools. For learning purposes, Kali can be run as a virtual machine or through WSL2. The Kali documentation is the authoritative source for installation and configuration (https://www.kali.org/docs/).

**Step 1 — Verify Kali version**

```bash
cat /etc/os-release
```

**Expected output:** A block of key-value pairs including `PRETTY_NAME="Kali GNU/Linux Rolling"` and a version identifier.

**Explanation:** `/etc/os-release` contains operating system identification data. Reading it is a read-only operation.

**Step 2 — List installed security tools (read-only)**

```bash
dpkg -l | grep -E 'nmap|burpsuite|zaproxy|semgrep' | head -20
```

**Expected output:** A table of installed packages matching the search terms, or no output if none are installed.

**Explanation:** `dpkg -l` lists installed Debian packages; `grep` filters for specific tool names; `head` limits output. No system changes are made.

**Step 3 — Update package index (requires sudo)**

```bash
sudo apt update
```

**Prerequisites:** Sudo privileges; network access to Kali repositories.

**Expected output:** A list of repositories contacted and package index updates.

**Explanation:** `apt update` refreshes the local package index from configured repositories. It does not install or upgrade packages.

**Cleanup:** No cleanup required for read-only commands. If packages were installed during setup, they can be removed with `sudo apt remove <package-name>`.

### 13.2 Windows PowerShell 7.x

PowerShell 7.x is a cross-platform shell and scripting language built on .NET. It is the modern successor to Windows PowerShell 5.1 and is recommended for security work on Windows. Documentation: https://learn.microsoft.com/powershell/.

**Step 1 — Verify PowerShell version**

Open PowerShell and run:

```powershell
$PSVersionTable.PSVersion
```

**Expected output:** A version object displaying Major, Minor, Build, and Revision (e.g., 7.4.x).

**Explanation:** `$PSVersionTable` is an automatic variable containing PowerShell engine information. Reading it is read-only.

**Step 2 — Check execution policy**

```powershell
Get-ExecutionPolicy
```

**Expected output:** One of `Restricted`, `AllSigned`, `RemoteSigned`, `Unrestricted`, or `Bypass`.

**Explanation:** The execution policy determines which scripts PowerShell will run. `Restricted` (default on Windows) prevents script execution but allows interactive commands. This book uses interactive commands only; no script execution policy changes are required.

**Step 3 — List security-related modules**

```powershell
Get-Module -ListAvailable | Where-Object { $_.Name -like '*Security*' -or $_.Name -like '*Defender*' }
```

**Expected output:** A list of installed security-related modules, or no output.

**Explanation:** `Get-Module -ListAvailable` enumerates installed modules; `Where-Object` filters by name. Read-only operation.

**Cleanup:** No cleanup required for read-only commands.

### 13.3 WSL2 Ubuntu

WSL2 (Windows Subsystem for Linux version 2) runs a genuine Linux kernel inside a lightweight virtual machine on Windows, allowing Kali or Ubuntu tooling to run side-by-side with Windows. Documentation: https://learn.microsoft.com/windows/wsl/.

**Step 1 — Verify WSL installation (from PowerShell)**

```powershell
wsl --list --verbose
```

**Expected output:** A table of installed distributions, their state (Running/Stopped), and WSL version (1 or 2).

**Explanation:** `wsl --list --verbose` displays installed WSL distributions without modifying them.

**Step 2 — Launch Ubuntu and check version**

From PowerShell:

```powershell
wsl -d Ubuntu cat /etc/os-release
```

**Expected output:** OS identification data for the Ubuntu distribution.

**Explanation:** `wsl -d Ubuntu` runs the specified command inside the Ubuntu distribution and returns output to PowerShell.

**Step 3 — Update package index inside WSL (requires sudo)**

```bash
sudo apt update
```

**Prerequisites:** Sudo privileges inside WSL; network access to Ubuntu repositories.

**Expected output:** Repository contact and package index update output.

**Cleanup:** No cleanup required for read-only commands.

### Interop Notes

- WSL2 and Windows share localhost networking, so a service listening on `localhost` in WSL2 is reachable from Windows and vice versa.
- Windows files are accessible from WSL2 at `/mnt/c/...` (and other drive letters). WSL2 filesystem performance is slower for files stored on the Windows filesystem; keep active project files in the WSL2 filesystem (`~/...`) and only access Windows files when needed.
- PowerShell 7.x and WSL2 can coexist; use PowerShell for Windows-native tasks and WSL2 for Linux-native tooling.

---

## 14. Safe Practical Exercises

All exercises below are defensive and perform no system changes beyond reading state. None of them scan, probe, or interact with any third-party system or network.

### Exercise 1.1: Record System Information on Kali

**Objective:** Practice reading system state on Kali without making changes.

1. Open a terminal in Kali Linux.
2. Run `uname -a` and record the kernel version.
3. Run `cat /etc/os-release` and record the distribution name and version.
4. Run `whoami` and record the current username.
5. Run `pwd` and record the current working directory.

**Safety note:** All commands are read-only. No system state is modified.

### Exercise 1.2: Record System Information on Windows PowerShell

**Objective:** Practice reading system state on Windows without making changes.

1. Open PowerShell 7.x.
2. Run `$PSVersionTable.PSVersion` and record the PowerShell version.
3. Run `Get-ComputerInfo | Select-Object OsName, OsVersion` and record the Windows version.
4. Run `whoami` and record the current user.
5. Run `Get-Location` and record the current directory.

**Safety note:** All commands are read-only. No system state is modified.

### Exercise 1.3: Verify WSL2 Interoperability

**Objective:** Confirm that WSL2 Ubuntu is installed and reachable from Windows.

1. From PowerShell, run `wsl --list --verbose`.
2. Confirm Ubuntu appears in the list with version 2.
3. From PowerShell, run `wsl -d Ubuntu uname -a` and record the Linux kernel version.
4. From PowerShell, run `wsl -d Ubuntu cat /etc/os-release` and record the Ubuntu version.

**Safety note:** All commands are read-only.

### Exercise 1.4: Locate Authoritative Sources

**Objective:** Practice finding genuine security documentation rather than relying on secondary or invented sources.

1. Navigate to https://owasp.org/www-project-web-security-testing-guide/ and confirm the WSTG version number displayed.
2. Navigate to https://owasp.org/www-project-application-security-verification-standard/ and confirm ASVS 5.0.0 is listed.
3. Navigate to https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final and confirm NIST SP 800-53 Rev. 5 exists.
4. Navigate to https://learn.microsoft.com/powershell/ and confirm PowerShell documentation is available.

**Safety note:** This is a web research exercise. Do not download or execute any scripts from unverified sources.

---

## 15. Expected Results

After completing this chapter and its exercises, you should observe:

- Kali Linux reports `PRETTY_NAME="Kali GNU/Linux Rolling"` from `/etc/os-release`.
- PowerShell 7.x reports a version of 7.x.x from `$PSVersionTable.PSVersion`.
- WSL2 lists Ubuntu with state `Running` and version `2` from `wsl --list --verbose`.
- Each read-only command produces output without modifying system state.
- You can navigate to the OWASP, NIST, and Microsoft Learn documentation sites and locate the referenced standards.

If any of these results differ, see the Troubleshooting section below.

---

## 16. Common Mistakes

| Mistake | Why It Matters | Correction |
|---------|---------------|------------|
| Confusing a vulnerability with a threat | Leads to imprecise risk communication and misdirected controls | Use precise definitions: vulnerability = weakness, threat = potential cause of harm, risk = likelihood × impact |
| Assuming bug bounty programs authorize any testing | Testing out-of-scope assets is unauthorized access and may be illegal | Always review scope and rules of engagement before testing |
| Believing tools alone provide security | Tools detect known patterns; they do not replace secure design, code review, or monitoring | Combine tools with secure SDLC practices, threat modeling, and manual review |
| Using PowerShell 5.1 when examples require 7.x | Some cmdlets and syntax differ between versions | Install PowerShell 7.x from https://learn.microsoft.com/powershell/ and verify with `$PSVersionTable.PSVersion` |
| Treating public write-ups as authoritative sources | Public articles may contain inaccuracies or invented statistics | Cite primary sources: OWASP, NIST, RFCs, vendor documentation |

---

## 17. Troubleshooting

| Problem | Likely Cause | Resolution |
|---------|--------------|------------|
| `command not found` in Kali | Tool not installed or not in PATH | Install with `sudo apt install <package>`; verify with `dpkg -l \| grep <package>` |
| PowerShell version shows 5.1 instead of 7.x | PowerShell 7.x not installed or not in PATH | Download and install from https://learn.microsoft.com/powershell/; use `pwsh` instead of `powershell` |
| `wsl` command not recognized | WSL not enabled or Windows version too old | Enable WSL via Windows Features or `wsl --install`; restart if required |
| `sudo: command not found` in WSL | sudo package not installed in the distribution | Install with `apt install sudo` inside WSL, or run commands as root |
| Cannot reach OWASP or NIST websites | Network connectivity issue or proxy | Check internet connection; use a different network; verify proxy settings if on a corporate network |

---

## 18. Defensive Implementation

Defensive implementation begins before any vulnerability is found. The controls below apply universally and are expanded in later chapters:

- **Asset inventory** — Maintain a current inventory of all applications, domains, APIs, and services. You cannot protect what you do not know exists.
- **Secure development lifecycle** — Integrate security requirements, threat modeling, code review, and testing into every phase of development (see Chapter 61).
- **Input validation** — Validate all input from untrusted sources against allow-list patterns (see Chapter 63 and Example 1.1).
- **Output encoding** — Encode data for its output context (HTML, JavaScript, URL, etc.) before rendering (see Chapter 63).
- **Authentication and authorization** — Verify identity on every request and enforce access checks for every resource (see Chapter 64).
- **Logging and monitoring** — Record authentication events, access decisions, and errors; monitor for anomalies (see Chapter 67).
- **Vulnerability disclosure process** — Publish a security policy (e.g., `security.txt` or a dedicated page) explaining how researchers can report findings and what scope applies.

---

## 19. Remediation Techniques

When a weakness is identified, remediation follows this general sequence:

1. **Confirm the finding** — Reproduce the issue in a controlled environment using only authorized methods.
2. **Assess impact** — Determine which assets, data, and users are affected.
3. **Develop a fix** — Modify code, configuration, or infrastructure to eliminate the weakness without introducing new issues.
4. **Test the fix** — Verify the fix resolves the issue and does not regress functionality.
5. **Deploy the fix** — Roll out through the normal change-management process.
6. **Verify deployment** — Confirm the fix is live and effective.
7. **Communicate** — Inform affected parties and, if applicable, the researcher who reported the issue.

Each vulnerability class in Part IV (Chapters 22–43) includes class-specific remediation techniques in Section 19 of its chapter.

---

## 20. Security Verification

Security verification confirms that defenses are present and effective. For this chapter, verification consists of:

- Confirming each platform (Kali, PowerShell 7.x, WSL2 Ubuntu) is installed and reports the expected version.
- Confirming all commands used are read-only and produce no system changes.
- Confirming all referenced standards (OWASP WSTG v4.2, ASVS 5.0.0, NIST SP 800-53 Rev. 5, RFC 9110, RFC 5246) are accessible at their official URLs.
- Confirming no exercise scans, probes, or interacts with any third-party system.

Verification is repeated for every chapter in this book using the checklist in `TECHNICAL_VERIFICATION.md`.

---

## 21. Chapter Summary

This chapter introduced the foundations of defensive cybersecurity:

- The CIA triad — Confidentiality, Integrity, Availability — defines what security controls preserve.
- Vulnerability, threat, and risk are distinct concepts with precise definitions.
- Vulnerabilities pass through a lifecycle: introduction, discovery, disclosure, remediation, verification, public disclosure.
- Bug bounty programs provide authorized channels for external researchers to report findings, governed by scope, rules of engagement, and disclosure timelines.
- Authorization is the legal and ethical boundary between security research and unauthorized access.
- Kali Linux, PowerShell 7.x, and WSL2 Ubuntu form the dual-platform workstation used throughout this book.
- All practical exercises in this book are defensive: source-code review, static analysis, local lab testing, configuration hardening, and defensive verification.

The next chapter (Chapter 2) covers ethical hacking, authorization, and legal boundaries in greater depth.

---

## 22. Review Questions (with Answers/Explanations)

**Q1.** Which of the following is NOT part of the CIA triad?
A) Confidentiality  
B) Integrity  
C) Availability  
D) Attribution

**A1.** D) Attribution. Attribution (identifying the actor behind an incident) is important in incident response but is not one of the three CIA triad properties.

**Q2.** What is the difference between a vulnerability and a risk?

**A2.** A vulnerability is a weakness in a system. Risk is the combination of the likelihood that a threat exploits that vulnerability and the impact if it does. A vulnerability with no plausible threat path poses little risk.

**Q3.** True or false: A bug bounty program authorizes testing of any asset owned by the organization.

**A3.** False. A bug bounty program authorizes testing only of assets explicitly listed in its scope, and only using techniques permitted by its rules of engagement.

**Q4.** Which command displays the Kali Linux distribution name and version?

**A4.** `cat /etc/os-release`

**Q5.** Which command displays the PowerShell version?

**A5.** `$PSVersionTable.PSVersion`

**Q6.** What should a researcher do before testing any asset in a bug bounty program?

**A6.** Review the program's scope and rules of engagement to confirm the asset and techniques are authorized.

**Q7.** Name one defensive implementation control from Section 18.

**A7.** Any of: asset inventory, secure development lifecycle, input validation, output encoding, authentication and authorization, logging and monitoring, or vulnerability disclosure process.

**Q8.** Why is allow-list input validation preferred over deny-list validation?

**A8.** Allow-list validation accepts only known-good values. Deny-list validation rejects known-bad values but can be bypassed by new or unexpected malicious input that was not on the deny list.

---

## 23. Practical Assignments

**Assignment 1.1: Build Your Research Workstation**

Install and verify Kali Linux (or Kali in WSL2), PowerShell 7.x, and WSL2 Ubuntu. Run the version-check commands from Section 13 and record the output in a research notebook. This workstation will be used for all subsequent chapters.

**Assignment 1.2: Define Your Lab Boundary**

Write a one-page lab boundary document for your own learning environment. List which systems you own or control and therefore may test, which techniques you will use (read-only inspection, source-code review, static analysis), and which techniques you will not use (denial of service, data exfiltration, testing third-party systems). Update this document as you progress through the book.

**Assignment 1.3: Source Verification Exercise**

Locate the OWASP WSTG v4.2 table of contents and identify three testing categories relevant to web applications. Locate NIST SP 800-53 Rev. 5 and identify three control families relevant to access control. Record the section names and official URLs in your research notebook.

---

## 24. References

- OWASP Web Security Testing Guide (WSTG) v4.2, Introduction and Methodology. https://owasp.org/www-project-web-security-testing-guide/
- OWASP Application Security Verification Standard (ASVS) 5.0.0, Introduction. https://owasp.org/www-project-application-security-verification-standard/
- NIST SP 800-53 Rev. 5, Security and Privacy Controls for Information Systems and Organizations. https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final
- RFC 9110, HTTP Semantics, IETF. https://www.rfc-editor.org/rfc/rfc9110
- RFC 5246, The TLS Protocol Version 1.2, IETF. https://www.rfc-editor.org/rfc/rfc5246
- Kali Linux Documentation, Installation and Usage. https://www.kali.org/docs/
- Microsoft Learn, PowerShell Documentation. https://learn.microsoft.com/powershell/
- Microsoft Learn, WSL2 Documentation. https://learn.microsoft.com/windows/wsl/

---

*End of Chapter 1. Next: Chapter 2 — Ethical Hacking, Authorization and Legal Boundaries.*