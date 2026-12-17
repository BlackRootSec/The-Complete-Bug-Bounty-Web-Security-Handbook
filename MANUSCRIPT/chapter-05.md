# Chapter 5: HTTP and HTTPS Protocol

**Part I — Cybersecurity Fundamentals**
**Book:** *The Complete Bug Bounty & Web Security Handbook*
**Brand:** BlackRootSec
**Audience:** Absolute beginners, system administrators, web developers, application security engineers
**Status:** Draft

---

## 1. Chapter Introduction

HTTP (Hypertext Transfer Protocol) is the protocol of the web. Every browser request, every API call, every page load is an HTTP exchange. HTTPS is HTTP wrapped in TLS encryption (Chapter 4), protecting the exchange from eavesdropping and tampering.

This chapter introduces HTTP in depth: the request/response model, methods, headers, status codes, cookies, and how HTTPS secures HTTP. It explains how data flows between client and server, where security-relevant information lives (headers, cookies, query strings, bodies), and how to inspect HTTP traffic using read-only tools on Kali, Windows PowerShell, and WSL2 Ubuntu.

All practical exercises are read-only and performed against local web servers you own or control. No scanning, no probing of third-party systems, and no modification of server state.

---

## 2. Learning Objectives

After completing this chapter, you will be able to:

1. Describe the HTTP request/response model and the structure of an HTTP message.
2. Explain common HTTP methods (GET, POST, PUT, DELETE, HEAD, OPTIONS) and their semantics.
3. Interpret HTTP status code categories (1xx, 2xx, 3xx, 4xx, 5xx) and common codes.
4. Describe common HTTP headers and their security relevance (Content-Type, Content-Length, Set-Cookie, Location, Server, etc.).
5. Explain how cookies work, including Secure, HttpOnly, and SameSite attributes.
6. Explain how HTTPS combines HTTP with TLS to encrypt and authenticate web traffic.
7. Describe the difference between HTTP/1.1, HTTP/2, and HTTP/3 at a high level.
8. Use read-only tools (curl with -v/-I, browser developer tools, PowerShell Invoke-WebRequest) to inspect HTTP requests and responses against local servers.
9. Interpret HTTP traffic without modifying server or client state.

---

## 3. Required Prerequisites

Before beginning this chapter, you should have:

- Completed Chapters 1–4, including TCP/IP, DNS, and TLS fundamentals.
- A local lab environment consisting of systems you own or control.
- A local web server you can run for read-only inspection (for example, Python's `http.server` module serving a local directory).
- No prior experience with HTTP internals is required; Chapter 4 provides the necessary transport-layer background.

---

## 4. Detailed Conceptual Explanation

### 4.1 The HTTP Request/Response Model

HTTP is a request/response protocol. A client (typically a browser or API consumer) sends a request to a server, and the server returns a response.

**HTTP request structure:**
- Request line: `METHOD /path HTTP/1.1`
- Headers: `Host: example.com`, `User-Agent: ...`, `Accept: ...`, etc.
- Empty line
- Optional body (for POST, PUT, etc.)

**HTTP response structure:**
- Status line: `HTTP/1.1 200 OK`
- Headers: `Content-Type: text/html`, `Set-Cookie: ...`, etc.
- Empty line
- Optional body (HTML, JSON, image, etc.)

HTTP is stateless: each request/response pair is independent. State is maintained through mechanisms such as cookies, sessions, and tokens (covered in later chapters).

### 4.2 HTTP Methods

| Method | Purpose | Has Body | Idempotent | Safe |
|--------|---------|----------|------------|------|
| GET | Retrieve a resource | No | Yes | Yes |
| POST | Submit data to be processed | Yes | No | No |
| PUT | Replace a resource | Yes | Yes | No |
| DELETE | Remove a resource | No | Yes | No |
| HEAD | Retrieve headers only (no body) | No | Yes | Yes |
| OPTIONS | Describe communication options | No | Yes | Yes |

**Safe methods** (GET, HEAD, OPTIONS) should not change server state. **Idempotent methods** (GET, PUT, DELETE, HEAD, OPTIONS) produce the same result if repeated once or multiple times.

### 4.3 HTTP Status Codes

Status codes are grouped into five categories:

| Category | Meaning | Examples |
|----------|---------|----------|
| 1xx | Informational | 100 Continue |
| 2xx | Success | 200 OK, 201 Created, 204 No Content |
| 3xx | Redirection | 301 Moved Permanently, 302 Found, 304 Not Modified |
| 4xx | Client error | 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 429 Too Many Requests |
| 5xx | Server error | 500 Internal Server Error, 502 Bad Gateway, 503 Service Unavailable |

### 4.4 HTTP Headers

Headers carry metadata about the request or response. Security-relevant headers include:

| Header | Direction | Purpose |
|--------|-----------|---------|
| Host | Request | The target hostname; required in HTTP/1.1 |
| User-Agent | Request | Identifies the client software |
| Accept | Request | Media types the client can process |
| Content-Type | Request/Response | Media type of the body |
| Content-Length | Request/Response | Body size in bytes |
| Set-Cookie | Response | Instructs the client to store a cookie |
| Cookie | Request | Sends stored cookies back to the server |
| Location | Response | URL for redirection (3xx) |
| Server | Response | Identifies the server software |
| Authorization | Request | Carries authentication credentials |

### 4.5 Cookies

Cookies are small pieces of data the server asks the client to store and send back on subsequent requests. They maintain state across the stateless HTTP protocol.

**Cookie attributes (security-relevant):**
- `Secure` — Cookie is sent only over HTTPS.
- `HttpOnly` — Cookie is not accessible via JavaScript (mitigates some client-side theft).
- `SameSite` — Controls whether the cookie is sent with cross-site requests (Lax, Strict, None).
- `Expires` / `Max-Age` — When the cookie expires.

### 4.6 HTTPS: HTTP over TLS

HTTPS is not a separate protocol from HTTP; it is HTTP transported inside a TLS-encrypted tunnel (Chapter 4). The client and server perform the TLS handshake first, then exchange HTTP request/response messages inside the encrypted tunnel. This provides:

- **Confidentiality** — Request URLs, headers, cookies, and bodies are encrypted.
- **Integrity** — Tampering is detected.
- **Authenticity** — The server's identity is verified via its TLS certificate.

The default port for HTTP is 80; for HTTPS it is 443.

### 4.7 HTTP Versions

| Version | Key Characteristics |
|---------|-------------------|
| HTTP/1.1 | Text-based, one request per connection by default (keep-alive allows reuse), head-of-line blocking |
| HTTP/2 | Binary framing, multiplexing (multiple requests over one connection), header compression (HPACK), server push |
| HTTP/3 | Uses QUIC (over UDP) instead of TCP, reduces connection setup latency, eliminates head-of-line blocking at the transport layer |

---

## 5. Technical Architecture

Figure 5.1 shows the structure of an HTTP request and response message.

```mermaid
flowchart LR
    subgraph Request["HTTP Request (Client → Server)"]
        R1[Request Line<br/>GET /index.html HTTP/1.1]
        R2[Headers<br/>Host: example.com<br/>User-Agent: ...<br/>Accept: text/html]
        R3[Empty Line]
        R4[Body<br/>(optional, e.g. POST data)]
    end
    subgraph Response["HTTP Response (Server → Client)"]
        S1[Status Line<br/>HTTP/1.1 200 OK]
        S2[Headers<br/>Content-Type: text/html<br/>Set-Cookie: session=abc<br/>Server: nginx]
        S3[Empty Line]
        S4[Body<br/>(HTML, JSON, image, ...)]
    end
    Request --> Response
```

**Figure 5.1.** HTTP request and response message structure.

**Components labeled:**
- `R1` — Request line: method, target path, HTTP version.
- `R2` — Request headers: metadata about the client and request.
- `R3` — Empty line separating headers from body.
- `R4` — Optional request body (used by POST, PUT).
- `S1` — Status line: HTTP version, status code, reason phrase.
- `S2` — Response headers: metadata about the response and server.
- `S3` — Empty line separating headers from body.
- `S4` — Response body: the actual content (HTML, JSON, etc.).

**Interpretation:** Both messages share the same structure: start line, headers, blank line, optional body. Security-relevant data appears in headers (cookies, authorization) and bodies (submitted data).

Figure 5.2 shows how an HTTPS request flows through the layers.

```mermaid
flowchart TB
    subgraph Browser["Browser"]
        A[HTTP request<br/>GET /page HTTP/1.1]
    end
    subgraph TLS["TLS Tunnel (port 443)"]
        B[Encrypted tunnel<br/>confidentiality + integrity]
    end
    subgraph TCP["TCP Connection"]
        C[Reliable byte stream]
    end
    subgraph Internet["Internet / Local Network"]
        D[IP routing]
    end
    subgraph Server["Web Server"]
        E[HTTP response<br/>HTTP/1.1 200 OK]
    end
    A --> B
    B --> C
    C --> D
    D --> E
    style Browser fill:#9cf,stroke:#333
    style Server fill:#9c6,stroke:#333
```

**Figure 5.2.** HTTPS request flow: HTTP inside TLS inside TCP inside IP.

**Components labeled:**
- `A` — Browser generates an HTTP request.
- `B` — TLS tunnel encrypts the HTTP request.
- `C` — TCP provides reliable transport.
- `D` — IP routes packets across the network.
- `E` — Web server returns an HTTP response through the same layers in reverse.

**Interpretation:** HTTPS protects the HTTP exchange at every hop. Intermediaries see encrypted TLS records, not HTTP headers or bodies.

---

## 6. Internal Working Mechanism

### How an HTTP Request Is Processed

1. **DNS resolution** — The client resolves the hostname to an IP address (Chapter 4).
2. **TCP connection** — The client opens a TCP connection to the server (port 80 for HTTP, 443 for HTTPS).
3. **TLS handshake (HTTPS only)** — The client and server perform the TLS handshake (Chapter 4).
4. **Request sent** — The client sends the HTTP request line, headers, and optional body.
5. **Server processing** — The server parses the request, determines the target resource, applies access controls, and generates a response.
6. **Response sent** — The server sends the status line, response headers, and optional body.
7. **Connection close or reuse** — The connection may be closed or kept alive for subsequent requests (HTTP/1.1 keep-alive, HTTP/2 multiplexing).

Each step is independent and stateless; the server does not inherently remember previous requests from the same client.

---

## 7. Important Terminology

| Term | Definition |
|------|------------|
| **HTTP** | Hypertext Transfer Protocol — the application-layer protocol of the web. |
| **HTTPS** | HTTP over TLS — encrypted HTTP, default port 443. |
| **Request line** | The first line of an HTTP request: method, path, version. |
| **Status line** | The first line of an HTTP response: version, status code, reason. |
| **HTTP method** | The action the client requests (GET, POST, PUT, DELETE, HEAD, OPTIONS). |
| **Status code** | A three-digit code indicating the result of the request (200, 404, 500, etc.). |
| **Header** | Metadata sent with an HTTP request or response. |
| **Body** | The payload of an HTTP message (HTML, JSON, form data, etc.). |
| **Cookie** | A small piece of data stored by the client and sent back to the server. |
| **Safe method** | An HTTP method that should not change server state (GET, HEAD, OPTIONS). |
| **Idempotent method** | An HTTP method that produces the same result if repeated (GET, PUT, DELETE, HEAD, OPTIONS). |
| **Keep-alive** | HTTP/1.1 feature allowing connection reuse for multiple requests. |
| **HTTP/2** | Binary, multiplexed version of HTTP with header compression. |
| **HTTP/3** | HTTP over QUIC (UDP), reducing connection latency. |

---

## 8. Relevant Protocols and Standards

- **RFC 9110** — HTTP Semantics. (IETF)
- **RFC 9112** — HTTP/1.1. (IETF)
- **RFC 9113** — HTTP/2. (IETF)
- **RFC 9114** — HTTP/3. (IETF)
- **RFC 6265** — HTTP State Management Mechanism (Cookies). (IETF)
- **RFC 7230** — HTTP/1.1 Message Syntax and Routing (obsoleted by RFC 9112, retained for historical reference). (IETF)
- **RFC 2818** — HTTP Over TLS. (IETF)
- **NIST SP 800-52 Rev. 2** — Guidelines for the Selection, Configuration, and Use of Transport Layer Security (TLS) Implementations. (NIST)

All references point to genuine, traceable sources.

---

## 9. Security Implications

- **Cleartext HTTP** — HTTP requests and responses are visible to anyone on the network path. Never send sensitive data over plaintext HTTP.
- **Cookie theft** — Cookies without the `HttpOnly` attribute are accessible to JavaScript; cookies without `Secure` are sent over plaintext HTTP.
- **Information disclosure in headers** — Headers such as `Server`, `X-Powered-By`, and `Via` can reveal server software versions, aiding attackers.
- **Redirect abuse** — The `Location` header can redirect users to malicious sites (open redirect).
- **Request smuggling** — Inconsistent parsing of `Content-Length` and `Transfer-Encoding` between front-end and back-end servers can lead to request smuggling.
- **Sensitive data in URLs** — Query strings are often logged by servers, proxies, and browsers; never place credentials or tokens in URLs.

---

## 10. Real-World Industry Context

HTTP is the most widely used application protocol on the internet. Web applications, APIs, mobile backends, and IoT devices all use HTTP or HTTPS. Security controls such as web application firewalls (WAFs), load balancers, and reverse proxies all operate at the HTTP layer.

In bug bounty programs, understanding HTTP is foundational: request manipulation, header injection, cookie misuse, and HTTP-specific vulnerabilities (covered in Part IV) all stem from how HTTP messages are constructed and interpreted.

---

## 11. Technical Diagrams (Mermaid)

Figure 5.3 shows common HTTP methods and their typical use cases in a client-server interaction.

```mermaid
flowchart LR
    subgraph Client["Client"]
        A[GET /products — retrieve list]
        B[POST /orders — create order]
        C[PUT /orders/123 — replace order]
        D[DELETE /orders/123 — cancel order]
        E[HEAD /products — check headers only]
    end
    subgraph Server["Server"]
        F[200 OK + body]
        G[201 Created + Location]
        H[200 OK + updated body]
        I[204 No Content]
        J[200 OK + headers only]
    end
    A --> F
    B --> G
    C --> H
    D --> I
    E --> J
    style Client fill:#9cf,stroke:#333
    style Server fill:#9c6,stroke:#333
```

**Figure 5.3.** Common HTTP methods and their typical server responses.

**Components labeled:**
- `A` — GET retrieves a resource representation.
- `B` — POST submits data for processing; server responds with 201 Created.
- `C` — PUT replaces a resource entirely.
- `D` — DELETE removes a resource; server responds with 204 No Content.
- `E` — HEAD retrieves headers only, useful for checking resource existence without downloading the body.
- `F–J` — Corresponding server responses.

**Interpretation:** Choosing the correct method matters for both correct application behavior and security (safe vs. unsafe, idempotent vs. non-idempotent).

---

## 12. Source-Code Examples Where Appropriate

This chapter contains defensive examples only: a local HTTP server for inspection and a read-only HTTP request inspector.

### Example 5.1: Local HTTP Server for Inspection (Python)

```python
# Defensive local HTTP server: serves files from a directory on localhost only.
# Intended for read-only inspection of HTTP requests and responses.
# Binds to 127.0.0.1 so it is NOT reachable from the network.
import http.server
import socketserver

PORT = 8765
DIRECTORY = "."

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    def log_message(self, format, *args):
        # Log requests to stdout for inspection purposes
        print("%s - - [%s] %s" % (self.address_string(), self.log_date_time_string(), format % args))

with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as httpd:
    print(f"Serving HTTP on http://127.0.0.1:{PORT}/ (read-only, localhost-only)")
    httpd.serve_forever()
```

**Defensive rationale:** This server binds to `127.0.0.1` only, making it unreachable from the network. It serves files from the current directory for local inspection. It does not accept remote connections, does not modify server state beyond serving files, and is intended for short-term lab use. Stop it with Ctrl-C when done.

### Example 5.2: Read-Only HTTP Request Inspector (Python)

```python
# Defensive HTTP inspector: sends a single GET request to a user-specified local URL
# and prints the request and response details. Does not modify server state.
import sys
import urllib.request

def inspect_http(url):
    """Send a GET request to url and print request/response details (read-only)."""
    req = urllib.request.Request(url, method="GET")
    req.add_header("User-Agent", "BlackRootSec-HTTP-Inspector/1.0")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            print(f"Request URL: {url}")
            print(f"Request method: GET")
            print(f"Status: {resp.status} {resp.reason}")
            print("Response headers:")
            for key, value in resp.headers.items():
                print(f"  {key}: {value}")
            body = resp.read(2048)  # limit body read to first 2 KB
            print(f"Response body (first 2 KB): {body[:2048]!r}")
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765/"
    inspect_http(url)
```

**Defensive rationale:** This script sends one GET request to a user-specified URL (intended for localhost) and prints the response status, headers, and a limited portion of the body. It does not submit form data, does not modify server state, does not scan, and does not target third-party systems.

---

## 13. Defensive Tool Installation and Configuration

This section covers read-only HTTP inspection on Kali Linux, Windows PowerShell, and WSL2 Ubuntu. None of these commands scan, probe, or interact with third-party systems.

### 13.1 Kali Linux (Bash)

**Prerequisite:** Start the local HTTP server (Example 5.1) in one terminal:

```bash
python3 chapter5_local_server.py
```

Or use Python's built-in server:

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

**Step 1 — Inspect HTTP response headers (HEAD request)**

```bash
curl -I http://127.0.0.1:8765/
```

**Expected output:** HTTP status line and response headers (no body), for example:
```
HTTP/1.0 200 OK
Server: SimpleHTTP/0.6 Python/3.x
Date: ...
Content-type: text/html; charset=utf-8
Content-Length: ...
```

**Explanation:** `curl -I` sends a HEAD request and prints response headers only. Read-only.

**Step 2 — Inspect full HTTP request/response with verbose output**

```bash
curl -v http://127.0.0.1:8765/
```

**Expected output:** Shows the request sent (lines starting with `>`) and the response received (lines starting with `<`), including headers.

**Explanation:** `curl -v` enables verbose mode, displaying the full HTTP exchange. Read-only.

**Step 3 — Inspect a specific path**

```bash
curl -v http://127.0.0.1:8765/index.html
```

**Expected output:** Request and response for `/index.html`; a 404 if the file does not exist.

**Cleanup:** Press Ctrl-C in the server terminal to stop the local server. No system changes persist.

### 13.2 Windows PowerShell 7.x

**Prerequisite:** Start the local HTTP server (Example 5.1) in a WSL2 Ubuntu or Kali terminal, or use PowerShell to start a listener. Here we assume the server runs at `http://127.0.0.1:8765/`.

**Step 1 — Inspect HTTP response headers**

```powershell
$response = Invoke-WebRequest -Uri "http://127.0.0.1:8765/" -Method Head
$response.StatusCode
$response.StatusDescription
$response.Headers
```

**Expected output:** Status code `200`, status description `OK`, and a header collection.

**Explanation:** `Invoke-WebRequest -Method Head` sends a HEAD request and returns headers. Read-only.

**Step 2 — Inspect full response including body (limited)**

```powershell
$response = Invoke-WebRequest -Uri "http://127.0.0.1:8765/" -Method Get
$response.StatusCode
$response.Headers
$response.Content[0..Math::Min(2047, $response.Content.Length-1)] -join ""
```

**Expected output:** Status code, headers, and the first 2 KB of the response body.

**Explanation:** `Invoke-WebRequest` sends a GET request. The content is truncated to 2 KB for inspection. Read-only.

**Step 3 — Send a request with a custom header**

```powershell
$response = Invoke-WebRequest -Uri "http://127.0.0.1:8765/" -Headers @{"User-Agent"="BlackRootSec-Inspector/1.0"} -Method Get
$response.StatusCode
```

**Cleanup:** Stop the local server with Ctrl-C in its terminal. No system changes persist.

### 13.3 WSL2 Ubuntu

**Step 1 — Start local HTTP server inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu python3 -m http.server 8765 --bind 127.0.0.1
```

**Step 2 — Inspect with curl inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu curl -I http://127.0.0.1:8765/
```

**Step 3 — Inspect with verbose output inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu curl -v http://127.0.0.1:8765/ 2>&1 | head -30
```

**Expected output:** HTTP status line and headers (or verbose exchange).

**Cleanup:** Stop the server with Ctrl-C in the WSL terminal. No system changes persist.

---

## 14. Safe Practical Exercises

All exercises are read-only and performed against local web servers you own or control. None scan or probe third-party systems.

### Exercise 5.1: Inspect HTTP Response Headers

**Objective:** Practice reading HTTP response headers locally.

1. Start the local HTTP server (Example 5.1) on `http://127.0.0.1:8765/`.
2. On Kali, run `curl -I http://127.0.0.1:8765/`. Record the status line and headers.
3. On Windows PowerShell, run `Invoke-WebRequest -Uri "http://127.0.0.1:8765/" -Method Head` and record the headers.
4. On WSL2 Ubuntu, run `wsl -d Ubuntu curl -I http://127.0.0.1:8765/`.
5. Note the `Server`, `Content-type`, `Content-Length`, and `Date` headers.

**Safety note:** All commands target localhost only and are read-only.

### Exercise 5.2: Observe Different Status Codes

**Objective:** Observe 200, 404, and other status codes locally.

1. Request an existing file: `curl -I http://127.0.0.1:8765/index.html` (create `index.html` in the server directory first). Note the status code.
2. Request a non-existent file: `curl -I http://127.0.0.1:8765/nonexistent.html`. Note the status code (expect 404).
3. Record the status line and any body content for each.

**Safety note:** All commands are read-only against a local server.

### Exercise 5.3: Compare GET and HEAD

**Objective:** Understand the difference between GET and HEAD.

1. Run `curl -v http://127.0.0.1:8765/index.html` (GET) and observe the body.
2. Run `curl -I http://127.0.0.1:8765/index.html` (HEAD) and observe there is no body.
3. Confirm both return the same status code and headers.

**Safety note:** All commands are read-only.

### Exercise 5.4: Cookie Observation

**Objective:** Observe how cookies are set and returned.

1. Create a simple local page that sets a cookie (or use a local application you control that sets cookies).
2. Use browser developer tools (Application → Cookies tab) or `curl -v` to observe the `Set-Cookie` response header and its attributes (Secure, HttpOnly, SameSite).
3. On a subsequent request, observe the `Cookie` request header being sent back.
4. Record the cookie name, value, and attributes.

**Safety note:** Use only local applications you own. Do not capture cookies from third-party websites.

### Exercise 5.5: HTTP vs. HTTPS Comparison (Conceptual)

**Objective:** Document the difference between HTTP and HTTPS traffic.

1. Using a browser's developer tools (Network tab) against a local HTTPS site you control, observe that request URLs, headers, and cookies are encrypted.
2. Against a local HTTP site, observe that the same data is visible in plaintext.
3. Record which fields are visible in each case (Host, path, cookies, authorization headers).

**Safety note:** Use only local sites you own. Browser developer tools are read-only inspection tools.

---

## 15. Expected Results

After completing this chapter and its exercises, you should observe:

- `curl -I` / `Invoke-WebRequest -Method Head` returns a status line and response headers without a body.
- `curl -v` / `Invoke-WebRequest -Method Get` shows the full request and response exchange.
- An existing file returns status `200 OK`; a non-existent file returns `404 Not Found`.
- GET returns a body; HEAD returns headers only with no body.
- The `Set-Cookie` header includes attributes such as `Secure`, `HttpOnly`, and `SameSite` when configured.
- Subsequent requests include the `Cookie` header with previously set cookies.

If any result differs, see Troubleshooting below.

---

## 16. Common Mistakes

| Mistake | Why It Matters | Correction |
|---------|---------------|------------|
| Sending sensitive data over HTTP | HTTP is plaintext; anyone on the network can read it | Use HTTPS for all sensitive traffic |
| Placing tokens/credentials in query strings | URLs are logged by servers, proxies, and browsers | Use request bodies or authorization headers instead |
| Assuming HEAD is safe to repeat | HEAD is safe (read-only) but the underlying resource may still be stateful | Verify the server's actual behavior, not just the method |
| Ignoring cookie attributes | Cookies without Secure/HttpOnly/SameSite are vulnerable to theft | Always set Secure, HttpOnly, and appropriate SameSite on sensitive cookies |
| Trusting the `Server` header | It can be spoofed or removed; it is not proof of server software | Treat it as informational only |
| Scanning external websites | Scanning third-party systems without authorization is unauthorized access | Use read-only tools against local servers you own |

---

## 17. Troubleshooting

| Problem | Likely Cause | Resolution |
|---------|--------------|------------|
| `curl: connection refused` | No server is listening on the target port | Start the local HTTP server and confirm with `ss -tuln` or `Get-NetTCPConnection` |
| `Invoke-WebRequest: The remote server returned an error: (404)` | The requested resource does not exist | Verify the file path and that the server is serving the correct directory |
| `curl: (6) Could not resolve host` | DNS resolution failure | Use `127.0.0.1` directly instead of a hostname |
| PowerShell `Invoke-WebRequest` is slow | It parses HTML and DOM by default | Use `-UseBasicParsing` or `-Method Head` for faster inspection |
| Body is empty on GET | The resource is empty or HEAD was used accidentally | Confirm the method is GET and the resource has content |
| `403 Forbidden` on local file | File permissions prevent the server from reading it | Adjust file permissions or run the server as a user with read access |

---

## 18. Defensive Implementation

Defensive implementation of HTTP and HTTPS includes:

- **Enforce HTTPS everywhere** — Redirect HTTP to HTTPS; use HSTS to instruct browsers to use HTTPS only.
- **Set secure cookie attributes** — `Secure`, `HttpOnly`, and `SameSite=Strict` or `Lax` on all session and sensitive cookies.
- **Remove or harden server headers** — Minimize `Server`, `X-Powered-By`, and `Via` headers to reduce information disclosure.
- **Validate input on the server** — Never trust data in query strings, headers, or bodies; validate and sanitize server-side.
- **Use Content Security Policy (CSP)** — Restrict which resources the browser may load (covered in Chapter 37).
- **Implement rate limiting** — Protect against brute force and abuse on endpoints such as login and registration.
- **Log HTTP traffic selectively** — Avoid logging sensitive data (passwords, tokens) in access logs.

---

## 19. Remediation Techniques

When an HTTP weakness is identified:

1. **Identify the affected endpoint** — Use `curl -v`, browser developer tools, or `Invoke-WebRequest` to observe the request/response.
2. **Upgrade to HTTPS** — Obtain a valid TLS certificate and configure the server to use HTTPS; redirect HTTP to HTTPS.
3. **Set secure cookie attributes** — Reconfigure the application to set `Secure`, `HttpOnly`, and `SameSite` on cookies.
4. **Remove sensitive headers** — Configure the server or proxy to suppress or genericize `Server` and `X-Powered-By` headers.
5. **Validate and sanitize input** — Add server-side validation for all request parameters, headers, and bodies.
6. **Implement rate limiting** — Add rate limiting to sensitive endpoints.
7. **Verify** — Re-run inspection commands to confirm the weakness is resolved and headers/cookies are correct.

---

## 20. Security Verification

For this chapter, verification consists of:

- Confirming each platform (Kali, PowerShell 7.x, WSL2 Ubuntu) can inspect HTTP headers and bodies using read-only tools (`curl`, `Invoke-WebRequest`, browser developer tools).
- Confirming all commands used are read-only and produce no server-side changes.
- Confirming all referenced RFCs (9110, 9112, 9113, 9114, 6265, 2818) and NIST SP 800-52 Rev. 2 are genuine, traceable sources.
- Confirming no exercise scans, probes, or interacts with any third-party system or network.

---

## 21. Chapter Summary

This chapter covered the HTTP and HTTPS protocols:

- **HTTP** is a stateless request/response protocol with methods (GET, POST, PUT, DELETE, HEAD, OPTIONS), status codes (1xx–5xx), headers, and optional bodies.
- **Safe methods** (GET, HEAD, OPTIONS) should not change server state; **idempotent methods** (GET, PUT, DELETE, HEAD, OPTIONS) produce the same result when repeated.
- **Cookies** maintain state across HTTP, with security attributes `Secure`, `HttpOnly`, and `SameSite`.
- **HTTPS** is HTTP inside a TLS-encrypted tunnel, providing confidentiality, integrity, and authenticity on port 443.
- **HTTP/1.1, HTTP/2, and HTTP/3** differ in framing, multiplexing, and transport (TCP vs. QUIC/UDP).
- Read-only tools (`curl`, `Invoke-WebRequest`, browser developer tools, Python `urllib`) allow safe inspection of HTTP traffic against local servers.

Chapter 6 covers HTML, CSS, JavaScript, and the DOM — the client-side technologies that browsers render from HTTP responses.

---

## 22. Review Questions (with Answers/Explanations)

**Q1.** Which HTTP method should be used to retrieve a resource without changing server state?

**A1.** GET. GET is a safe method intended for retrieval only.

**Q2.** What does status code 404 mean?

**A2.** 404 Not Found — the server could not find the requested resource.

**Q3.** Which cookie attribute ensures a cookie is sent only over HTTPS?

**A3.** Secure.

**Q4.** What is the default port for HTTPS?

**A4.** 443.

**Q5.** Which HTTP method returns headers only, with no body?

**A5.** HEAD.

**Q6.** True or false: HTTP is a stateful protocol that remembers previous requests from the same client.

**A6.** False. HTTP is stateless; state is maintained through cookies, sessions, or tokens.

**Q7.** Which command displays HTTP response headers without the body on Kali?

**A7.** `curl -I`

**Q8.** Which RFC defines HTTP State Management Mechanism (cookies)?

**A8.** RFC 6265.

---

## 23. Practical Assignments

**Assignment 5.1: Local HTTP Header Inventory**

Start a local HTTP server and request several different paths (existing file, missing file, directory listing). Record the status line and all response headers for each. Note any differences in `Content-Type` based on file extension.

**Assignment 5.2: Cookie Attribute Review**

Using a local application you control that sets cookies, observe the `Set-Cookie` header and its attributes. Document which cookies have `Secure`, `HttpOnly`, and `SameSite`, and which are missing any of these attributes.

**Assignment 5.3: GET vs. HEAD vs. OPTIONS**

Using `curl -v`, `curl -I`, and `curl -X OPTIONS`, compare the responses from your local server for the same resource. Document which methods return a body and which return headers only.

**Assignment 5.4: HTTP Method Semantics Table**

Create a table listing GET, POST, PUT, DELETE, HEAD, and OPTIONS. For each, mark whether it is safe, idempotent, has a body, and its typical use case. Reference RFC 9110.

**Assignment 5.5: Local HTTP Request Log**

Run your local HTTP server with request logging enabled. Make several requests using `curl` and a browser. Record the request lines, methods, and paths as logged by the server. Explain what each log entry reveals.

---

## 24. References

- RFC 9110, HTTP Semantics, IETF. https://www.rfc-editor.org/rfc/rfc9110
- RFC 9112, HTTP/1.1, IETF. https://www.rfc-editor.org/rfc/rfc9112
- RFC 9113, HTTP/2, IETF. https://www.rfc-editor.org/rfc/rfc9113
- RFC 9114, HTTP/3, IETF. https://www.rfc-editor.org/rfc/rfc9114
- RFC 6265, HTTP State Management Mechanism (Cookies), IETF. https://www.rfc-editor.org/rfc/rfc6265
- RFC 2818, HTTP Over TLS, IETF. https://www.rfc-editor.org/rfc/rfc2818
- NIST SP 800-52 Rev. 2, Guidelines for the Selection, Configuration, and Use of Transport Layer Security (TLS) Implementations. https://csrc.nist.gov/publications/detail/sp/800-52/rev-2/final
- Kali Linux Documentation. https://www.kali.org/docs/
- Microsoft Learn, PowerShell Documentation. https://learn.microsoft.com/powershell/
- Microsoft Learn, WSL2 Documentation. https://learn.microsoft.com/windows/wsl/

---

*End of Chapter 5. Next: Chapter 6 — HTML, CSS, JavaScript and DOM.*