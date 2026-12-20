# FIGURE REGISTER
## *The Complete Bug Bounty & Web Security Handbook*
**BlackRootSec** | Version 1.0 | Status: *In Progress*

**Standard:** Every figure is Mermaid syntax (flowchart, sequenceDiagram, classDiagram, stateDiagram). Each entry: figure number, chapter, type, title, labeled components, interpretive explanation, caption, source attribution (if adapted from a standard).

---

## Part I — Cybersecurity Fundamentals (Chapters 1–7)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 1.1 | 1 | flowchart | Vulnerability Lifecycle | Code introduced → Discovered → Reported → Patched → Disclosed | Original |
| 1.2 | 1 | flowchart | Defensive vs. Offensive Security Scope | Authorized lab testing → Reporting → Remediation | Original |
| 3.1 | 3 | flowchart | OSI Model (7 layers) | Layer 7 Application → Layer 1 Physical | Generic networking model |
| 3.2 | 3 | flowchart | TCP/IP Model (4 layers) | Application → Transport → Internet → Network Access | Generic networking model |
| 3.3 | 3 | flowchart | IPv4 Address and Subnet Mask | Network bits | Host bits | Original |
| 4.1 | 4 | sequenceDiagram | DNS Resolution Flow | Stub resolver → Recursive → Root → TLD → Authoritative | Generic DNS |
| 4.2 | 4 | sequenceDiagram | TCP Three-Way Handshake | Client → SYN → Server → SYN-ACK → Client → ACK → Server | Generic TCP |
| 4.3 | 4 | sequenceDiagram | TLS 1.2 Handshake (simplified) | ClientHello → ServerHello → Certificate → Key Exchange → Finished | RFC 5246 |
| 5.1 | 5 | flowchart | HTTP Request/Response Structure | Request line → Headers → Body | RFC 9112 |
| 5.2 | 5 | sequenceDiagram | HTTPS Transaction | TCP connect → TLS handshake → HTTP request → Response → Render | RFC 5246 + RFC 9112 |
| 5.3 | 5 | flowchart | Common HTTP Methods and Responses | GET → 200 OK | POST → 201 Created | PUT → 200 OK | DELETE → 204 No Content | HEAD → 200 OK (headers only) | Original |
| 6.1 | 6 | flowchart | DOM Tree Representation | html → head/body → elements → text nodes | Generic DOM |
| 6.2 | 6 | flowchart | Same-Origin Policy | Same origin (scheme+host+port match) → read allowed; Different origin → read blocked | Generic browser security |
| 6.3 | 6 | flowchart | Browser Rendering Pipeline | HTML parse → DOM → CSS parse → CSSOM → Render tree → Layout → Paint → Composite | Generic browser rendering |
| 7.1 | 7 | flowchart | Web Request Lifecycle | Client → DNS → TCP/TLS → Web Server → App → Database → Response | Original |
| 7.2 | 7 | flowchart | Three-Tier Application Architecture | Presentation → Application → Data; request down, response up | Original |
| 7.3 | 7 | sequenceDiagram | REST API Request Flow | Client → Gateway/Token validation → Application/Ownership check → Database/Parameterized query → Response | Original |

---

## Part II — Kali Linux and Windows Environments (Chapters 8–15)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 8.1 | 8 | flowchart | Kali Installation Selection Workflow | Host OS choice → Isolation preference → Native / VM / WSL2 → Post-Install Hardening | Original |
| 8.2 | 8 | flowchart | WSL2 Architecture Overview | Windows Host → Hyper-V → Shared Linux Kernel → Kali RootFS → Win-Kex GUI | Original |
| 9.1 | 9 | flowchart | Linux Filesystem Hierarchy | / | /bin | /etc | /home | /var | /tmp | /usr | /opt | FHS standard |
| 10.1 | 10 | flowchart | Windows Security Stack Architecture | Hardware → Kernel → SRM/UAC → Integrity Levels → Defender → AMSI → BitLocker | Microsoft Learn |
| 11.1 | 11 | flowchart | PowerShell Engine Architecture and Object Pipeline | Host → Engine → Pipeline Processor → Cmdlet → .NET Object → Providers | Original |
| 11.2 | 11 | sequenceDiagram | PowerShell Script Execution, AMSI Scanning, and Logging Flow | Analyst → Engine → AMSI → ETW/Event Log | Original |
| 12.1 | 12 | flowchart | WSL2 Architecture: Hyper-V Utility VM with Linux Kernel and Plan9 Filesystem Integration | Windows Host → Hyper-V / VMBus → WSL2 Utility VM → Linux Kernel → /init PID 1 → User Namespace → Plan9/9P Server → /mnt/c, /mnt/d → SMB \\wsl$\\Distro\\ | Original |
| 12.2 | 12 | sequenceDiagram | WSL2 Command Execution and Filesystem Access Sequence | User → Windows Host → VMBus → WSL2 VM → Linux Kernel → /init → Plan9 Server → 9P READDIR → Host NTFS → Response | Original |
| 13.1 | 13 | flowchart | VM Networking Modes: NAT, Bridged, Host-Only, Internal | Windows Host → Virtual Switch Manager → NAT/Bridged/Host-only/Internal Switches → Guest VMs → Network Scope (Internet/LAN/Host-only/Guest-only) | Original |
| 13.2 | 13 | flowchart | Snapshot Lifecycle: Branching Timeline for Bug Bounty Research | Base Disk → Snapshot 1 (Clean) → Snapshot 2 (Tools) → Snapshot 3 (Recon) → Branch A (Exploit A) / Branch B (Exploit B) | Original |
| 14.1 | 14 | flowchart | Docker Architecture | Docker Client → Docker Daemon → Images → Containers → Registry | Docker docs |
| 14.2 | 14 | flowchart | Container vs. VM | VM: Guest OS per VM | Container: Shared host kernel | Original |
| 15.1 | 15 | flowchart | Browser DevTools Architecture | Browser Process (Network Service, Cookie Store, Cache Storage, Certificate Verifier) → Renderer Process (DevTools Frontend, CDP/Remote Debugging Protocol, JS Engine, DOM/Layout Engine, Storage APIs) | Original |
| 15.2 | 15 | flowchart | DevTools Security Research Workflow | Target Application → DevTools → Network Panel (API Discovery) → Sources/Debugger (Static Analysis) → Application/Storage (Data Audit) → Security Panel (TLS Validation) → Console (Dynamic Testing) | Original |

---

## Part III — Bug Bounty Methodology (Chapters 16–21)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 16.1 | 16 | flowchart | Bug Bounty Ecosystem Architecture | Platforms (HackerOne, Bugcrowd, Intigriti, YesWeHack, Open Bug Bounty) → Programs (VDP, Bug Bounty, Hybrid) → Researchers (Registration, KYC, Scope Review) → Submissions → Triage → Rewards → Disclosure | Original |
| 16.2 | 16 | flowchart | Researcher Journey | Register → KYC/Identity Verification → Program Selection → Scope Review → Authorized Testing → Finding Documentation → Report Submission → Triage/Validation → Reward/Payout → Coordinated Disclosure → Hall of Fame Entry | Original |
| 17.1 | 17 | flowchart | Scope Interpretation Decision Tree | Program Policy → Scope Parser (Explicit, Wildcards, CIDR, Mobile, API) → Exclusion Filter → RoE Validator (Rate Limits, Prohibited Techniques, Data Handling, Attribution, Testing Windows) → Compliant Test Plan → Scope Decision Log → Testing Execution → Evidence → Report → Scope Compliance Attestation | Original |
| 17.2 | 17 | flowchart | RoE Compliance Checklist Decision Flow | Target → Explicit Match → Wildcard/CIDR → Exclusion Check → Rate Limit → Technique Allowed → Data Handling → Attribution → Testing Window → Log Decision → Test → Evidence → Report → Attest | Original |
| 18.1 | 18 | flowchart | Application Attack Surface | HTTP params → Headers → Cookies → File uploads → APIs → Webhooks | Original |
| 19.1 | 19 | flowchart | Trust Boundaries | Browser → WAF → App Server → Database → Third-party API | Original |
| 20.1 | 20 | flowchart | HTTP Request Anatomy | Method (GET/POST/PUT/DELETE/HEAD/OPTIONS/PATCH/CONNECT/TRACE) → Request-target (origin-form /path?query, absolute-form, authority-form, asterisk-form) → HTTP-version (HTTP/1.1) → Header fields (name: value pairs, colon-delimited) → CRLF delimiter (blank line) → Message body (framed by Content-Length or Transfer-Encoding: chunked) | RFC 9112, RFC 9110 |
| 20.2 | 20 | flowchart | HTTP Response Anatomy | HTTP-version (HTTP/1.1) → Status-code (1xx/2xx/3xx/4xx/5xx) → Reason-phrase (informational text) → Header fields (name: value pairs, colon-delimited) → CRLF delimiter (blank line) → Message body (framed by Content-Length, Transfer-Encoding: chunked, or special cases per RFC 9112 Section 6) | RFC 9112, RFC 9110 |
| 21.1 | 21 | flowchart | Research Evidence Architecture | Research Session → Notebook (Git) → Evidence Collection → Classification → Integrity Controls (Hash/Sign/Timestamp) → Manifest → Reproducible PoC → Report Package | Original |
| 21.2 | 21 | sequenceDiagram | Evidence Lifecycle Sequence Diagram | Researcher → Notebook Entry → Evidence Artifact → SHA-256 Hash → GPG Clearsign → TSA Timestamp → Evidence Manifest → Verification → Report Inclusion | Original |
| 21.3 | 21 | flowchart | Standardized Evidence Package Directory Layout | /evidence/ → {session-id}/ → {raw/, processed/, manifest.json, hash.sha256, signature.asc, timestamp.tsr} → /reproducible-poc/ → {poc.py, requirements.lock, Dockerfile, README.md} → /report/ → {finding.md, executive-summary.md, technical-details.md, remediation.md} | Original |

---

## Part IV — Web Application Vulnerabilities (Chapters 22–43)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 22.1 | 22 | flowchart | Security Misconfiguration Attack Surface Across Stack Layers | Infrastructure Layer (LB/WAF, CDN, Firewall) → Platform Layer (Web Server, App Server, Database, Message Queue) → Application Layer (Framework Config, Middleware, API Endpoints, Static Assets) → Cloud/Orchestration Layer (K8s Control Plane, Cloud IAM, CI/CD Pipeline, Container Registry, Service Mesh) | Original |
| 22.2 | 22 | sequenceDiagram | Misconfiguration Detection and Remediation Workflow | Researcher → Automated Scanners (Nuclei, Nikto, ZAP, Checkov, kube-linter, Prowler) → Findings → Manual Verification → Baseline Comparison → Remediation Plan → Hardening Implementation → Drift Detection → Verification Scan → Report | Original |
| 22.3 | 22 | flowchart | Secure Configuration Baseline Repository Structure | /baselines/ → {web-servers/, databases/, kubernetes/, cloud/, ci-cd/} → /policies/ → {opa/, checkov/, custom/} → /scripts/ → {verify-baselines.sh, drift-detect.sh, remediate.sh} → /environments/ → {dev/, staging/, prod/} → /docs/ → {hardening-checklists.md, change-log.md} | Original |
| 23.1 | 23 | flowchart | Information Disclosure Attack Surface Across Stack Layers | Client Layer (Error pages, Source maps, Debug endpoints, Default pages) → Application Layer (Verbose errors, Stack traces, Source code, Config exposure) → Platform Layer (Server headers, Directory listings, Backup files, Debug files) → Infrastructure Layer (Cloud storage, API errors, CDN cache, LB configs) | Original |
| 23.2 | 23 | sequenceDiagram | Error Handling and Debug Endpoint Detection Workflow | Researcher → Target Application → Trigger Errors (Invalid input, Missing params, Edge cases) → Capture Responses → Analyze for Disclosure (Stack traces, Paths, Config, Source) → Enumerate Debug Endpoints (/debug, /actuator, /health, /metrics) → Verify Exposure → Document Findings → Report | Original |
| 23.3 | 23 | flowchart | Secure Error Page Repository Structure | /error-pages/ → {400/, 401/, 403/, 404/, 500/, 502/, 503/} → /templates/ → {generic-error.html, error-header.html, error-footer.html, tracking-id.html} → /middleware/ → {error-handler.js, logging-middleware.js, sanitization-middleware.js} → /config/ → {production.json, staging.json, development.json} → /tests/ → {error-page.test.js, disclosure.test.js} | Original |
| 24.1 | 24 | flowchart | Authentication Attack Surface Across Stack Layers | Client/Browser Layer (Login/Registration Forms, Client Validation, Cookie/Token Storage) → Application/API Layer (Login endpoints, Rate Limiting/Throttling, Password Hashing/Verify, Session Generation) → Identity Provider Layer (OAuth 2.0/OIDC Endpoints, SAML ACS Endpoint, Third-Party SSO) → Infrastructure Layer (User Database/Password Hashes, Redis Session Store, JWT Signing Secrets) | Original |
| 24.2 | 24 | sequenceDiagram | Session Regeneration and Authentication Flow | User → App (POST /api/v1/login with credentials) → App (Verify credentials with Argon2id) → Security Check: Regenerate Session ID → SessionStore (Create new session token, destroy old) → User (Set-Cookie: session=xyz; Secure; HttpOnly; SameSite=Lax) → User → App (GET /dashboard with Cookie) → SessionStore (Validate session) → App (Dashboard Rendered) | Original |
| 24.3 | 24 | flowchart | Secure Authentication and MFA Verification Workflow | User Submits Credentials → Credentials Valid? (No: Increment Failed Attempts/Rate Limit; Yes: MFA Enabled? No: Regenerate Session & Issue Cookie; Yes: Issue Temp Auth Token & Request MFA → User Submits TOTP/FIDO2 → MFA Valid? No: Reject & Increment Counter; Yes: Regenerate Session & Issue Cookie) | Original |
| 25.1 | 25 | flowchart | Session Management Architecture Across Stack Layers | Client Layer (Login Forms, Cookie/Token Storage, Client Validation) → Application Layer (Session Middleware, Token Generation/Validation, Rotation Logic, Concurrent Limit Enforcement) → Session Store Layer (Redis: Session Data, Idle TTL, Absolute TTL, Per-User Sorted Sets, Atomic Lua Scripts) → Infrastructure Layer (TLS Termination, Load Balancer Session Affinity, Secure Cookie Flags) | Original |
| 25.2 | 25 | sequenceDiagram | Secure Session Lifecycle and Fixation Prevention | User → App (POST /login) → App (Verify Credentials) → App (Security Check: Regenerate Session ID) → Session Store (Create New Session, Destroy Pre-Auth Session) → User (Set-Cookie: session=xyz; Secure; HttpOnly; SameSite=Lax; __Host-) → User → App (GET /dashboard) → Session Store (Validate Session + Idle/Absolute TTL) → App (Render Dashboard) → [Idle Timeout] Session Store (Auto-Expire) → [Absolute Timeout] Session Store (Force Rotation) → [Privilege Change] App (Rotate Session) → Session Store (Atomic Replace) | Original |
| 25.3 | 25 | flowchart | Session Validation and Rotation Decision Flow | Request Received → Session ID Present? (No: Issue New Session; Yes: Validate in Store) → Session Valid? (No: Reject + Log; Yes: Check Idle TTL) → Idle Expired? (Yes: Destroy + Issue New; No: Check Absolute TTL) → Absolute Expired? (Yes: Force Rotation + Re-auth; No: Check Privilege Change) → Privilege Changed? (Yes: Rotate Session + Preserve Data; No: Update Last Activity + Extend Idle TTL) → Allow Request | Original |
| 26.1 | 26 | flowchart | IDOR Attack Concept | User A requests /user/123 → Server returns User A data | User B requests /user/123 → Server returns User B data (no check) | Original |
| 27.1 | 27 | flowchart | SQL Injection Concept | User input → String concatenation → Altered SQL query → Database executes | Original |
| 28.1 | 28 | flowchart | XSS Types | Reflected | Stored | DOM-based | Original |
| 29.1 | 29 | sequenceDiagram | CSRF Attack | Victim → Evil site → Forged request → Victim's cookies → Target app | Original |
| 30.1 | 30 | flowchart | SSRF Concept | Attacker supplies URL → Server fetches → Internal resource exposed | Original |
| 31.1 | 31 | flowchart | Path Traversal | ../../../etc/passwd → Outside intended directory | Original |
| 32.1 | 32 | flowchart | File Upload Risks | Double extension | MIME spoofing | Web shell | Path traversal | Original |
| 33.1 | 33 | flowchart | OS Command Injection | User input → Shell exec → Arbitrary command | Original |
| 34.1 | 34 | flowchart | XXE Concept | External entity → SYSTEM file:// → Local file disclosed | Original |
| 35.1 | 35 | flowchart | Insecure Deserialization | Untrusted data → Deserialize → Gadget chain → RCE | Original |
| 36.1 | 36 | flowchart | SSTI Concept | User input → Template engine → Expression executed | Original |
| 37.1 | 37 | flowchart | Security Headers | CSP | X-Frame-Options | X-Content-Type-Options | HSTS | Referrer-Policy | Original |
| 38.1 | 38 | flowchart | Open Redirect | /redirect?url=evil.com → Phishing | Original |
| 40.1 | 40 | flowchart | Race Condition TOCTOU | Check → Use → Time window between | Original |
| 41.1 | 41 | flowchart | HTTP Caching | Cache-Control | Expires | ETag | Vary | Original |
| 42.1 | 42 | flowchart | Crypto Mistakes | Weak algo | Hardcoded key | Predictable randomness | Custom crypto | Original |
| 43.1 | 43 | flowchart | Prototype Pollution | __proto__ merge → Object.prototype modified | Original |

---

## Part V — API, Cloud and Modern Application Security (Chapters 44–51)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 44.1 | 44 | flowchart | REST API Security | API key/Bearer token → AuthZ ownership check → Schema validation → Rate limit | Original |
| 46.1 | 46 | sequenceDiagram | OAuth 2.0 Authorization Code Flow | Client → Authz Server → Resource Owner → Authz Code → Token → Resource Server | RFC 6749 |
| 46.2 | 46 | flowchart | JWT Structure | Header | Payload | Signature | RFC 7519 |
| 47.1 | 47 | flowchart | Mass Assignment | Client fields → Auto-map → Model → Role field changed | Original |
| 48.1 | 48 | sequenceDiagram | WebSocket Handshake | HTTP Upgrade → WSS → Auth → Messages | Original |
| 49.1 | 49 | flowchart | Cloud Shared Responsibility | Provider: Physical/Hypervisor | Customer: Data/IAM/App/OS | Generic cloud model |
| 49.2 | 49 | flowchart | IAM Policy Evaluation | User → Role → Policy → Allow/Deny | Original |
| 50.1 | 50 | flowchart | Container Security Layers | Host → Runtime → Image → App | Original |
| 51.1 | 51 | flowchart | Secure CI/CD Pipeline | Build → SAST → SCA → Container scan → Deploy → Signed release | Original |

---

## Part VI — Security Tools and Technologies (Chapters 52–60)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 53.1 | 53 | flowchart | Burp Suite Architecture | Proxy → Target → Repeater → Scanner → Decoder | PortSwigger docs |
| 54.1 | 54 | flowchart | ZAP Architecture | Proxy → Spider → Passive scan → Active scan → Alerts | ZAP docs |
| 56.1 | 56 | flowchart | Semgrep Rule Match | Pattern → Metavariable → Match → Severity | Semgrep docs |
| 58.1 | 58 | flowchart | Trivy Scan Targets | Container image | Filesystem | Git repo | IaC | Trivy docs |

---

## Part VII — Defensive Security Engineering (Chapters 61–67)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 61.1 | 61 | flowchart | STRIDE Threat Categories | Spoofing | Tampering | Repudiation | Info Disclosure | DoS | Elevation of Privilege | Generic threat model |
| 61.2 | 61 | flowchart | Data Flow Diagram with Trust Boundaries | External entity → Process → Data store → Data flow → Trust boundary | Generic DFD |
| 67.1 | 67 | flowchart | Incident Response Phases | Preparation → Detection → Containment → Eradication → Recovery → Post-mortem | NIST SP 800-61 concept |

---

## Part VIII — Professional Bug Bounty Research (Chapters 68–70)

| Fig # | Chapter | Type | Title | Components | Source |
|-------|---------|------|-------|------------|--------|
| 69.1 | 69 | flowchart | CVSS Metric Groups | Base | Temporal | Environmental | FIRST CVSS v3.1 |

---

## Part IX — Final Projects (No fixed figures; diagrams per project)

---

## Figure Standards Checklist (per figure)

- [ ] Mermaid syntax valid (flowchart/sequenceDiagram/classDiagram/stateDiagram)
- [ ] Figure number assigned (Chapter.FIG)
- [ ] Title included
- [ ] All components labeled
- [ ] Interpretive explanation (1–2 paragraphs) follows the diagram
- [ ] Caption included
- [ ] Source attributed (standard name or "Original")
- [ ] Cross-referenced in chapter text ("See Figure X.Y")

---

## Register Maintenance

- Figures are drafted alongside each chapter in Stage 3.
- The Technical Verification register confirms each figure's Mermaid syntax renders correctly.
- The Chapter Progress register tracks figure completion per chapter.

## Chapter 9 Figures
- **Figure 9.1**: Command Execution and POSIX Permission Enforcement Architecture (Flowchart) — Section 5 / Section 11. Illustrates shell parsing, kernel syscall validation, and FHS access.
- **Figure 9.2**: Kernel Permission Evaluation Sequence during File Access (Sequence Diagram) — Section 11. Shows inode security checks against UID/GID.

## Chapter 10 Figures
- **Figure 10.1**: Windows Security Stack Architecture (Flowchart) — Section 5. Hardware-to-User security layers.
- **Figure 10.2**: Windows UAC and ACL Evaluation Sequence (Sequence Diagram) — Section 11. Interaction between SRM, UAC, and Objects.

## Chapter 11 Figures
- **Figure 11.1**: PowerShell Engine Architecture and Object Pipeline (Flowchart) — Section 5. Illustrates the flow from host through parser, pipeline processor, cmdlet execution emitting .NET objects, and provider abstraction layer.
- **Figure 11.2**: PowerShell Script Execution, AMSI Scanning, and Logging Flow (Sequence Diagram) — Section 11. Shows the critical defensive interception points: AST parsing for Script Block Logging, and AMSI scanning before execution.

## Chapter 12 Figures
- **Figure 12.1**: WSL2 Architecture: Hyper-V Utility VM with Linux Kernel and Plan9 Filesystem Integration (Flowchart) — Section 5 / Section 11. Shows the host-hypervisor-VM boundary, the Linux kernel/init, user namespace, 9P filesystem server for Windows mounts, and SMB exposure of the Linux root. Networking modes (NAT vs Mirrored) are depicted as optional configurations.
- **Figure 12.2**: WSL2 Command Execution and Filesystem Access Sequence (Sequence Diagram) — Section 6 / Section 11. Traces a `wsl` command from Windows Terminal through the host, VMBus, VM boot, init, Plan9 filesystem server, and back. Highlights the 9P protocol for `/mnt/c` access and binfmt_misc registration for interop.

## Chapter 13 Figures
- **Figure 13.1**: VM Networking Modes: NAT, Bridged, Host-Only, Internal (Flowchart) — Section 5 / Section 11. Shows the host's virtual switch manager creating four switch types, each connecting guest VMs to different network scopes. NAT provides outbound internet via host IP; Bridged gives guests their own LAN IP; Host-only restricts traffic to host-guest; Internal isolates guests from both host and LAN.
- **Figure 13.2**: Snapshot Lifecycle: Branching Timeline for Bug Bounty Research (Flowchart) — Section 6 / Section 11. Shows a base disk with a linear snapshot chain (Clean → Tools → Recon) branching into two parallel exploit test paths (A and B). Each snapshot is a differencing disk; reverting to "Recon Complete" allows testing alternative exploits without re-running reconnaissance.

## Chapter 14 Figures
- **Figure 14.1**: Docker Architecture: Client, Daemon, Image Store, Containers, Registry (Flowchart) — Section 5 / Section 11. Shows the Docker CLI client talking to the daemon over a REST API, the daemon orchestrating containerd and the OCI runtime, image layers stored via the union filesystem (overlay2), and running containers sharing those layers. The registry (Docker Hub or private) is the source of image layers. Color coding: Client (blue), Daemon (orange), Registry (green).
- **Figure 14.2**: Container vs. Virtual Machine (Flowchart) — Section 11. Left: each VM runs its own guest kernel on virtualized hardware provided by a hypervisor (orange), with a full guest user space and application stack. Right: containers share the host kernel (green), isolated by namespaces and cgroups managed by the container runtime (blue). Containers start faster and use less disk/memory but share the kernel attack surface. Yellow highlights the kernel boundary.

## Chapter 15 Figures
- **Figure 15.1**: Browser DevTools Architecture (Flowchart) — Section 5 / Section 11. Shows the browser process (networking, cookies, cache, TLS verification) and renderer process (JavaScript engine, DOM, storage APIs) with DevTools frontend attaching via CDP/Remote Debugging Protocol. DevTools inspects the renderer internals while the browser process handles cross-origin network concerns. Components are color-coded: Browser Process (blue), Renderer Process (green), DevTools attachment (orange), External target (purple).
- **Figure 15.2**: DevTools Security Research Workflow (Flowchart) — Section 11. Shows the primary DevTools panels (Network, Sources/Debugger, Application/Storage, Security, Console) and their security-focused outputs feeding into automated testing, source-to-sink tracing, data auditing, TLS validation, and dynamic testing. The workflow traces a typical bug bounty reconnaissance session from target interaction through each panel's specialized output to actionable testing artifacts (HAR export, breakpoints on sinks, storage audit reports, certificate details, CSP violations). Key decision points are highlighted in orange (DevTools entry point) and the five panel outputs in orange (actionable security data).

## Chapter 16 Figures
- **Figure 16.1**: Bug Bounty Ecosystem Architecture (Flowchart) — Section 5 / Section 11. Shows the major bug bounty platforms (HackerOne, Bugcrowd, Intigriti, YesWeHack, Open Bug Bounty) connecting to program types (VDP, Bug Bounty, Hybrid), researchers flowing through registration/KYC/scope review, and the submission lifecycle from triage through validation to rewards and disclosure. Platforms are color-coded (blue), program types (green), researcher journey (orange), submission flow (purple).
- **Figure 16.2**: Researcher Journey (Flowchart) — Section 11. Detailed end-to-end flow from initial platform registration through KYC/identity verification, program selection and scope review, authorized testing within scope boundaries, finding documentation with evidence, report submission via platform templates, triage and validation by program staff, reward/payout processing, coordinated disclosure timeline management, and Hall of Fame/leaderboard recognition. Decision points (scope compliance, severity assessment, duplicate checking) highlighted in orange. Safe harbor and legal protection boundaries marked in green.

## Chapter 17 Figures
- **Figure 17.1**: Scope Interpretation Decision Tree (Flowchart) — Section 5 / Section 11. Shows the flow from program policy through scope parsing (explicit inclusions, wildcards/CIDRs, mobile apps, APIs), exclusion filtering, RoE validation (rate limits, prohibited techniques, data handling, attribution, testing windows), compliant test plan generation, scope decision logging, and final testing execution with scope compliance attestation. Red highlights exclusion filtering; orange highlights RoE validation; green highlights compliant outputs.
- **Figure 17.2**: RoE Compliance Checklist Decision Flow (Flowchart) — Section 11. A step-by-step decision tree for every target: explicit inclusion check → wildcard/CIDR expansion → exclusion filter → rate limit validation → technique allowance → data handling compliance → attribution validation → testing window check → decision log → test execution → evidence collection → report drafting → scope compliance attestation. Red nodes = hard stops (excluded/prohibited); Yellow = conditional delay (throttle); Green = approved path.

## Chapter 18 Figures
- **Figure 18.1**: Application Attack Surface Mapping Architecture (Flowchart) — Section 5 / Section 11. Shows the six primary attack surface categories (Network, Application, Data, Human, Supply Chain, Client-Side) feeding into a unified attack surface catalog. Each category decomposes into specific entry points: Network (ports, services, protocols), Application (parameters, headers, cookies, endpoints, file uploads, WebSockets), Data (PII, secrets, tokens), Human (social engineering vectors, error messages), Supply Chain (dependencies, CI/CD, third-party integrations), Client-Side (DOM sources, JavaScript sinks, storage). Color coding: Network (blue), Application (green), Data (purple), Human (orange), Supply Chain (red), Client-Side (teal), Catalog (gold).
- **Figure 18.2**: Layered Attack Surface Enumeration Flow (Flowchart) — Section 6 / Section 11. Illustrates the four-layer enumeration methodology: Layer 1 — Passive Reconnaissance (DNS enumeration, certificate transparency, search engines, public archives, third-party intel); Layer 2 — Active Crawling & Discovery (spidering, API schema retrieval, JavaScript analysis, robots.txt/sitemap parsing); Layer 3 — Parameter & Input Discovery (query parameters, body parameters, headers, cookies, file upload fields, GraphQL introspection); Layer 4 — Deep Analysis & Prioritization (taint analysis, source-to-sink tracing, trust boundary mapping, exploitability scoring, coverage gain calculation). Each layer outputs artifacts feeding the next layer and the unified catalog. Decision diamonds show prioritization gates: Coverage Gain > threshold → deep analysis; Exploitability × Impact / Effort > score → high priority.

## Chapter 19 Figures
- **Figure 19.1**: RBAC Decision Flow (Flowchart) — Section 5 / Section 11. Shows the complete RBAC authorization flow from an incoming request through the subject-role lookup, role-permission matrix, permission-action matching, and final allow/deny decision. Components include: Request → Subject Identity Resolution → Role Assignment Lookup → Role Hierarchy Traversal → Permission Aggregation → Action Matching → Decision (Allow/Deny) → Audit Log. Color coding: Request input (blue), Resolution/Traversal (green), Decision logic (orange), Audit (purple). Decision diamonds highlight where role inheritance terminates and where implicit deny applies.
- **Figure 19.2**: ABAC Decision Flow (Sequence Diagram) — Section 11. Illustrates the attribute-based access control evaluation sequence using OPA/Rego. Participants: Client → Policy Enforcement Point (PEP) → Policy Decision Point (PDP/OPA) → Policy Information Point (PIP) → Policy Administration Point (PAP). Flow: Request arrives at PEP → PEP extracts subject/object/action/environment attributes → PDP queries PIP for additional attributes → PDP evaluates Rego policy against combined attributes → Decision (allow/deny/obligations) returned to PEP → PEP enforces with obligations (logging, masking, MFA step-up). Color coding: Client/PEP (blue), PDP/OPA (green), PIP (orange), PAP (purple). Obligations and advice annotations shown as dashed return messages.

## Chapter 20 Figures
- **Figure 20.1**: HTTP Request Anatomy (Flowchart) — Section 5 / Section 11. Shows the complete HTTP request structure per RFC 9112 and RFC 9110: Request-line (method SP request-target SP HTTP-version CRLF), header fields (name: value pairs), blank line delimiter (CRLF), and message body framed by Content-Length or Transfer-Encoding: chunked. Color coding: Request-line (blue), Headers (green), Body delimiter (orange), Body (purple).
- **Figure 20.2**: HTTP Response Anatomy (Flowchart) — Section 5 / Section 11. Shows the complete HTTP response structure per RFC 9112 and RFC 9110: Status-line (HTTP-version SP status-code SP reason-phrase CRLF), header fields, blank line delimiter, and message body framed by Content-Length, Transfer-Encoding: chunked, or special cases per RFC 9112 Section 6. Color coding: Status-line (blue), Headers (green), Body delimiter (orange), Body (purple).

## Chapter 21 Figures
- **Figure 21.1**: Research Evidence Architecture (Flowchart) — Section 5 / Section 11. Shows the end-to-end research evidence pipeline: a research session produces notebook entries (version-controlled in Git), which feed evidence collection and classification (observational, computational, testimonial, environmental). Integrity controls apply SHA-256 hashing, GPG clearsigning, and RFC 3161 trusted timestamping to each artifact. The evidence manifest aggregates all artifacts with their integrity metadata. Reproducible PoC scripts (parameterized, pinned dependencies, idempotent, machine-readable output) validate findings. The final report package consumes the manifest and PoC outputs. Color coding: Research input (blue), Notebook/Git (green), Evidence processing (orange), Integrity controls (red), Manifest/PoC (purple), Report output (gold).
- **Figure 21.2**: Evidence Lifecycle Sequence Diagram (Sequence Diagram) — Section 6 / Section 11. Illustrates the chronological evidence lifecycle: Researcher creates a notebook entry → Evidence artifact collected → SHA-256 hash computed → GPG clearsign applied → TSA timestamp requested and received → Evidence manifest updated with all integrity metadata → Verification step re-computes hash, validates signature, checks timestamp → Verified artifacts included in final report package. Participants: Researcher, Notebook (Git), Evidence Store, Hash Function, GPG Key, TSA Server, Manifest Generator, Verifier, Report Builder. Dashed lines indicate cryptographic operations; solid lines indicate data flow. Color coding: Human actions (blue), Automated processing (green), Cryptographic operations (red), Verification (orange), Report generation (purple).
- **Figure 21.3**: Standardized Evidence Package Directory Layout (Flowchart) — Section 11. Shows the canonical directory structure for a reproducible evidence package: /evidence/{session-id}/{raw/, processed/, manifest.json, hash.sha256, signature.asc, timestamp.tsr} for evidence artifacts with integrity proofs; /reproducible-poc/{poc.py, requirements.lock, Dockerfile, README.md} for parameterized, pinned-dependency PoC scripts with containerized execution environment; /report/{finding.md, executive-summary.md, technical-details.md, remediation.md} for structured report components. Each component cross-references the evidence manifest for traceability. Color coding: Evidence tree (blue), PoC tree (green), Report tree (orange), Integrity artifacts (red), Cross-references (dashed purple).

## Chapter 22 Figures
- **Figure 22.1**: Security Misconfiguration Attack Surface Across Stack Layers (Flowchart) — Section 5 / Section 11. Shows the four-layer attack surface architecture for security misconfiguration: Infrastructure Layer (Load Balancer/WAF, CDN/Edge, Firewall/Security Groups) feeding into Platform Layer (Web Server nginx/Apache/IIS, App Server Node/Java/Go/Python/PHP, Database PostgreSQL/MySQL/MongoDB/Redis, Message Queue RabbitMQ/Kafka) which connects to Application Layer (Framework Configuration, Middleware Stack, API Endpoints, Static Assets/SPA) and Cloud/Orchestration Layer (Kubernetes Control Plane, Cloud IAM, CI/CD Pipeline, Container Registry, Service Mesh). Each layer enumerates specific misconfiguration vectors: default credentials, unnecessary features, verbose errors, missing headers, exposed services, and configuration drift. Color coding: Infrastructure (blue), Platform (green), Application (purple), Cloud/Orchestration (orange), Misconfiguration vectors (red).
- **Figure 22.2**: Misconfiguration Detection and Remediation Workflow (Sequence Diagram) — Section 6 / Section 11. Illustrates the end-to-end detection and remediation lifecycle: Researcher initiates automated scanning with multiple scanners (Nuclei templates for web/framework/cloud, Nikto for web server, OWASP ZAP for application, Checkov/kube-linter for IaC/Kubernetes, Prowler for cloud) → Findings aggregated and deduplicated → Manual verification of high-severity findings against authorized test environment → Baseline comparison using secure configuration baselines repository → Remediation plan with prioritized hardening actions → Hardening implementation via Infrastructure-as-Code and configuration management → Continuous drift detection through scheduled scans → Verification scan confirming remediation → Final report generation. Participants: Researcher, Automated Scanners, Finding Aggregator, Manual Verifier, Baseline Store, Remediation Engine, Drift Detector, Verification Scanner, Report Generator. Dashed lines indicate policy-as-code evaluation; solid lines indicate data flow. Color coding: Automated detection (blue), Manual verification (green), Baseline/compliance (purple), Remediation (orange), Continuous monitoring (red), Reporting (gold).
- **Figure 22.3**: Secure Configuration Baseline Repository Structure (Flowchart) — Section 11. Shows the canonical directory structure for a version-controlled secure configuration baseline repository: /baselines/ containing technology-specific baselines (web-servers/ for nginx/Apache/IIS, databases/ for PostgreSQL/MySQL/MongoDB/Redis, kubernetes/ for Pod Security Standards/NetworkPolicies, cloud/ for AWS/Azure/GCP IAM and services, ci-cd/ for pipeline security) → /policies/ containing policy-as-code definitions (opa/ for Rego policies, checkov/ for Checkov custom checks, custom/ for organization-specific rules) → /scripts/ containing automation (verify-baselines.sh for compliance checking, drift-detect.sh for continuous monitoring, remediate.sh for automated remediation) → /environments/ containing environment-specific overrides (dev/, staging/, prod/ with progressive hardening) → /docs/ containing hardening checklists and change log. Color coding: Baselines (blue), Policies (green), Scripts (orange), Environments (purple), Documentation (gold).

## Chapter 23 Figures
- **Figure 23.1**: Information Disclosure Attack Surface Across Stack Layers (Flowchart) — Section 5 / Section 11. Shows the four-layer attack surface for information disclosure vulnerabilities: Client Layer (Error pages with stack traces, Source maps in production, Debug endpoints exposed, Default pages revealing tech stack) feeding into Application Layer (Verbose error messages with internal details, Stack traces exposing code paths, Source code exposure via backup files or .git, Configuration exposure through env files) which connects to Platform Layer (Server version headers, Directory listings exposing file structure, Backup files (.bak, ~, .orig), Debug files and logs) and Infrastructure Layer (Cloud storage bucket misconfiguration, API error responses with internal details, CDN caching of error pages, Load balancer configuration exposure). Each layer enumerates specific disclosure vectors. Color coding: Client (blue), Application (green), Platform (purple), Infrastructure (orange), Disclosure vectors (red).
- **Figure 23.2**: Error Handling and Debug Endpoint Detection Workflow (Sequence Diagram) — Section 6 / Section 11. Illustrates the detection methodology for information disclosure: Researcher interacts with Target Application → Triggers errors through invalid input, missing parameters, edge cases, and malformed requests → Captures and analyzes responses for disclosure indicators (stack traces, file paths, configuration snippets, source code fragments) → Enumerates common debug endpoints (/debug, /actuator, /health, /metrics, /trace, /env, /config) → Verifies exposure in production environment → Documents findings with evidence (response bodies, headers, endpoint paths) → Reports through authorized channels. Participants: Researcher, Target Application, Error Triggering Module, Response Analyzer, Debug Endpoint Enumerator, Evidence Collector, Report Generator. Dashed lines indicate automated scanning; solid lines indicate manual verification. Color coding: Reconnaissance (blue), Error analysis (green), Endpoint enumeration (orange), Evidence/documentation (purple), Reporting (gold).
- **Figure 23.3**: Secure Error Page Repository Structure (Flowchart) — Section 11. Shows the canonical directory structure for a secure error handling implementation: /error-pages/ containing HTTP-status-specific error pages (400/, 401/, 403/, 404/, 500/, 502/, 503/ each with generic user-friendly content) → /templates/ containing reusable components (generic-error.html with no stack traces, error-header.html with minimal branding, error-footer.html with support contact only, tracking-id.html for correlation without internals) → /middleware/ containing error handling logic (error-handler.js with environment-aware responses, logging-middleware.js with structured logging excluding sensitive data, sanitization-middleware.js for header/body scrubbing) → /config/ containing environment-specific settings (production.json with minimal errors, staging.json with enhanced debugging, development.json with full diagnostics) → /tests/ containing verification tests (error-page.test.js verifying no stack traces in production, disclosure.test.js verifying no sensitive data in error responses). Color coding: Error pages (blue), Templates (green), Middleware (orange), Config (purple), Tests (gold).

## Chapter 24 Figures
- **Figure 24.1**: Authentication Attack Surface Across Stack Layers (Flowchart) — Section 5 / Section 11. Shows the four-layer authentication attack surface architecture: Client/Browser Layer (Login/Registration Forms, Client Validation, Cookie/Token Storage) feeding into Application/API Layer (Authentication endpoints /api/v1/login, /api/v1/register, /api/v1/password-reset, Rate Limiting/Throttling, Password Hashing/Verification, Session Generation) which connects to Identity Provider Layer (OAuth 2.0/OIDC Endpoints, SAML Assertion Consumer Service, Third-Party SSO Integrations) and Infrastructure Layer (User Database/Password Hashes, Redis Session Store, JWT Signing Secrets). Each layer enumerates specific authentication vectors and trust boundaries. Color coding: Client (light blue #e1f5fe), Application (light green #e8f5e9), Identity Provider (light orange #fff3e0), Infrastructure (light purple #f3e5f5).
- **Figure 24.2**: Session Regeneration and Authentication Flow (Sequence Diagram) — Section 11. Illustrates the secure session management sequence upon successful authentication: User submits credentials via POST /api/v1/login → Application verifies credentials using Argon2id hashing → Security check triggers session regeneration (destroy old session, create new session token) → Session Store creates new session → Application returns Set-Cookie with Secure, HttpOnly, SameSite=Lax flags → User accesses protected resource (/dashboard) with new session cookie → Session Store validates session → Application renders dashboard. Participants: User, Application, Session Store. Color coding: User actions (blue), Application logic (green), Security checks (orange), Session management (purple).
- **Figure 24.3**: Secure Authentication and MFA Verification Workflow (Flowchart) — Section 11. Shows the complete authentication decision flow: User Submits Credentials → Credentials Valid? (No: Increment Failed Attempts/Rate Limit; Yes: MFA Enabled? No: Regenerate Session & Issue Cookie; Yes: Issue Temporary Auth Token & Request MFA → User Submits TOTP/FIDO2 → MFA Valid? No: Reject & Increment Counter; Yes: Regenerate Session & Issue Cookie). The diagram emphasizes defense-in-depth: rate limiting on failures, mandatory MFA for privileged accounts, session regeneration on both single-factor and multi-factor success paths, and token invalidation on MFA failure. Color coding: Initial authentication (light blue), Failure paths (red), MFA challenge (orange), Success paths (green), Temporary state (yellow).

## Chapter 25 Figures
- **Figure 25.1**: Session Management Architecture Across Stack Layers (Flowchart) — Section 5 / Section 11. Shows the four-layer session management architecture: Client Layer (Login Forms, Cookie/Token Storage, Client Validation) → Application Layer (Session Middleware, Token Generation/Validation, Rotation Logic, Concurrent Limit Enforcement) → Session Store Layer (Redis: Session Data, Idle TTL, Absolute TTL, Per-User Sorted Sets, Atomic Lua Scripts) → Infrastructure Layer (TLS Termination, Load Balancer Session Affinity, Secure Cookie Flags). Each layer enumerates specific session management controls and trust boundaries. Color coding: Client (light blue #e1f5fe), Application (light green #e8f5e9), Session Store (light orange #fff3e0), Infrastructure (light purple #f3e5f5).
- **Figure 25.2**: Secure Session Lifecycle and Fixation Prevention (Sequence Diagram) — Section 6 / Section 11. Illustrates the secure session lifecycle with fixation prevention: User → App (POST /login) → App (Verify Credentials) → App (Security Check: Regenerate Session ID) → Session Store (Create New Session, Destroy Pre-Auth Session) → User (Set-Cookie: session=xyz; Secure; HttpOnly; SameSite=Lax; __Host-) → User → App (GET /dashboard) → Session Store (Validate Session + Idle/Absolute TTL) → App (Render Dashboard) → [Idle Timeout] Session Store (Auto-Expire) → [Absolute Timeout] Session Store (Force Rotation) → [Privilege Change] App (Rotate Session) → Session Store (Atomic Replace). Participants: User, Application, Session Store. Color coding: User actions (blue), Application logic (green), Security checks (orange), Session management (purple), Token lifecycle (red).
- **Figure 25.3**: Session Validation and Rotation Decision Flow (Flowchart) — Section 11. Shows the complete session validation and rotation decision flow: Request Received → Session ID Present? (No: Issue New Session; Yes: Validate in Store) → Session Valid? (No: Reject + Log; Yes: Check Idle TTL) → Idle Expired? (Yes: Destroy + Issue New; No: Check Absolute TTL) → Absolute Expired? (Yes: Force Rotation + Re-auth; No: Check Privilege Change) → Privilege Changed? (Yes: Rotate Session + Preserve Data; No: Update Last Activity + Extend Idle TTL) → Allow Request. Emphasizes defense-in-depth: idle timeout 15–30 min, absolute timeout 4–8 hours, mandatory rotation on privilege change. Color coding: Normal flow (green), Expiry handling (orange), Security rotation (red), Rejection paths (purple).
