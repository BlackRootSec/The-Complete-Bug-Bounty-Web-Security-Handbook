# GLOSSARY OF TECHNICAL TERMS
## *The Complete Bug Bounty & Web Security Handbook*
**BlackRootSec** | Version 1.0 | Status: *In Progress*

**Standard:** ~400 entries. Each entry: term, concise definition, chapter where introduced, related terms (cross-references). Entries are alphabetical. This is a living document — terms are added as chapters are written.

---

## A

**Authentication Vulnerability** — A weakness in an application's mechanism for verifying the identity of a user or system, leading to unauthorized access, impersonation, or session compromise. Introduced: Chapter 24.

**Account lockout** — A defensive control that disables an account after a configured number of failed authentication attempts. Introduced: Chapter 24.

**Argon2id** — A memory-hard password hashing algorithm designed to resist GPU and ASIC cracking attacks by requiring significant memory and CPU resources; the recommended choice for password storage per OWASP and NIST. Introduced: Chapter 24.

**Absolute path** — A file system path that begins from the root directory (e.g., `/etc/passwd` on Linux, `C:\Windows\System32` on Windows). Introduced: Chapter 9.

**Absolute Timeout** — A hard limit on total session duration (typically 4–8 hours) after which the session is forcibly terminated and the user must re-authenticate, regardless of activity; limits the window of exposure if a session token is compromised. Introduced: Chapter 25.

**Argon2id** — A memory-hard password hashing algorithm designed to resist GPU and ASIC cracking attacks by requiring significant memory and CPU resources; the recommended choice for password storage per OWASP and NIST. Introduced: Chapter 24.

**Access control** — The mechanism by which a system grants or denies requests to access resources based on identity and permissions. Introduced: Chapter 19.

**Asset Inventory** — A catalog of all systems, applications, and services within an organization's attack surface; forms the basis for scope definition in bug bounty programs. Introduced: Chapter 17.

**Attack Surface Mapping** — The process of enumerating and documenting all entry points, endpoints, and exposed services of a target to understand its scope and risk profile. Introduced: Chapter 17.

**Account lockout** — A defensive control that disables an account after a configured number of failed authentication attempts. Introduced: Chapter 24.


**ACK** — Acknowledgment flag in TCP, used to confirm receipt of data. Introduced: Chapter 4.

**AMSI (Antimalware Scan Interface)** — A standard interface allowing scripts and applications to be scanned for malware at runtime. Introduced: Chapter 10.

**API** — Application Programming Interface, a defined boundary through which one program requests services from another; web APIs most commonly run over HTTP. Introduced: Chapter 7.

**API endpoint** — A specific URL path exposed by an API that represents a resource or operation (e.g., /api/orders/123). Introduced: Chapter 7.

**Application tier** — The server-side layer of a three-tier architecture that runs application code and business logic, mediating between the presentation tier (client) and the data tier (database). Introduced: Chapter 7.

**API Error Response** — An error message returned by an API that inadvertently exposes sensitive information such as stack traces, internal paths, database schemas, or configuration details, aiding attackers in reconnaissance. Introduced: Chapter 23.

**Attack surface** — The sum of all points where an application can receive input from untrusted sources. Introduced: Chapter 18.

**Attack Surface Mapping** — The process of enumerating and documenting all entry points, endpoints, and exposed services of a target to understand its scope and risk profile. Introduced: Chapter 17, expanded in Chapter 18.

**Attribute** — A name-value pair attached to an HTML element that provides additional information or configuration (e.g., `href`, `src`, `class`). Introduced: Chapter 6.

**Authentication** — The process of verifying the identity of a user, system, or service. Introduced: Chapter 19.

**Authorization** — The process of determining what an authenticated entity is permitted to do. Introduced: Chapter 19.

**Authorization Triangle** — The three vertices of an authorization decision: subject (active entity), object (resource), and action (operation). A decision of allow or deny requires evaluation of all three vertices against the active policy model. Introduced: Chapter 19.

**Auto-escaping** — A template engine feature that automatically encodes output for its context (HTML, JavaScript, etc.) to prevent injection. Introduced: Chapter 28.

---

## B

**Bearer token** — An access token used in OAuth 2.0 where possession of the token is sufficient to authorize requests. Introduced: Chapter 46.

**Binfmt_misc** — A Linux kernel feature that registers binary format handlers, enabling WSL2 to execute Windows executables (.exe) directly from Linux via WSL_INTEROP. Introduced: Chapter 12.

**Blackboxing / Ignore List** — Debugger setting to skip stepping through specified scripts (libraries, frameworks) while preserving their execution. Introduced: Chapter 15.

**Bug Bounty Scope** — The explicitly defined set of assets, vulnerability types, and testing techniques authorized for a bug bounty program; testing outside scope voids safe harbor. Introduced: Chapter 17.

**Bridged Networking** — A VM/WSL networking mode where the virtual interface connects directly to the physical network, receiving its own IP address from the LAN DHCP server. Introduced: Chapter 12, Chapter 13.

**Body** — The payload of an HTTP request or response message (e.g., HTML, JSON, form data). Introduced: Chapter 5.

**Brute force** — An attack method that systematically tries all possible combinations (e.g., passwords) until the correct one is found. *Not demonstrated in this book.* Introduced: Chapter 24 (defensive context only).

**Bug Bounty Program (BBP)** — A structured program offering monetary rewards for valid security vulnerabilities found within defined scope. Introduced: Chapter 16.

**Bug bounty** — A reward-based program where security researchers report vulnerabilities to an organization under defined scope and rules. Introduced: Chapter 1.

**Bounty** — Monetary reward paid for a validated vulnerability. Introduced: Chapter 16.

**Bind Mount** — A Docker mount type that maps a specific host directory or file into a container at a given path, providing direct access to the host filesystem; unlike volumes, bind mounts are not managed by Docker and can access any host path. Introduced: Chapter 14. See also: Volume.

---

## C

**Cache API** — An API for storing and retrieving network request/response objects, typically used by Service Workers to enable offline functionality. Introduced: Chapter 15.

**Certificate Transparency (CT)** — Public log framework for auditing TLS certificates; browsers require Signed Certificate Timestamps (SCTs) for trust. Introduced: Chapter 15.

**Chrome DevTools Protocol (CDP)** — JSON-RPC based protocol for instrumenting Chromium-based browsers; used by Puppeteer, Playwright, and DevTools frontend. Introduced: Chapter 15.

**cgroups (Control Groups)** — A Linux kernel feature that limits, accounts for, and isolates resource usage (CPU, memory, I/O, PIDs) of process groups; Docker uses cgroups to enforce container resource limits (--memory, --cpus, --pids-limit). Introduced: Chapter 14. See also: Container, Namespace.

**Container** — A lightweight, isolated runtime instance of a Docker image, created by the Docker daemon from image layers plus a writable container layer; shares the host kernel but has isolated namespaces and cgroups. Introduced: Chapter 14. See also: Image, Layer, Namespace, cgroups, Docker Daemon.

**Container escape** — A security vulnerability where a process breaks out of container isolation to access the host system; mitigated by user namespaces, --cap-drop ALL, --read-only, seccomp profiles, and non-root execution. Introduced: Chapter 14. See also: Namespace, Non-root user, Capability.

---

**Certificate Authority (CA)** — A trusted entity that issues digital certificates binding public keys to identities. Introduced: Chapter 4.

**Checksum** — A fixed-size value computed from data (e.g., SHA-256, SHA-512) used to verify integrity and detect corruption or tampering. Introduced: Chapter 8.

**Cloud Storage Exposure** — A misconfiguration where cloud storage buckets (e.g., AWS S3, Azure Blob, GCS) are publicly accessible, allowing unauthorized read/write access to sensitive data, source code, or configuration files. Introduced: Chapter 23.

**Controlled Folder Access** — A Windows Defender feature that protects designated folders from unauthorized modification by untrusted applications, mitigating ransomware and malicious writes. Introduced: Chapter 12.

**Coverage Gain** — The incremental increase in attack surface coverage achieved by a specific enumeration step or technique; used in prioritization scoring. Introduced: Chapter 18.

**Chain of Custody** — Chronological documentation of evidence handling, showing who collected, accessed, transferred, or modified evidence and when. Introduced: Chapter 21.

**CIA Triad** — Confidentiality, Integrity, Availability: the three core goals of information security. Introduced: Chapter 1.

**Clickjacking** — A UI redress attack where a victim is tricked into clicking on a concealed element, typically via an iframe. Introduced: Chapter 37.

**Coordinated Disclosure** — Agreed timeline between researcher and vendor for public vulnerability details after fix. Introduced: Chapter 16.

**CIDR** — Classless Inter-Domain Routing, a notation for IP address ranges (e.g., 192.168.1.0/24). Introduced: Chapter 3.

**Clickjacking** — A UI redress attack where a victim is tricked into clicking on a concealed element, typically via an iframe. Introduced: Chapter 37.

**ClientHello** — The first message in a TLS handshake, sent by the client to initiate a secure connection. Introduced: Chapter 4.

**Cmdlet** — A lightweight command implemented as a .NET class following Verb-Noun naming convention, the fundamental unit of PowerShell functionality. Introduced: Chapter 11.

**Content Security Policy (CSP)** — An HTTP header that restricts which sources can load scripts, styles, images, and other resources on a page. Introduced: Chapter 37.

**Content-Length** — Header field indicating the size of the message body in octets; used for message framing when Transfer-Encoding is not present. Introduced: Chapter 20.

**Cookie** — A small piece of data stored by the browser and sent with requests to the same origin, used for session management. Introduced: Chapter 5.

**CORS** — Cross-Origin Resource Sharing, a browser mechanism that allows or restricts cross-origin HTTP requests. Introduced: Chapter 37.

**Credential stuffing** — The automated use of breached username/password pairs against multiple services, exploiting password reuse. Introduced: Chapter 24 (defensive context only).

**Credential Stuffing** — The automated use of breached username/password pairs against multiple services, exploiting password reuse across platforms; mitigated by MFA, rate limiting, and credential breach monitoring. Introduced: Chapter 24 (defensive context only).

**Cross-Site Request Forgery (CSRF)** — An attack where a victim's browser is induced to send a state-changing request to an application where the victim is authenticated. Introduced: Chapter 29.

**Cross-Site Scripting (XSS)** — A vulnerability where untrusted data is included in a web page without proper encoding, causing the browser to execute script in the page's context. Introduced: Chapter 28.

**CSS** — Cascading Style Sheets, a stylesheet language used to describe the presentation of HTML documents, including colors, layout, and fonts. Introduced: Chapter 6.

**Chunked encoding** — A method of encoding HTTP message bodies where the payload is divided into chunks, each with its own size indicator (hex length prefix), allowing streaming without knowing the total length in advance. Introduced: Chapter 20 (defined in RFC 9112 Section 7.1). See also: Transfer-Encoding, Message framing.

## D

**Data Flow Diagram (DFD)** — A diagram showing how data moves through a system, used in threat modeling to identify trust boundaries. Introduced: Chapter 61.

**Denial of Service (DoS)** — An attack that makes a service unavailable to its intended users. *Not demonstrated in this book.* Introduced: Chapter 40 (defensive context only).

**Directory traversal** — See Path Traversal. Introduced: Chapter 31.

**Debug Endpoint** — An application endpoint (e.g., /debug, /actuator, /health, /metrics) exposed in production that provides internal application state, configuration, or diagnostics, enabling information disclosure. Introduced: Chapter 23.

**Debug File** — A file generated during development or debugging (e.g., .map, .log, .tmp, backup files) that is inadvertently deployed to production, potentially revealing source code, stack traces, or internal paths. Introduced: Chapter 23.

**Default Credentials** — Factory-set usernames and passwords that remain unchanged after deployment (e.g., admin/admin, root/root, postgres/postgres). Introduced: Chapter 22.

**Default Page** — A web server's built-in default document (e.g., index.html, default.aspx, welcome.php) that may reveal server version, technology stack, or directory structure when no application index is present. Introduced: Chapter 23.

**Directory Browsing** — A web server feature that lists directory contents when no default index file is present, potentially exposing source code, backup files, configuration files, or hidden endpoints to unauthorized users. Introduced: Chapter 23.

**Directory Listing** — A web server feature that displays the contents of a directory when no index file (e.g., index.html) is present, potentially exposing source code, backup files, or hidden endpoints. Introduced: Chapter 22.

**Disclosure Timeline** — The agreed schedule between researcher and vendor for coordinated public disclosure after a fix is deployed. Introduced: Chapter 16.

**Exclusion** — An explicitly out-of-scope asset, vulnerability class, or technique defined in a program's rules of engagement; testing exclusions voids safe harbor protections. Introduced: Chapter 17.

**Explicit Scope** — Scope defined by an enumerated list of in-scope assets (domains, IPs, APIs, mobile apps) with no ambiguity; preferred over implicit scope for clarity and safe harbor assurance. Introduced: Chapter 17.

**DNS** — Domain Name System, which resolves hostnames to IP addresses. Introduced: Chapter 4.

**Document root** — The directory from which a web server serves files (e.g., /var/www/html on Apache, C:\inetpub\wwwroot on IIS). Introduced: Chapter 7.

**Differencing Disk** — A virtual disk that stores only changes from a parent disk, enabling snapshot chains and efficient storage; used by Hyper-V (AVHDX), VirtualBox (differencing VDI), and VMware (delta VMDK). Introduced: Chapter 13.

**Docker Daemon** — The background service (dockerd) that manages Docker objects (images, containers, networks, volumes) and exposes the Docker API; communicates with the client via REST over Unix socket or TCP. Introduced: Chapter 14. See also: Dockerfile, Image, Container.

**Dockerfile** — A text file containing instructions to build a Docker image (e.g., FROM, RUN, COPY, CMD, ENTRYPOINT, USER); each instruction creates a new layer. Introduced: Chapter 14. See also: Image, Layer, Docker Daemon.

**DOM** — Document Object Model, a tree representation of an HTML document that scripts can read and modify. Introduced: Chapter 6.

**Domain** — A namespace in the DNS hierarchy (e.g., example.com). Introduced: Chapter 3.

**Duplicate** — A report for a vulnerability already reported by another researcher; typically receives no bounty under FCFS. Introduced: Chapter 16.

**Duplicate Policy** — The program-specific rule determining how duplicate vulnerability reports are handled (e.g., first-come-first-served, collaborative split). Introduced: Chapter 16.

**Virtual host** — A web server configuration that serves multiple domain names from a single server instance, each with its own document root and settings. Introduced: Chapter 7.

---

## E

**Element** — An HTML component defined by a start tag and end tag (or a self-closing tag), possibly containing attributes and child content; the basic building block of the DOM tree. Introduced: Chapter 6.

**Error-Based Disclosure** — Information leakage through application error messages (stack traces, database errors, framework exceptions) that reveal internal architecture, technology stack, file paths, or sensitive data to unauthorized users. Introduced: Chapter 23.

**Environment lock** — A file pinning exact versions of all dependencies (tools, libraries, container image digests) required to reproducibly execute proof-of-concept scripts. Introduced: Chapter 21.

**Evidence Manifest** — A cryptographic inventory listing every evidence file with its hash (typically SHA-256), enabling tamper detection. Introduced: Chapter 21.

**Encryption** — The process of converting plaintext into ciphertext using an algorithm and key, so that only authorized parties can read it. Introduced: Chapter 42.

**Entity** — In XML, a named piece of content; external entities can reference local files or remote resources (basis of XXE). Introduced: Chapter 34.

**Event loop** — JavaScript's concurrency mechanism that processes the call stack, task queue, and microtasks in order, enabling non-blocking I/O in a single-threaded runtime. Introduced: Chapter 6.

**Entry Point** — A location in an application where untrusted input can enter the system (e.g., URL parameters, headers, cookies, file uploads, WebSocket messages). Introduced: Chapter 18. See also: Attack surface, Source (Client-Side).

**Execution Policy** — A safety rule in PowerShell that determines which scripts can run (Restricted, AllSigned, RemoteSigned, Unrestricted, Bypass); not a security boundary. Introduced: Chapter 11.

**Exfiltration** — The unauthorized transfer of data from a system. *Prohibited in this book's exercises.* Introduced: Chapter 2 (ethical context).

**First-Come, First-Served (FCFS)** — Duplicate resolution policy awarding bounty to the first valid report. Introduced: Chapter 16.

## F

**FHS** — Filesystem Hierarchy Standard, defining directory structure and path conventions in Linux. Introduced: Chapter 9.

**Firewall** — A network security system that monitors and controls incoming and outgoing traffic based on rules. Introduced: Chapter 10.

**Same-origin policy** — A browser security restriction that prevents scripts from reading resources from a different origin (scheme, host, port). Introduced: Chapter 6.

---

## G

**GRUB** — GRand Unified Bootloader, the default bootloader for most Linux distributions including Kali; manages multi-boot and kernel selection at startup. Introduced: Chapter 8.

**GPG Clearsign** — A digital signature format that wraps the signed data in plaintext alongside the signature, allowing verification without extracting the original. Introduced: Chapter 21.

**Hall of Fame / Leaderboard** — Public ranking of researchers by bounties, signal, or valid reports. Introduced: Chapter 16.

---

## H

**Handshake (TLS)** — The initial negotiation between client and server to establish a secure TLS connection. Introduced: Chapter 4.

**HAR (HTTP Archive)** — JSON format for exporting/importing network waterfall data including requests, responses, timings, and headers. Introduced: Chapter 15.

**Host-only Networking** — A VM network isolation mode where virtual machines communicate only with the host and each other through a dedicated virtual switch, with no access to the physical network or internet. Introduced: Chapter 13.

**Hypervisor** — The software layer (Type 1 bare-metal or Type 2 hosted) that creates and manages virtual machines by abstracting physical hardware resources. Introduced: Chapter 13.

**Hash** — A fixed-size output produced by a hash function from variable-size input; used for integrity verification and password storage. Introduced: Chapter 42.

**Header** — Metadata sent with an HTTP request or response (e.g., Content-Type, Set-Cookie, Authorization). Introduced: Chapter 5.

**HSTS** — HTTP Strict Transport Security, a header that tells browsers to only connect over HTTPS. Introduced: Chapter 37.

**Hardening** — The process of reducing a system's attack surface by disabling unnecessary features, applying least privilege, configuring secure defaults, and removing default credentials. Introduced: Chapter 22.

**HTML** — Hypertext Markup Language, the standard markup language for web pages. Introduced: Chapter 6.

**HTTP** — Hypertext Transfer Protocol, the foundation of data communication on the web. Introduced: Chapter 5.

**HTTP method** — The action the client requests the server to perform (GET, POST, PUT, DELETE, HEAD, OPTIONS). Introduced: Chapter 5.

**HTTP/2** — A binary, multiplexed version of HTTP with header compression (HPACK), allowing multiple requests over one connection. Introduced: Chapter 5.

**HTTP/3** — HTTP over QUIC (UDP), reducing connection setup latency and eliminating head-of-line blocking at the transport layer. Introduced: Chapter 5.

**HTTPS** — HTTP over TLS, providing encrypted communication. Introduced: Chapter 5.

**Header field** — A name-value pair in the HTTP header section conveying metadata about the message, sender, target resource, or connection. Syntax: `Field-Name: field-value`. Introduced: Chapter 20.

**Hop-by-hop header** — An HTTP header consumed by intermediaries and not forwarded to the next hop (e.g., Connection, Keep-Alive, Proxy-Authenticate, Proxy-Authorization, TE, Trailer, Transfer-Encoding, Upgrade). Defined in RFC 9110 Section 7.6.1. Introduced: Chapter 20.

**Host header** — Mandatory HTTP/1.1 request header specifying the target host and port (origin-form requests) or forwarded host (via X-Forwarded-Host). Used for virtual hosting and cache keys; must be validated against an allowlist to prevent Host header injection. Introduced: Chapter 20.

**HTTP message framing** — The mechanism delimiting the message body: Transfer-Encoding: chunked (highest priority), Content-Length, special cases for 1xx/204/304/CONNECT, or connection close (legacy). Defined in RFC 9112 Section 6. Introduced: Chapter 20.

**HTTP request smuggling** — An attack exploiting framing disagreements between frontend and backend parsers (CL.TE, TE.CL, TE.TE variants), allowing an attacker to smuggle a request that the backend interprets differently than the frontend. Introduced: Chapter 20.

**HTTP response splitting** — An attack where CRLF injection into a response header (e.g., Location, Set-Cookie) terminates headers early and injects a second response body, potentially poisoning caches or stealing credentials. Introduced: Chapter 20.

---

## I

**Idempotent method** — An HTTP method that produces the same result whether invoked once or multiple times (GET, PUT, DELETE, HEAD, OPTIONS). Introduced: Chapter 5.

**Idempotent PoC** — A proof-of-concept script that produces identical results on every execution without side effects, enabling safe re-validation. Introduced: Chapter 21.

**Idle Timeout** — A configurable duration of inactivity (typically 15–30 minutes) after which a session is automatically invalidated; resets on each valid request. Introduced: Chapter 25.

**IDOR** — Insecure Direct Object Reference, where an application exposes a direct reference to an internal object (e.g., database key) without checking authorization. Introduced: Chapter 26.

**Information Disclosure** — A vulnerability where an application reveals more data than intended to unauthorized users. Introduced: Chapter 23.

**Inode** — A data structure in a Unix-like filesystem that stores metadata about a file or directory, excluding its name and actual data. Introduced: Chapter 9.

**Image** — A read-only, content-addressed filesystem template (identified by SHA-256 digest) built from layered Dockerfile instructions; serves as the blueprint for containers. Introduced: Chapter 14. See also: Layer, Dockerfile, Registry, Container.

**Implicit Scope** — Scope inferred from general program descriptions or asset categories without explicit enumeration; riskier than explicit scope because boundaries are ambiguous and may lead to unintentional out-of-scope testing. Introduced: Chapter 17.

**Input validation** — The process of checking that user-supplied data meets expected criteria (type, length, format) before processing. Introduced: Chapter 63.

**Internal Networking** — A VM network isolation mode where virtual machines communicate only with each other on a completely isolated virtual network, with no access to the host, physical network, or internet. Introduced: Chapter 13.

**Snapshot** — A point-in-time capture of a VM's state (memory, disks, configuration) enabling rollback; implemented via differencing disks forming a branching timeline. Introduced: Chapter 13.

**Integrity** — One of the CIA triad goals: ensuring data is not altered in an unauthorized manner. Introduced: Chapter 1.

**Integrity Level (IL)** — A security marker assigned to processes and objects to control their interaction; higher integrity processes can manage lower ones, but not vice versa. Introduced: Chapter 10.

**IP address** — A numerical label assigned to each device on a network. Introduced: Chapter 3.

**ISO Image** — A sector-by-sector copy of an optical disc filesystem (ISO 9660), commonly used to distribute operating system installation media. Introduced: Chapter 8.

---

## J

**JavaScript** — A scripting language that runs in the browser to add interactivity to web pages, able to read and modify the DOM. Introduced: Chapter 6.

**JWT** — JSON Web Token, a compact URL-safe means of representing claims to be transferred between two parties. Introduced: Chapter 46.

---

## K

**Kali Linux** — A Debian-based Linux distribution designed for security testing and digital forensics. Introduced: Chapter 8.

**Keep-alive** — An HTTP/1.1 feature allowing a TCP connection to be reused for multiple request/response exchanges. Introduced: Chapter 5.

**KYC (Know Your Customer)** — Identity verification required by platforms for payout eligibility (government ID, tax forms). Introduced: Chapter 16.

**Key derivation** — The process of deriving one or more cryptographic keys from a secret value (e.g., password) using a KDF. Introduced: Chapter 42.

---

## L

**Layer** — A read-only filesystem diff created by a Dockerfile instruction; layers stack via union filesystem (overlay2) to form an image, with a final writable container layer added at runtime. Introduced: Chapter 14. See also: Image, Union File System, Dockerfile.

**Layered Enumeration** — A structured attack surface discovery methodology progressing through passive reconnaissance, active crawling, parameter discovery, and deep analysis layers to maximize coverage while minimizing noise. Introduced: Chapter 18.

**Least privilege** — The principle that users and processes should have only the minimum permissions necessary to perform their tasks. Introduced: Chapter 19.

**Local Overrides (Chrome)** — Persistent network response overrides stored locally, applied across reloads without server changes. Introduced: Chapter 15.

**Localhost** — The loopback hostname referring to the local machine (127.0.0.1 on IPv4, ::1 on IPv6). Introduced: Chapter 3.

---

## M

**Man-in-the-Middle (MitM)** — An attack where an attacker secretly relays and possibly alters communications between two parties. Introduced: Chapter 4.

**Mass Assignment** — A vulnerability where client-supplied fields are automatically mapped to model fields, potentially modifying protected attributes (e.g., role). Introduced: Chapter 47.

**Metapackage** — A package that depends on other packages but contains no files itself; used to install groups of related tools (e.g., kali-linux-default, kali-linux-large). Introduced: Chapter 8.

**MFA** — Multi-Factor Authentication, requiring two or more verification factors to authenticate. Introduced: Chapter 24.

**MFA Bypass** — A vulnerability where multi-factor authentication controls are circumvented through implementation flaws, such as missing verification of the second factor, token reuse, or predictable backup codes. Introduced: Chapter 24 (defensive context only).

**Middleware** — Software that sits between an application and the network or OS, often used for authentication, logging, and authorization checks. Introduced: Chapter 64.

**Mirrored Networking** — A WSL2 networking mode (Windows 11 22H2+) where the Linux instance shares the Windows host's network stack directly, giving the Linux side the same IP addresses, interfaces, and DNS as the host, enabling seamless LAN visibility and IPv6 support. Introduced: Chapter 12.

**Machine-Readable Output** — Structured output (JSON, CSV, SARIF) from a tool or script that can be programmatically parsed and validated without human interpretation. Introduced: Chapter 21.

**Misconfiguration** — A security weakness caused by incorrect or incomplete security settings in software, servers, or cloud resources. Introduced: Chapter 22.

**Configuration Baseline** — A documented, approved set of secure configuration settings for a system or component against which compliance is measured. Introduced: Chapter 22.

**Configuration Drift** — The divergence of a running system's configuration from its defined baseline (IaC, golden image, policy) due to manual changes or unauthorized modifications. Introduced: Chapter 22.

**Mixed Content** — HTTPS page loading subresources over HTTP; active mixed content (scripts, XHR) is blocked by modern browsers. Introduced: Chapter 15.

**Module** — A package containing cmdlets, functions, variables, and drives that can be imported to extend a PowerShell session. Introduced: Chapter 11.

**Multi-Account Containers (Firefox)** — Built-in feature isolating cookies/storage per container tab, enabling parallel sessions on same site. Introduced: Chapter 15.

**Message body** — The payload data of an HTTP request or response message, following the header section and an empty line (CRLF delimiter). Framed by Transfer-Encoding: chunked, Content-Length, or special-case rules. Introduced: Chapter 20.

**Message framing** — See HTTP message framing. Introduced: Chapter 20.

**Method (HTTP)** — The action the client requests the server to perform (GET, POST, PUT, DELETE, HEAD, OPTIONS, PATCH, CONNECT, TRACE). Case-sensitive token in the request-line. Introduced: Chapter 5, expanded in Chapter 20.

## N

**NAT (Network Address Translation)** — A networking mode where VMs share the host's IP address through a virtual router, with the hypervisor translating between internal and external addresses for outbound connections. Introduced: Chapter 13.

**Namespace** — A Linux kernel feature that isolates a global system resource (PID, Mount, Network, UTS, IPC, User) for a group of processes; containers use namespaces to provide process, filesystem, network, and user isolation. Introduced: Chapter 14. See also: cgroups, Container.

**NESTED VIRTUALIZATION** — Running a hypervisor inside a virtual machine, enabling VMs to host their own VMs; requires CPU virtualization extensions (VT-x/AMD-V) exposed by the outer hypervisor. Introduced: Chapter 13.

**NIST** — National Institute of Standards and Technology, a U.S. agency that publishes security standards and guidelines. Introduced: Chapter 42.

**Node** — A single item in the DOM tree; can be an element node, text node, comment node, or document node, each with its own type and behavior. Introduced: Chapter 6.

**Non-root user** — A container process running with a non-zero UID (via Dockerfile USER instruction or --user flag), reducing the impact of container escape by denying root privileges inside the container. Introduced: Chapter 14. See also: Container escape, Capability, Dockerfile.

**Nonce** — A number used once, often in cryptographic protocols to prevent replay attacks. Introduced: Chapter 46.

---

## O

**OAuth 2.0** — An authorization framework enabling third-party applications to obtain limited access to resources on behalf of a resource owner. Introduced: Chapter 46.

**OpenID Connect (OIDC)** — An identity layer on top of OAuth 2.0, providing authentication and user information. Introduced: Chapter 46.

**Origin** — The combination of scheme, host, port that defines a web page's security principal; browsers use the same-origin policy to isolate resources from different origins. Introduced: Chapter 6.

**Out of Scope** — Assets, vulnerability classes, or techniques explicitly excluded from testing; testing these voids safe harbor. Introduced: Chapter 16.

**Output encoding** — The process of converting data into a safe format for a specific output context (HTML, JavaScript, URL, etc.) to prevent injection. Introduced: Chapter 63.

**OWASP** — Open Web Application Security Project, a nonprofit foundation that produces free security resources (WSTG, ASVS, Cheat Sheets, Top 10). Introduced: Chapter 1.

**OVA/OVF** — Open Virtualization Format (OVF) is an open standard for packaging and distributing virtual appliances; an OVA is a single tar archive containing an OVF package. Introduced: Chapter 13.

**obs-fold** — Obsolete line folding in HTTP header fields (RFC 9110 Section 5.2), where a header field value could be split across multiple lines by inserting CRLF followed by whitespace. Deprecated due to parsing ambiguity and security risks (request smuggling); recipients should reject or replace with SP. Introduced: Chapter 20.

---

## P

**Parameter Discovery** — The process of identifying all input parameters accepted by an endpoint, including query strings, body fields, headers, and cookies; a core layer in layered enumeration. Introduced: Chapter 18.

**Parameterized query** — A database query where user data is supplied as parameters rather than concatenated into the SQL string, preventing SQL injection. Introduced: Chapter 27.

**Parameterized PoC** — A proof-of-concept script that accepts target parameters (URL, headers, credentials) as runtime inputs rather than hardcoding them, enabling reuse across environments. Introduced: Chapter 21.

**Pinned Dependency** — A dependency declared at an exact version or content-addressed digest (e.g., SHA-256) to guarantee reproducible builds and prevent supply-chain drift. Introduced: Chapter 21.

**Payload** — The data portion of a transmitted message, or in security contexts, the code executed by an exploit. *No weaponized payloads are provided in this book.* Introduced: Chapter 27.

**Password Spraying** — A brute-force technique that tests a small number of common passwords against many accounts to avoid per-account lockout thresholds; mitigated by MFA, rate limiting, and account lockout policies. Introduced: Chapter 24 (defensive context only).

**Penetration test** — An authorized simulated attack on a system to evaluate its security. Introduced: Chapter 2.

**PHI** — Protected Health Information, health data subject to privacy protections. Introduced: Chapter 19 (data classification).

**Pipeline** — The mechanism by which objects are passed from one cmdlet to the next using the | operator, enabling object-oriented composition. Introduced: Chapter 11.

**PKCE** — Proof Key for Code Exchange, an extension to OAuth 2.0 for public clients to secure the authorization code flow. Introduced: Chapter 46.

**Plan9/9P** — A network filesystem protocol (9P2000.L) used by WSL2 to mount Windows drives (/mnt/c) over VMBus, providing cross-OS filesystem access with POSIX semantics. Introduced: Chapter 12.

**Port** — A 16-bit number identifying a specific process or service on a networked host. Introduced: Chapter 3.

**Port publishing** — The Docker mechanism (`-p`/`--publish`) that maps a container port to a host port, making the service accessible outside the container; can bind to specific host IPs or all interfaces (`0.0.0.0`). Introduced: Chapter 14.

**POSIX** — Portable Operating System Interface, a family of standards specified by IEEE for maintaining compatibility between operating systems. Introduced: Chapter 9.

**Prototype Pollution** — A JavaScript vulnerability where an attacker modifies the prototype of a base object, affecting all objects that inherit from it. Introduced: Chapter 43.

**Provider** — A .NET component that makes a specialized data store (Registry, Certificates, Environment variables) accessible as a navigable drive. Introduced: Chapter 11.

**PSCustomObject** — A synthetic object type created dynamically in PowerShell for structured data output with defined properties. Introduced: Chapter 11.

**Public key** — A cryptographic key that can be shared publicly and is used to encrypt data or verify signatures. Introduced: Chapter 42.

## R

**RFC 3161 Timestamp** — A cryptographic timestamp token issued by a Trusted Timestamping Authority (TSA) per RFC 3161, proving data existed at a specific time. Introduced: Chapter 21.

**Research Notebook** — A version-controlled, chronologically ordered record of research sessions, hypotheses, commands, and findings; serves as the authoritative source for report generation and reproducibility. Introduced: Chapter 21.

**Database** — An organized collection of structured data stored and accessed electronically, managed by a database management system (DBMS) such as MySQL, PostgreSQL, or SQLite. Introduced: Chapter 7.

**Rate limiting** — A defensive control that restricts the number of requests a client can make within a time window. Introduced: Chapter 40.

**Rate Limit (RoE)** — A program-defined constraint on request frequency (e.g., requests per second, concurrent connections) to prevent service degradation; exceeding rate limits violates rules of engagement. Introduced: Chapter 17.

**Session Fixation** — A vulnerability where an attacker sets a user's session identifier before authentication, then hijacks the session after the user logs in; mitigated by session regeneration on privilege change. Introduced: Chapter 24 (defensive context only).

**Session Regeneration** — The practice of issuing a new session identifier upon authentication, privilege escalation, or security-relevant state change to prevent session fixation attacks. Introduced: Chapter 24.

**User Enumeration** — A vulnerability where an application reveals whether a username or email exists (e.g., via different error messages, timing differences, or HTTP status codes), enabling targeted attacks. Introduced: Chapter 24 (defensive context only).

**Reason-phrase** — The human-readable text following the status code in an HTTP status-line (e.g., "OK" in HTTP/1.1 200 OK). Not parsed by clients; purely informational per RFC 9110. Introduced: Chapter 20.

**Reconnaissance** — The phase of security research where information about a target is gathered. In this book, limited to authorized lab environments. Introduced: Chapter 16.

**Retest** — Re-verification that a reported vulnerability is fixed after the vendor deploys a patch. Introduced: Chapter 16.

**Rules of Engagement (RoE)** — The behavioral and technical constraints governing a researcher's interaction with the target. Introduced: Chapter 16.

**Reflected XSS** — A type of XSS where malicious script is included in a request and immediately reflected back in the response. Introduced: Chapter 28.

**Reflow** — The browser process of recalculating the positions and sizes of elements in the render tree after a DOM or style change; can be costly on large pages. Introduced: Chapter 6.

**Remote Debugging Protocol (Firefox)** — WebSocket-based protocol for attaching DevTools to Firefox renderer processes; compatible with CDP via translation layer. Introduced: Chapter 15.

**Render tree** — A tree of visible elements computed from the DOM and CSSOM, used by the browser to lay out and paint the page; elements with `display: none` are excluded. Introduced: Chapter 6.

**Repaint** — The browser process of redrawing pixels for elements whose appearance changed without affecting layout (e.g., color, visibility); cheaper than reflow but still costly on large pages. Introduced: Chapter 6.

**Request line** — The first line of an HTTP request, containing the method, target path, and HTTP version (e.g., GET /index.html HTTP/1.1). Introduced: Chapter 5.

**Request-line** — Formal RFC 9110 term for the request line: method SP request-target SP HTTP-version CRLF. Parsed as a single line; no obs-fold allowed. Introduced: Chapter 20.

**Request-target** — The target URI in an HTTP request-line; four forms per RFC 9110: origin-form (/path?query), absolute-form (http://host/path), authority-form (host:port for CONNECT), and asterisk-form (* for OPTIONS). Introduced: Chapter 20.

**Responsible disclosure** — The practice of privately reporting a vulnerability to a vendor and allowing time for a fix before public disclosure. Introduced: Chapter 2.

**REST** — Representational State Transfer, an architectural style for networked applications where resources are identified by URLs and manipulated via standard HTTP methods. Introduced: Chapter 7.

**Reverse proxy** — A server that sits behind a firewall and forwards client requests to backend servers. Introduced: Chapter 7.

**Rolling Release** — A software release model where updates are delivered continuously rather than in discrete versions; Kali Linux follows a rolling release model. Introduced: Chapter 8.

**Root directory** — The top-level directory in a file system hierarchy (`/` on Linux, `C:\` on Windows). Introduced: Chapter 9.

**Registry** — A service that stores and distributes container images (e.g., Docker Hub, ghcr.io, private registries); referenced by image name with optional tag or digest (e.g., `nginx:alpine`, `registry.example.com/app@sha256:...`). Introduced: Chapter 14.

---

## S

**Safe Harbor** — Legal protection from liability for authorized testing conducted per program rules. Introduced: Chapter 16.

**Safe method** — An HTTP method that should not change server state (GET, HEAD, OPTIONS). Introduced: Chapter 5.

**SameSite Cookie Attribute** — Controls cross-site request cookie sending: `Strict` (same-site only), `Lax` (top-level navigations), `None` (cross-site, requires `Secure`). Introduced: Chapter 15.

**SAN** — Subject Alternative Name, an extension in a TLS certificate listing additional hostnames the certificate is valid for. Introduced: Chapter 4.

**SAST** — Static Application Security Testing, analysis of source code without executing it to find insecure patterns. Introduced: Chapter 56.

**SCA** — Software Composition Analysis, identifying third-party components and known vulnerabilities in dependencies. Introduced: Chapter 59.

**Scope** — In bug bounty, the set of assets and techniques authorized for testing. Introduced: Chapter 16.

**Signal / Reputation** — Platform metrics reflecting researcher quality (valid reports, accuracy, response time). Introduced: Chapter 16.

**Script Block Logging** — A PowerShell security feature that logs the fully parsed, de-obfuscated content of every script block executed (Event ID 4104). Introduced: Chapter 11.

**Secure Boot** — A security standard developed by the PC industry to help ensure that a device boots using only software that is trusted by the Original Equipment Manufacturer (OEM). Introduced: Chapter 10.

**Security Headers** — HTTP response headers that instruct browsers to enforce security policies, including Content-Security-Policy (CSP), Strict-Transport-Security (HSTS), X-Frame-Options, X-Content-Type-Options, Referrer-Policy, and Permissions-Policy. Introduced: Chapter 22.

**Security Misconfiguration** — A security weakness caused by incorrect or incomplete security settings in software, servers, or cloud resources, such as default credentials, debug mode enabled, directory listing, verbose errors, missing headers, or exposed administrative interfaces. Introduced: Chapter 22.

**Secure SDLC** — A software development lifecycle that integrates security practices at every phase. Introduced: Chapter 61.

**Selector** — A CSS pattern used to match one or more elements in the DOM for styling (e.g., a class selector `.btn` or an ID selector `#header`). Introduced: Chapter 6.

**Service Worker** — Event-driven script running in background, intercepting network requests via FetchEvent; enables offline, push, background sync. Introduced: Chapter 15.

**Session** — Server-side state associated with a user after authentication, typically identified by a session token. Introduced: Chapter 25.

**Session Fixation** — An attack where an attacker forces a known session identifier on a victim before authentication, then uses that same session after the victim logs in; prevented by regenerating the session ID upon successful authentication. Introduced: Chapter 24, expanded in Chapter 25.

**Session Hijacking** — The act of stealing or predicting a valid session identifier to impersonate an authenticated user without their credentials; mitigated by CSPRNG-generated tokens, Secure/HttpOnly/SameSite cookies, TLS, and short idle/absolute timeouts. Introduced: Chapter 25.

**Session Identifier** — A cryptographically random token (minimum 128 bits, 256 bits recommended) generated by a CSPRNG (e.g., `crypto.randomBytes(32)`, `secrets.token_urlsafe(32)`) that uniquely identifies a user's session; must be unpredictable, unguessable, and never logged in full. Introduced: Chapter 25.

**Session Rotation** — The practice of issuing a new session identifier while preserving session data at security-critical moments: successful authentication, MFA completion, privilege elevation, password change, or absolute timeout expiry; prevents fixation and limits hijacking windows. Introduced: Chapter 25.

**Source (Client-Side)** — In taint analysis, a JavaScript API or DOM property that provides attacker-controllable input (e.g., `location.search`, `document.referrer`, `postMessage` data). Introduced: Chapter 18. See also: Sink (Client-Side), Taint Analysis.

**Source Code Exposure** — The unintentional disclosure of application source code through misconfigured servers (directory listing, .git exposure, backup files, source maps), version control repositories, or debug endpoints, enabling attackers to analyze logic for vulnerabilities. Introduced: Chapter 23.

**Source Map** — JSON file mapping minified/transpiled code positions to original source positions (line, column, name). Enables debugging original TypeScript/ES6 in production. Introduced: Chapter 15.

**Source Map Leakage** — The unintentional deployment of source map files (*.map) to production environments, enabling reconstruction of original source code from minified assets and exposing application logic, internal paths, and potential secrets. Introduced: Chapter 23.

**Sink (Client-Side)** — In taint analysis, a JavaScript API or DOM property that executes or renders data in a security-sensitive context (e.g., `innerHTML`, `eval()`, `document.write`, `location.href`). Introduced: Chapter 18. See also: Source (Client-Side), Taint Analysis.

**SQL** — Structured Query Language, used to manage and query relational databases. Introduced: Chapter 27.

**SQL Injection** — A vulnerability where user input alters the structure of a SQL query, potentially allowing unauthorized data access. Introduced: Chapter 27.

**SSH** — Secure Shell, a protocol for secure remote login and command execution. Introduced: Chapter 3.

**SSRF** — Server-Side Request Forgery, where a server is induced to make requests to internal or external resources on an attacker's behalf. Introduced: Chapter 30.

**Standard Streams** — The default communication channels (`stdin`, `stdout`, `stderr`) established for command execution. Introduced: Chapter 9.

**Status code** — A three-digit code in an HTTP response indicating the result of the request (e.g., 200 OK, 404 Not Found, 500 Internal Server Error). Introduced: Chapter 5.

**Status line** — The first line of an HTTP response, containing the HTTP version, status code, and reason phrase (e.g., HTTP/1.1 200 OK). Introduced: Chapter 5.

**Status-line** — Formal RFC 9110 term for the status line: HTTP-version SP status-code SP reason-phrase CRLF. Parsed as a single line; no obs-fold allowed. Introduced: Chapter 20.

**Sticky Bit** — A special directory permission that restricts file deletion to the file owner, directory owner, or root. Introduced: Chapter 9.

**Stored XSS** — A type of XSS where malicious script is permanently stored on the server (e.g., in a database) and served to other users. Introduced: Chapter 28.

**STRIDE** — A threat modeling framework: Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege. Introduced: Chapter 61.

**Subdomain** — A domain that is part of a larger domain (e.g., app.example.com is a subdomain of example.com). Introduced: Chapter 17.

**Scope Creep** — The gradual expansion of testing beyond authorized boundaries, often unintentional; mitigated by explicit scope definitions, asset inventories, and regular RoE review. Introduced: Chapter 17.

**Scope Interpretation** — The process of determining whether a specific asset, endpoint, or technique falls within or outside a program's defined scope; requires analyzing wildcards, CIDR ranges, exclusions, and program communications. Introduced: Chapter 17.

**SUID** — Set User ID, a special permission that allows a user to execute a binary with the permissions of the file owner. Introduced: Chapter 9.

**Swag** — Non-monetary rewards (t-shirts, stickers, hardware) offered by some programs. Introduced: Chapter 16.

**Supply chain** — The series of components, libraries, and services that compose an application. Introduced: Chapter 51.

**Symmetric encryption** — Encryption using the same key for both encryption and decryption. Introduced: Chapter 42.

## T

**Taint Analysis** — A static or dynamic analysis technique that tracks the flow of untrusted data from sources through transformations to sinks, identifying potential vulnerability paths. Introduced: Chapter 18. See also: Source (Client-Side), Sink (Client-Side).

**TLS** — Transport Layer Security, the protocol providing encrypted communication over a network (successor to SSL). Introduced: Chapter 4.

**Trusted Timestamping Authority (TSA)** — A trusted third party that issues RFC 3161 cryptographic timestamp tokens, proving data existed at a specific time without requiring trust in the requester's clock. Introduced: Chapter 21.

**TOCTOU** — Time-of-check to time-of-use, a race condition where the state of a resource changes between checking and using it. Introduced: Chapter 40.

**Transfer-Encoding** — HTTP header field indicating the encoding applied to the message body for transfer (e.g., chunked). Per RFC 9112, overrides Content-Length for framing; multiple values form a chain. Key to request smuggling when mishandled. Introduced: Chapter 20.

**Token** — In authentication, a piece of data representing a user's authenticated session or access rights. Introduced: Chapter 25.

**TPM (Trusted Platform Module)** — A dedicated microcontroller designed to secure hardware through integrated cryptographic keys. Introduced: Chapter 10.

**Trust boundary** — A boundary where data moves between zones of different trust levels (e.g., browser to application server). Introduced: Chapter 19.

---

## U

**Unified Attack Surface Catalog** — A consolidated inventory of all discovered entry points, endpoints, parameters, and trust boundaries across an application, enabling systematic coverage assessment and prioritized testing. Introduced: Chapter 18.

**UAC (User Account Control)** — A security component that prevents unauthorized changes to the OS by prompting for permission before allowing administrative actions. Introduced: Chapter 10.

**UUID** — Universally Unique Identifier, a 128-bit value used as a unique reference, often used instead of sequential IDs to prevent IDOR. Introduced: Chapter 26.

**Union File System (UnionFS)** — A filesystem that overlays multiple directories (branches) into a single coherent view; Docker uses overlay2 to stack read-only image layers with a writable container layer, enabling copy-on-write and efficient layer sharing. Introduced: Chapter 14.

---

## V

**Validation** — See Input validation. Introduced: Chapter 63.

**VDP (Vulnerability Disclosure Program)** — A program providing a safe harbor for reporting vulnerabilities without monetary rewards. Introduced: Chapter 16.

**Verbose Error Message** — An error response that includes detailed diagnostic information such as stack traces, database queries, file paths, internal class names, or configuration details, enabling attackers to map application internals and identify attack vectors. Introduced: Chapter 23.

**WebAuthn/FIDO2** — A web standard for passwordless authentication using public key cryptography and hardware authenticators (e.g., YubiKeys, platform biometrics), resistant to phishing and credential theft. Introduced: Chapter 24.

**Verbose Errors** — Error responses that include stack traces, database queries, file paths, or internal implementation details, providing attackers with information useful for further exploitation. Introduced: Chapter 22.

**Vulnerability Disclosure Program (VDP)** — See VDP. Introduced: Chapter 16.

**Vulnerability Disclosure Program (VDP)** — See VDP. Introduced: Chapter 16.

**Virtual Switch** — A software-defined network switch within a hypervisor (Hyper-V Virtual Switch, VirtualBox Host-Only/Internal Networks) connecting VMs to each other, the host, or external networks. Introduced: Chapter 13.

**Volume** — A Docker-managed persistent data store (`docker volume create`) stored in `/var/lib/docker/volumes/` on Linux, isolated from the host filesystem layout and portable across containers; preferred over bind mounts for application data. Introduced: Chapter 14.

**Vulnerability** — A weakness in a system that can be exploited to violate security policy. Introduced: Chapter 1.

---

## W

**Web application** — An application accessed via a web browser over a network, typically HTTP/HTTPS. Introduced: Chapter 1.

**Web server** — Software that stores, processes, and delivers web pages to clients over HTTP/HTTPS (e.g., Apache, Nginx, IIS). Introduced: Chapter 7.

**Wildcard Scope** — A scope definition using wildcard notation (e.g., *.example.com) to include all subdomains of a domain; requires careful interpretation to avoid unintended in-scope assets. Introduced: Chapter 17.

**WebGoat** — An intentionally vulnerable web application maintained by OWASP for educational purposes. Introduced: Chapter 40 (lab context).

**WebSocket** — A protocol providing full-duplex communication over a single TCP connection, often used for real-time applications. Introduced: Chapter 48.

**Win-Kex** — Windows KEX (Kali Experience), a package providing a seamless Kali desktop environment on WSL2 via VNC/RDP/X11 integration. Introduced: Chapter 8.

**Workspaces (Chrome)** — Mapping DevTools sources to local filesystem for live editing and persistence. Introduced: Chapter 15.

**WSL_INTEROP** — The mechanism enabling Windows executables to be invoked from Linux and Linux binaries from Windows via binfmt_misc registration, providing seamless cross-OS command execution. Introduced: Chapter 12.

**WSLg** — Windows Subsystem for Linux GUI, a system distro providing Wayland/X11 compositor, pulse audio, and GPU acceleration for graphical Linux apps on WSL2. Introduced: Chapter 12.

**Utility VM** — The lightweight Hyper-V virtual machine (utility VM) that runs the genuine Linux kernel in WSL2, hosting the Linux user space with /init as PID 1. Introduced: Chapter 12.

**VMBus** — The Hyper-V channel-based communication bus connecting the utility VM to the Windows host, enabling filesystem redirection, interop, and networking. Introduced: Chapter 12.

**WSTG** — OWASP Web Security Testing Guide. Introduced: Chapter 16.

---

## X

**XSS** — See Cross-Site Scripting. Introduced: Chapter 28.

**XXE** — XML External Entity, a vulnerability where XML processors parse external entity references, potentially disclosing local files or performing SSRF. Introduced: Chapter 34.
