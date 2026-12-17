# Chapter 18: Application Attack Surface

## 1. Chapter Introduction

The attack surface of an application is the sum of all points where an attacker can attempt to enter, extract, or manipulate data. For bug bounty researchers, systematic attack surface mapping is the difference between scattered, low-impact findings and a coherent vulnerability narrative that demonstrates real business risk. This chapter provides a structured methodology for discovering, cataloging, and prioritizing every entry point in modern web applications—from traditional HTTP parameters and headers to modern API endpoints, WebSocket connections, file upload vectors, third-party integrations, and client-side attack surfaces.

Building on the scope interpretation skills from Chapter 17, this chapter focuses on the *what* of authorized testing: given a scope definition, how do you comprehensively enumerate every testable interface? The techniques here apply to web applications, SPAs, mobile backends, microservices architectures, and serverless functions—all within the defensive-only, authorized-testing framework established in prior chapters.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:
1. Define and classify attack surface categories: network, application, data, human, and supply chain.
2. Enumerate HTTP-based entry points: parameters (query, body, path), headers, cookies, and HTTP methods.
3. Map API attack surfaces: REST endpoints, GraphQL schemas, gRPC services, webhooks, and server-sent events.
4. Discover client-side attack surfaces: DOM sources/sinks, postMessage handlers, storage mechanisms, service workers, and WebAssembly modules.
5. Identify file upload and processing vectors: parsers, converters, metadata extractors, and async job queues.
6. Catalog third-party and supply chain surfaces: OAuth flows, SaaS integrations, CDN configurations, and dependency endpoints.
7. Prioritize attack surface areas by exploitability, impact, and coverage efficiency using a repeatable scoring model.
8. Execute practical exercises mapping attack surfaces against authorized targets using defensive tooling.

---

## 3. Required Prerequisites

- Completion of Chapters 16–17: Bug bounty platform fundamentals, scope interpretation, and RoE compliance.
- Familiarity with HTTP/HTTPS (Chapters 4–5), web application architecture (Chapter 7), browser DevTools (Chapter 15).
- Active researcher account with at least one program in scope for testing.
- Command-line tools: curl, jq, nuclei, ffuf, subfinder, katana, gau, waybackurls.
- Understanding of REST, GraphQL, WebSocket, and gRPC protocols.
- Text editor and spreadsheet application for attack surface catalogs.

---

## 4. Detailed Conceptual Explanation

### Attack Surface Taxonomy

An application's attack surface spans five dimensions. Each dimension requires distinct discovery techniques:

```
┌─────────────────────────────────────────────────────────────────────┐
│                   ATTACK SURFACE TAXONOMY                           │
├──────────────────┬──────────────────────────────────────────────────┤
│ NETWORK          │ Open ports, protocols, TLS config, load balancer │
│ SURFACE          │ rules, WAF bypass paths, internal service mesh   │
├──────────────────┼──────────────────────────────────────────────────┤
│ APPLICATION      │ HTTP params, headers, cookies, API endpoints,    │
│ SURFACE          │ WebSockets, GraphQL, gRPC, file uploads, jobs    │
├──────────────────┼──────────────────────────────────────────────────┤
│ DATA SURFACE     │ PII fields, secrets in responses, cacheable      │
│                  │ sensitive data, export APIs, backup endpoints    │
├──────────────────┼──────────────────────────────────────────────────┤
│ HUMAN SURFACE    │ Social engineering vectors, support channels,    │
│                  │ account recovery, admin impersonation paths      │
├──────────────────┼──────────────────────────────────────────────────┤
│ SUPPLY CHAIN     │ Third-party JS, OAuth providers, SaaS webhooks,  │
│ SURFACE          │ CI/CD artifacts, dependency confusion, npm/pypi  │
└──────────────────┴──────────────────────────────────────────────────┘
```

**Scope Boundary**: This chapter covers **Application Surface** and **Data Surface** discovery within authorized scope. Network surface mapping (port scanning, service enumeration) is only authorized when explicitly included in scope (CIDR ranges). Human surface testing (social engineering) is prohibited by virtually all bug bounty RoE. Supply chain surface analysis is covered in Chapter 58 (Supply Chain Security).

### Application Surface Categories

| Category | Vectors | Discovery Method |
|----------|---------|------------------|
| **HTTP Parameters** | Query string, POST body (form/JSON), path params, matrix params | Crawling, proxy history, OpenAPI specs, JS analysis |
| **HTTP Headers** | Standard (Host, Origin, Referer), Custom (X-*, Authorization), Security (CSP, HSTS) | Proxy inspection, header fuzzing, security header analysis |
| **Cookies** | Session, tracking, feature flags, JWT in cookie, SameSite/secure flags | DevTools Application panel, proxy, cookie jar export |
| **HTTP Methods** | GET, POST, PUT, PATCH, DELETE, OPTIONS, HEAD, TRACE, custom | OPTIONS requests, method fuzzing, WebDAV checks |
| **API Endpoints** | REST (/api/v1/users), GraphQL (/graphql), gRPC (protobuf), Webhooks (/webhook/*) | OpenAPI/Schema introspection, JS reverse engineering, crawl |
| **Real-time** | WebSocket (ws://, wss://), Server-Sent Events (EventSource), Socket.io, SignalR | JS analysis, network panel WS frames, protocol detection |
| **File Upload** | Direct upload, chunked upload, import/export, avatar, document | Form analysis, accepted MIME types, parser identification |
| **Async/Jobs** | Background jobs, webhook callbacks, polling endpoints, SSE streams | JS analysis, network polling patterns, queue endpoint discovery |
| **Client-Side** | DOM XSS sources/sinks, postMessage, localStorage, IndexedDB, SW, WASM | Static JS analysis, DevTools, CSP bypass enumeration |

### Data Surface Categories

| Category | Vectors | Risk |
|----------|---------|------|
| **PII Exposure** | Email, phone, address, SSN, DOB in responses | Privacy violation, regulatory |
| **Secrets Leakage** | API keys, tokens, JWTs, DB credentials in JS/HTML | Account takeover, lateral movement |
| **Cacheable Sensitive Data** | Authenticated responses with `Cache-Control: public` | Info disclosure via shared cache |
| **Export/Backup APIs** | `/export`, `/backup`, `/dump`, `/admin/export` | Mass data exfiltration |
| **Debug/Introspection** | `/actuator`, `/debug`, `/health`, `/metrics`, GraphQL introspection | Architecture disclosure |
| **Version/Build Info** | `X-Version`, `Server`, `/version`, `package.json` in webroot | Targeted exploit facilitation |

### Attack Surface Mapping Methodology

The mapping process follows a **layered enumeration** approach:

```
Layer 1: Passive Reconnaissance (Zero interaction with target)
  ├─ DNS enumeration (subfinder, amass, crt.sh)
  ├─ Certificate transparency logs
  ├─ Wayback Machine / Common Crawl / URLScan.io
  ├─ GitHub/GitLab code search (public repos)
  ├─ npm/pypi/maven dependency analysis
  └─ Technology fingerprinting (Wappalyzer, builtwith)

Layer 2: Active Crawling (Authorized, rate-limited)
  ├─ Katana / hakrawler / gau for URL discovery
  ├─ OpenAPI/Swagger schema download (if public)
  ├─ GraphQL introspection (if enabled and in scope)
  ├─ robots.txt, sitemap.xml, .well-known/*
  └─ JavaScript file download and static analysis

Layer 3: Interactive Enumeration (Authorized, authenticated)
  ├─ Authenticated crawl (Burp Suite, ZAP with session)
  ├─ API endpoint brute force (ffuf with wordlists)
  ├─ Parameter discovery (Param Miner, Arjun)
  ├─ Header/cookie fuzzing
  └─ File upload enumeration (accepted types, size limits)

Layer 4: Deep Analysis (Manual, hypothesis-driven)
  ├─ Business logic flow mapping
  ├─ State transition analysis
  ├─ Trust boundary identification
  ├─ Data flow tracing (source to sink)
  └─ Chained vulnerability hypothesis
```

### Prioritization Scoring Model

Not all attack surface is equal. Score each discovered vector:

```
PRIORITY = (EXPLOITABILITY × IMPACT × COVERAGE_GAIN) / EFFORT

EXPLOITABILITY (1–5):
  5 = Unauthenticated, public, known vuln class (e.g., SQLi in search)
  4 = Authenticated low-privilege, public endpoint
  3 = Authenticated, requires specific role/condition
  2 = Internal only, requires pivot/chain
  1 = Theoretical, no known exploit path

IMPACT (1–5):
  5 = RCE, full account takeover, mass data exfiltration
  4 = Privilege escalation, significant data access
  3 = IDOR, stored XSS, SSRF with internal access
  2 = Reflected XSS, info disclosure, DoS
  1 = Low-severity info disclosure, UI bug

COVERAGE_GAIN (1–3):
  3 = New attack surface class not previously tested
  2 = Extends coverage within known class
  1 = Redundant with existing coverage

EFFORT (1–5):
  5 = Trivial (single curl request)
  4 = Low (automated scan, minutes)
  3 = Medium (manual testing, hours)
  2 = High (complex chain, days)
  1 = Very high (requires special access, weeks)
```

**Example**: Unauthenticated `/api/v1/users` with IDOR → Exploitability 5, Impact 4, Coverage 3, Effort 5 = **12.0** (High priority)
**Example**: Authenticated GraphQL introspection → Exploitability 3, Impact 2, Coverage 2, Effort 3 = **4.0** (Medium priority)

---

## 5. Technical Architecture

```mermaid
flowchart TD
    A[Scope Definition] --> B{Asset Type}
    B -->|Web App| C[Passive Recon Layer]
    B -->|API| D[Schema Discovery]
    B -->|Mobile| E[Static Analysis]
    B -->|Cloud| F[Infrastructure Enum]
    
    C --> G[Katana/gau/hakrawler]
    C --> H[Wayback/URLScan/CommonCrawl]
    C --> I[JS File Download]
    C --> J[Tech Fingerprint]
    
    D --> K[OpenAPI/Swagger]
    D --> L[GraphQL Introspection]
    D --> M[gRPC Reflection]
    D --> N[Webhook Registry]
    
    E --> O[APK/IPA Download]
    E --> P[MobSF/jadx/ghidra]
    E --> Q[Endpoint Extraction]
    E --> R[Certificate Pinning Check]
    
    F --> S[Cloud Asset Enum]
    F --> T[Serverless Function Enum]
    F --> U[Container Registry Enum]
    F --> V[IaC State Analysis]
    
    G --> W[URL Corpus]
    H --> W
    I --> X[JS Analysis Engine]
    J --> Y[Tech Stack Profile]
    K --> Z[Endpoint Catalog]
    L --> Z
    M --> Z
    N --> Z
    O --> Q
    P --> Q
    Q --> Z
    R --> AA[Mobile Config]
    S --> AB[Cloud Asset List]
    T --> AB
    U --> AB
    V --> AB
    
    W --> AC[Parameter Discovery]
    X --> AC
    X --> AD[Source/Sink Mapping]
    Y --> AE[Tech-Specific Checks]
    Z --> AF[API Surface Map]
    AA --> AF
    AB --> AG[Infra Surface Map]
    
    AC --> AH[Unified Attack Surface Catalog]
    AD --> AH
    AE --> AH
    AF --> AH
    AG --> AH
    
    AH --> AI[Prioritization Engine]
    AI --> AJ[Scored Target List]
    AJ --> AK[Test Plan Generation]
    AK --> AL[RoE-Compliant Execution]
    
    style A fill:#69f,stroke:#333
    style AI fill:#f96,stroke:#333
    style AH fill:#9f9,stroke:#333
    style AK fill:#6f6,stroke:#333
```

**Figure 18.1:** *Attack Surface Mapping Architecture.* Shows the layered enumeration flow from scope definition through asset-type-specific discovery (web app passive recon, API schema discovery, mobile static analysis, cloud infrastructure enumeration), unified catalog construction, prioritization scoring, and RoE-compliant test plan generation. Blue = input/scope; Orange = processing/analysis; Green = output/actionable artifacts.

---

## 6. Internal Working Mechanism

### URL Corpus Construction

The foundation of attack surface mapping is a **deduplicated, normalized URL corpus** with rich metadata:

```python
# Internal representation (conceptual)
@dataclass
class DiscoveredEndpoint:
    url: str                           # Normalized URL
    method: str                        # HTTP method(s) observed
    source: str                        # "crawl", "wayback", "js", "schema", "brute"
    parameters: Dict[str, ParamInfo]   # Query, body, path, header params
    headers: Dict[str, str]            # Request/response headers observed
    auth_required: bool                # Observed auth challenge
    status_codes: List[int]            # Observed responses
    tech_stack: List[str]              # Inferred from headers/body
    js_sources: List[str]              # JS files referencing this endpoint
    discovered_at: datetime
    in_scope: bool                     # Validated against scope (Chapter 17)
```

**Normalization Rules**:
- Sort query parameters alphabetically
- Remove fragment (`#...`)
- Normalize path: `/api/v1/users/123` → `/api/v1/users/{id}`
- Deduplicate by (normalized_url, method)
- Track all observed parameter names per endpoint

### Parameter Discovery Algorithm

For each endpoint, build a comprehensive parameter map:

```
PARAMETER_SOURCES = {
    "observed": parameters seen in requests/responses,
    "schema": parameters defined in OpenAPI/GraphQL schema,
    "js_static": parameters referenced in JS (fetch, axios, $.ajax),
    "js_dynamic": parameters observed in DevTools during interaction,
    "brute_forced": parameters discovered via wordlist fuzzing (Arjun, Param Miner),
    "inferred": parameters inferred from patterns (e.g., `user_id` → `admin_id`, `role`)
}
```

**Parameter Classification**:
| Type | Examples | Testing Priority |
|------|----------|------------------|
| **Identifier** | `id`, `user_id`, `order_id`, `uuid` | IDOR, access control |
| **Search/Filter** | `q`, `search`, `filter`, `sort`, `page` | Injection, DoS |
| **Action/State** | `action`, `cmd`, `do`, `state`, `next` | Logic bypass, RCE |
| **File/Upload** | `file`, `upload`, `avatar`, `document`, `import` | File upload, path traversal |
| **Callback/Redirect** | `callback`, `redirect`, `return_to`, `next` | Open redirect, SSRF |
| **Debug/Internal** | `debug`, `test`, `internal`, `admin`, `dev` | Info disclosure, hidden features |

### Source-to-Sink Mapping (Client-Side)

For JavaScript attack surface, trace data flow from **sources** (attacker-controlled inputs) to **sinks** (dangerous functions):

```
SOURCES (Input):
  ├─ URL: location.hash, location.search, location.href, document.referrer
  ├─ Storage: localStorage, sessionStorage, IndexedDB, cookies
  ├─ Network: fetch/XHR response, WebSocket messages, SSE data
  ├─ postMessage: event.data from cross-origin frames
  ├─ HTML: element.innerHTML, element.outerHTML, form values
  └─ APIs: navigator.*, screen.*, webkit*, chrome.*

SINKS (Dangerous):
  ├─ DOM XSS: element.innerHTML=, element.outerHTML=, document.write(),
  │            element.insertAdjacentHTML(), $.html(), React dangerouslySetInnerHTML
  ├─ Code Execution: eval(), Function(), setTimeout(string), setInterval(string),
  │                   new Function(), WebAssembly.instantiate()
  ├─ Navigation: location=, location.href=, location.assign(), location.replace(),
  │               window.open(), document.domain=
  ├─ Storage: localStorage.setItem(), sessionStorage.setItem(), indexedDB.put()
  ├─ Network: fetch(), XMLHttpRequest.send(), WebSocket.send(), navigator.sendBeacon()
  └─ postMessage: window.postMessage(), iframe.contentWindow.postMessage()

TRANSFORMATIONS (Sanitizers/Validators):
  ├─ Encoding: encodeURIComponent, encodeURI, btoa, DOMPurify.sanitize
  ├─ Validation: regex match, allowlist, schema validation
  └─ Framework: React auto-escape, Angular sanitization, Vue v-html risks
```

**Taint Analysis**: Build a directed graph from sources through transformations to sinks. Paths without adequate sanitization = potential vulnerabilities.

---

## 7. Important Terminology

- **Attack Surface** — The sum of all points where an unauthorized user can try to enter, extract, or manipulate data in a system. Introduced: Chapter 7; Detailed: Chapter 18.
- **Attack Surface Mapping** — The systematic process of discovering, cataloging, and prioritizing all testable interfaces within authorized scope. Introduced: Chapter 18.
- **Entry Point** — A specific interface (URL, API endpoint, parameter, header, WebSocket) where input enters the application. Introduced: Chapter 18.
- **Source (Client-Side)** — An attacker-controlled input in the browser: URL fragments, storage, network responses, postMessage data. Introduced: Chapter 18.
- **Sink (Client-Side)** — A dangerous function that can execute code or cause side effects when fed untrusted data: innerHTML, eval, location, fetch. Introduced: Chapter 18.
- **Taint Analysis** — Static or dynamic tracking of untrusted data from sources through transformations to sinks. Introduced: Chapter 18.
- **Parameter Discovery** — The process of identifying all input parameters (query, body, path, header) an endpoint accepts, including hidden/undocumented ones. Introduced: Chapter 18.
- **Coverage Gain** — A prioritization metric measuring how much new attack surface class or code path a test vector exercises beyond existing coverage. Introduced: Chapter 18.
- **Layered Enumeration** — A methodology progressing from passive recon (zero interaction) to active crawling to authenticated interactive enumeration to deep manual analysis. Introduced: Chapter 18.
- **Unified Attack Surface Catalog** — A structured, deduplicated inventory of all discovered endpoints, parameters, and client-side vectors with metadata for prioritization. Introduced: Chapter 18.

---

## 8. Relevant Protocols and Standards

- **RFC 9110**: HTTP Semantics — Methods, headers, status codes.
- **RFC 9112**: HTTP/1.1 — Message syntax and routing.
- **RFC 8441**: HTTP/2 — Framing, streams, prioritization.
- **RFC 9204**: QUIC / HTTP/3 — Transport and HTTP mapping.
- **OpenAPI Specification 3.1**: REST API description format.
- **GraphQL Specification**: Schema definition, introspection, execution.
- **gRPC Protocol**: Protocol Buffers over HTTP/2, reflection service.
- **WebSocket Protocol (RFC 6455)**: ws:// and wss:// framing.
- **Server-Sent Events (SSE)**: EventSource API, text/event-stream.
- **OWASP WSTG v4.2**: *WSTG-INFO-01* to *WSTG-INFO-10* (Information Gathering), *WSTG-CLNT-01* to *WSTG-CLNT-11* (Client-Side Testing).
- **OWASP ASVS v4.0.3**: *V1 Architecture*, *V4 Access Control*, *V5 Validation*, *V10 Malicious Code*, *V13 API*.
- **OWASP Attack Surface Analysis Cheat Sheet**: Classification and measurement methodology.
- **ProjectDiscovery Katana**: Crawling and URL discovery tool documentation.
- **PortSwigger Burp Suite**: Scanner, crawler, and parameter discovery (Param Miner) documentation.

---

## 9. Security Implications

### Attack Surface Expansion Risks

| Risk | Description | Mitigation |
|------|-------------|------------|
| **Shadow APIs** | Undocumented endpoints deployed without review | Schema-driven development; API gateway enforcement |
| **Zombie Endpoints** | Deprecated but functional endpoints | Automated deprecation scanning; versioned API lifecycle |
| **Debug Endpoints** | `/actuator`, `/debug`, `/metrics` exposed in prod | Environment-based feature flags; WAF rules |
| **Excessive CORS** | `Access-Control-Allow-Origin: *` with credentials | Strict origin allowlist; no wildcard with credentials |
| **Client-Side Secrets** | API keys, tokens in JS bundles | Build-time secret stripping; backend proxy pattern |
| **Over-Privileged Tokens** | JWTs with broad scopes in localStorage | Short-lived access tokens; refresh token rotation; httpOnly cookies |

### Discovery vs. Testing Boundaries

**Discovery** (mapping) ≠ **Testing** (exploitation). During attack surface mapping:
- ✅ Send benign requests (GET, OPTIONS) to enumerate
- ✅ Observe responses, headers, error messages
- ✅ Download and analyze static assets (JS, WASM, manifests)
- ✅ Probe for parameter names with non-malicious values (`test`, `1`, `abc`)
- ❌ Do NOT send payloads designed to trigger vulnerabilities (SQLi, XSS, path traversal)
- ❌ Do NOT attempt authentication bypass, IDOR enumeration, or privilege escalation
- ❌ Do NOT upload malicious files or trigger state-changing operations

**Transition to Testing**: Only after attack surface catalog is complete, prioritized, and RoE-compliant test plan is approved (per Chapter 17).

### Data Surface Exposure Consequences

| Exposure Type | Regulatory Impact | Business Impact |
|---------------|-------------------|-----------------|
| PII in responses | GDPR Art. 32, CCPA §1798.150 | Fines, class actions, trust loss |
| Secrets in JS | PCI DSS Req 8, SOC 2 CC6.1 | Supply chain compromise, lateral movement |
| Cacheable auth data | GDPR Art. 25 (Privacy by Design) | Session hijacking via shared proxy/cache |
| Export APIs | GDPR Art. 20 (Portability) misused | Mass data exfiltration, competitive harm |
| GraphQL introspection | N/A (design choice) | Schema-driven attack facilitation |

---

## 10. Real-World Industry Context

### Enterprise Attack Surface Patterns

| Pattern | Description | Common In Such Environments |
|---------|-------------|----------------------------|
| **API Gateway Facade** | Single entry point routing to microservices | Kubernetes, service mesh (Istio, Linkerd) |
| **BFF (Backend for Frontend)** | Per-client APIs (web, iOS, Android, partner) | Multi-platform products |
| **GraphQL Federation** | Unified schema stitching multiple subgraphs | Large-scale microservices |
| **Event-Driven Async** | Kafka/RabbitMQ topics as attack surface | High-throughput, eventual consistency |
| **Serverless Functions** | AWS Lambda, Cloud Functions, Azure Functions | Event-driven, pay-per-execution |
| **Edge Computing** | Cloudflare Workers, AWS Lambda@Edge, Fastly Compute | Low-latency, geographic distribution |

### Bug Bounty Program Attack Surface Profiles

| Program Type | Typical Surface | Discovery Challenges |
|--------------|-----------------|---------------------|
| **SaaS Platform** | REST API, webhooks, OAuth, admin panel | Multi-tenant isolation, feature flags |
| **E-commerce** | Checkout flow, payment callbacks, user accounts | PCI scope, third-party payment iframes |
| **Fintech/Banking** | Transaction APIs, KYC flows, admin tools | Heavy regulation, strict RoE, low rate limits |
| **Social/Media** | Feed algorithms, media upload, messaging | Scale, real-time, UGC moderation |
| **Developer Tools** | CLI APIs, CI/CD webhooks, artifact storage | Supply chain, token scopes, namespace isolation |
| **IoT/Device** | Device management, telemetry, OTA updates | Firmware, local network, hardware interfaces |

### Industry Tools and Trends

1. **Automated API Discovery**: Postman, Akita, Traceable auto-discover APIs from traffic.
2. **Client-Side SAST**: Semgrep, CodeQL, SonarQube rules for DOM XSS sinks.
3. **Attack Surface Management (ASM) Platforms**: Censys, Shodan, Assetnote, Intruder for continuous external surface monitoring.
4. **GraphQL Security**: Apollo GraphOS, GraphQL Armor, Escape.tech for schema analysis.
5. **Mobile App Analysis**: MobSF, Quark Engine, Ostorlab for automated static/dynamic analysis.
6. **Supply Chain Scanning**: Snyk, Dependabot, Socket, Endor Labs for dependency attack surface.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
flowchart TD
    START([Target in Scope]) --> PASSIVE[Layer 1: Passive Recon]
    PASSIVE --> DNS[Subdomain Enum\nsubfinder/amass/crt.sh]
    PASSIVE --> ARCHIVE[Archive Mining\nwayback/gau/urlscan]
    PASSIVE --> GIT[Code Search\nGitHub/GitLab public]
    PASSIVE --> DEPS[Dependency Analysis\nnpm/pypi/maven]
    PASSIVE --> TECH[Tech Fingerprint\nWappalyzer/builtwith]
    
    DNS --> CRAWL[Layer 2: Active Crawl]
    ARCHIVE --> CRAWL
    GIT --> CRAWL
    DEPS --> CRAWL
    TECH --> CRAWL
    
    CRAWL --> KATANA[Katana/hakrawler/gau]
    CRAWL --> SCHEMA[Schema Download\nOpenAPI/GraphQL/gRPC]
    CRAWL --> JS[JS Download & Analysis]
    CRAWL --> ROBOTS[robots.txt/sitemap/.well-known]
    
    KATANA --> CORPUS[URL Corpus\nNormalized, Deduped]
    SCHEMA --> CORPUS
    JS --> CORPUS
    ROBOTS --> CORPUS
    
    CORPUS --> PARAM[Layer 3: Parameter Discovery]
    PARAM --> OBSERVED[Observed Params\nfrom requests]
    PARAM --> SCHEMA_PARAMS[Schema Params\nfrom OpenAPI/GraphQL]
    PARAM --> JS_PARAMS[JS Static Params\nfetch/axios patterns]
    PARAM --> BRUTE[Brute Force\nArjun/Param Miner]
    PARAM --> INFERRED[Inferred Params\npattern-based]
    
    OBSERVED --> CATALOG[Unified Attack\nSurface Catalog]
    SCHEMA_PARAMS --> CATALOG
    JS_PARAMS --> CATALOG
    BRUTE --> CATALOG
    INFERRED --> CATALOG
    
    JS --> SOURCES[Source/Sink\nAnalysis]
    SOURCES --> CATALOG
    
    CATALOG --> SCORE[Prioritization\nScoring Engine]
    SCORE --> PLAN[Test Plan\nGeneration]
    PLAN --> ROE{RoE Compliant?}
    ROE -->|Yes| EXECUTE[Execute Tests]
    ROE -->|No| ADJUST[Adjust Rate/\nScope/Technique]
    ADJUST --> PLAN
    
    style START fill:#69f,stroke:#333
    style PASSIVE fill:#9f9,stroke:#333
    style CRAWL fill:#9f9,stroke:#333
    style PARAM fill:#9f9,stroke:#333
    style CATALOG fill:#ff9,stroke:#333
    style SCORE fill:#f96,stroke:#333
    style PLAN fill:#6f6,stroke:#333
    style ROE fill:#f66,stroke:#333
    style EXECUTE fill:#6f6,stroke:#333
```

**Figure 18.2:** *Layered Attack Surface Enumeration Flow.* Shows the four-layer methodology: Layer 1 Passive Recon (DNS, archives, code search, dependencies, tech fingerprint) → Layer 2 Active Crawl (Katana, schema download, JS analysis, robots/sitemap) → Layer 3 Parameter Discovery (observed, schema, JS static, brute force, inferred) → Unified Catalog → Prioritization Scoring → RoE-Compliant Test Plan → Execution. Green = discovery layers; Yellow = catalog; Orange = prioritization; Red = RoE gate; Green = execution.

---

## 12. Source-Code Examples Where Appropriate

### Example 18.1: Unified Attack Surface Catalog Builder (Python)

```python
#!/usr/bin/env python3
# attack_surface_catalog.py
# Builds a unified attack surface catalog from multiple discovery sources
# Usage: python3 attack_surface_catalog.py --scope scope.json --output catalog.json

import json
import re
import argparse
import sys
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Set, Optional, Any
from urllib.parse import urlparse, parse_qs
from collections import defaultdict
from datetime import datetime
import hashlib

@dataclass
class Parameter:
    name: str
    location: str  # "query", "body", "path", "header", "cookie"
    param_type: str  # "string", "integer", "boolean", "array", "object", "file"
    required: bool = False
    description: str = ""
    source: str = "observed"  # "observed", "schema", "js_static", "brute", "inferred"
    example_values: List[str] = field(default_factory=list)
    classification: str = "unknown"  # "identifier", "search", "action", "file", "callback", "debug"

@dataclass
class Endpoint:
    url: str
    normalized_url: str
    methods: Set[str]
    parameters: Dict[str, Parameter]  # key: "location:name"
    headers: Dict[str, str]
    auth_required: bool
    status_codes: List[int]
    tech_stack: List[str]
    sources: List[str]  # discovery sources
    discovered_at: str
    in_scope: bool = True
    scope_basis: str = ""
    js_references: List[str] = field(default_factory=list)
    client_side_vectors: Dict[str, List[str]] = field(default_factory=dict)  # source->sinks

    def param_key(self, location: str, name: str) -> str:
        return f"{location}:{name}"

def normalize_url(url: str) -> str:
    """Normalize URL for deduplication."""
    parsed = urlparse(url)
    # Sort query params
    query_params = parse_qs(parsed.query, keep_blank_values=True)
    sorted_query = "&".join(
        f"{k}={v[0]}" for k in sorted(query_params.keys()) for v in [query_params[k]]
    )
    # Normalize path: replace numeric IDs with {id}, UUIDs with {uuid}
    path = parsed.path
    path = re.sub(r'/\d+(?=/|$)', '/{id}', path)
    path = re.sub(r'/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}(?=/|$)', '/{uuid}', path, flags=re.I)
    # Reconstruct
    normalized = f"{parsed.scheme}://{parsed.netloc}{path}"
    if sorted_query:
        normalized += f"?{sorted_query}"
    return normalized

def classify_parameter(name: str) -> str:
    """Classify parameter by name patterns."""
    name_lower = name.lower()
    if any(kw in name_lower for kw in ['id', 'uuid', 'key', 'token', 'hash']):
        return "identifier"
    if any(kw in name_lower for kw in ['search', 'q', 'query', 'filter', 'sort', 'page', 'limit', 'offset']):
        return "search"
    if any(kw in name_lower for kw in ['action', 'cmd', 'do', 'exec', 'run', 'state', 'next', 'step']):
        return "action"
    if any(kw in name_lower for kw in ['file', 'upload', 'avatar', 'document', 'image', 'import', 'attachment']):
        return "file"
    if any(kw in name_lower for kw in ['callback', 'redirect', 'return', 'next_url', 'continue', 'goto']):
        return "callback"
    if any(kw in name_lower for kw in ['debug', 'test', 'dev', 'admin', 'internal', 'hidden', 'secret']):
        return "debug"
    return "unknown"

def parse_katana_output(filepath: str) -> List[Endpoint]:
    """Parse Katana JSONL output into Endpoint objects."""
    endpoints = {}
    with open(filepath) as f:
        for line in f:
            if not line.strip():
                continue
            data = json.loads(line)
            url = data.get("url", "")
            if not url:
                continue
            norm = normalize_url(url)
            method = data.get("method", "GET").upper()
            
            if norm not in endpoints:
                endpoints[norm] = Endpoint(
                    url=url,
                    normalized_url=norm,
                    methods=set(),
                    parameters={},
                    headers={},
                    auth_required=False,
                    status_codes=[],
                    tech_stack=[],
                    sources=["katana"],
                    discovered_at=datetime.utcnow().isoformat() + "Z"
                )
            ep = endpoints[norm]
            ep.methods.add(method)
            ep.sources.append("katana")
            # Extract query parameters
            parsed = urlparse(url)
            query_params = parse_qs(parsed.query, keep_blank_values=True)
            for param_name, values in query_params.items():
                key = ep.param_key("query", param_name)
                if key not in ep.parameters:
                    ep.parameters[key] = Parameter(
                        name=param_name,
                        location="query",
                        param_type="string",
                        source="observed",
                        example_values=values[:3],
                        classification=classify_parameter(param_name)
                    )
                else:
                    ep.parameters[key].example_values.extend(values[:3])
    return list(endpoints.values())

def parse_openapi_schema(filepath: str) -> List[Endpoint]:
    """Parse OpenAPI 3.x schema into Endpoint objects."""
    endpoints = {}
    with open(filepath) as f:
        spec = json.load(f)
    
    base_path = spec.get("servers", [{}])[0].get("url", "")
    paths = spec.get("paths", {})
    
    for path, methods in paths.items():
        full_url = base_path.rstrip("/") + path
        norm = normalize_url(full_url)
        
        for method, details in methods.items():
            if method.upper() not in ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS", "HEAD"]:
                continue
            
            if norm not in endpoints:
                endpoints[norm] = Endpoint(
                    url=full_url,
                    normalized_url=norm,
                    methods=set(),
                    parameters={},
                    headers={},
                    auth_required=bool(details.get("security")),
                    status_codes=[],
                    tech_stack=["openapi"],
                    sources=["openapi"],
                    discovered_at=datetime.utcnow().isoformat() + "Z"
                )
            ep = endpoints[norm]
            ep.methods.add(method.upper())
            ep.sources.append("openapi")
            
            # Path parameters
            for param in details.get("parameters", []):
                if param.get("in") == "path":
                    key = ep.param_key("path", param["name"])
                    ep.parameters[key] = Parameter(
                        name=param["name"],
                        location="path",
                        param_type=param.get("schema", {}).get("type", "string"),
                        required=param.get("required", True),
                        description=param.get("description", ""),
                        source="schema",
                        classification=classify_parameter(param["name"])
                    )
            
            # Query/Header/Cookie parameters
            for param in details.get("parameters", []):
                if param.get("in") in ["query", "header", "cookie"]:
                    key = ep.param_key(param["in"], param["name"])
                    ep.parameters[key] = Parameter(
                        name=param["name"],
                        location=param["in"],
                        param_type=param.get("schema", {}).get("type", "string"),
                        required=param.get("required", False),
                        description=param.get("description", ""),
                        source="schema",
                        classification=classify_parameter(param["name"])
                    )
            
            # Request body
            request_body = details.get("requestBody", {})
            content = request_body.get("content", {})
            for media_type, media in content.items():
                schema = media.get("schema", {})
                if schema.get("type") == "object":
                    for prop_name, prop_schema in schema.get("properties", {}).items():
                        key = ep.param_key("body", prop_name)
                        ep.parameters[key] = Parameter(
                            name=prop_name,
                            location="body",
                            param_type=prop_schema.get("type", "string"),
                            required=prop_name in schema.get("required", []),
                            description=prop_schema.get("description", ""),
                            source="schema",
                            classification=classify_parameter(prop_name)
                        )
    return list(endpoints.values())

def merge_catalogs(catalogs: List[List[Endpoint]]) -> List[Endpoint]:
    """Merge multiple endpoint lists, deduplicating by normalized_url + method."""
    merged = {}
    for catalog in catalogs:
        for ep in catalog:
            for method in ep.methods:
                key = f"{ep.normalized_url}|{method}"
                if key not in merged:
                    # Create new endpoint with this method only
                    new_ep = Endpoint(
                        url=ep.url,
                        normalized_url=ep.normalized_url,
                        methods={method},
                        parameters={k: v for k, v in ep.parameters.items()},
                        headers=dict(ep.headers),
                        auth_required=ep.auth_required,
                        status_codes=list(ep.status_codes),
                        tech_stack=list(ep.tech_stack),
                        sources=list(ep.sources),
                        discovered_at=ep.discovered_at,
                        in_scope=ep.in_scope,
                        scope_basis=ep.scope_basis,
                        js_references=list(ep.js_references),
                        client_side_vectors=dict(ep.client_side_vectors)
                    )
                    merged[key] = new_ep
                else:
                    # Merge into existing
                    existing = merged[key]
                    existing.sources.extend(ep.sources)
                    existing.tech_stack.extend(ep.tech_stack)
                    existing.js_references.extend(ep.js_references)
                    # Merge parameters (new source wins for metadata)
                    for pk, param in ep.parameters.items():
                        if pk not in existing.parameters or param.source in ["schema", "js_static"]:
                            existing.parameters[pk] = param
                        else:
                            existing.parameters[pk].example_values.extend(param.example_values)
                            existing.parameters[pk].example_values = list(set(existing.parameters[pk].example_values))
    return list(merged.values())

def score_endpoint(ep: Endpoint) -> float:
    """Calculate priority score for an endpoint."""
    # Base exploitability
    exploitability = 3
    if not ep.auth_required:
        exploitability = 5
    elif any("admin" in s for s in ep.sources):
        exploitability = 2
    
    # Impact based on parameter classifications
    impact = 1
    classifications = [p.classification for p in ep.parameters.values()]
    if "identifier" in classifications:
        impact = max(impact, 3)  # IDOR potential
    if "file" in classifications:
        impact = max(impact, 4)  # File upload
    if "action" in classifications:
        impact = max(impact, 3)  # Logic/RCE
    if "callback" in classifications:
        impact = max(impact, 2)  # SSRF/Redirect
    if "debug" in classifications:
        impact = max(impact, 2)  # Info disclosure
    
    # Coverage gain (simplified: more unique params = higher)
    coverage_gain = min(3, 1 + len(ep.parameters) // 5)
    
    # Effort (lower = easier)
    effort = 5 if not ep.auth_required else 3
    if "POST" in ep.methods or "PUT" in ep.methods or "PATCH" in ep.methods:
        effort = max(1, effort - 1)
    
    return (exploitability * impact * coverage_gain) / effort

def main():
    parser = argparse.ArgumentParser(description="Build unified attack surface catalog")
    parser.add_argument("--katana", help="Katana JSONL output file")
    parser.add_argument("--openapi", help="OpenAPI/Swagger JSON file")
    parser.add_argument("--scope", help="Scope validator JSON (from Chapter 17)")
    parser.add_argument("--output", required=True, help="Output catalog JSON file")
    args = parser.parse_args()
    
    catalogs = []
    if args.katana:
        catalogs.append(parse_katana_output(args.katana))
    if args.openapi:
        catalogs.append(parse_openapi_schema(args.openapi))
    
    if not catalogs:
        print("Error: No input sources provided", file=sys.stderr)
        sys.exit(1)
    
    merged = merge_catalogs(catalogs)
    
    # Scope validation (if provided)
    if args.scope:
        # Import scope_validator from Chapter 17
        sys.path.insert(0, ".")
        from scope_validator import validate_target, parse_hackerone_scope
        with open(args.scope) as f:
            scope_data = json.load(f)
        rules = parse_hackerone_scope(scope_data)
        for ep in merged:
            result = validate_target(ep.normalized_url, rules)
            ep.in_scope = result.allowed
            ep.scope_basis = result.reason
    
    # Score and sort
    for ep in merged:
        ep.priority_score = score_endpoint(ep)
    merged.sort(key=lambda e: e.priority_score, reverse=True)
    
    # Output
    output_data = []
    for ep in merged:
        ep_dict = asdict(ep)
        ep_dict["methods"] = list(ep.methods)
        ep_dict["parameters"] = {k: asdict(v) for k, v in ep.parameters.items()}
        ep_dict["priority_score"] = ep.priority_score
        output_data.append(ep_dict)
    
    with open(args.output, "w") as f:
        json.dump(output_data, f, indent=2)
    
    print(f"Catalog built: {len(merged)} endpoints")
    print(f"In-scope: {sum(1 for e in merged if e.in_scope)}")
    print(f"Top 10 by priority:")
    for ep in merged[:10]:
        print(f"  {ep.priority_score:.2f} {ep.normalized_url} ({','.join(ep.methods)})")

if __name__ == "__main__":
    main()
```

### Example 18.2: Client-Side Source/Sink Analyzer (JavaScript/Node.js)

```javascript
// source_sink_analyzer.js
// Static analysis of JavaScript for DOM XSS sources and sinks
// Usage: node source_sink_analyzer.js --input ./js_files --output vectors.json

const fs = require('fs');
const path = require('path');
const { program } = require('commander');
const esprima = require('esprima');
const estraverse = require('estraverse');

program
  .option('-i, --input <dir>', 'Directory containing JS files')
  .option('-o, --output <file>', 'Output JSON file')
  .parse(process.argv);

const SOURCES = [
  // URL-based
  'location.hash', 'location.search', 'location.href', 'location.pathname',
  'location.origin', 'document.referrer', 'document.URL', 'document.documentURI',
  'document.baseURI', 'window.name',
  // Storage
  'localStorage', 'sessionStorage', 'indexedDB', 'cookies', 'cookieStore',
  // Network
  'response', 'responseText', 'responseXML', 'result', 'data', 'message',
  // postMessage
  'event.data', 'event.origin', 'event.source',
  // HTML/DOM
  'innerHTML', 'outerHTML', 'textContent', 'innerText', 'value',
  // Navigator/Screen
  'navigator.userAgent', 'navigator.platform', 'navigator.language',
  'screen.width', 'screen.height', 'screen.colorDepth',
];

const SINKS = {
  dom_xss: [
    'innerHTML', 'outerHTML', 'document.write', 'document.writeln',
    'insertAdjacentHTML', 'insertAdjacentText', 'insertBefore',
    'appendChild', 'replaceChild', 'createElement', 'createElementNS',
    'dangerouslySetInnerHTML', 'v-html', '[innerHTML]', 'innerHTML=',
  ],
  code_execution: [
    'eval', 'Function', 'setTimeout', 'setInterval', 'setImmediate',
    'execScript', 'new Function', 'WebAssembly.instantiate',
    'WebAssembly.compile', 'WebAssembly.instantiateStreaming',
  ],
  navigation: [
    'location', 'location.href', 'location.assign', 'location.replace',
    'location.reload', 'window.open', 'document.domain', 'history.pushState',
    'history.replaceState', 'navigate', 'router.push', 'router.replace',
  ],
  storage: [
    'localStorage.setItem', 'sessionStorage.setItem', 'indexedDB.open',
    'IDBDatabase.createObjectStore', 'IDBObjectStore.put', 'IDBObjectStore.add',
    'cookieStore.set', 'document.cookie',
  ],
  network: [
    'fetch', 'XMLHttpRequest', 'XMLHttpRequest.send', 'axios', '$.ajax',
    '$.get', '$.post', '$.getJSON', 'WebSocket', 'WebSocket.send',
    'EventSource', 'navigator.sendBeacon',
  ],
  post_message: [
    'postMessage', 'contentWindow.postMessage', 'contentDocument.postMessage',
    'window.parent.postMessage', 'window.top.postMessage', 'window.opener.postMessage',
  ],
};

const SANITIZERS = [
  'encodeURIComponent', 'encodeURI', 'escape', 'unescape',
  'btoa', 'atob', 'DOMPurify.sanitize', 'sanitizeHtml',
  '$.trim', 'String.prototype.trim', 'validator.escape',
  'xssFilters.inHTMLData', 'xssFilters.attrVal',
];

function analyzeFile(filepath) {
  const code = fs.readFileSync(filepath, 'utf8');
  let ast;
  try {
    ast = esprima.parseModule(code, { range: true, loc: true, tolerant: true });
  } catch (e) {
    // Try as script
    try {
      ast = esprima.parseScript(code, { range: true, loc: true, tolerant: true });
    } catch (e2) {
      return { file: filepath, error: e2.message, vectors: [] };
    }
  }

  const vectors = [];
  const findings = [];

  estraverse.traverse(ast, {
    enter: (node, parent) => {
      // MemberExpression: obj.prop or obj['prop']
      if (node.type === 'MemberExpression') {
        const objName = getObjectName(node.object);
        const propName = node.computed ? getComputedProperty(node.property) : node.property.name;
        const fullName = objName ? `${objName}.${propName}` : propName;
        
        checkSink(fullName, node, filepath, findings);
        checkSource(fullName, node, filepath, findings);
        checkSanitizer(fullName, node, filepath, findings);
      }
      
      // CallExpression: func()
      if (node.type === 'CallExpression') {
        const calleeName = getCalleeName(node.callee);
        if (calleeName) {
          checkSink(calleeName, node, filepath, findings);
          checkSource(calleeName, node, filepath, findings);
          checkSanitizer(calleeName, node, filepath, findings);
        }
      }
      
      // AssignmentExpression: x = y
      if (node.type === 'AssignmentExpression' && node.operator === '=') {
        const leftName = getObjectName(node.left);
        if (leftName) {
          checkSink(leftName, node, filepath, findings);
        }
      }
    }
  });

  // Build taint paths (simplified: source -> ... -> sink in same function scope)
  const vectorsByFunction = groupByFunction(findings);
  for (const [funcName, items] of Object.entries(vectorsByFunction)) {
    const sources = items.filter(i => i.type === 'source');
    const sinks = items.filter(i => i.type === 'sink');
    const sanitizers = items.filter(i => i.type === 'sanitizer');
    
    for (const source of sources) {
      for (const sink of sinks) {
        const hasSanitizer = sanitizers.some(s => 
          s.loc.start.line >= source.loc.start.line && 
          s.loc.start.line <= sink.loc.start.line
        );
        vectors.push({
          file: filepath,
          function: funcName,
          source: source.name,
          source_loc: source.loc,
          sink: sink.name,
          sink_category: sink.category,
          sink_loc: sink.loc,
          sanitized: hasSanitizer,
          risk: hasSanitizer ? 'LOW' : 'HIGH'
        });
      }
    }
  }

  return { file: filepath, vectors };
}

function getObjectName(node) {
  if (!node) return null;
  if (node.type === 'Identifier') return node.name;
  if (node.type === 'MemberExpression') {
    const obj = getObjectName(node.object);
    const prop = node.computed ? getComputedProperty(node.property) : node.property.name;
    return obj ? `${obj}.${prop}` : prop;
  }
  if (node.type === 'ThisExpression') return 'this';
  return null;
}

function getComputedProperty(node) {
  if (node.type === 'Literal') return node.value;
  if (node.type === 'Identifier') return node.name;
  return null;
}

function getCalleeName(node) {
  if (node.type === 'Identifier') return node.name;
  if (node.type === 'MemberExpression') return getObjectName(node);
  if (node.type === 'CallExpression') return getCalleeName(node.callee);
  return null;
}

function checkSink(name, node, filepath, findings) {
  for (const [category, sinks] of Object.entries(SINKS)) {
    if (sinks.some(s => name.includes(s) || name === s)) {
      findings.push({
        type: 'sink',
        name,
        category,
        loc: node.loc,
        filepath,
      });
      break;
    }
  }
}

function checkSource(name, node, filepath, findings) {
  if (SOURCES.some(s => name.includes(s) || name === s)) {
    findings.push({
      type: 'source',
      name,
      loc: node.loc,
      filepath,
    });
  }
}

function checkSanitizer(name, node, filepath, findings) {
  if (SANITIZERS.some(s => name.includes(s) || name === s)) {
    findings.push({
      type: 'sanitizer',
      name,
      loc: node.loc,
      filepath,
    });
  }
}

function groupByFunction(findings) {
  const grouped = {};
  for (const f of findings) {
    // Simplified: group by file and approximate function scope
    const key = `${f.filepath}:${f.loc?.start?.line || 0}`;
    if (!grouped[key]) grouped[key] = [];
    grouped[key].push(f);
  }
  return grouped;
}

function walkDir(dir, filelist = []) {
  const files = fs.readdirSync(dir);
  for (const file of files) {
    const filepath = path.join(dir, file);
    const stat = fs.statSync(filepath);
    if (stat.isDirectory()) {
      walkDir(filepath, filelist);
    } else if (file.endsWith('.js') || file.endsWith('.mjs') || file.endsWith('.ts')) {
      filelist.push(filepath);
    }
  }
  return filelist;
}

// Main
const inputDir = program.input || './js_files';
const outputFile = program.output || 'vectors.json';

console.log(`Analyzing JS files in ${inputDir}...`);
const files = walkDir(inputDir);
console.log(`Found ${files.length} JS/TS files`);

const allVectors = [];
for (const file of files) {
  const result = analyzeFile(file);
  if (result.vectors.length > 0) {
    allVectors.push(...result.vectors);
  }
}

const highRisk = allVectors.filter(v => v.risk === 'HIGH');
console.log(`Total vectors: ${allVectors.length}, High risk (unsanitized): ${highRisk.length}`);

fs.writeFileSync(outputFile, JSON.stringify(allVectors, null, 2));
console.log(`Results written to ${outputFile}`);
```

### Example 18.3: Attack Surface Catalog Template (Markdown/CSV)

```markdown
# Attack Surface Catalog — Program: Example Corp
# Scope Version: 2024.12.17-v3 | Date: 2024-12-17
# Researcher: @researcher_handle

## Summary
- Total Endpoints: 247
- In-Scope: 189
- High Priority (≥10): 23
- Medium Priority (5–10): 67
- Low Priority (<5): 99
- Client-Side Vectors: 34 (12 HIGH risk)

## Network/API Endpoints

| Priority | Endpoint | Methods | Parameters | Auth | Tech Stack | Source | Scope Basis | Notes |
|----------|----------|---------|------------|------|------------|--------|-------------|-------|
| 18.0 | /api/v1/users/{id} | GET,PUT,DELETE | path:id, query:fields, body:email,role | Bearer | Node/Express | openapi,katana | Explicit: *.api.example.com | IDOR on id; role escalation via body |
| 15.0 | /api/v1/upload | POST | body:file,type,path | Bearer | Java/Spring | katana,js | Wildcard: *.api.example.com | File upload; path traversal in path param |
| 12.0 | /api/v1/search | GET | query:q,filter,sort,page,limit | None | Go/Gin | openapi,wayback | Explicit: *.api.example.com | SQLi in q; DoS via limit=10000 |
| 10.5 | /graphql | POST | body:query,variables | Bearer | Apollo | schema,introspection | Explicit: *.api.example.com | Introspection enabled; depth DoS |
| 9.0 | /webhook/stripe | POST | header:stripe-signature, body:* | None | Python/FastAPI | katana | Explicit: *.api.example.com | Signature verification bypass? |
| 8.0 | /api/v1/export | GET | query:format,date_from,date_to,user_id | Bearer | Node/Express | js,brute | Wildcard: *.api.example.com | Mass export; user_id IDOR |

## Client-Side Vectors

| Risk | File | Function | Source | Sink | Category | Sanitized | Notes |
|------|------|----------|--------|------|----------|-----------|-------|
| HIGH | app.abc123.js | initDashboard | location.hash | innerHTML | dom_xss | No | Hash-based routing without sanitization |
| HIGH | vendor.xyz789.js | trackEvent | event.data (postMessage) | eval | code_execution | No | postMessage handler trusts all origins |
| HIGH | main.def456.js | redirectUser | location.search | location.href | navigation | No | Open redirect via ?next= parameter |
| MEDIUM | app.abc123.js | savePreferences | localStorage.userPrefs | localStorage.setItem | storage | Yes (JSON.parse) | Preference injection possible |
| MEDIUM | chat.ghi012.js | renderMessage | response.data.message | innerHTML | dom_xss | Partial (escapeHtml) | escapeHtml misses event handlers |

## Parameter Inventory (Top 20 by Frequency)

| Parameter | Count | Locations | Classifications | Endpoints |
|-----------|-------|-----------|-----------------|-----------|
| id | 47 | path,query,body | identifier | /users/{id}, /orders/{id}, /api/v1/* |
| q | 12 | query | search | /search, /api/v1/search, /products |
| file | 8 | body | file | /upload, /import, /avatar |
| callback | 6 | query,body | callback | /oauth/callback, /webhook/*, /api/v1/async |
| debug | 4 | query,header | debug | /actuator/*, /debug/*, /health |
| redirect | 5 | query,body | callback | /login, /oauth/authorize, /sso/* |
| sort | 15 | query | search | /api/v1/*/list, /admin/* |
| page | 18 | query | search | /api/v1/*/list, /admin/* |
| limit | 16 | query | search | /api/v1/*/list, /export |
| token | 9 | header,query,body | identifier | /auth/*, /api/v1/*, /webhook/* |

## Discovery Source Breakdown

| Source | Endpoints | Unique Parameters | Notes |
|--------|-----------|-------------------|-------|
| katana (crawl) | 156 | 234 | Authenticated crawl with session |
| openapi (schema) | 89 | 167 | Downloaded from /api/docs/openapi.json |
| wayback (archive) | 67 | 89 | Historical endpoints, some deprecated |
| js_static (analysis) | 43 | 112 | Extracted from 127 JS files |
| brute (arjun) | 28 | 41 | 5000-word param wordlist |
| inferred | 15 | 15 | Pattern-based (id → user_id, admin_id) |
| graphql_introspection | 1 | 234 | Full schema from /graphql |

## Next Steps
1. Test top 10 high-priority endpoints for IDOR, injection, file upload
2. Investigate 3 HIGH-risk client-side vectors (DOM XSS, eval, open redirect)
3. Request clarification on /webhook/* scope (third-party vs owned)
4. Map data flow for /export endpoint (PII exposure risk)
5. Schedule authenticated crawl for admin panel (separate scope)
```

```csv
# CSV for tooling integration
priority,endpoint,methods,param_count,auth_required,tech_stack,sources,in_scope,scope_basis,notes
18.0,/api/v1/users/{id},"GET,PUT,DELETE",4,true,"Node/Express","openapi,katana",true,"Explicit: *.api.example.com","IDOR on id; role escalation"
15.0,/api/v1/upload,POST,3,true,"Java/Spring","katana,js",true,"Wildcard: *.api.example.com","File upload; path traversal"
12.0,/api/v1/search,GET,5,false,"Go/Gin","openapi,wayback",true,"Explicit: *.api.example.com","SQLi in q; DoS via limit"
```

---

## 13. Defensive Tool Installation and Configuration

### Discovery Toolchain

```bash
# Katana - Next-gen crawler (ProjectDiscovery)
go install -v github.com/projectdiscovery/katana/cmd/katana@latest

# Katana usage for attack surface mapping
# Authenticated crawl with session cookie
katana -u https://app.example.com -H "Cookie: session=xyz" -jc -d 5 -o crawl.jsonl

# Headless browser crawl for SPA
katana -u https://app.example.com -headless -jc -d 5 -o spa_crawl.jsonl

# API-focused crawl (follow OpenAPI links)
katana -u https://api.example.com -aff -o api_crawl.jsonl

# gau - GetAllUrls (from Wayback, CommonCrawl, etc.)
go install -v github.com/lc/gau/v2/cmd/gau@latest

gau example.com --subs --providers wayback,commoncrawl,otx,urlscan -o gau_urls.txt

# hakrawler - Fast Go crawler
go install -v github.com/hakluke/hakrawler@latest

echo "https://app.example.com" | hakrawler -depth 3 -subs -json -o hakrawler.jsonl

# subfinder - Subdomain enumeration
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest

subfinder -d example.com -all -recursive -o subdomains.txt

# nuclei - Template-based scanner (for tech detection, not vuln scanning here)
go install -v github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest

# Technology detection templates
nuclei -t technologies/ -l subdomains.txt -silent -json -o tech_detect.jsonl

# Arjun - Parameter discovery
pip install arjun

arjun -u https://api.example.com/endpoint -m GET -oT params.txt

# Param Miner (Burp Suite extension) - Install via Burp Extender
# No CLI; use Burp Suite Professional

# OpenAPI schema download
curl -s https://api.example.com/openapi.json > openapi.json
curl -s https://api.example.com/swagger.json > swagger.json

# GraphQL introspection (if enabled)
curl -s -X POST https://api.example.com/graphql \
  -H "Content-Type: application/json" \
  -d '{"query":"{__schema{types{name,fields{name,type{name,kind,ofType{name,kind}}}}}}"}' \
  > graphql_schema.json

# JS file download and analysis
# Using katana to find JS files
katana -u https://app.example.com -jc -kf "js" -o js_files.jsonl

# Extract endpoints from JS
# Example 18.2: node source_sink_analyzer.js --input ./js_files --output vectors.json

# MobSF - Mobile Security Framework (for mobile app analysis)
# Docker
docker run -it --rm -p 8000:8000 opensecurity/mobile-security-framework-mobsf:latest

# Or standalone
git clone https://github.com/MobSF/Mobile-Security-Framework-MobSF
cd Mobile-Security-Framework-MobSF
./setup.sh
```

### Catalog Management Tools

```bash
# Build catalog (Example 18.1)
python3 attack_surface_catalog.py \
  --katana crawl.jsonl \
  --openapi openapi.json \
  --scope scope.json \
  --output catalog.json

# Export to CSV for spreadsheet analysis
python3 -c "
import json, csv
with open('catalog.json') as f:
    data = json.load(f)
with open('catalog.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['priority','endpoint','methods','param_count','auth','tech','sources','in_scope','notes'])
    for ep in data:
        writer.writerow([
            ep.get('priority_score', 0),
            ep['normalized_url'],
            ','.join(ep['methods']),
            len(ep['parameters']),
            ep['auth_required'],
            ','.join(ep['tech_stack']),
            ','.join(set(ep['sources'])),
            ep['in_scope'],
            ep.get('scope_basis', '')
        ])
"

# Filter high-priority in-scope targets for testing
jq '[.[] | select(.in_scope and .priority_score >= 10)] | sort_by(.priority_score) | reverse' catalog.json > high_priority.json

# Generate test plan
python3 -c "
import json
with open('high_priority.json') as f:
    targets = json.load(f)
for t in targets[:20]:
    print(f\"# {t['priority_score']:.1f} {t['normalized_url']} ({','.join(t['methods'])})")
    print(f\"# Params: {', '.join([f'{k}({v[\"location\"]})' for k,v in t['parameters'].items()])}\")
    print()
" > test_plan.md
```

### RoE-Compliant Discovery Configuration

```bash
# Katana with rate limiting and scope restriction
katana -u https://app.example.com \
  -rate-limit 10 \              # 10 req/s (respect RoE)
  -delay 100 \                  # 100ms delay between requests
  -timeout 10 \                 # 10s timeout
  -retries 1 \                  # Minimal retries
  -scope "*.example.com" \      # Stay in scope
  -out-of-scope "staging.example.com,blog.example.com" \  # Exclusions
  -jc -d 5 -o crawl.jsonl

# gau with rate limiting
gau example.com --subs --rate 5 --retries 1 -o gau_urls.txt

# ffuf parameter discovery with rate limit
ffuf -rate 5 -w /usr/share/wordlists/seclists/Discovery/Web-Content/common.txt \
  -u "https://api.example.com/endpoint?FUZZ=test" \
  -fs 0 -fc 404 -o ffuf_params.json

# nuclei tech detection (passive, no exploitation)
nuclei -t technologies/ -l subdomains.txt -rate-limit 5 -silent -json -o tech.jsonl
```

---

## 14. Safe Practical Exercises

### Exercise 18.1: Passive Reconnaissance and URL Corpus Building
1. Select a program with web application scope (e.g., `*.example.com`).
2. Run passive discovery (zero interaction with target):
   ```bash
   # Subdomain enumeration
   subfinder -d example.com -all -o subdomains.txt
   
   # Archive mining
   gau example.com --subs --providers wayback,commoncrawl,otx,urlscan -o gau_urls.txt
   
   # Technology fingerprinting (passive - no requests to target)
   # Use cached data or CDN headers only
   ```
3. Build initial URL corpus:
   ```bash
   # Combine and deduplicate
   cat subdomains.txt gau_urls.txt | sort -u > initial_corpus.txt
   
   # Normalize with attack_surface_catalog.py (or manual)
   python3 attack_surface_catalog.py --katana /dev/null --openapi /dev/null --output corpus.json
   ```
4. Document findings in Attack Surface Catalog template. Count unique endpoints, parameters, tech stack.

### Exercise 18.2: Active Crawling and Schema Discovery
1. **Authorized only**: Ensure target is in scope and RoE permits crawling.
2. Run authenticated crawl with Katana:
   ```bash
   # Get session cookie from browser DevTools
   katana -u https://app.example.com \
     -H "Cookie: session=YOUR_SESSION_COOKIE" \
     -rate-limit 10 -delay 100 \
     -jc -d 5 -o auth_crawl.jsonl
   ```
3. Download and parse API schemas:
   ```bash
   curl -s -H "Authorization: Bearer YOUR_TOKEN" \
     https://api.example.com/openapi.json > openapi.json
   
   # GraphQL introspection (if in scope)
   curl -s -X POST https://api.example.com/graphql \
     -H "Authorization: Bearer YOUR_TOKEN" \
     -H "Content-Type: application/json" \
     -d '{"query":"{__schema{types{name,fields{name,type{name,kind,ofType{name,kind}}}}}}"}' \
     > graphql_schema.json
   ```
4. Build unified catalog:
   ```bash
   python3 attack_surface_catalog.py \
     --katana auth_crawl.jsonl \
     --openapi openapi.json \
     --scope scope.json \
     --output catalog.json
   ```
5. Review top 20 prioritized endpoints. Document parameter classifications.

### Exercise 18.3: Client-Side Attack Surface Analysis
1. Download JavaScript files from the target:
   ```bash
   # Using katana to find JS files
   katana -u https://app.example.com -jc -kf "js" -o js_urls.jsonl
   
   # Download JS files
   mkdir -p js_files
   jq -r '.url' js_urls.jsonl | while read url; do
     curl -s "$url" -o "js_files/$(echo $url | sed 's/.*\///' | sed 's/[?#].*//')"
   done
   ```
2. Run source/sink analysis:
   ```bash
   # Install dependencies
   npm install esprima estraverse commander
   
   # Run analyzer (Example 18.2)
   node source_sink_analyzer.js --input ./js_files --output vectors.json
   ```
3. Review HIGH-risk vectors. For each:
   - Identify the source (user input origin)
   - Identify the sink (dangerous function)
   - Check if sanitization exists and is adequate
   - Document in Attack Surface Catalog template
4. **Do not exploit**. Only document and hypothesize.

### Exercise 18.4: Parameter Discovery and Classification
1. Select 5 high-priority endpoints from your catalog.
2. Run Arjun for parameter discovery:
   ```bash
   for endpoint in $(jq -r '.[:5] | .[].normalized_url' high_priority.json); do
     arjun -u "$endpoint" -m GET -oT "params_$(echo $endpoint | sed 's/[^a-zA-Z0-9]/_/g').txt"
   done
   ```
3. Classify discovered parameters using the classification taxonomy.
4. Update catalog with new parameters and re-score.
5. Identify 3 endpoints with "identifier" class parameters for IDOR testing (authorized only).

---

## 15. Expected Results

- **Exercise 18.1**: Initial corpus of 100–500+ URLs from passive sources. Subdomain list, historical endpoints, technology fingerprints documented.
- **Exercise 18.2**: Unified catalog with 200–1000+ endpoints, parameters extracted from schemas and crawl, priority scores assigned. Top 20 targets identified for authorized testing.
- **Exercise 18.3**: Client-side vector report with source/sink mappings. HIGH-risk vectors (unsanitized flows to dangerous sinks) documented for authorized testing.
- **Exercise 18.4**: Expanded parameter inventory with classifications. New "identifier", "file", "callback", "debug" parameters discovered and prioritized.

---

## 16. Common Mistakes

- **Crawling out of scope**: Katana/subfinder following redirects to third-party domains. Use `-scope` and `-out-of-scope` flags.
- **Ignoring rate limits**: Running Katana/gau/ffuf at default speeds triggering WAF blocks. Always configure `--rate-limit` per RoE.
- **Testing during discovery**: Sending payloads (SQLi, XSS) during enumeration phase. Discovery = benign requests only.
- **Missing authenticated surface**: Only crawling public pages. Authenticated crawl often reveals 5–10× more endpoints.
- **Neglecting client-side**: Focusing only on server endpoints. Modern SPAs have significant attack surface in JS.
- **Not normalizing URLs**: Treating `/api/users/123` and `/api/users/456` as different endpoints. Normalize to `/api/users/{id}`.
- **Ignoring schema sources**: Not downloading OpenAPI/GraphQL schemas when available. Schemas reveal hidden parameters and endpoints.
- **No parameter classification**: Treating all parameters equally. Classification drives vulnerability hypothesis (IDOR, injection, upload).
- **Single-source reliance**: Only using Katana or only gau. Each source finds unique endpoints; combine for coverage.
- **Not validating scope**: Testing endpoints that scope validator (Chapter 17) marks as excluded. Always run scope check.

---

## 17. Troubleshooting

| Issue / Symptom | Root Cause | Remediation |
|-----------------|------------|-------------|
| Katana crawl returns 403/429 immediately | Rate limit exceeded or WAF block | Reduce `-rate-limit`, increase `-delay`, check RoE |
| Katana misses SPA routes | No headless mode or insufficient wait | Use `-headless`, increase `-depth`, add `-wait-for-network-idle` |
| OpenAPI schema returns 404 | Schema endpoint not public or different path | Check `/swagger.json`, `/api-docs`, `/v3/api-docs`, `/docs/openapi.json` |
| GraphQL introspection disabled | Program explicitly disabled it | Check for `introspection: false` in schema; test via Altair/GraphiQL if in scope |
| JS files minified/obfuscated | Production build with sourcemaps separate | Download `.map` files; use `source-map` npm package to reconstruct |
| Arjun finds no parameters | Endpoint expects POST body or specific headers | Try `-m POST`, add `-H "Content-Type: application/json"`, use wordlist for JSON keys |
| Catalog deduplication fails | URL normalization edge cases | Check `normalize_url()` logic; handle matrix params `;param=value` |
| Priority scores seem wrong | Scoring weights not calibrated for target | Adjust `score_endpoint()` weights; calibrate against known vulns |
| Scope validator marks in-scope as excluded | Scope pattern mismatch (wildcard level, CIDR) | Debug with `scope_validator.py --target`; check exclusion precedence |

---

## 18. Defensive Implementation

- **Automated Attack Surface Monitoring**: Schedule daily Katana/gau runs against scoped assets; diff catalogs to detect new endpoints:
  ```bash
  # Daily cron (via systemd timer or GitHub Actions)
  katana -u https://app.example.com -rate-limit 5 -jc -o crawl_$(date +%F).jsonl
  python3 attack_surface_catalog.py --katana crawl_$(date +%F).jsonl --scope scope.json --output catalog_$(date +%F).json
  python3 diff_catalogs.py catalog_$(date -d yesterday +%F).json catalog_$(date +%F).json --alert-new
  ```

- **CI/CD Integration**: Block deployment if new attack surface introduced without security review:
  ```yaml
  # .github/workflows/attack-surface-check.yml
  name: Attack Surface Check
  on: [pull_request]
  jobs:
    check:
      runs-on: ubuntu-latest
      steps:
        - uses: actions/checkout@v4
        - name: Build Catalog
          run: |
            katana -u https://staging.example.com -rate-limit 5 -jc -o crawl.jsonl
            python3 attack_surface_catalog.py --katana crawl.jsonl --scope scope.json --output catalog.json
        - name: Compare with Baseline
          run: |
            python3 diff_catalogs.py baseline_catalog.json catalog.json --fail-on-new-high-risk
  ```

- **Client-Side SAST Pipeline**: Integrate source/sink analysis into build:
  ```bash
  # In frontend build pipeline
  node source_sink_analyzer.js --input ./dist --output vectors.json
  python3 check_vectors.py vectors.json --fail-on HIGH
  ```

- **Parameter Inventory as Code**: Store parameter classifications in version control; enforce review for new "debug" or "callback" parameters.

- **Scope-Aware Tooling**: All discovery tools wrapped with scope validator (Chapter 17) preventing out-of-scope requests.

---

## 19. Remediation Techniques

If attack surface mapping reveals excessive or dangerous exposure:

1. **Endpoint Removal**: Delete zombie/debug endpoints (`/actuator`, `/debug`, `/test`).
2. **Schema Restriction**: Disable GraphQL introspection in production; restrict OpenAPI to authenticated users.
3. **Parameter Validation**: Implement allowlist validation for all parameters; reject unexpected parameters.
4. **Client-Side Hardening**: Apply CSP `script-src 'self'`; use DOMPurify for all dynamic HTML; remove `eval`/`Function` usage.
5. **CORS Tightening**: Replace `Access-Control-Allow-Origin: *` with explicit origin list; disable credentials for wildcard.
6. **Secret Removal**: Strip API keys from JS bundles; use backend proxy pattern for third-party APIs.
7. **Rate Limiting**: Apply per-endpoint rate limits matching RoE; return 429 with `Retry-After`.
8. **Security Headers**: Deploy CSP, HSTS, X-Content-Type-Options, Referrer-Policy, Permissions-Policy.

---

## 20. Security Verification

```bash
# Verify catalog completeness
python3 -c "
import json
with open('catalog.json') as f:
    cat = json.load(f)
print(f'Total endpoints: {len(cat)}')
print(f'In-scope: {sum(1 for e in cat if e[\"in_scope\"])}')
print(f'High priority (>=10): {sum(1 for e in cat if e.get(\"priority_score\",0) >= 10)}')
print(f'With identifier params: {sum(1 for e in cat if any(p[\"classification\"]==\"identifier\" for p in e[\"parameters\"].values()))}')
print(f'With file params: {sum(1 for e in cat if any(p[\"classification\"]==\"file\" for p in e[\"parameters\"].values()))}')
print(f'With debug params: {sum(1 for e in cat if any(p[\"classification\"]==\"debug\" for p in e[\"parameters\"].values()))}')
"

# Verify no out-of-scope endpoints in test plan
python3 -c "
import json
with open('high_priority.json') as f:
    targets = json.load(f)
oos = [t for t in targets if not t['in_scope']]
if oos:
    print(f'WARNING: {len(oos)} out-of-scope endpoints in test plan!')
    for t in oos:
        print(f'  {t[\"normalized_url\"]} - {t.get(\"scope_basis\", \"unknown\")}')
else:
    print('All test plan endpoints are in-scope ✓')
"

# Verify client-side vectors have source/sink mapping
python3 -c "
import json
with open('vectors.json') as f:
    vectors = json.load(f)
high = [v for v in vectors if v['risk'] == 'HIGH']
print(f'HIGH-risk vectors: {len(high)}')
for v in high:
    print(f'  {v[\"file\"]}: {v[\"source\"]} -> {v[\"sink\"]} ({v[\"sink_category\"]})')
"

# Verify RoE compliance for discovery tools
# Check Katana rate limit config
grep -E 'rate-limit|delay' crawl.jsonl | head -5
# Should show configured limits matching RoE
```

---

## 21. Chapter Summary

This chapter established a comprehensive methodology for attack surface mapping within authorized bug bounty scope. We defined the five-dimensional attack surface taxonomy (Network, Application, Data, Human, Supply Chain) and focused on systematic discovery of Application and Data surfaces through a four-layer enumeration process: Passive Recon → Active Crawl → Parameter Discovery → Deep Analysis. The Unified Attack Surface Catalog provides a structured, deduplicated inventory with rich metadata (parameters, classifications, sources, tech stack). Prioritization scoring (Exploitability × Impact × Coverage / Effort) enables efficient allocation of testing effort. Client-side source/sink analysis reveals DOM XSS and code execution vectors in JavaScript. All discovery activities are constrained by RoE-compliant tooling configurations and scope validation (Chapter 17). The chapter emphasizes that mapping ≠ testing: discovery uses only benign requests; exploitation requires a separate, approved test plan.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: During passive reconnaissance, you discover a subdomain `api.internal.example.com` via certificate transparency logs. The program scope is `*.example.com` with exclusion `!*.internal.example.com`. Is this subdomain in scope?**  
   *Answer*: **No**. The exclusion `!*.internal.example.com` explicitly removes all subdomains under `internal.example.com`. Exclusions override wildcard inclusions. Document as EXCLUDED in your catalog.

2. **Q: Your Katana crawl discovers 500 endpoints but only 50 have OpenAPI schema definitions. Should you only test the 50 with schemas?**  
   *Answer*: **No**. Schema coverage is often incomplete (internal endpoints, legacy routes, webhooks). The crawl discovers actual runtime behavior. Test both: schema-defined endpoints for parameter completeness, crawl-discovered endpoints for behavioral testing. Prioritize endpoints appearing in both sources.

3. **Q: A JavaScript file contains `eval(userInput)` where `userInput` comes from `location.hash`. Your source/sink analyzer flags this as HIGH risk. The program RoE prohibits "client-side exploitation." Can you test this?**  
   *Answer*: **Document only**. "Client-side exploitation" prohibition typically means don't execute exploits in victims' browsers (e.g., no phishing, no malicious links sent to users). However, *local* static analysis and *authorized* testing in your own browser (e.g., visiting `https://app.example.com/#payload`) is usually permitted. Check program policy; if unclear, ask triage. Never send crafted links to others.

4. **Q: You find a parameter `debug=true` that enables verbose error messages with stack traces. The parameter is not in the OpenAPI schema. Classification?**  
   *Answer*: **debug**. Hidden debug parameters are high-value for information disclosure. Add to catalog with classification "debug", source "brute" or "inferred". Prioritize for authorized testing of error leakage.

5. **Q: Your catalog shows `/api/v1/admin/users` with priority score 8.0 but it requires admin role. Your test account is standard user. Should you include it in test plan?**  
   *Answer*: **Include but mark as "requires privilege escalation"**. The endpoint exists in the attack surface. If you discover a privilege escalation path (IDOR, role manipulation), this becomes testable. Document the auth requirement in catalog; test plan should note dependency.

---

## 23. Practical Assignments

1. **Assignment 18.1**: Select a bug bounty program with web application scope. Perform complete attack surface mapping:
   - Passive recon (subfinder, gau, waybackurls, GitHub code search)
   - Authenticated crawl (Katana with session, rate-limited per RoE)
   - Schema download (OpenAPI, GraphQL introspection if in scope)
   - JS file download and source/sink analysis (Example 18.2)
   - Parameter discovery (Arjun on top 20 endpoints)
   - Build unified catalog (Example 18.1) with priority scores
   - Produce Attack Surface Catalog document (template in Example 18.3)
   - Identify top 10 test targets with vulnerability hypotheses

2. **Assignment 18.2**: Build an automated attack surface monitoring pipeline:
   - Fork `attack_surface_catalog.py` and extend with:
     - Daily scheduled execution (GitHub Actions or cron)
     - Catalog diffing (new/removed/changed endpoints)
     - Alert on new HIGH-priority endpoints (score ≥ 10)
     - Alert on new "debug", "callback", "file" parameters
     - Integration with scope validator (auto-exclude out-of-scope)
     - HTML report generation for trend visualization
   - Deploy against a test program (or local staging environment)
   - Demonstrate detection of a deliberately added test endpoint

---

## 24. References

- OWASP. (2023). *Web Security Testing Guide v4.2*. WSTG-INFO-01 to WSTG-INFO-10, WSTG-CLNT-01 to WSTG-CLNT-11.
- OWASP. (2023). *Application Security Verification Standard v4.0.3*. V1, V4, V5, V10, V13.
- OWASP. (2022). *Attack Surface Analysis Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Attack_Surface_Analysis_Cheat_Sheet.html
- ProjectDiscovery. (2024). *Katana Documentation*. https://github.com/projectdiscovery/katana
- ProjectDiscovery. (2024). *nuclei Documentation: Technology Detection*. https://nuclei.projectdiscovery.io/
- LC. (2024). *gau - GetAllUrls*. https://github.com/lc/gau
- Hakluke. (2024). *hakrawler*. https://github.com/hakluke/hakrawler
- PortSwigger. (2024). *Param Miner Documentation*. https://portswigger.net/bappstore/17d2949a985c4b7ca092728dba871943
- Arjun. (2024). *HTTP Parameter Discovery*. https://github.com/s0md3v/Arjun
- OpenAPI Initiative. (2024). *OpenAPI Specification 3.1*. https://spec.openapis.org/oas/v3.1.0
- GraphQL Foundation. (2024). *GraphQL Specification*. https://spec.graphql.org/
- gRPC. (2024). *gRPC Protocol Documentation*. https://grpc.io/docs/protocol/
- MDN Web Docs. (2024). *DOM XSS Prevention*. https://developer.mozilla.org/en-US/docs/Web/Security/DOM_based_XSS_prevention
- Google. (2024). *DOMPurify - XSS Sanitizer*. https://github.com/cure53/DOMPurify
- NIST. (2018). *Guide for Conducting Risk Assessments*. NIST SP 800-30 Rev. 1.
- MITRE. (2024). *ATT&CK Framework: Reconnaissance Techniques*. https://attack.mitre.org/tactics/TA0043/