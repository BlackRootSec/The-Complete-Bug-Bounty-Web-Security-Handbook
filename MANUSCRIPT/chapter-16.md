# Chapter 16: Understanding Bug Bounty Programs

## 1. Chapter Introduction

Bug bounty programs are the cornerstone of modern vulnerability coordination, connecting security researchers with organizations willing to pay for valid findings. This chapter provides a comprehensive foundation for navigating the bug bounty ecosystem: platform landscapes, program classifications, researcher lifecycles, authorization boundaries, and the rules of engagement that define every engagement. Understanding these structures is essential before attempting any security testing—unauthorized testing, even with good intentions, exposes researchers to legal risk and undermines the trust that makes bug bounties viable.

Unlike penetration testing (Chapter 2), which operates under a explicit contract with defined scope and timeline, bug bounty programs are often open-ended, competitive, and governed by platform-specific terms. Researchers must master platform mechanics, program nuances, and the art of writing reports that reproduce cleanly and demonstrate impact—skills this chapter and the subsequent chapters in Part III develop systematically.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:
1. Distinguish between bug bounty programs, vulnerability disclosure programs (VDPs), and penetration testing engagements.
2. Navigate major platforms (HackerOne, Bugcrowd, Intigriti, YesWeHack, Open Bug Bounty) and their workflows.
3. Classify program types: public, private, invite-only, time-limited challenges, and live hacking events.
4. Interpret scope definitions (in-scope, out-of-scope, bonus targets) and asset inventories.
5. Understand the researcher journey: registration, identity verification, program enrollment, testing, reporting, triage, and payout.
6. Apply authorization boundaries: what "authorized testing" means legally and practically.
7. Write effective vulnerability reports that meet triage standards.
8. Manage multiple program engagements simultaneously with proper evidence handling (Chapter 21).

---

## 3. Required Prerequisites

- Completion of Part I (Chapters 1–7): networking, HTTP, web architecture fundamentals.
- Completion of Part II (Chapters 8–15): environment setup (Kali, Windows, WSL2, virtualization, containers, DevTools).
- Chapter 2: Ethical Hacking, Authorization and Legal Boundaries — legal framework for authorized testing.
- Chapter 18: Understanding Application Attack Surfaces — target enumeration and mapping.
- Active accounts on at least one bug bounty platform (HackerOne, Bugcrowd, or Intigriti) for exercises.
- Basic familiarity with Markdown, JSON, and HTTP request/response structure for report writing.

---

## 4. Detailed Conceptual Explanation

### Bug Bounty vs. VDP vs. Penetration Test

| Dimension | Bug Bounty Program | Vulnerability Disclosure Program (VDP) | Penetration Test |
|-----------|-------------------|----------------------------------------|------------------|
| **Compensation** | Monetary rewards (bounties) per severity | Typically no monetary reward; recognition only | Fixed fee / retainer |
| **Scope** | Defined assets, often expanding | Broad ("any asset") | Contract-defined, fixed |
| **Timeline** | Ongoing / continuous | Ongoing | Fixed engagement window |
| **Competition** | Multiple researchers concurrently | Usually non-competitive | Single team / firm |
| **Reporting** | Platform-mediated, competitive | Direct to security@ or platform | Formal deliverable to client |
| **Legal Protection** | Safe harbor via platform terms | Safe harbor via policy (often legal) | Contractual (NDA, MSA, rules of engagement) |
| **Examples** | HackerOne, Bugcrowd programs | Google VDP, Microsoft VDP, FDA guidance | Cobalt, Synack, dedicated firms |

**Key distinction**: A VDP says "if you find something, tell us safely." A bug bounty says "if you find something in scope, we pay you." A penetration test says "we hire you to test these specific things in this window."

### Program Lifecycle

```
Program Launch → Researcher Enrollment → Testing → Report Submission → Triage → Validation → Payout → Disclosure
```

1. **Program Launch**: Organization defines scope, rewards, rules; publishes on platform or self-hosted.
2. **Researcher Enrollment**: Identity verification (KYC), NDAs, skill assessments (some platforms).
3. **Testing**: Authorized research within scope; researchers compete for first valid report.
4. **Report Submission**: Structured report via platform; includes reproduction steps, impact, evidence.
5. **Triage**: Platform analysts or program staff validate reproducibility, severity, and scope compliance.
6. **Validation**: Program owner confirms fix; may request retest.
7. **Payout**: Bounty awarded per severity tier (P1–P5 / Critical–Informational).
8. **Disclosure**: Coordinated disclosure timeline (typically 30–90 days post-fix); researcher may publish write-up.

### First-Come, First-Served vs. Collaborative

Most platforms operate **first-come, first-served (FCFS)** for duplicate handling: the first valid report for a given vulnerability receives the bounty; subsequent duplicates are marked "duplicate" and receive no reward (or a small "duplicate bounty" on some platforms). This incentivizes speed and thoroughness.

Some programs (especially private/invite-only) use **collaborative** models where multiple researchers may work on the same target, and duplicates split rewards or receive partial credit. Always check the program's "Duplicate Policy" in the policy page.

---

## 5. Technical Architecture

```mermaid
flowchart TD
    subgraph "Bug Bounty Ecosystem"
    A[Organization / Program Owner] -->|Defines scope, rewards, policy| B[Platform]
    B -->|Hosts program, mediates| C[Researcher]
    C -->|Submits report| B
    B -->|Triages, validates| D[Program Security Team]
    D -->|Confirms, fixes| B
    B -->|Pays bounty| C
    D -->|Coordinates disclosure| E[Public / Limited Disclosure]
    end

    subgraph "Platform Layer"
    B1[HackerOne]
    B2[Bugcrowd]
    B3[Intigriti]
    B4[YesWeHack]
    B5[Open Bug Bounty]
    B6[Self-Hosted / Custom]
    end

    subgraph "Researcher Workflow"
    C1[Recon & Enumeration] --> C2[Vulnerability Discovery]
    C2 --> C3[Local Reproduction]
    C3 --> C4[Report Drafting]
    C4 --> C5[Platform Submission]
    C5 --> C6[Triage Interaction]
    C6 --> C7[Retest after Fix]
    C7 --> C8[Payout & Disclosure]
    end

    style A fill:#69f,stroke:#333
    style B fill:#f96,stroke:#333
    style C fill:#9f9,stroke:#333
```

**Figure 16.1:** *Bug Bounty Ecosystem Architecture.* Shows the three-party relationship: Program Owner defines scope and rewards; Platform mediates submission, triage, and payment; Researcher discovers and reports. The researcher workflow (right) details the end-to-end process from reconnaissance to disclosure. Platforms (center) vary in features, community, and program inventory.

---

## 6. Internal Working Mechanism

### Platform Mechanics

**HackerOne** — Largest program inventory; "HackerOne Clear" for enterprise; strong triage team; HackerOne Insights for analytics; "HackerOne Ambassador" program for top researchers.

**Bugcrowd** — "Crowdmatch" AI for program matching; "Bugcrowd University" learning platform; strong private program focus; "Priority Support" tiers.

**Intigriti** — European focus (GDPR-friendly); "Intigriti Challenge" monthly CTF-style events; "Hybrid" programs (bounty + pentest); strong community features.

**YesWeHack** — French/EU origin; "YesWeHack DoJo" training; "Operational Security" focus; OPSEC guidelines for researchers.

**Open Bug Bounty** — Non-profit; coordinated disclosure only (no bounties); ISO 29147/30111 aligned; good for VDP experience.

### Scope Definition Mechanics

Scope is expressed as **asset lists** with optional **technical constraints**:

| Scope Element | Format | Example |
|---------------|--------|---------|
| **Wildcard Domain** | `*.example.com` | All subdomains of example.com |
| **Exact Domain** | `api.example.com` | Single subdomain |
| **CIDR Range** | `192.0.2.0/24` | IP block (rare, usually for infrastructure) |
| **Mobile App** | Bundle ID / Package name | `com.example.app` (iOS), `com.example.app` (Android) |
| **API Endpoint** | Base URL + paths | `https://api.example.com/v1/*` |
| **Exclusion** | Prefixed with `!` | `!staging.example.com`, `!/admin/*` |
| **Bonus Target** | Marked "Bonus" in UI | Newly acquired subsidiary, pre-release feature |

**Critical**: Scope is **not** just a list of URLs. It includes:
- **Technical constraints**: "No DoS," "No automated scanning >10 req/s," "No social engineering," "No physical testing."
- **Data handling rules**: "Do not access PII," "Do not exfiltrate data," "Delete test accounts after."
- **Attribution requirements**: "Use platform email," "Include X-Bug-Bounty header."

### Severity Classification

Most platforms align with **CVSS 3.1/4.0** but map to simplified tiers:

| Platform Tier | CVSS Range | Typical Payout Range | Description |
|---------------|------------|---------------------|-------------|
| **Critical / P1** | 9.0–10.0 | $3,000–$50,000+ | RCE, authentication bypass, massive data exposure |
| **High / P2** | 7.0–8.9 | $1,000–$5,000 | SQLi, SSRF to internal, stored XSS on sensitive page |
| **Medium / P3** | 4.0–6.9 | $250–$1,500 | Reflected XSS, IDOR (limited), info disclosure |
| **Low / P4** | 0.1–3.9 | $50–$500 | Self-XSS, minor info disclosure, CSP bypass (no exploit) |
| **Informational / P5** | 0.0 | $0–$100 | Security header missing, version disclosure, best practice |

**Note**: Payouts vary wildly by program. A "Critical" on a small startup may pay $500; on a major tech company, $50,000+. Always check the program's **reward range table** before investing time.

---

## 7. Important Terminology

- **Bug Bounty Program (BBP)** — A structured program offering monetary rewards for valid security vulnerabilities found within defined scope. Introduced: Chapter 16.
- **Vulnerability Disclosure Program (VDP)** — A program providing a safe harbor for reporting vulnerabilities without monetary rewards. Introduced: Chapter 16.
- **Scope** — The explicit list of assets, vulnerability types, and techniques authorized for testing. Introduced: Chapter 16.
- **Out of Scope** — Assets, vulnerability classes, or techniques explicitly excluded from testing; testing these voids safe harbor. Introduced: Chapter 16.
- **Safe Harbor** — Legal protection from liability for authorized testing conducted per program rules. Introduced: Chapter 16.
- **Rules of Engagement (RoE)** — The behavioral and technical constraints governing a researcher's interaction with the target. Introduced: Chapter 16.
- **Triage** — The process of validating a report's reproducibility, severity, and scope compliance. Introduced: Chapter 16.
- **Duplicate** — A report for a vulnerability already reported by another researcher; typically receives no bounty under FCFS. Introduced: Chapter 16.
- **First-Come, First-Served (FCFS)** — Duplicate resolution policy awarding bounty to the first valid report. Introduced: Chapter 16.
- **Bounty** — Monetary reward paid for a validated vulnerability. Introduced: Chapter 16.
- **Signal / Reputation** — Platform metrics reflecting researcher quality (valid reports, accuracy, response time). Introduced: Chapter 16.
- **Private Program** — Invite-only program with restricted researcher pool; often higher rewards, less competition. Introduced: Chapter 16.
- **Public Program** — Open to all registered researchers on the platform. Introduced: Chapter 16.
- **VDP (Vulnerability Disclosure Program)** — See above. Introduced: Chapter 16.
- **Coordinated Disclosure** — Agreed timeline between researcher and vendor for public vulnerability details after fix. Introduced: Chapter 16.
- **Retest** — Re-verification that a reported vulnerability is fixed after the vendor deploys a patch. Introduced: Chapter 16.
- **KYC (Know Your Customer)** — Identity verification required by platforms for payout eligibility (government ID, tax forms). Introduced: Chapter 16.
- **Swag** — Non-monetary rewards (t-shirts, stickers, hardware) offered by some programs. Introduced: Chapter 16.
- **Hall of Fame / Leaderboard** — Public ranking of researchers by bounties, signal, or valid reports. Introduced: Chapter 16.

---

## 8. Relevant Protocols and Standards

- **ISO/IEC 29147:2018** — *Information technology — Security techniques — Vulnerability disclosure.*
- **ISO/IEC 30111:2019** — *Information technology — Security techniques — Vulnerability handling processes.*
- **CVSS v3.1 / v4.0** — Common Vulnerability Scoring System (FIRST.org).
- **CWE (Common Weakness Enumeration)** — MITRE classification of vulnerability types.
- **CVE (Common Vulnerabilities and Exposures)** — Unique identifiers for publicly known vulnerabilities.
- **OWASP WSTG (Web Security Testing Guide)** — Testing methodology aligned with bug bounty workflows.
- **Platform-Specific Policies** — HackerOne "Hacker Guidelines," Bugcrowd "Code of Conduct," Intigriti "Researcher Rules."
- **NIST SP 800-53 Rev. 5** — Controls SI-2 (Flaw Remediation), PM-14 (Testing, Training, Monitoring), relevant to program operations.
- **GDPR Article 33/34** — Breach notification; relevant when testing discovers real data exposure.
- **CISA Binding Operational Directive 20-01** — U.S. federal vulnerability disclosure policy requirement.

---

## 9. Security Implications

### Legal and Authorization Risks

**Unauthorized Testing = Legal Exposure**: Testing assets not in scope, using prohibited techniques (DoS, social engineering, physical access), or exceeding rate limits voids safe harbor. Researchers have faced:
- **CFAA (US)**: Criminal charges for exceeding authorized access.
- **Computer Misuse Act (UK)**: Similar provisions.
- **GDPR**: Fines for accessing personal data during testing.
- **Civil suits**: Damages for service disruption or data exposure.

**Safe Harbor Is Conditional**: It applies *only* when:
1. You test **only** in-scope assets.
2. You use **only** permitted techniques.
3. You **report** via the platform (not public disclosure).
4. You **do not** access, modify, or exfiltrate data beyond what's necessary for proof-of-concept.
5. You **comply** with coordinated disclosure timelines.

### Operational Security (OPSEC) for Researchers

- **Segregate environments**: Use dedicated VMs (Chapter 13) or WSL2 distros (Chapter 12) per program.
- **Use platform proxy/VPN**: HackerOne VPN, Bugcrowd Proxy, or your own controlled egress IP.
- **Never reuse credentials**: Unique emails, API keys, test accounts per program.
- **Evidence hygiene**: Store screenshots, HAR files, logs encrypted; wipe after payout/disclosure (Chapter 21).
- **Attribution headers**: Add `X-Bug-Bounty: <platform>-<username>` to requests when required.

### Program-Specific Risks

- **Scope creep temptation**: "Just checking this subdomain" → out of scope → legal risk.
- **Data exposure**: Finding real PII in a test account; must report immediately, not explore.
- **Retest pressure**: Vendors may push for quick retest; verify fix thoroughly before confirming.
- **Disclosure disputes**: Vendor delays fix; platform mediation or coordinated disclosure deadline applies.

---

## 10. Real-World Industry Context

### Platform Market Share (2024 Estimates)

| Platform | Notable Programs | Researcher Base | Specialization |
|----------|------------------|-----------------|----------------|
| **HackerOne** | Google, Microsoft, Twitter/X, PayPal, DoD, Goldman Sachs | 1.5M+ | Enterprise, government, largest inventory |
| **Bugcrowd** | Tesla, Mastercard, Fitbit, Atlassian, ExpressVPN | 500K+ | Private programs, crowdmatch AI |
| **Intigriti** | Nintendo, Ubisoft, Ethereum Foundation, EU institutions | 150K+ | European, crypto/blockchain, hybrid |
| **YesWeHack** | Orange, OVHcloud, French gov, healthcare | 50K+ | EU sovereignty, OPSEC focus |
| **Open Bug Bounty** | Various (non-profit coordinated disclosure) | 30K+ | VDP-only, ISO-aligned |

### Program Maturity Models

Organizations evolve through stages:
1. **VDP Only** — "Email security@"; no bounties; reactive.
2. **Private Pilot** — Invite-only, limited scope, testing platform mechanics.
3. **Public Launch** — Open enrollment, defined rewards, dedicated triage.
4. **Mature/Continuous** — Multiple programs (web, mobile, API, IoT), bonus targets, live hacking events, researcher advisory board.
5. **Platform-Agnostic** — Self-hosted submission (e.g., Google VRP, Microsoft MSRC) alongside platform programs.

### Live Hacking Events

Time-boxed (1–3 day) events where invited researchers test a target together, often on-site or virtual:
- **HackerOne Live** / **Bugcrowd Bash** / **Intigriti Live**
- Higher reward pools; real-time triage; networking.
- Require NDA, travel (sometimes), specific skill sets.
- Good for building reputation and private program invites.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
flowchart TD
    A[Researcher Registration] --> B[Identity Verification KYC]
    B --> C[Platform Profile: Skills, Signal, Hall of Fame]
    C --> D{Program Discovery}
    D -->|Public| E[Browse / Search Programs]
    D -->|Private| F[Invitation / Application]
    E --> G[Read Policy: Scope, Rewards, RoE]
    F --> G
    G --> H[Enroll / Accept Invitation]
    H --> I[Reconnaissance: Asset Mapping]
    I --> J[Vulnerability Research]
    J --> K{Found Valid Issue?}
    K -->|No| J
    K -->|Yes| L[Local Reproduction & Evidence]
    L --> M[Draft Report: Title, Severity, Steps, Impact, PoC]
    M --> N[Submit via Platform]
    N --> O[Platform Triage]
    O -->|Invalid / Out of Scope| P[Closed: Not Applicable]
    O -->|Duplicate| Q[Closed: Duplicate]
    O -->|Needs Info| R[Request Clarification] --> M
    O -->|Valid| S[Program Owner Review]
    S -->|Confirmed| T[Fix Development]
    T --> U[Retest Request]
    U --> V[Researcher Retest]
    V -->|Fixed| W[Bounty Awarded]
    V -->|Not Fixed| T
    W --> X[Coordinated Disclosure Timeline]
    X --> Y[Public Disclosure / Write-up]

    style A fill:#69f,stroke:#333
    style N fill:#f96,stroke:#333
    style W fill:#9f9,stroke:#333
    style Y fill:#ff9,stroke:#333
```

**Figure 16.2:** *Researcher Journey: Registration to Disclosure.* End-to-end flow from platform onboarding through program enrollment, research, reporting, triage, validation, retest, payout, and coordinated disclosure. Decision points (diamonds) show where reports can be rejected (invalid, duplicate, needs info) or require iteration (retest failure). Color coding: Blue=onboarding, Orange=submission/triage, Green=payout, Yellow=disclosure.

---

## 12. Source-Code Examples Where Appropriate

### Example 16.1: Platform API Automation — Program Enumeration (Bash + jq)

```bash
#!/usr/bin/env bash
# Script: list-programs.sh
# Enumerates public programs from HackerOne API (requires API token)
# Docs: https://api.hackerone.com/docs/v1

set -euo pipefail

H1_TOKEN="${H1_TOKEN:-}"  # Set via environment: export H1_TOKEN="api_user:api_token"
if [[ -z "$H1_TOKEN" ]]; then
    echo "Usage: H1_TOKEN='user:token' $0"
    exit 1
fi

# Fetch all public programs (paginated)
curl -s -u "$H1_TOKEN" "https://api.hackerone.com/v1/hackers/programs" \
  | jq -r '.data[] | select(.attributes.state=="public") | [.id, .attributes.handle, .attributes.name, .attributes.offers_bounties, .attributes.currency] | @tsv' \
  | sort -k2 \
  | column -t -s $'\t' -N ID,HANDLE,NAME,BOUNTIES,CURRENCY

# Example output:
# ID                                    HANDLE           NAME                              BOUNTIES  CURRENCY
# 12345                                 google           Google Vulnerability Reward Program    true  USD
# 67890                                 microsoft        Microsoft Bug Bounty Program           true  USD
```

### Example 16.2: Scope Parser — Extract In-Scope Assets from Policy (Python)

```python
#!/usr/bin/env python3
# Script: parse_scope.py
# Fetches and parses program scope from HackerOne / Bugcrowd policy pages
# Usage: python3 parse_scope.py <program_handle> [--platform hackerone|bugcrowd]

import sys
import re
import json
import argparse
from urllib.request import urlopen, Request
from urllib.error import HTTPError

def fetch_hackerone_scope(handle: str) -> dict:
    url = f"https://hackerone.com/{handle}/policy"
    req = Request(url, headers={"User-Agent": "BugBountyScopeParser/1.0"})
    try:
        with urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8")
    except HTTPError as e:
        print(f"[!] HTTP {e.code} fetching {url}", file=sys.stderr)
        return {}

    # HackerOne policy pages embed scope in JSON-LD or data attributes
    # This is a simplified extraction; real implementation uses their GraphQL API
    in_scope = []
    out_of_scope = []

    # Pattern for structured scope blocks (simplified)
    for match in re.finditer(r'data-scope-type="(in_scope|out_of_scope)"[^>]*>([^<]+)', html):
        scope_type, asset = match.groups()
        asset = asset.strip()
        if asset and not asset.startswith("!"):
            (in_scope if scope_type == "in_scope" else out_of_scope).append(asset)

    return {"in_scope": in_scope, "out_of_scope": out_of_scope}

def fetch_bugcrowd_scope(handle: str) -> dict:
    url = f"https://bugcrowd.com/{handle}"
    req = Request(url, headers={"User-Agent": "BugBountyScopeParser/1.0"})
    try:
        with urlopen(req, timeout=15) as resp:
            html = resp.read().decode("utf-8")
    except HTTPError as e:
        print(f"[!] HTTP {e.code} fetching {url}", file=sys.stderr)
        return {}

    # Bugcrowd scope often in JSON-LD script tag
    in_scope = []
    out_of_scope = []

    for match in re.finditer(r'"target":\s*"([^"]+)"[^}]*"type":\s*"(website|api|ios|android|other)"[^}]*"eligible_for_bounty":\s*(true|false)', html):
        asset, target_type, eligible = match.groups()
        if eligible == "true":
            in_scope.append(f"{asset} ({target_type})")
        else:
            out_of_scope.append(f"{asset} ({target_type})")

    return {"in_scope": in_scope, "out_of_scope": out_of_scope}

def main():
    parser = argparse.ArgumentParser(description="Parse bug bounty program scope")
    parser.add_argument("handle", help="Program handle (e.g., 'google', 'tesla')")
    parser.add_argument("--platform", choices=["hackerone", "bugcrowd"], default="hackerone")
    args = parser.parse_args()

    if args.platform == "hackerone":
        scope = fetch_hackerone_scope(args.handle)
    else:
        scope = fetch_bugcrowd_scope(args.handle)

    print(json.dumps(scope, indent=2))

if __name__ == "__main__":
    main()
```

### Example 16.3: Report Template — Markdown Structure for Platform Submission

```markdown
<!-- 
Template: bug-report-template.md
Use for HackerOne, Bugcrowd, Intigriti submissions.
Fill all sections; delete instructional comments before submitting.
-->

# [Vulnerability Title: Concise, Specific, e.g., "Stored XSS in /api/v1/comments via unsanitized 'content' parameter"]

## Summary
**Severity**: [Critical / High / Medium / Low / Informational]  
**CVSS 3.1 Score**: [e.g., 8.2]  
**CVSS Vector**: [e.g., CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:H/I:L/A:N]  
**CWE**: [e.g., CWE-79: Improper Neutralization of Input During Web Page Generation]  
**Affected Asset**: [e.g., api.example.com / com.example.app (Android)]  
**Affected Endpoint/Component**: [e.g., POST /api/v1/comments, parameter: content]

## Description
[2–3 sentences: What is the vulnerability? Where does it occur? What is the root cause?]

## Steps to Reproduce
1. [Prerequisites: account type, role, configuration]
2. [Action 1: Navigate to...]
3. [Action 2: Submit payload...]
4. [Observation: Describe the vulnerable behavior]

**Minimal Reproduction Request** (cURL / HTTP raw):
```http
POST /api/v1/comments HTTP/1.1
Host: api.example.com
Content-Type: application/json
Authorization: Bearer <token>
X-Bug-Bounty: hackerone-username

{"content": "<script>alert(document.domain)</script>", "post_id": 123}
```

**Expected Response**: Input sanitized / rejected / encoded.
**Actual Response**: Script executes in victim's browser when viewing comment.

## Impact
[Concrete impact: What can an attacker achieve? Account takeover? Data exfiltration? Defacement? Chain with other issues?]
- **Confidentiality**: [e.g., Access to user session tokens via stolen cookies]
- **Integrity**: [e.g., Modify victim's data, deface page]
- **Availability**: [e.g., N/A]
- **Business Impact**: [e.g., Regulatory exposure (GDPR), brand damage, user trust]

## Proof of Concept
[Attach: screenshot, HAR file, video link (platform upload), or code snippet]
- **PoC Type**: [Screenshot / HAR / Video / Live Demo Request]
- **Environment**: [Browser: Chrome 128, OS: Kali Linux, Proxy: Burp Suite]

## Remediation Suggestion
[Specific, actionable: "Implement context-aware output encoding using DOMPurify for HTML contexts" — not "fix XSS"]

## References
- [OWASP XSS Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)
- [CWE-79](https://cwe.mitre.org/data/definitions/79.html)
- [Platform-specific guidelines if applicable]

## Disclosure Timeline
- **Reported**: [YYYY-MM-DD]
- **Triaged**: [YYYY-MM-DD]
- **Fix Deployed**: [YYYY-MM-DD]
- **Retest Passed**: [YYYY-MM-DD]
- **Bounty Awarded**: [YYYY-MM-DD] ($XXX)
- **Public Disclosure**: [YYYY-MM-DD or "Per coordinated disclosure"]
```

### Example 16.4: Automated Retest Script (Bash + curl)

```bash
#!/usr/bin/env bash
# Script: retest-vuln.sh
# Automates retest of a reported vulnerability after vendor claims fix
# Usage: ./retest-vuln.sh <report_id> <original_payload_file> <endpoint_url>

set -euo pipefail

REPORT_ID="$1"
PAYLOAD_FILE="$2"
ENDPOINT="$3"
PLATFORM="${4:-hackerone}"  # or bugcrowd, intigriti

if [[ ! -f "$PAYLOAD_FILE" ]]; then
    echo "[!] Payload file not found: $PAYLOAD_FILE"
    exit 1
fi

PAYLOAD=$(cat "$PAYLOAD_FILE")
TIMESTAMP=$(date -u +"%Y-%m-%dT%H:%M:%SZ")
RESULTS_DIR="retest-results/${REPORT_ID}-${TIMESTAMP}"
mkdir -p "$RESULTS_DIR"

echo "[+] Retesting Report $REPORT_ID at $TIMESTAMP"
echo "[+] Endpoint: $ENDPOINT"
echo "[+] Results dir: $RESULTS_DIR"

# Send original payload
echo "[+] Sending original payload..."
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$ENDPOINT" \
  -H "Content-Type: application/json" \
  -H "X-Bug-Bounty: retest-${REPORT_ID}" \
  -d "$PAYLOAD" \
  --output "$RESULTS_DIR/response.body" \
  --dump-header "$RESULTS_DIR/response.headers")

HTTP_CODE=$(tail -n1 <<< "$RESPONSE")
echo "[+] HTTP Response: $HTTP_CODE"

# Check for vulnerability indicators
if grep -qi "<script>alert" "$RESULTS_DIR/response.body"; then
    echo "[!] VULNERABILITY STILL PRESENT: XSS payload reflected unencoded"
    VULN_STATUS="vulnerable"
elif grep -q "error\|exception\|stack trace" "$RESULTS_DIR/response.body"; then
    echo "[?] Error response — may indicate WAF block or partial fix"
    VULN_STATUS="error"
else
    echo "[+] Payload appears mitigated (no reflection / encoded / rejected)"
    VULN_STATUS="fixed"
fi

# Save metadata
cat > "$RESULTS_DIR/metadata.json" <<EOF
{
  "report_id": "$REPORT_ID",
  "retest_timestamp": "$TIMESTAMP",
  "endpoint": "$ENDPOINT",
  "http_code": $HTTP_CODE,
  "vuln_status": "$VULN_STATUS",
  "payload_sha256": "$(sha256sum "$PAYLOAD_FILE" | cut -d' ' -f1)"
}
EOF

echo "[+] Retest complete. Results in $RESULTS_DIR"
echo "[+] Attach $RESULTS_DIR/response.body and metadata.json to platform retest comment."
```

---

## 13. Defensive Tool Installation and Configuration

### Platform Accounts and CLI Tools

```bash
# HackerOne CLI (h1) — Official CLI for researchers
# Install: https://github.com/hackerone/h1-cli
# macOS: brew install hackerone/tap/h1
# Linux: Download binary from releases
# Windows: scoop install h1 (community bucket)

# Bugcrowd CLI — Community maintained
# pip install bugcrowd-cli

# Intigriti CLI — Community
# npm install -g @intigriti/cli

# Authentication (HackerOne example)
h1 auth login --username "your_username" --api-token "your_api_token"
h1 auth whoami  # Verify

# Configure default program for commands
h1 config set default_program "google"
```

### Researcher Workstation Hardening (Per-Program Isolation)

```bash
# Create per-program WSL2 distro (Chapter 12) or VM (Chapter 13)
# Example: Dedicated Kali for each major program

# WSL2 approach:
wsl --import "Kali-Google" "$HOME/WSL/Kali-Google" "$HOME/ISOs/kali-wsl.tar.gz" --version 2
wsl --import "Kali-Microsoft" "$HOME/WSL/Kali-Microsoft" "$HOME/ISOs/kali-wsl.tar.gz" --version 2

# Each distro: unique hostname, isolated /home, separate tool configs
# ~/.config/burp/, ~/.config/nuclei/, ~/.ssh/ per distro

# Proxy configuration for platform attribution
# Burp Suite: Project options → Connections → Upstream proxy → Platform proxy (if provided)
# Or system proxy: export HTTP_PROXY="http://platform-proxy:8080"
```

### Evidence Management Tooling

```bash
# Install evidence tools
sudo apt update && sudo apt install -y \
  ffmpeg  # Screen recording
  imagemagick  # Screenshot annotation
  jq  # JSON processing for HAR/API
  yq  # YAML processing
  har2md  # HAR to Markdown (npm: npm install -g har2md)

# HAR capture automation (Chrome DevTools Protocol)
# See Chapter 15 for CDP/Puppeteer scripts
```

---

## 14. Safe Practical Exercises

### Exercise 16.1: Platform Registration and Profile Setup
1. Register on **HackerOne**, **Bugcrowd**, and **Intigriti** using a dedicated email.
2. Complete identity verification (KYC): upload government ID, complete tax forms (W-8BEN/W-9).
3. Configure profile: skills, interests, preferred vulnerability types, public handle.
4. Enable 2FA on all platforms (TOTP preferred over SMS).
5. Document your researcher URL/profile links for reference.

**Expected**: Verified accounts on 3 platforms; 2FA enabled; profile complete.

### Exercise 16.2: Program Discovery and Scope Analysis
1. On HackerOne, filter programs: "Public," "Offers Bounties," "Web Application."
2. Select 5 programs. For each, read the full policy page.
3. Extract and document:
   - In-scope assets (domains, APIs, mobile apps)
   - Out-of-scope assets and vulnerability types
   - Reward ranges per severity
   - Special rules (rate limits, prohibited techniques, attribution headers)
4. Create a comparison table in Markdown.

**Expected**: Markdown file with 5 programs' scope, rewards, and rules compared side-by-side.

### Exercise 16.3: Mock Report Writing
1. Choose a public disclosure write-up (e.g., from HackerOne Hacktivity, Bugcrowd Blog, or researcher blog).
2. Recreate the vulnerability in a local lab (DVWA, Juice Shop, or custom app).
3. Write a complete report using the template in Example 16.3.
4. Include: HAR file, screenshots, minimal cURL reproduction, CVSS score with vector.
5. Self-review against platform guidelines (HackerOne "Writing a Great Report," Bugcrowd "Submission Guidelines").

**Expected**: Complete report package (Markdown + HAR + screenshots) ready for hypothetical submission.

### Exercise 16.4: Duplicate Handling Simulation
1. Find a program with public Hacktivity/activity feed showing duplicates.
2. Analyze 3 duplicate pairs: what made the first report win? (Time, detail, reproducibility, impact clarity)
3. Document lessons: what to include in your reports to avoid being "duplicate" on valid findings.

**Expected**: Analysis document with 3 case studies and actionable takeaways.

---

## 15. Expected Results

- **Exercise 16.1**: Three verified platform accounts with 2FA, complete profiles, KYC done.
- **Exercise 16.2**: Structured scope comparison table for 5 programs; clear understanding of in/out-of-scope boundaries.
- **Exercise 16.3**: Professional-grade vulnerability report with all required evidence artifacts.
- **Exercise 16.4**: Written analysis of duplicate patterns with personal checklist for report quality.

---

## 16. Common Mistakes

- **Testing before reading policy**: "I didn't see that subdomain was out of scope" — voids safe harbor.
- **Submitting without reproduction**: "It worked yesterday" — triage rejects non-reproducible reports.
- **Over-claiming impact**: "This leads to RCE" when it's reflected XSS — damages credibility.
- **Ignoring rate limits**: Automated scanning triggers WAF bans; platform may flag account.
- **Public disclosure before coordination**: Posting on Twitter/blog before vendor fix — loses bounty, legal risk.
- **Reusing test accounts across programs**: Cross-contamination of evidence; OPSEC failure.
- **Not verifying fix before retest confirmation**: Confirming "fixed" when it's not — hurts signal/reputation.
- **Missing attribution headers**: Some programs require `X-Bug-Bounty` header; omitting it may cause false WAF blocks.
- **Scope assumption**: "api.example.com is in scope, so api-staging.example.com must be too" — false; each asset explicit.

---

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `Report closed: Out of scope` | Tested asset not in policy | Re-read policy; check wildcard vs. exact matches; ask platform support if ambiguous. |
| `Report closed: Duplicate` | Another researcher reported first | Improve speed: better recon automation; monitor program for new assets; submit immediately on discovery. |
| `Report closed: Not reproducible` | Triage cannot replicate steps | Provide exact steps, HAR, video, environment details; test in clean VM before submit. |
| `Report closed: Informational / No bounty` | Severity assessed lower than expected | Align CVSS with program's reward table; demonstrate concrete impact chain, not theoretical. |
| `Triage asks for clarification` | Report missing key details | Respond promptly with requested info; keep communication in platform (not email). |
| `Account locked / KYC rejected` | ID mismatch, expired doc, sanctions list | Use exact legal name; valid unexpired government ID; check OFAC/sanctions lists if applicable. |
| `Payout delayed / failed` | Tax form incomplete, banking info wrong | Complete W-8BEN (non-US) or W-9 (US); verify bank/SWIFT/IBAN; use platform payout settings. |
| `Platform proxy / VPN not working` | Config error, IP rotation, cert issues | Use platform's official client; check firewall; try personal proxy (Burp) with platform header. |

---

## 18. Defensive Implementation

### Organizational Bug Bounty Program Setup (For Program Owners)

If you are building a bug bounty program (defensive perspective):

1. **Start with VDP**: Publish `security@` email, PGP key, safe harbor statement per ISO 29147.
2. **Define Scope Precisely**: Asset inventory (domains, IPs, apps, APIs); exclude third-party/SaaS.
3. **Set Reward Tiers**: Align with CVSS; publish ranges; budget for 12 months.
4. **Choose Platform**: Evaluate HackerOne, Bugcrowd, Intigriti, self-hosted; consider triage needs.
5. **Hire/Assign Triage**: Internal team or platform managed; define SLA (e.g., 72h first response).
6. **Legal Review**: Safe harbor language, researcher terms, data handling, export control.
7. **Launch Private First**: Invite trusted researchers; iterate on scope, rewards, comms.
8. **Public Launch**: Announce; monitor volume; adjust triage capacity.
9. **Continuous Improvement**: Retrospectives on each payout; update scope; run live hacking events.

### Researcher Operational Security Checklist

- [ ] Dedicated VM/WSL2 per major program (or per program tier)
- [ ] Platform proxy/VPN configured and tested
- [ ] Attribution header (`X-Bug-Bounty`) added to all tooling (Burp, nuclei, ffuf, curl)
- [ ] Unique email aliases per program (e.g., `bugbounty+google@domain.com`)
- [ ] Encrypted evidence storage (VeraCrypt / LUKS / BitLocker)
- [ ] Automated evidence wipe script (post-payout/disclosure)
- [ ] PGP key for sensitive comms; platform 2FA enabled
- [ ] Legal safe harbor text saved offline for reference

---

## 19. Remediation Techniques

### For Researchers: Report Rejected — Next Steps

1. **Out of Scope**: Verify asset against policy. If genuinely ambiguous, ask platform support for clarification (not the vendor directly). Document for future.
2. **Duplicate**: Check Hacktivity/activity feed timing. If you were close, improve automation speed. If weeks apart, improve monitoring (new asset alerts).
3. **Not Reproducible**: Re-test in clean environment. Add HAR/video. Resubmit with "Additional Information" if platform allows, or new report if fixed.
4. **Severity Dispute**: Provide CVSS calculation with justification. Reference similar public reports. Request program owner review (not platform triage).
5. **No Response / Stuck in Triage**: Escalate via platform support after SLA (typically 7–14 days). Be polite, reference report ID.

### For Program Owners: Common Triage Failures

- **False negatives**: Valid reports marked "not reproducible" due to environment mismatch → Require researchers to provide Docker/VM repro; maintain staging mirror.
- **False positives**: WAF blocks misclassified as "fixed" → Triage must test bypass, not just original payload.
- **Severity inflation/deflation**: Inconsistent CVSS → Calibration sessions with triage team; reference program-specific severity guide.
- **Communication delays**: Researcher ghosted → Automated status updates; dedicated triage Slack/email.

---

## 20. Security Verification

```bash
# Verify researcher environment isolation
# 1. Check no cross-program contamination
ls -la ~/WSL/  # Separate distros per program
# 2. Verify proxy attribution
curl -s -H "X-Bug-Bounty: hackerone-testuser" http://httpbin.org/headers | jq '.headers."X-Bug-Bounty"'
# Should return "hackerone-testuser"

# 3. Verify evidence encryption
lsblk -f | grep -E '(crypto_LUKS|BitLocker)'
# 4. Check 2FA status on platforms (manual: account settings)

# Automated scope compliance check (pre-submit)
# Example: nuclei template to verify target in scope
# nuclei -t scope-check.yaml -target target.example.com
# scope-check.yaml contains allowlist from program policy
```

```python
# verify_report_quality.py — Pre-submission report validation
import json
import sys

REQUIRED_FIELDS = [
    "title", "summary", "severity", "cvss_score", "cvss_vector",
    "cwe", "affected_asset", "steps_to_reproduce", "impact",
    "poc_type", "poc_evidence", "remediation"
]

def validate_report(report_path: str) -> tuple[bool, list[str]]:
    with open(report_path) as f:
        report = json.load(f)
    
    missing = [field for field in REQUIRED_FIELDS if field not in report or not report[field]]
    return len(missing) == 0, missing

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 verify_report_quality.py <report.json>")
        sys.exit(1)
    
    valid, missing = validate_report(sys.argv[1])
    if valid:
        print("[+] Report passes quality checks")
        sys.exit(0)
    else:
        print(f"[!] Missing required fields: {missing}")
        sys.exit(1)
```

---

## 21. Chapter Summary

This chapter established the foundational knowledge for participating in bug bounty programs effectively and safely. We covered the ecosystem architecture (program owners, platforms, researchers), the critical distinctions between bug bounties, VDPs, and penetration tests, and the end-to-end researcher journey from registration through coordinated disclosure. Key technical elements include scope parsing, severity classification, report writing standards, and operational security practices. The dual-track perspective—researcher participation and program ownership—equips readers to engage from either side. Practical exercises build the muscle memory for platform navigation, scope analysis, and professional report construction. The next chapter (Chapter 17) deepens scope interpretation, rules of engagement, and exclusion handling.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What is the fundamental difference between a bug bounty program and a vulnerability disclosure program (VDP)?**  
   *Answer*: A bug bounty program offers monetary rewards for valid in-scope findings; a VDP provides safe harbor for coordinated disclosure but typically pays no bounty. Both offer legal protection for authorized testing.

2. **Q: Under first-come, first-served (FCFS) duplicate policy, what determines which researcher receives the bounty?**  
   *Answer*: The timestamp of the first *valid* (reproducible, in-scope, sufficient detail) report submission. Incomplete or non-reproducible reports do not "claim" the vulnerability.

3. **Q: Why is testing an out-of-scope asset dangerous even if you find a critical vulnerability?**  
   *Answer*: It voids safe harbor protection. The researcher has no authorization for that asset, exposing them to CFAA/Computer Misuse Act liability, and the program is not obligated to pay or protect them.

4. **Q: What are the three essential components of a minimal reproducible proof-of-concept for a web vulnerability report?**  
   *Answer*: (1) Exact HTTP request (cURL/raw) that triggers the issue, (2) Expected vs. actual response demonstrating the vulnerability, (3) Environment details (browser, OS, proxy, authentication state).

5. **Q: When should a researcher use a platform's proxy/VPN versus their own infrastructure?**  
   *Answer*: Use the platform proxy when the program requires attribution headers or IP allowlisting. Use your own infrastructure (with proper `X-Bug-Bounty` header) for general testing to avoid platform proxy limitations (rate limits, geographic restrictions, certificate pinning issues).

---

## 23. Practical Assignments

1. **Assignment 16.1**: Build a "Bug Bounty Dashboard" — a local web app (or Markdown + scripts) that tracks your program enrollments, scope assets, submission history, payouts, and disclosure deadlines. Include: program comparison matrix, asset inventory per program, report status tracker, and retest calendar. Automate scope fetching via platform APIs where available.

2. **Assignment 16.2**: Complete the "Bugcrowd University" or "Hacker101" curriculum (free online). Document each module's key takeaways and map them to chapters in this book (e.g., "Hacker101: XSS" → Chapter 28). Submit a summary linking learning objectives to book content.

3. **Assignment 16.3**: Select a public program with recent Hacktivity. Analyze the last 20 disclosed reports: categorize by vulnerability type, severity, asset type, and time-to-triage. Write a 2-page analysis: "What this program rewards, and how to optimize research for it." Present findings in a format suitable for sharing with a research team.

---

## 24. References

- HackerOne. (2024). *Hacker Guidelines and Code of Conduct*. https://www.hackerone.com/hacker-guidelines
- Bugcrowd. (2024). *Bugcrowd Code of Conduct and Submission Guidelines*. https://www.bugcrowd.com/code-of-conduct
- Intigriti. (2024). *Researcher Rules and Program Policy*. https://www.intigriti.com/researchers/rules
- YesWeHack. (2024). *Researcher Guidelines and OPSEC Recommendations*. https://www.yeswehack.com/guidelines
- Open Bug Bounty. (2024). *Coordinated Disclosure Policy (ISO 29147/30111 Aligned)*. https://www.openbugbounty.org/policy/
- International Organization for Standardization. (2018). *ISO/IEC 29147:2018 — Vulnerability Disclosure*.
- International Organization for Standardization. (2019). *ISO/IEC 30111:2019 — Vulnerability Handling Processes*.
- FIRST. (2024). *Common Vulnerability Scoring System v3.1 / v4.0*. https://www.first.org/cvss/
- MITRE. (2024). *Common Weakness Enumeration (CWE)*. https://cwe.mitre.org/
- CISA. (2020). *Binding Operational Directive 20-01: Develop and Publish a Vulnerability Disclosure Policy*. https://www.cisa.gov/bod-20-01
- Google. (2024). *Google Vulnerability Reward Program (VRP) Rules*. https://bughunters.google.com/rules
- Microsoft. (2024). *Microsoft Bug Bounty Programs*. https://www.microsoft.com/en-us/msrc/bounty
- OWASP. (2024). *Web Security Testing Guide (WSTG) v4.2*. https://owasp.org/www-project-web-security-testing-guide/