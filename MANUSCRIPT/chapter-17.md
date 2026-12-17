# Chapter 17: Scope, Rules of Engagement and Exclusions

## 1. Chapter Introduction

Scope and Rules of Engagement (RoE) form the legal and operational boundaries of every bug bounty engagement. A researcher's authorization to test extends only to what is explicitly defined in the program's scope document and governed by its RoE. Misinterpreting scope—whether by testing an excluded asset, exceeding rate limits, or using a prohibited technique—can result in report rejection, platform sanctions, or legal exposure. This chapter provides a systematic framework for interpreting scope definitions, understanding RoE constraints, and managing exclusions to ensure every testing activity remains authorized, defensible, and productive.

Building on the platform fundamentals from Chapter 16, this chapter focuses on the *operational* layer: how to read a scope document, map it to actionable targets, and maintain compliance throughout the research lifecycle. The skills here apply equally to Vulnerability Disclosure Programs (VDPs), private bug bounty programs, and hybrid models across HackerOne, Bugcrowd, Intigriti, YesWeHack, and Open Bug Bounty.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:
1. Parse and interpret scope definitions including wildcards, CIDR ranges, mobile applications, APIs, and third-party services.
2. Distinguish between explicit scope (in-scope assets) and implicit scope (assets reasonably inferred) while recognizing exclusion boundaries.
3. Apply Rules of Engagement: rate limits, prohibited techniques, data handling requirements, attribution rules, and safe harbor conditions.
4. Identify and manage scope creep—both accidental expansion and deliberate boundary testing—and document scope decisions for defensibility.
5. Build a personal Scope Interpretation Decision Tree and RoE Compliance Checklist for consistent, repeatable assessments.
6. Execute practical exercises validating scope against live programs using authorized tools and documentation.

---

## 3. Required Prerequisites

- Completion of Chapter 16 (Understanding Bug Bounty Programs): platform registration, KYC, program types, severity tiers, safe harbor, coordinated disclosure.
- Familiarity with HTTP/HTTPS (Chapters 4–5), web application architecture (Chapter 7), and browser DevTools (Chapter 15) for target enumeration.
- Active researcher account on at least one major platform (HackerOne, Bugcrowd, Intigriti, YesWeHack) with KYC completed.
- Understanding of CIDR notation, DNS wildcards, and mobile app bundle identifiers.
- Text editor and command-line tools (curl, jq, dig, nslookup) for scope validation.

---

## 4. Detailed Conceptual Explanation

### The Authorization Triangle

Every bug bounty engagement rests on three pillars that together define *authorization*:

```
┌─────────────────────────────────────────────────────────────┐
│                    AUTHORIZATION TRIANGLE                    │
├─────────────────────────────────────────────────────────────┤
│  SCOPE (What)     ROE (How)         SAFE HARBOR (Protection)│
│  ─────────────    ──────────        ──────────────────────  │
│  • Domains/IPs    • Rate limits     • Legal protection for  │
│  • Wildcards      • Prohibited      │   good-faith testing  │
│  • CIDR ranges    │   techniques    • Platform mediation    │
│  • Mobile apps    • Data handling   • Disclosure timeline   │
│  • APIs           • Attribution     • Good faith standard   │
│  • Exclusions     • Testing windows │   (not negligence)    │
└─────────────────────────────────────────────────────────────┘
```

**Scope** defines *what* you may test. **RoE** defines *how* you may test it. **Safe Harbor** defines the *legal protection* you retain when operating within both. All three must align; a gap in any one invalidates authorization for that activity.

### Explicit vs. Implicit Scope

**Explicit Scope** is what the program *literally lists*: `*.example.com`, `192.0.2.0/24`, `com.example.app` (iOS), `com.example.app` (Android), `api.example.com/v2/*`. These are unambiguous inclusions.

**Implicit Scope** is what a reasonable researcher would infer as included based on the program's business context, but which is *not* explicitly listed. Examples:
- A wildcard `*.example.com` implies `staging.example.com`, `dev.example.com`, `api.example.com` unless explicitly excluded.
- A main domain `example.com` often implies its primary web application, but *not* necessarily its email infrastructure (`mail.example.com`), CDN (`cdn.example.com`), or third-party SaaS integrations (`example.slack.com`, `example.zendesk.com`).

**Critical Rule**: *Never assume implicit scope.* If an asset is not explicitly listed and not covered by an explicit wildcard/CIDR, it is **out of scope** unless you obtain written clarification from the program. Document your reasoning if you test an implicit asset; be prepared to justify it during triage.

### Exclusions: Hard Boundaries

Exclusions are explicitly *out-of-scope* assets or activities. They override any wildcard or implicit inclusion. Common exclusion categories:

| Exclusion Type | Examples | Rationale |
|----------------|----------|-----------|
| **Third-party services** | `*.cloudflare.com`, `*.amazonaws.com`, `example.atlassian.net` | Not owned/controlled by program |
| **Non-production** | `staging.example.com`, `dev.example.com`, `test.example.com` | May lack monitoring; testing disrupts dev |
| **Specific subdomains** | `blog.example.com`, `careers.example.com`, `status.example.com` | Low risk; managed by vendors |
| **Physical/social** | Offices, employees, phishing, social engineering | Safety; legal; brand protection |
| **Techniques** | DoS, brute force, automated scanning > X req/s, fuzzing | Service availability; resource protection |
| **Data actions** | Account takeover, data exfiltration, privilege escalation | Privacy; compliance; user trust |
| **Mobile-specific** | Jailbreak detection bypass, certificate pinning bypass | Anti-tamper; DRM; store policy |

**Explicit Exclusion Syntax**: Programs use `!` prefix or `exclude:` blocks:
```
*.example.com
!staging.example.com
!*.internal.example.com
192.0.2.0/24
exclude: 192.0.2.100-192.0.2.200
```

### Wildcard and CIDR Interpretation

| Pattern | Covers | Does Not Cover |
|---------|--------|----------------|
| `*.example.com` | `api.example.com`, `app.example.com`, `www.example.com` | `example.com` (apex), `sub.sub.example.com` (two levels) |
| `*.*.example.com` | `staging.api.example.com`, `dev.app.example.com` | `example.com`, `api.example.com` (single level) |
| `example.com` | Apex domain only | All subdomains |
| `*.example.com, example.com` | Apex + all first-level subdomains | Second-level subdomains |
| `192.0.2.0/24` | 192.0.2.0 – 192.0.2.255 | 192.0.3.0/24, 198.51.100.0/24 |
| `192.0.2.0/25` | 192.0.2.0 – 192.0.2.127 | Upper half of /24 |

**Mobile App Scope**: Identified by bundle ID (iOS: `com.example.app`, Android: `com.example.app`). Scope may specify:
- Specific versions: `com.example.app v3.2.1+`
- Platforms: iOS only, Android only, or both
- Build types: Production only (exclude TestFlight, internal builds)

**API Scope**: Defined by base path and version: `api.example.com/v2/*`, `api.example.com/graphql`. May include/exclude specific endpoints: `include: /v2/users/*`, `exclude: /v2/admin/*`.

### Rules of Engagement (RoE) Deep Dive

RoE are the *operational constraints* on your testing. Violating RoE—even within scope—voids safe harbor.

#### Rate Limits
| Limit Type | Typical Values | Enforcement |
|------------|----------------|-------------|
| **Requests/second** | 5–30 req/s (varies by program) | WAF/rate limiter returns 429 |
| **Concurrent connections** | 10–50 | Connection drops |
| **Daily/hourly quota** | 10,000–100,000 req/day | API key throttle |
| **Burst allowance** | 2× sustained for 10–30s | Token bucket |

**Compliance**: Use tools with built-in throttling (ffuf `-rate`, nuclei `-rate-limit`, Burp Suite throttle). Monitor response headers: `X-RateLimit-Limit`, `X-RateLimit-Remaining`, `Retry-After`.

#### Prohibited Techniques
| Technique | Why Prohibited | Alternative |
|-----------|----------------|-------------|
| **DoS/stress testing** | Service disruption | Load testing in staging (if in scope) |
| **Brute force / credential stuffing** | Account lockout; credential exposure | Password policy review (if authorized) |
| **Automated scanning > rate limit** | WAF evasion; resource exhaustion | Manual testing + targeted automation |
| **Social engineering / phishing** | Human risk; legal; brand damage | Report phishing vectors as info disclosure |
| **Physical testing** | Safety; trespassing | Not applicable to remote programs |
| **Malware upload / persistence** | Destructive; legal exposure | File upload validation (benign files only) |
| **Third-party service testing** | No authorization | Report via third party's own VDP |

#### Data Handling Requirements
- **No exfiltration**: Do not download, store, or transmit PII, credentials, tokens, or business data beyond what is needed for the proof-of-concept.
- **Minimal PoC**: Capture only what demonstrates the vulnerability (e.g., one record, not the full database).
- **Immediate deletion**: Delete any sensitive data captured during testing within 24 hours or per program policy.
- **No sharing**: Do not share PoC data with other researchers, on public channels, or in unencrypted reports.

#### Attribution Rules
- **Single identity**: Test under one platform account; do not use multiple accounts to bypass rate limits or duplicate checks.
- **No anonymization**: Do not use Tor, VPNs, or proxy chains that obscure attribution unless explicitly permitted (rare).
- **User-Agent**: Include platform identifier (e.g., `BugBounty-HackerOne/1.0`) if requested; otherwise use a standard browser UA.
- **Source IP**: Test from a consistent, identifiable IP range. Document if using cloud instances.

#### Testing Windows
Some programs restrict testing to:
- Business hours (e.g., Mon–Fri 9 AM–5 PM UTC)
- Specific maintenance windows
- Exclusion during major releases/incidents
- **Always check** the program policy page for temporal restrictions before launching intensive tests.

### Scope Creep: Recognition and Prevention

**Scope creep** occurs when a researcher—intentionally or accidentally—expands testing beyond authorized boundaries.

| Creep Type | Trigger | Prevention |
|------------|---------|------------|
| **Wildcard overreach** | `*.example.com` → testing `vpn.example.com` (excluded) | Maintain exclusion list; verify each subdomain |
| **CIDR drift** | `192.0.2.0/24` → scanning `192.0.3.0/24` | Use CIDR calculator; lock target list |
| **Pivot escalation** | Compromise in-scope host → pivot to out-of-scope | Stop at trust boundary; report pivot vector only |
| **Technique escalation** | XSS found → test for RCE via same vector | Stay within technique RoE; report escalation path only |
| **Data escalation** | IDOR found → enumerate all records | Stop at first proof; report enumeration risk |

**Documentation Defense**: Maintain a Scope Decision Log (see Section 12) recording:
- Date/time
- Target tested
- Scope basis (explicit line, wildcard, CIDR)
- RoE constraints applied
- Decision: proceed / defer / exclude

---

## 5. Technical Architecture

```mermaid
flowchart TD
    A[Program Policy Page] --> B{Scope Parser}
    B --> C[Explicit Inclusions]
    B --> D[Wildcards/CIDRs]
    B --> E[Mobile Apps]
    B --> F[APIs]
    B --> G[Explicit Exclusions]
    
    C --> H[Target Enumeration Engine]
    D --> H
    E --> H
    F --> H
    G --> I[Exclusion Filter]
    
    H --> I
    I --> J[Validated Target List]
    
    J --> K{RoE Validator}
    K --> L[Rate Limit Config]
    K --> M[Prohibited Techniques]
    K --> N[Data Handling Rules]
    K --> O[Attribution Config]
    K --> P[Testing Windows]
    
    L --> Q[Compliant Test Plan]
    M --> Q
    N --> Q
    O --> Q
    P --> Q
    
    Q --> R[Scope Decision Log]
    R --> S[Testing Execution]
    S --> T[Evidence Collection]
    T --> U[Report Drafting]
    U --> V[Scope Compliance Attestation]
    
    style A fill:#69f,stroke:#333
    style B fill:#f96,stroke:#333
    style I fill:#f66,stroke:#333
    style K fill:#f96,stroke:#333
    style Q fill:#9f9,stroke:#333
    style V fill:#6f6,stroke:#333
```

**Figure 17.1:** *Scope Interpretation Decision Tree.* Shows the flow from program policy through scope parsing (explicit inclusions, wildcards/CIDRs, mobile apps, APIs), exclusion filtering, RoE validation (rate limits, prohibited techniques, data handling, attribution, testing windows), compliant test plan generation, scope decision logging, and final testing execution with scope compliance attestation. Red highlights exclusion filtering; orange highlights RoE validation; green highlights compliant outputs.

---

## 6. Internal Working Mechanism

### Scope Resolution Algorithm

When a program publishes scope, the effective target set is computed as:

```
EFFECTIVE_TARGETS = (EXPLICIT_INCLUSIONS ∪ WILDCARD_EXPANSION ∪ CIDR_EXPANSION ∪ MOBILE_APPS ∪ API_ENDPOINTS)
                  \ EXPLICIT_EXCLUSIONS
                  \ IMPLICIT_EXCLUSIONS (third-party, non-prod if policy states)
```

**Wildcard Expansion**:
- `*.example.com` → all first-level subdomains discoverable via DNS enumeration (crt.sh, subfinder, Amass)
- Expansion is *discovery-time*: you only test what resolves at test time
- New subdomains appearing after scope publication are covered if they match the pattern

**CIDR Expansion**:
- `192.0.2.0/24` → 256 IPv4 addresses
- Validate ownership via WHOIS, RPKI, or program confirmation before scanning
- Cloud provider ranges (AWS, GCP, Azure) often require explicit inclusion; default to excluded

**Mobile App Resolution**:
- Bundle ID → App Store/Play Store lookup → current production version
- Download IPA/APK → static analysis (MobSF, jadx, ghidra) → endpoint extraction
- Only test endpoints the *app itself* communicates with (not backend admin APIs unless in scope)

**API Endpoint Resolution**:
- Base path + OpenAPI/Swagger spec (if public) → endpoint enumeration
- GraphQL introspection (if enabled and in scope) → schema mapping
- Exclude deprecated versions unless explicitly included

### RoE Compliance Engine

Before each test action, the researcher (or automation) must validate:

```
ALLOW(action) = 
    target ∈ EFFECTIVE_TARGETS
    AND technique ∉ PROHIBITED_TECHNIQUES
    AND current_rate < RATE_LIMIT
    AND current_time ∈ TESTING_WINDOWS
    AND attribution_config == VALID
    AND data_handling_plan == APPROVED
```

This is a **continuous** check, not a one-time gate. Rate limits are dynamic; testing windows change; new exclusions may be added mid-engagement.

### Exclusion Precedence

Exclusions follow **most-specific-match wins**:
1. Exact match (FQDN, IP, bundle ID) → highest precedence
2. Wildcard match (`*.internal.example.com`) → medium
3. CIDR match → medium
4. Category exclusion (`exclude: all staging`) → policy-dependent

If a target matches both an inclusion and an exclusion, **exclusion wins**. Document the conflict and seek clarification.

---

## 7. Important Terminology

- **Scope** — The defined set of assets (domains, IPs, mobile apps, APIs) and vulnerabilities a researcher is authorized to test. Introduced: Chapter 16; Detailed: Chapter 17.
- **Rules of Engagement (RoE)** — Operational constraints governing how testing may be conducted: rate limits, prohibited techniques, data handling, attribution, testing windows. Introduced: Chapter 16; Detailed: Chapter 17.
- **Explicit Scope** — Assets literally listed in the program policy (domains, IPs, wildcards, CIDRs, bundle IDs, API paths). Introduced: Chapter 17.
- **Implicit Scope** — Assets a reasonable researcher might infer as included based on business context, but not explicitly listed. Requires written clarification to test safely. Introduced: Chapter 17.
- **Exclusion** — An asset or activity explicitly declared out of scope, overriding any wildcard or implicit inclusion. Introduced: Chapter 16; Detailed: Chapter 17.
- **Wildcard Scope** — A scope pattern using `*` to match subdomains (e.g., `*.example.com` matches `api.example.com` but not `example.com` or `sub.api.example.com`). Introduced: Chapter 17.
- **CIDR Scope** — A scope definition using Classless Inter-Domain Routing notation (e.g., `192.0.2.0/24`) to specify IP address ranges. Introduced: Chapter 17.
- **Scope Creep** — The gradual or accidental expansion of testing beyond authorized boundaries, whether through wildcard overreach, CIDR drift, pivot escalation, or technique escalation. Introduced: Chapter 17.
- **Scope Interpretation** — The process of resolving a program's scope policy into a concrete, testable target list while respecting exclusions and RoE. Introduced: Chapter 17.
- **Rate Limit (RoE)** — A constraint on request frequency (req/s), concurrency, or volume (req/day) imposed by the program to protect service availability. Introduced: Chapter 17.
- **Safe Harbor** — Legal protection for good-faith security testing conducted within scope and RoE, shielding researchers from liability under laws like CFAA, DMCA 1201, and platform terms. Introduced: Chapter 16; Reinforced: Chapter 17.
- **Attribution (RoE)** — Requirements for identifying the researcher's traffic: consistent source IP, platform User-Agent, single account, no anonymization proxies. Introduced: Chapter 17.
- **Scope Decision Log** — A dated, structured record of each target tested, the scope basis for inclusion, RoE constraints applied, and the proceed/defer/exclude decision. Introduced: Chapter 17.

---

## 8. Relevant Protocols and Standards

- **RFC 4632**: Classless Inter-Domain Routing (CIDR) — IP range notation standard.
- **RFC 6125**: Representation and Verification of Domain-Based Application Service Identity — Wildcard certificate validation.
- **OWASP WSTG v4.2**: *Information Gathering* (WSTG-INFO-01 to WSTG-INFO-10) — Authorized reconnaissance techniques.
- **OWASP ASVS v4.0.3**: *V1 Architecture*, *V4 Access Control*, *V13 API* — Verification requirements mapping to scope.
- **NIST SP 800-115**: *Technical Guide to Information Security Testing and Assessment* — Rules of engagement framework.
- **FIRST PSIRT Services Framework**: Coordinated vulnerability disclosure — Safe harbor and disclosure timelines.
- **HackerOne / Bugcrowd / Intigriti / YesWeHack Program Policy Templates**: Platform-specific scope and RoE schemas.
- **CISA Binding Operational Directive 22-01**: Vulnerability disclosure policy for US federal agencies — Scope/RoE model for government VDPs.
- **ISO/IEC 29147**: *Vulnerability Disclosure* — International standard for disclosure processes including scope.

---

## 9. Security Implications

### Scope Violation Consequences

| Violation | Platform Consequence | Legal Risk | Reputation Impact |
|-----------|---------------------|------------|-------------------|
| Testing excluded asset | Report rejected; warning | CFAA violation (unauthorized access) | Platform ban; community distrust |
| Exceeding rate limits | Temporary block; warning | Contract breach (ToS) | Reduced program access |
| Using prohibited technique | Report rejected; suspension | CFAA; state anti-hacking laws | Permanent platform ban |
| Data exfiltration | Permanent ban; law enforcement referral | CFAA; GDPR/CCPA; trade secrets | Career-ending |
| Scope creep (unintentional) | Report rejected; education | Potential CFAA if reckless | Warning; mentorship required |
| Attribution evasion (VPN/Tor) | Immediate suspension | Obstruction; CFAA enhancement | Permanent ban |

**Key Principle**: *Authorization is binary.* You are either fully within scope+RoE (safe harbor applies) or you are not (no protection). There is no "partial authorization."

### Exclusion Bypass Risks

Researchers sometimes attempt to bypass exclusions via:
- **Subdomain enumeration on excluded domains**: `excluded.example.com` → `test.excluded.example.com` — still excluded.
- **IP pivot**: Compromise in-scope host → scan excluded CIDR from inside — pivot is unauthorized.
- **Third-party confusion**: `example.zendesk.com` looks like `example.com` — but Zendesk owns it; test via Zendesk's VDP.
- **Wildcard stretching**: `*.example.com` → `anything.example.com.attacker.com` — not a subdomain; DNS delegation trick.

**Mitigation**: Treat every exclusion as a hard stop. If you discover a potential issue on an excluded asset, *stop testing*, document the finding, and report it through the asset owner's own VDP (if any) or the program's triage team for forwarding.

### RoE as a Defense

Strict RoE compliance is your **primary legal defense**. If challenged:
1. Show your Scope Decision Log (contemporaneous records).
2. Demonstrate rate limiting in tool configs (ffuf `-rate`, nuclei `-rate-limit`).
3. Prove attribution compliance (consistent IP, platform UA, single account).
4. Present minimal PoC (no data exfiltration).
5. Reference program policy version tested against (URL + access date).

---

## 10. Real-World Industry Context

### Platform-Specific Scope/RoE Patterns

| Platform | Scope Format | RoE Enforcement | Notable Features |
|----------|--------------|-----------------|------------------|
| **HackerOne** | Structured YAML/JSON; asset table | Automated rate limit headers; 429 responses | `structured_scope` API; asset tagging; retesting workflow |
| **Bugcrowd** | Markdown table; CIDR/wildcard support | Crowdcontrol rate limiting; burst detection | `target_groups`; researcher tiers affect limits |
| **Intigriti** | Program page + API; GraphQL schema for scope | Challenge-based rate limits; challenge page | `challenge` model; hybrid VDP/bounty |
| **YesWeHack** | JSON scope; yeswehack.com/api | Strict attribution; IP allowlisting | European focus; GDPR-aligned data handling |
| **Open Bug Bounty** | Simple domain list; no CIDR/wildcard | Community moderation; no automated enforcement | Public VDP only; no private programs |

### Enterprise VDP Patterns

- **Google VRP**: `*.google.com` with extensive exclusions (Blogger, Sites, third-party). Rate limit: 10 req/s. Prohibits automated scanning without approval.
- **Microsoft Bounty**: Structured scope per product (Azure, Office, Windows). Separate RoE per program. Requires MSA account linkage.
- **Meta (Facebook) Bug Bounty**: `*.facebook.com`, `*.fb.com`, `*.instagram.com` with product-specific exclusions. Strict data handling: no account takeover demonstration.
- **Apple Security Bounty**: iOS/macOS/tvOS/watchOS binaries; network services. No web scope. Requires Apple Developer account for some categories.

### Industry Trends

1. **Structured Scope APIs**: Platforms moving from Markdown to machine-readable scope (HackerOne `structured_scope`, Bugcrowd API v4). Enables automated target validation.
2. **Dynamic Rate Limits**: Limits adjust based on researcher tier, program load, time of day. Requires real-time header parsing.
3. **RoE-as-Code**: Programs publishing RoE in OpenAPI/JSON for CI/CD integration (e.g., `rate_limit: 10`, `prohibited: ["sqlmap", "nmap -sS"]`).
4. **Scope Versioning**: Programs versioning scope documents; researchers must attest to tested version. Prevents "scope changed after I tested" disputes.
5. **Attestation Requirements**: Some programs now require signed scope compliance attestation with each submission.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
flowchart TD
    START([New Target Identified]) --> PARSE{Parse Scope Policy}
    PARSE --> EXPLICIT[Explicit Inclusion Match?]
    EXPLICIT -->|Yes| WILDCARD{Wildcard/CIDR Match?}
    EXPLICIT -->|No| EXCLUDED[EXCLUDED: Not in Scope]
    WILDCARD -->|Yes| EXCLUSION{Explicit Exclusion Match?}
    WILDCARD -->|No| EXCLUDED
    EXCLUSION -->|Yes| EXCLUDED
    EXCLUSION -->|No| ROE{RoE Compliant?}
    ROE -->|Rate Limit OK| TECHNIQUE{Technique Allowed?}
    ROE -->|Rate Limit Exceeded| THROTTLE[Throttle / Wait]
    THROTTLE --> ROE
    TECHNIQUE -->|Yes| DATA{Data Handling OK?}
    TECHNIQUE -->|No| PROHIBITED[PROHIBITED: Technique Violation]
    DATA -->|Yes| ATTRIBUTION{Attribution Valid?}
    DATA -->|No| DATA_VIOLATION[VIOLATION: Data Handling]
    ATTRIBUTION -->|Yes| WINDOW{In Testing Window?}
    ATTRIBUTION -->|No| ATTR_VIOLATION[VIOLATION: Attribution]
    WINDOW -->|Yes| LOG[Log Decision: PROCEED]
    WINDOW -->|No| WINDOW_VIOLATION[VIOLATION: Time Window]
    LOG --> TEST[Execute Test]
    TEST --> EVIDENCE[Collect Minimal Evidence]
    EVIDENCE --> REPORT[Draft Report]
    REPORT --> ATTEST[Scope Compliance Attestation]
    ATTEST --> SUBMIT[Submit via Platform]
    
    style EXCLUDED fill:#f66,stroke:#333
    style PROHIBITED fill:#f66,stroke:#333
    style DATA_VIOLATION fill:#f66,stroke:#333
    style ATTR_VIOLATION fill:#f66,stroke:#333
    style WINDOW_VIOLATION fill:#f66,stroke:#333
    style THROTTLE fill:#ff9,stroke:#333
    style LOG fill:#9f9,stroke:#333
    style TEST fill:#9f9,stroke:#333
    style ATTEST fill:#6f6,stroke:#333
```

**Figure 17.2:** *RoE Compliance Checklist Decision Flow.* A step-by-step decision tree for every target: explicit inclusion check → wildcard/CIDR expansion → exclusion filter → rate limit validation → technique allowance → data handling compliance → attribution validation → testing window check → decision log → test execution → evidence collection → report drafting → scope compliance attestation. Red nodes = hard stops (excluded/prohibited); Yellow = conditional delay (throttle); Green = approved path.

---

## 12. Source-Code Examples Where Appropriate

### Example 17.1: Scope Parser and Target Validator (Python)

```python
#!/usr/bin/env python3
# scope_validator.py
# Parses program scope (HackerOne structured_scope JSON) and validates targets
# Usage: python3 scope_validator.py --scope scope.json --target api.example.com

import json
import ipaddress
import re
import argparse
import sys
from typing import List, Dict, Set, Tuple
from dataclasses import dataclass
from urllib.parse import urlparse

@dataclass
class ScopeRule:
    asset_type: str  # "URL", "WILDCARD", "CIDR", "MOBILE", "API"
    pattern: str
    is_exclusion: bool = False
    metadata: Dict = None

@dataclass
class ValidationResult:
    target: str
    allowed: bool
    reason: str
    matched_rules: List[ScopeRule]

def parse_hackerone_scope(scope_json: Dict) -> List[ScopeRule]:
    """Parse HackerOne structured_scope response into ScopeRule list."""
    rules = []
    for asset in scope_json.get("structured_scope", []):
        asset_type = asset.get("asset_type", "").upper()
        asset_identifier = asset.get("asset_identifier", "")
        eligible = asset.get("eligible_for_bounty", True)
        eligible_for_submission = asset.get("eligible_for_submission", True)
        
        is_exclusion = not (eligible and eligible_for_submission)
        
        if asset_type == "URL":
            rules.append(ScopeRule("URL", asset_identifier, is_exclusion, asset))
        elif asset_type == "WILDCARD":
            rules.append(ScopeRule("WILDCARD", asset_identifier, is_exclusion, asset))
        elif asset_type == "CIDR":
            rules.append(ScopeRule("CIDR", asset_identifier, is_exclusion, asset))
        elif asset_type == "MOBILE":
            rules.append(ScopeRule("MOBILE", asset_identifier, is_exclusion, asset))
        elif asset_type == "API":
            rules.append(ScopeRule("API", asset_identifier, is_exclusion, asset))
    return rules

def matches_wildcard(target: str, pattern: str) -> bool:
    """Check if target matches wildcard pattern (single-level * only)."""
    # Convert wildcard to regex: *.example.com → ^[^.]+\.example\.com$
    regex_pattern = re.escape(pattern).replace(r'\*', r'[^.]+')
    return bool(re.match(f'^{regex_pattern}$', target))

def matches_cidr(target: str, pattern: str) -> bool:
    """Check if target IP falls within CIDR range."""
    try:
        target_ip = ipaddress.ip_address(target)
        network = ipaddress.ip_network(pattern, strict=False)
        return target_ip in network
    except ValueError:
        return False  # target is not an IP

def validate_target(target: str, rules: List[ScopeRule]) -> ValidationResult:
    """Validate a single target against scope rules."""
    matched = []
    allowed = False
    reason = "No matching inclusion rule"
    
    # Parse target
    parsed = urlparse(target if "://" in target else f"http://{target}")
    hostname = parsed.hostname or target
    is_ip = False
    try:
        ipaddress.ip_address(hostname)
        is_ip = True
    except ValueError:
        pass
    
    # Check inclusions first
    for rule in rules:
        if rule.is_exclusion:
            continue
        match = False
        if rule.asset_type == "URL" and rule.pattern == hostname:
            match = True
        elif rule.asset_type == "WILDCARD" and matches_wildcard(hostname, rule.pattern):
            match = True
        elif rule.asset_type == "CIDR" and is_ip and matches_cidr(hostname, rule.pattern):
            match = True
        elif rule.asset_type == "MOBILE" and rule.pattern == hostname:  # bundle ID
            match = True
        elif rule.asset_type == "API" and hostname == rule.pattern.split("/")[0]:
            # API base path match
            match = True
        
        if match:
            matched.append(rule)
            allowed = True
            reason = f"Matched inclusion: {rule.asset_type} {rule.pattern}"
    
    if not allowed:
        return ValidationResult(target, False, reason, [])
    
    # Check exclusions (override inclusions)
    for rule in rules:
        if not rule.is_exclusion:
            continue
        match = False
        if rule.asset_type == "URL" and rule.pattern == hostname:
            match = True
        elif rule.asset_type == "WILDCARD" and matches_wildcard(hostname, rule.pattern):
            match = True
        elif rule.asset_type == "CIDR" and is_ip and matches_cidr(hostname, rule.pattern):
            match = True
        elif rule.asset_type == "MOBILE" and rule.pattern == hostname:
            match = True
        elif rule.asset_type == "API" and hostname == rule.pattern.split("/")[0]:
            match = True
        
        if match:
            return ValidationResult(target, False, 
                f"Explicitly excluded by: {rule.asset_type} {rule.pattern}", 
                matched + [rule])
    
    return ValidationResult(target, True, reason, matched)

def main():
    parser = argparse.ArgumentParser(description="Validate targets against bug bounty scope")
    parser.add_argument("--scope", required=True, help="Path to HackerOne structured_scope JSON")
    parser.add_argument("--target", help="Single target to validate")
    parser.add_argument("--targets-file", help="File with targets (one per line)")
    parser.add_argument("--output", choices=["json", "text"], default="text")
    args = parser.parse_args()
    
    with open(args.scope) as f:
        scope_data = json.load(f)
    
    rules = parse_hackerone_scope(scope_data)
    
    targets = []
    if args.target:
        targets.append(args.target)
    if args.targets_file:
        with open(args.targets_file) as f:
            targets.extend([line.strip() for line in f if line.strip()])
    
    if not targets:
        print("Error: No targets provided", file=sys.stderr)
        sys.exit(1)
    
    results = [validate_target(t, rules) for t in targets]
    
    if args.output == "json":
        print(json.dumps([{
            "target": r.target,
            "allowed": r.allowed,
            "reason": r.reason,
            "matched_rules": [{"type": m.asset_type, "pattern": m.pattern, "exclusion": m.is_exclusion} for m in r.matched_rules]
        } for r in results], indent=2))
    else:
        for r in results:
            status = "✓ ALLOWED" if r.allowed else "✗ DENIED"
            print(f"{status}: {r.target}")
            print(f"  Reason: {r.reason}")
            if r.matched_rules:
                for m in r.matched_rules:
                    tag = " (EXCLUSION)" if m.is_exclusion else ""
                    print(f"  Matched: {m.asset_type} {m.pattern}{tag}")
            print()

if __name__ == "__main__":
    main()
```

### Example 17.2: RoE-Compliant Rate-Limited Scanner Wrapper (Bash)

```bash
#!/usr/bin/env bash
# roe_scanner.sh
# Wrapper for nuclei/ffuf that enforces RoE rate limits and logs compliance
# Usage: ./roe_scanner.sh --tool nuclei --rate 10 --targets targets.txt --template cves/

set -euo pipefail

TOOL=""
RATE_LIMIT=10
TARGETS_FILE=""
TOOL_ARGS=()
LOG_FILE="roe_compliance_$(date +%Y%m%d-%H%M%S).log"
PROGRAM_NAME=""
SCOPE_VERSION=""

log() {
    echo "[$(date -u +'%Y-%m-%dT%H:%M:%SZ')] $*" | tee -a "$LOG_FILE"
}

log_decision() {
    local target="$1"
    local decision="$2"
    local reason="$3"
    echo "DECISION|${target}|${decision}|${reason}" >> "$LOG_FILE"
}

# Parse args
while [[ $# -gt 0 ]]; do
    case $1 in
        --tool) TOOL="$2"; shift 2 ;;
        --rate) RATE_LIMIT="$2"; shift 2 ;;
        --targets) TARGETS_FILE="$2"; shift 2 ;;
        --program) PROGRAM_NAME="$2"; shift 2 ;;
        --scope-version) SCOPE_VERSION="$2"; shift 2 ;;
        --) shift; TOOL_ARGS+=("$@"); break ;;
        *) TOOL_ARGS+=("$1"); shift ;;
    esac
done

if [[ -z "$TOOL" || -z "$TARGETS_FILE" ]]; then
    echo "Usage: $0 --tool <nuclei|ffuf> --rate <req/s> --targets <file> [--program <name>] [--scope-version <ver>] -- [tool args...]"
    exit 1
fi

log "RoE Scanner Session Started"
log "Tool: $TOOL"
log "Rate Limit: $RATE_LIMIT req/s"
log "Program: ${PROGRAM_NAME:-unknown}"
log "Scope Version: ${SCOPE_VERSION:-unknown}"
log "Targets File: $TARGETS_FILE"
log "Tool Args: ${TOOL_ARGS[*]}"

# Validate targets file exists
if [[ ! -f "$TARGETS_FILE" ]]; then
    log "ERROR: Targets file not found: $TARGETS_FILE"
    exit 1
fi

TARGET_COUNT=$(wc -l < "$TARGETS_FILE")
log "Target Count: $TARGET_COUNT"

# Run tool with rate limiting
case $TOOL in
    nuclei)
        # nuclei has built-in rate limiting
        log "Executing: nuclei -rate-limit $RATE_LIMIT -l $TARGETS_FILE ${TOOL_ARGS[*]}"
        nuclei -rate-limit "$RATE_LIMIT" -l "$TARGETS_FILE" "${TOOL_ARGS[@]}" 2>&1 | tee -a "$LOG_FILE"
        ;;
    ffuf)
        # ffuf rate limiting via -rate
        log "Executing: ffuf -rate $RATE_LIMIT -w $TARGETS_FILE ${TOOL_ARGS[*]}"
        ffuf -rate "$RATE_LIMIT" -w "$TARGETS_FILE" "${TOOL_ARGS[@]}" 2>&1 | tee -a "$LOG_FILE"
        ;;
    *)
        log "ERROR: Unsupported tool: $TOOL"
        exit 1
        ;;
esac

EXIT_CODE=${PIPESTATUS[0]}
log "Scanner exited with code: $EXIT_CODE"
log "RoE Compliance Log: $LOG_FILE"

# Generate compliance summary
ALLOWED=$(grep -c "^DECISION|.*|ALLOWED|" "$LOG_FILE" 2>/dev/null || echo 0)
DENIED=$(grep -c "^DECISION|.*|DENIED|" "$LOG_FILE" 2>/dev/null || echo 0)
log "Compliance Summary: $ALLOWED allowed, $DENIED denied decisions logged"

exit $EXIT_CODE
```

### Example 17.3: Scope Decision Log Template (Markdown/CSV)

```markdown
# Scope Decision Log — Program: Example Corp (HackerOne)
# Scope Version: 2024.12.17-v3 | Researcher: @researcher_handle
# Date Range: 2024-12-17 to 2024-12-20

| Date (UTC) | Target | Scope Basis | Rule Matched | Exclusion Check | RoE Check | Decision | Notes |
|------------|--------|-------------|--------------|-----------------|-----------|----------|-------|
| 2024-12-17 10:15 | api.example.com | Explicit inclusion | URL: api.example.com | No match | Rate: 5/s ✓, Tech: nuclei ✓, Attribution: ✓ | PROCEED | Primary API endpoint |
| 2024-12-17 10:20 | staging.example.com | Wildcard *.example.com | WILDCARD: *.example.com | EXCLUSION: !staging.example.com | N/A | DENIED | Explicitly excluded |
| 2024-12-17 10:25 | dev.api.example.com | Wildcard *.example.com | WILDCARD: *.example.com (2-level?) | No match | Rate: 5/s ✓ | DEFER | 2-level wildcard? Need clarification |
| 2024-12-17 11:00 | 192.0.2.50 | CIDR 192.0.2.0/24 | CIDR: 192.0.2.0/24 | No match | Rate: 5/s ✓ | PROCEED | Confirmed in CIDR |
| 2024-12-17 11:05 | 192.0.3.10 | CIDR 192.0.2.0/24 | No match | N/A | N/A | DENIED | Outside CIDR |
| 2024-12-17 14:30 | com.example.app (iOS) | Explicit mobile | MOBILE: com.example.app | No match | Rate: N/A, Tech: static ✓ | PROCEED | Production build v3.2.1 |
| 2024-12-18 09:00 | blog.example.com | Wildcard *.example.com | WILDCARD: *.example.com | EXCLUSION: !blog.example.com | N/A | DENIED | Vendor-managed (WordPress) |
```

```csv
# CSV format for tooling
date_utc,target,scope_basis,rule_matched,exclusion_check,roe_rate_ok,roe_tech_ok,roe_attribution_ok,decision,notes
2024-12-17T10:15:00Z,api.example.com,Explicit inclusion,URL: api.example.com,No match,true,true,true,PROCEED,"Primary API endpoint"
2024-12-17T10:20:00Z,staging.example.com,Wildcard *.example.com,WILDCARD: *.example.com,EXCLUSION: !staging.example.com,N/A,N/A,N/A,DENIED,"Explicitly excluded"
2024-12-17T10:25:00Z,dev.api.example.com,Wildcard *.example.com,WILDCARD: *.example.com (2-level),No match,true,N/A,N/A,DEFER,"2-level wildcard needs clarification"
```

---

## 13. Defensive Tool Installation and Configuration

### Scope Validation Tools

```bash
# subfinder - Subdomain enumeration (for wildcard expansion verification)
# ProjectDiscovery
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest

# Verify wildcard coverage
subfinder -d example.com -silent | wc -l
subfinder -d example.com -silent | grep -E '^(api|app|admin|dev|staging|test)\.' | sort -u

# nuclei - Template-based scanner with built-in rate limiting
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest

# nuclei rate limiting (RoE compliance)
nuclei -rate-limit 10 -l targets.txt -t cves/ -o results.json

# ffuf - Fast web fuzzer with rate limiting
go install -v github.com/ffuf/ffuf/v2@latest

# ffuf rate limiting
ffuf -rate 10 -w targets.txt -u "https://FUZZ.example.com" -o results.json

# cidr-cli - CIDR expansion and validation
pip install cidr-cli
cidr-expand 192.0.2.0/24 > cidr_targets.txt

# jq - JSON processing for HackerOne/Bugcrowd APIs
# Ubuntu/Debian/Kali
sudo apt install -y jq
# Windows
winget install -e --id jqlang.jq

# HackerOne CLI (h1) - Structured scope download
# Requires API token
pip install h1
h1 scope download --program example-corp --output scope.json
```

### Scope Decision Log Tooling

```bash
# Create log directory
mkdir -p ~/bugbounty/logs/$(date +%Y-%m)

# Template creation
cat > ~/bugbounty/templates/scope_decision_log.md << 'EOF'
# Scope Decision Log — Program: {{PROGRAM}}
# Scope Version: {{VERSION}} | Researcher: {{HANDLE}}
# Date Range: {{START}} to {{END}}

| Date (UTC) | Target | Scope Basis | Rule Matched | Exclusion Check | RoE Check | Decision | Notes |
|------------|--------|-------------|--------------|-----------------|-----------|----------|-------|
EOF

# Quick log entry function (add to ~/.bashrc or ~/.zshrc)
log_scope_decision() {
    local log_file="$1"
    local target="$2"
    local basis="$3"
    local rule="$4"
    local exclusion="$5"
    local decision="$6"
    local notes="$7"
    local roe_rate="${8:-✓}"
    local roe_tech="${9:-✓}"
    local roe_attr="${10:-✓}"
    
    local roe_check="Rate: $roe_rate, Tech: $roe_tech, Attr: $roe_attr"
    echo "| $(date -u +'%Y-%m-%d %H:%M') | $target | $basis | $rule | $exclusion | $roe_check | $decision | $notes |" >> "$log_file"
}
```

### RoE Compliance Monitoring

```bash
# Monitor rate limit headers in real-time
# Usage: curl -s -D - -o /dev/null https://api.example.com/endpoint | grep -i ratelimit

monitor_rate_limits() {
    local target="$1"
    local duration="${2:-60}"
    local interval="${3:-5}"
    
    echo "Monitoring rate limit headers for $target for ${duration}s..."
    local end=$((SECONDS + duration))
    while [[ $SECONDS -lt $end ]]; do
        curl -s -D - -o /dev/null "$target" 2>/dev/null | grep -iE 'ratelimit|retry-after|x-rate' | while read -r line; do
            echo "[$(date -u +'%H:%M:%S')] $line"
        done
        sleep "$interval"
    done
}

# Test rate limit boundary
test_rate_boundary() {
    local target="$1"
    local max_rate="${2:-10}"
    local test_duration="${3:-10}"
    
    echo "Testing rate limit boundary: $max_rate req/s for ${test_duration}s"
    for i in $(seq 1 $((max_rate * test_duration))); do
        curl -s -o /dev/null -w "%{http_code} " "$target" &
        if [[ $((i % max_rate)) -eq 0 ]]; then
            wait
            sleep 1
        fi
    done
    wait
    echo "Done. Check for 429 responses above."
}
```

---

## 14. Safe Practical Exercises

### Exercise 17.1: Scope Parsing and Target Validation
1. Obtain a program's structured scope (HackerOne API: `GET /programs/:handle/structured_scope` or Bugcrowd API).
2. Save as `scope.json`.
3. Run `scope_validator.py` (Example 17.1) against a list of candidate targets:
   ```bash
   # Generate candidate targets
   subfinder -d example.com -silent > candidates.txt
   echo "api.example.com" >> candidates.txt
   echo "staging.example.com" >> candidates.txt
   echo "192.0.2.50" >> candidates.txt
   echo "com.example.app" >> candidates.txt
   
   # Validate
   python3 scope_validator.py --scope scope.json --targets-file candidates.txt --output json > validation.json
   ```
4. Review `validation.json`: confirm allowed/denied decisions match your manual analysis.
5. Document any ambiguous cases (e.g., two-level wildcards) in your Scope Decision Log.

### Exercise 17.2: RoE-Compliant Scanning
1. Choose a program with published rate limits (e.g., 10 req/s).
2. Configure `roe_scanner.sh` (Example 17.2) with `--rate 10`.
3. Run a nuclei scan against validated in-scope targets:
   ```bash
   ./roe_scanner.sh --tool nuclei --rate 10 --targets in_scope.txt --program example-corp --scope-version 2024.12-v3 -- -t cves/ -severity critical,high
   ```
4. Review the compliance log (`roe_compliance_*.log`):
   - Verify `DECISION` entries show ALLOWED for all tested targets.
   - Confirm no 429 responses in nuclei output (or they were handled via retry).
   - Check that scan completed within testing windows (if specified).
5. Simulate a rate limit violation by running with `--rate 50` and observe 429 responses and log entries.

### Exercise 17.3: Exclusion Boundary Testing
1. Identify a program with explicit exclusions (e.g., `!staging.example.com`, `!blog.example.com`).
2. Attempt to enumerate subdomains of excluded domains:
   ```bash
   subfinder -d staging.example.com -silent
   ```
3. **Do not test** any discovered assets. Instead:
   - Document the exclusion boundary in your Scope Decision Log.
   - Verify that the exclusion is honored by your scope validator.
   - If you find a security issue on an excluded asset, report it via the asset owner's VDP (e.g., WordPress.com for `blog.example.com`).
4. Reflect: Why is testing excluded assets a safe harbor violation even if you "find something good"?

### Exercise 17.4: Mobile App Scope Verification
1. Select a program with mobile scope (bundle ID: `com.example.app`).
2. Download the production app from App Store / Play Store (or use provided TestFlight/Play Console link).
3. Extract endpoints:
   ```bash
   # iOS (requires macOS)
   # Download IPA → unzip → strings Payload/*.app/* | grep -Eo 'https?://[^/"]+' | sort -u
   
   # Android
   # apktool d app.apk
   # grep -rHo 'https?://[^/"]+' app/ | sort -u
   ```
4. Cross-reference extracted endpoints against program's API scope.
5. Document any endpoints *not* covered by API scope in your Scope Decision Log as DEFER pending clarification.

---

## 15. Expected Results

- **Exercise 17.1**: Validation output correctly classifies targets per explicit inclusions, wildcards, CIDRs, and exclusions. Ambiguous cases (multi-level wildcards, new subdomains) are flagged for clarification.
- **Exercise 17.2**: RoE-compliant scan completes without rate limit violations (no 429s, or automatic retry with backoff). Compliance log shows ALLOWED decisions for all targets, with rate/technique/attribution checks passing.
- **Exercise 17.3**: Exclusion boundaries are documented; no testing occurs on excluded assets. Researcher demonstrates understanding that exclusion = hard stop, not "test carefully."
- **Exercise 17.4**: Mobile app endpoints mapped to API scope; gaps identified and logged for program clarification. Only production build tested; TestFlight/internal builds excluded unless explicitly in scope.

---

## 16. Common Mistakes

- **Assuming wildcard covers apex**: `*.example.com` does **not** include `example.com`. Both must be listed.
- **Assuming wildcard covers all levels**: `*.example.com` matches `api.example.com` but **not** `dev.api.example.com` (two levels). Use `*.*.example.com` for two levels (if program supports it).
- **Scanning CIDR without ownership verification**: Cloud IP ranges change; always verify via WHOIS/RPKI or program confirmation.
- **Ignoring rate limits**: "It's just a few more requests" → 429 → WAF block → program complaint → platform warning.
- **Using VPN/Tor for "privacy"**: Violates attribution RoE; immediate suspension on most platforms.
- **Testing excluded third-party services**: `example.zendesk.com` is Zendesk's asset; report via Zendesk's VDP.
- **Data exfiltration in PoC**: Downloading full user table to prove IDOR → safe harbor voided; legal exposure.
- **Pivoting from in-scope to out-of-scope**: Compromise `api.example.com` (in scope) → scan `internal.example.com` (excluded) → unauthorized access.
- **Not logging scope decisions**: No contemporaneous record → cannot defend good faith if challenged.
- **Testing outside testing windows**: Weekend/holiday testing when program specifies business hours only.

---

## 17. Troubleshooting

| Issue / Symptom | Root Cause | Remediation |
|-----------------|------------|-------------|
| `scope_validator.py` returns DENIED for target I believe is in scope | Wildcard pattern mismatch (e.g., two-level subdomain) | Check wildcard level; request clarification; log as DEFER |
| Nuclei/ffuf returns 429 immediately | Rate limit too high for program RoE | Reduce `--rate-limit` / `-rate`; add `-retries` with backoff |
| Program rejects report: "Out of scope" | Target matched exclusion or not in explicit scope | Review Scope Decision Log; if error, appeal with evidence |
| "Attribution violation" warning from platform | VPN/proxy detected, or inconsistent User-Agent | Disable VPN; use standard browser UA; single account only |
| Mobile app endpoints not in API scope | App calls third-party APIs (analytics, crash reporting) | Filter to only program-owned domains; log third-party as excluded |
| CIDR target resolves to different owner | Cloud provider reassigned IP; stale scope | Verify via `whois` + `dig`; contact program for scope update |
| Testing window expired mid-scan | Program has temporal restrictions | Schedule scans within windows; use cron/at for automation |
| Scope changed after testing started | Program updated scope mid-engagement | Document scope version tested; appeal with version evidence |

---

## 18. Defensive Implementation

- **Automated Scope Validation Pipeline**: Integrate `scope_validator.py` into CI/CD for continuous target validation:
  ```yaml
  # .github/workflows/scope-validation.yml
  name: Scope Validation
  on: [push, schedule]
  jobs:
    validate:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        - name: Download Scope
          run: h1 scope download --program ${{ secrets.PROGRAM }} --output scope.json
        - name: Validate Targets
          run: python3 scope_validator.py --scope scope.json --targets-file targets.txt --output json
  ```

- **RoE Compliance Middleware**: Wrapper scripts (`roe_scanner.sh`) for all scanning tools enforcing rate limits, logging decisions, and generating attestation artifacts.

- **Scope Decision Log as Code**: Store logs in version control (private repo) with signed commits for non-repudiation:
  ```bash
  git add scope_decision_log.md
  git commit -S -m "Scope decisions for example-corp 2024-12-17"
  ```

- **Attribution Configuration Management**: Centralized proxy/profile configuration ensuring consistent IP, UA, and account across all tools:
  ```bash
  # ~/.bugbounty/profile
  export BUG_BOUNTY_IP="203.0.113.42"  # Static research IP
  export BUG_BOUNTY_UA="BugBounty-HackerOne/1.0 (+https://hackerone.com/@handle)"
  export BUG_BOUNTY_ACCOUNT="researcher_handle"
  ```

- **Automated Exclusion Monitoring**: Watch for scope changes via platform webhooks or scheduled API polls; alert on new exclusions affecting active targets.

---

## 19. Remediation Techniques

If you discover you have violated scope or RoE:

1. **Immediate Cessation**: Stop all testing on the affected target/program immediately.
2. **Self-Report**: Notify the program via platform messaging: "I inadvertently tested [target] which is [excluded/over rate limit]. Testing stopped. Logs attached."
3. **Preserve Logs**: Export tool logs, Scope Decision Log, network captures (pcap) showing the violation scope and duration.
4. **Delete Captured Data**: If any data was captured from the unauthorized target, delete it securely (`shred`, `srm`) and confirm deletion in writing to the program.
5. **Root Cause Analysis**: Document why the violation occurred (tool misconfig, misunderstanding, automation error) and corrective action.
6. **Platform Cooperation**: Work with platform triage on any sanctions; demonstrate remediation to minimize impact.
7. **Process Improvement**: Update your validation pipeline, RoE wrapper, or decision log template to prevent recurrence.

---

## 20. Security Verification

```bash
# Verify scope validator against known test cases
python3 -m pytest test_scope_validator.py -v

# Test cases (test_scope_validator.py)
def test_explicit_inclusion():
    rules = [ScopeRule("URL", "api.example.com")]
    assert validate_target("api.example.com", rules).allowed == True

def test_wildcard_single_level():
    rules = [ScopeRule("WILDCARD", "*.example.com")]
    assert validate_target("api.example.com", rules).allowed == True
    assert validate_target("example.com", rules).allowed == False
    assert validate_target("dev.api.example.com", rules).allowed == False

def test_exclusion_overrides_inclusion():
    rules = [
        ScopeRule("WILDCARD", "*.example.com"),
        ScopeRule("URL", "staging.example.com", is_exclusion=True)
    ]
    assert validate_target("staging.example.com", rules).allowed == False

def test_cidr_validation():
    rules = [ScopeRule("CIDR", "192.0.2.0/24")]
    assert validate_target("192.0.2.50", rules).allowed == True
    assert validate_target("192.0.3.50", rules).allowed == False

def test_rate_limit_compliance():
    # Run roe_scanner.sh with --rate 10 against test endpoint
    # Verify no 429 in output; log shows ALLOWED decisions
    pass
```

```bash
# Verify RoE wrapper compliance
./roe_scanner.sh --tool nuclei --rate 10 --targets test_targets.txt -- -t /dev/null -silent 2>&1 | grep -c "429"
# Should be 0 (or handled via retry)

# Verify attribution consistency
curl -s -H "User-Agent: BugBounty-HackerOne/1.0" https://httpbin.org/user-agent | jq -r '.user-agent'
# Should match configured UA
```

---

## 21. Chapter Summary

This chapter established a rigorous framework for interpreting bug bounty scope, applying Rules of Engagement, and managing exclusions. We covered the Authorization Triangle (Scope, RoE, Safe Harbor), explicit vs. implicit scope, wildcard and CIDR semantics, mobile and API scope, exclusion precedence, and the full RoE constraint set (rate limits, prohibited techniques, data handling, attribution, testing windows). The Scope Interpretation Decision Tree (Figure 17.1) and RoE Compliance Checklist (Figure 17.2) provide repeatable processes for every target decision. Practical tooling—`scope_validator.py`, `roe_scanner.sh`, and the Scope Decision Log template—enables automated validation and auditable compliance records. The chapter emphasizes that safe harbor protection is binary: full compliance or no protection. Researchers must treat every exclusion as a hard stop, log every scope decision contemporaneously, and automate RoE compliance rather than relying on manual discipline.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: A program's scope lists `*.example.com` and `example.com`. The exclusion list contains `!staging.example.com`. You discover `dev.staging.example.com` via subdomain enumeration. Is it in scope?**  
   *Answer*: **No**. The exclusion `!staging.example.com` explicitly removes `staging.example.com`. While `dev.staging.example.com` is a subdomain of `staging.example.com`, exclusions on a parent domain typically extend to its subdomains unless the program specifies otherwise. Treat it as excluded; seek clarification if needed.

2. **Q: You are testing an API at `api.example.com/v2/` (in scope). You discover an IDOR allowing access to `/v2/users/123/orders`. You enumerate 500 orders to prove impact. Is this a RoE violation?**  
   *Answer*: **Yes**. Data handling RoE typically requires minimal PoC (one record). Enumerating 500 records constitutes data exfiltration beyond what is needed for proof. Stop at the first record; report the enumeration risk as the vulnerability impact.

3. **Q: A program's RoE states "Rate limit: 10 requests/second." Your nuclei scan runs at 15 req/s but the target returns no 429 responses. Are you compliant?**  
   *Answer*: **No**. Compliance is defined by the *configured limit*, not the *enforced limit*. The absence of 429s may mean the WAF is misconfigured, the limit is burst-tolerant, or you're hitting a different edge node. You must configure your tools to respect the stated limit regardless of observed enforcement.

4. **Q: You find a vulnerability on `blog.example.com` which is explicitly excluded (`!blog.example.com`). The blog runs WordPress and you find an RCE via a plugin. What do you do?**  
   *Answer*: **Stop testing immediately**. Do not exploit, do not enumerate further. Document the finding in your Scope Decision Log as DENIED (excluded). Report the vulnerability via WordPress.com's VDP or Automattic's HackerOne program, referencing that you discovered it during authorized testing of `example.com` but the asset is excluded there.

5. **Q: A program uses a wildcard `*.example.com`. A new subdomain `new-feature.example.com` appears two weeks into your testing. Is it automatically in scope?**  
   *Answer*: **Yes**, if it resolves and matches the wildcard pattern at test time. Wildcard scope is evaluated at discovery time. However, verify it's not a third-party service (CNAME to `something.else.com`) and check for new exclusions added since you started. Log the discovery date and scope basis in your decision log.

---

## 23. Practical Assignments

1. **Assignment 17.1**: Select three active bug bounty programs (one each from HackerOne, Bugcrowd, Intigriti/YesWeHack). For each:
   - Download the structured scope via API.
   - Run `scope_validator.py` against a comprehensive target list (subfinder + CIDR expansion + mobile bundle IDs).
   - Produce a Scope Decision Log with at least 20 entries covering inclusions, exclusions, and ambiguous cases.
   - Identify 3 scope clarification questions per program and submit them via platform messaging.
   - Document responses and update your log.

2. **Assignment 17.2**: Build a personal RoE Compliance Dashboard:
   - Fork `roe_scanner.sh` and extend it to support multiple tools (nuclei, ffuf, dalfox, sqlmap).
   - Add real-time rate limit header parsing and automatic backoff.
   - Integrate with your Scope Decision Log (auto-log DECISION entries).
   - Generate a compliance attestation PDF at scan completion (program, scope version, date, tool configs, rate limits, zero violations).
   - Test against a program with known rate limits; verify zero 429s and complete attestation.

---

## 24. References

- HackerOne. (2024). *Program Policy: Structured Scope and Rules of Engagement*. https://docs.hackerone.com/
- Bugcrowd. (2024). *Researcher Resources: Scope, Rules of Engagement, and Safe Harbor*. https://docs.bugcrowd.com/
- Intigriti. (2024). *Program Guidelines: Scope Definition and Testing Rules*. https://docs.intigriti.com/
- YesWeHack. (2024). *Researcher Handbook: Scope and Rules of Engagement*. https://docs.yeswehack.com/
- Open Bug Bounty. (2024). *Platform Rules and Researcher Guidelines*. https://www.openbugbounty.org/rules/
- ProjectDiscovery. (2024). *nuclei Documentation: Rate Limiting and Scope*. https://nuclei.projectdiscovery.io/
- ProjectDiscovery. (2024). *subfinder Documentation*. https://github.com/projectdiscovery/subfinder
- FFUF. (2024). *Documentation: Rate Limiting and Recursion*. https://github.com/ffuf/ffuf
- OWASP. (2023). *Web Security Testing Guide v4.2*. WSTG-INFO-01 to WSTG-INFO-10.
- OWASP. (2023). *Application Security Verification Standard v4.0.3*.
- NIST. (2008). *Technical Guide to Information Security Testing and Assessment*. NIST SP 800-115.
- FIRST. (2021). *PSIRT Services Framework: Coordinated Vulnerability Disclosure*.
- CISA. (2022). *Binding Operational Directive 22-01: Vulnerability Disclosure Policy*.
- ISO/IEC. (2018). *ISO/IEC 29147: Information technology — Security techniques — Vulnerability disclosure*.
- Google. (2024). *Google Vulnerability Reward Program Rules*. https://bughunters.google.com/rules
- Microsoft. (2024). *Microsoft Bug Bounty Programs*. https://www.microsoft.com/en-us/msrc/bounty
- Meta. (2024). *Meta Bug Bounty Program Terms*. https://www.facebook.com/whitehat/
- Apple. (2024). *Apple Security Bounty*. https://developer.apple.com/security-bounty/