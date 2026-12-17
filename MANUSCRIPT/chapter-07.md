# Chapter 7: Web Servers, Databases, APIs and Application Architecture

## 1. Chapter Introduction

Web applications do not run on a single program. They are assemblies of several software layers working together: a web server that accepts HTTP connections, an application server that executes business logic, a database that stores persistent data, and APIs that let components talk to one another. Understanding how these layers fit together is a prerequisite for every security topic that follows, because most vulnerabilities live in the seams between layers — a misconfigured web server, a database query built from user input, an API that forgets to check ownership, or an architecture that trusts the internal network too much.

This chapter explains the role and architecture of each layer, how requests flow through them, and how defenders can harden each boundary. All exercises are defensive and read-only: inspecting local server configuration, reviewing application source code, and verifying database access controls on systems you own. No exploit payloads, no brute force, no scanning of public third-party systems.

## 2. Learning Objectives

By the end of this chapter, you will be able to:

1. Describe the role of a web server and name common examples (Apache HTTP Server, Nginx, Microsoft IIS).
2. Explain how virtual hosts, document roots, and server modules affect request handling.
3. Distinguish between relational (SQL) and non-relational (NoSQL) databases and describe how an application connects to one.
4. Describe the structure of a REST API request and response, including endpoints, methods, headers, and status codes.
5. Diagram a three-tier application architecture (presentation, application, data) and label the trust boundaries between tiers.
6. Identify the security implications of each layer and apply defensive controls: server hardening, parameterized queries, API authentication and authorization, least privilege.
7. Perform safe, local-only inspection of web server configuration, database schema, and API endpoints on systems you own.

## 3. Required Prerequisites

- Completion of Chapter 5 (HTTP and HTTPS Protocol): you must understand request methods, status codes, headers, and the request/response cycle.
- Completion of Chapter 3 (Computer Networking Fundamentals): you must understand IP addresses, ports, and TCP connections.
- A Kali Linux instance (rolling release, Bash shell) or a Windows 10/11 machine with PowerShell 7.x and WSL2 Ubuntu.
- Administrative or sudo access on your local lab machine only — never on a system you do not own or have written authorization to test.
- A text editor (VS Code, nano, vim, or Notepad) for reviewing configuration files.

## 4. Detailed Conceptual Explanation

### 4.1 Web Servers

A web server is a program that listens for incoming HTTP (or HTTPS) connections on a TCP port — conventionally port 80 for HTTP and 443 for HTTPS — and returns responses, typically HTML pages, images, JSON, or error messages. When a browser requests `http://example.com/`, the request travels to the web server, which maps the URL path to a file on disk or hands it to an application, then returns an HTTP response.

Common web servers:

- **Apache HTTP Server** — a modular, process- or thread-based server widely used on Linux. Configuration lives in files such as `httpd.conf` and per-directory `.htaccess` files. It supports virtual hosting so one machine can serve many domain names.
- **Nginx** — an event-driven, asynchronous server known for high concurrency and use as a reverse proxy and load balancer. Configuration lives in `nginx.conf` and site files under `sites-available`/`sites-enabled`.
- **Microsoft IIS (Internet Information Services)** — the Windows-native web server, integrated with Active Directory and Windows authentication. Managed through IIS Manager or PowerShell cmdlets.

Key concepts:

- **Document root** — the directory on disk from which the server serves files. A request for `/about.html` maps to a file under the document root.
- **Virtual host** — a configuration block that lets one server process respond differently based on the `Host` header, so `site-a.example.com` and `site-b.example.com` can live on the same IP.
- **Module** — an extension that adds capability (PHP, URL rewriting, SSL termination, security headers).

### 4.2 Databases

A database stores structured data persistently so applications can read and write it across requests. Two broad categories appear in web applications:

- **Relational databases (RDBMS)** — organize data into tables with rows and columns; examples include MySQL, PostgreSQL, Microsoft SQL Server, and SQLite. Applications talk to them using SQL (Structured Query Language). Relationships between tables use primary and foreign keys.
- **Non-relational databases (NoSQL)** — store data as documents, key-value pairs, columns, or graphs; examples include MongoDB, Redis, and Cassandra. They often sacrifice strict consistency for scale and flexibility.

An application connects to a database through a connection string containing host, port, database name, and credentials. Each user request may trigger one or more queries: `SELECT` to read, `INSERT`/`UPDATE`/`DELETE` to write.

### 4.3 APIs

An API (Application Programming Interface) is a defined boundary through which one program requests services from another. In web applications, APIs most commonly run over HTTP:

- **REST (Representational State Transfer)** — resources are identified by URLs, and standard HTTP methods act on them: `GET` reads, `POST` creates, `PUT` replaces, `PATCH` updates partially, `DELETE` removes. Responses carry status codes (`200 OK`, `201 Created`, `404 Not Found`, `401 Unauthorized`, `403 Forbidden`) and a body, usually JSON.
- **GraphQL** — a query language where the client requests exactly the fields it needs through a single endpoint, and the server resolves a typed schema.
- **SOAP** — an XML-based protocol with a strict envelope structure, common in legacy enterprise systems.

API authentication commonly uses API keys, bearer tokens (JWT), or OAuth 2.0. Authorization must be enforced on every request: knowing a valid endpoint URL does not mean the caller may use it.

### 4.4 Application Architecture

A typical web application is arranged in tiers:

- **Presentation tier** — the browser or mobile app; renders UI and sends HTTP requests.
- **Application tier** — web server plus application code (Python, Node.js, Java, C#, PHP); implements business logic, authentication, authorization, and validation.
- **Data tier** — database and file storage; persists user data, sessions, and application state.

Each tier is a trust boundary. Data crossing a boundary must be validated, and each tier must assume the tiers outside its control may be compromised. Defense in depth means applying controls at every tier rather than relying on a single firewall or login screen.

## 5. Technical Architecture

The following Mermaid diagram shows the complete request lifecycle from a user's browser through DNS, TCP/TLS, the web server, application, and database, then back to the client.

**Figure 7.1 — Web Request Lifecycle**

```mermaid
flowchart TD
    A[Client Browser] -->|1. DNS resolve hostname| B[DNS Resolver]
    B -->|2. Return IP address| A
    A -->|3. TCP connect to port 80/443| C[Web Server]
    C -->|4. Accept HTTP request| D[Virtual Host / Routing]
    D -->|5. Serve static file OR hand to app| E[Application Server]
    E -->|6. Query database| F[(Database)]
    F -->|7. Return result set| E
    E -->|8. Build HTTP response| C
    C -->|9. Send response to client| A
    A -->|10. Render page / process JSON| A
```

**Interpretation:** A single page load can cross five trust boundaries — client to network, network to web server, web server to application, application to database, and database back to the client. Each arrow is a point where input should be validated and access should be checked. The diagram is labeled Original (BlackRootSec).

**Caption:** Figure 7.1 shows how an HTTP request flows from a client through DNS and TCP to a web server, application server, and database, with each layer returning data to the layer that called it.

## 6. Internal Working Mechanism

### How an HTTP request becomes a database row

1. **DNS resolution** — The client's OS resolver asks a recursive resolver for the IP address of the hostname. The answer may be cached locally or at the ISP.
2. **TCP connection** — The client opens a TCP socket to the server IP on port 80 (HTTP) or 443 (HTTPS). If HTTPS, a TLS handshake encrypts the channel before any HTTP bytes flow.
3. **HTTP request** — The client sends a request line (`GET /api/users/42 HTTP/1.1`), headers (`Host`, `Authorization`, `User-Agent`), and optionally a body.
4. **Web server receives** — The server matches the `Host` header to a virtual host, selects the document root, and checks rewrite rules and access controls.
5. **Application routing** — For dynamic paths, the web server forwards the request to the application server (often via FastCGI, uWSGI, or a reverse proxy on localhost). The application router matches the URL path to a handler function.
6. **Authorization check** — The application inspects the session token or API key, verifies the caller's identity, and checks whether that identity may perform the requested action on the requested resource.
7. **Database query** — The application builds and executes a query. Defensive code uses parameterized queries so user input never alters query structure.
8. **Response assembly** — The application formats results as HTML or JSON and returns them through the web server to the client.

### Where defects appear

| Layer | Common defect | Defensive control |
|-------|---------------|-------------------|
| Web server | Directory listing enabled, outdated version, verbose error messages | Server hardening, disable listing, custom error pages |
| Application | Missing authorization, input not validated | AuthZ checks, input validation, output encoding |
| Database | Query built by string concatenation | Parameterized queries, least-privilege DB account |
| API | Broken object-level authorization, excessive data exposure | Ownership checks per request, minimal response fields |

## 7. Important Terminology

The following terms are introduced in this chapter and defined in `GLOSSARY.md`:

- **Web server** — Introduced: Chapter 7.
- **Document root** — Introduced: Chapter 7.
- **Virtual host** — Introduced: Chapter 7.
- **Database** — Introduced: Chapter 7.
- **SQL** — Introduced: Chapter 7.
- **API** — Introduced: Chapter 7.
- **REST** — Introduced: Chapter 7.
- **API endpoint** — Introduced: Chapter 7.
- **Application tier** — Introduced: Chapter 7.
- **Trust boundary** — Introduced: Chapter 7.

## 8. Relevant Protocols and Standards

- RFC 9110 — HTTP Semantics (methods, status codes, semantics).
- RFC 9112 — HTTP/1.1 (message framing, connection management).
- RFC 7519 — JSON Web Token (JWT), commonly used for API authentication.
- RFC 6749 — OAuth 2.0 Authorization Framework, used for delegated API access.
- OWASP ASVS 5.0.0 — Verification requirements for architecture, design, and threat modeling (V1), authentication (V2), and data validation (V5).
- NIST SP 800-53 Rev. 5 — Access control (AC), system and communications protection (SC), and configuration management (CM) controls applicable to servers, databases, and APIs.

No invented citation numbers or statistics are used in this chapter.

## 9. Security Implications

Each layer introduces distinct risk:

- **Web server:** An unpatched or misconfigured server can disclose source code, list directories, or run with excessive privileges. Verbose error messages can reveal stack traces and framework versions useful to an attacker.
- **Application tier:** Missing authorization lets one user read or modify another's data (IDOR). Unvalidated input enables injection (SQL injection, command injection, path traversal).
- **Database:** A database account used by the application with excessive privileges (e.g., `DROP TABLE`) magnifies the impact of any injection flaw. Plaintext credentials in configuration files are a disclosure risk.
- **API:** Broken object-level authorization (BOLA) lets attackers guess resource identifiers and access other users' data. Excessive data exposure returns more fields than the client needs.
- **Architecture:** Trusting the internal network ("inside the firewall is safe") lets an attacker who compromises one tier move laterally to the others.

## 10. Real-World Industry Context

Production web applications almost always add a load balancer in front of the web servers, a WAF (Web Application Firewall) to filter known attack patterns, and a CDN at the edge. Micro-services split the monolithic application tier into many small services, each with its own database or data store, communicating over internal APIs. Cloud platforms (AWS, Azure, GCP) offer managed databases and serverless functions, shifting patching responsibility to the provider while leaving application-layer security — authentication, authorization, input validation — entirely with the customer. This book's defensive guidance applies whether the stack runs on-premises or in the cloud: harden the server, parameterize queries, authorize every API request, and treat every tier boundary as untrusted.

## 11. Technical Diagrams (Mermaid)

### Figure 7.1 — Web Request Lifecycle

See Section 5 above. Type: flowchart. Source: Original.

### Figure 7.2 — Three-Tier Application Architecture

```mermaid
flowchart TB
    subgraph Presentation["Presentation Tier (Client)"]
        A[Browser / Mobile App]
    end
    subgraph Application["Application Tier (Server)"]
        B[Web Server: Apache / Nginx / IIS]
        C[Application Code: Python / Node / Java / C#]
    end
    subgraph Data["Data Tier"]
        D[(Relational DB: PostgreSQL / MySQL / SQL Server)]
        E[(File Storage / Object Store)]
    end
    A -->|HTTPS request| B
    B -->|Forward to app| C
    C -->|SQL query / parameterized| D
    C -->|Read / write files| E
    D -->|Result set| C
    E -->|File contents| C
    C -->|HTTP response| B
    B -->|HTTP response| A
```

**Interpretation:** The client never talks directly to the database or file store. Every data access is mediated by the application tier, which must validate input and enforce authorization before forwarding anything to the data tier. The two arrows between the application and data tiers (query down, results up) are the most injection-prone paths in the architecture. Source: Original.

**Caption:** Figure 7.2 shows a three-tier application with the client, web/application servers, and data stores separated by trust boundaries; all data access is mediated by the application tier.

### Figure 7.3 — REST API Request Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant GW as API Gateway / WAF
    participant A as Application
    participant D as Database
    C->>GW: HTTPS GET /api/orders/123 + Bearer token
    GW->>GW: Validate token signature + rate limit
    GW->>A: Forward request with identity claims
    A->>A: Check ownership of order 123 for this identity
    A->>D: SELECT ... WHERE id = 123 AND owner_id = ?
    D-->>A: Return order row
    A-->>GW: HTTP 200 + JSON order (minimal fields)
    GW-->>C: HTTP 200 + JSON order
```

**Interpretation:** The gateway terminates TLS and enforces rate limiting before the application sees the request. The application checks ownership (`owner_id = ?`) inside the parameterized query — not merely in application memory — so an attacker cannot substitute another user's order ID. Source: Original.

**Caption:** Figure 7.3 shows a REST API call flowing through a gateway that validates tokens and rate-limits, then an application that enforces ownership before querying the database.

## 12. Source-Code Examples Where Appropriate

### Example 7.1 — Defensive server header review (read-only, local)

This Python script reads a local web server configuration file and reports potentially risky directives without modifying anything or making network connections.

```python
#!/usr/bin/env python3
# Defensive read-only inspection of Apache httpd.conf directives.
# No network access, no modification, local file only.

import sys
from pathlib import Path

CONFIG = "/etc/apache2/apache2.conf"  # Kali/Debian default
RISKY = {"DirectoryIndex", "ServerSignature", "ServerTokens", "Options"}

def inspect(path):
    p = Path(path)
    if not p.exists():
        print(f"Config not found: {path}")
        return 1
    for lineno, line in enumerate(p.read_text().splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        for directive in RISKY:
            if stripped.upper().startswith(directive.upper()):
                print(f"{path}:{lineno}: {stripped}")
    return 0

if __name__ == "__main__":
    sys.exit(inspect(sys.argv[1] if len(sys.argv) > 1 else CONFIG))
```

**Expected output:** Lists each line matching a risky directive, e.g. `/etc/apache2/apache2.conf:42: ServerSignature On`. Empty output means none of the listed directives were found in the scanned portion. This is informational only — never edit a production config from a script without review and a backup.

### Example 7.2 — Parameterized query (defensive database access)

This Python example uses the `sqlite3` module with parameter binding so user input cannot alter query structure. Run against a local SQLite database you created yourself.

```python
#!/usr/bin/env python3
# Defensive read-only query using parameter binding.
# Never concatenate user input into a SQL string.

import sqlite3
from pathlib import Path

DB = "lab.db"  # local database you own

def get_order(db_path, order_id, owner_id):
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT id, item, total FROM orders WHERE id = ? AND owner_id = ?",
            (order_id, owner_id),
        )
        return cur.fetchone()
    finally:
        conn.close()

if __name__ == "__main__":
    row = get_order(DB, "42", "alice")
    print(row)
```

**Prerequisites:** Python 3 installed; `lab.db` is a SQLite file you created and own. No network access occurs. If `lab.db` does not exist, `sqlite3.connect` creates an empty file — point the script at your own lab database instead.

### Example 7.3 — Minimal local REST API (read-only endpoints, local host only)

```python
#!/usr/bin/env python3
# Minimal read-only API bound to 127.0.0.1:8771 only.
# Not for production; educational demonstration of endpoint structure.

from http.server import BaseHTTPRequestHandler, HTTPServer
import json

ORDERS = {"101": {"item": "notebook", "total": 12.00, "owner": "alice"}}

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/orders/"):
            order_id = self.path.rsplit("/", 1)[-1]
            order = ORDERS.get(order_id)
            if order:
                body = json.dumps(order).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(body)
            else:
                self.send_response(404)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        return  # silence default logging for clarity

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8771), Handler)
    print("Listening on http://127.0.0.1:8771 (local only)")
    server.serve_forever()
```

**Prerequisites:** Python 3. Run locally; the server binds to `127.0.0.1` so it is not reachable from the network. Stop with `Ctrl+C`. No authentication is implemented — this is a structural example only; real APIs must authenticate and authorize every request.

## 13. Defensive Tool Installation and Configuration

All tools below are installed and run only on your local lab machine. Administrative access is required for package installation; never install or run security tools on a system you do not own.

### Kali Linux (Bash)

**Apache HTTP Server**

```bash
# Install Apache (requires sudo)
sudo apt update
sudo apt install -y apache2

# Verify service status
sudo systemctl status apache2

# Expected output: apache2.service - The Apache HTTP Server; active (running)

# Default document root on Kali/Debian: /var/www/html
ls -la /var/www/html

# Enable security headers module (defensive)
sudo a2enmod headers
sudo systemctl restart apache2

# Cleanup: remove Apache when the lab ends
# sudo systemctl stop apache2
# sudo apt remove --purge -y apache2
```

**Nginx**

```bash
sudo apt update
sudo apt install -y nginx
sudo systemctl status nginx
# Default document root: /var/www/html
ls -la /var/www/html
# Cleanup:
# sudo systemctl stop nginx
# sudo apt remove --purge -y nginx
```

**MySQL / MariaDB**

```bash
sudo apt update
sudo apt install -y mariadb-server
sudo systemctl status mariadb
# Secure installation (interactive; run once)
sudo mysql_secure_installation
# Connect locally as root (no password by default after secure install):
sudo mysql -u root -p
# Cleanup:
# sudo systemctl stop mariadb
# sudo apt remove --purge -y mariadb-server mariadb-client
```

**Verified versions:** Kali rolling, Apache 2.4, Nginx 1.x, MariaDB 10.x, verified 2026-12.

**Common errors:** `apt` lock if another package manager is running — wait and retry; port 80 already in use — stop the conflicting service first (`sudo systemctl stop <service>`).

### Windows (PowerShell 7.x / IIS)

**IIS (Internet Information Services)**

```powershell
# Install IIS web server role (requires Administrator)
Install-WindowsFeature -Name Web-Server -IncludeManagementTools

# Verify installation
Get-WindowsFeature Web-Server

# Default document root: C:\inetpub\wwwroot
Get-ChildItem C:\inetpub\wwwroot

# Start / stop the default website
# Start-Website -Name "Default Web Site"
# Stop-Website -Name "Default Web Site"

# Cleanup:
# Uninstall-WindowsFeature -Name Web-Server
```

**SQL Server Express (optional, local lab only)**

```powershell
# Download and install SQL Server Express from Microsoft Learn;
# then connect with sqlcmd or SQL Server Management Studio.
# Requires Administrator and a restart may be needed.
```

**Verified versions:** Windows 10/11, PowerShell 7.4, IIS 10, verified 2026-12. IIS cmdlets require the Web-Server role and the `WebAdministration` module; older Windows PowerShell 5.1 lacks some 7.x cmdlets — prefer PowerShell 7.x.

**Common errors:** `Install-WindowsFeature` requires elevated (Administrator) PowerShell; port 80 conflict if another web server is running — stop it first.

### WSL2 Ubuntu

```bash
# Install Apache and MySQL inside WSL2
sudo apt update
sudo apt install -y apache2 mysql-server
sudo systemctl status apache2   # may need 'service apache2 status' if systemd is not init
sudo systemctl status mysql

# Shared localhost: WSL2 and Windows share the same localhost network interface,
# so a server on 127.0.0.1:80 in WSL2 is reachable from a Windows browser at http://localhost/.

# Cleanup:
# sudo systemctl stop apache2 mysql
# sudo apt remove --purge -y apache2 mysql-server
```

**Verified versions:** WSL2 Ubuntu 24.04 LTS, Apache 2.4, MySQL 8.x, verified 2026-12.

**Interop note:** Accessing Windows files from WSL2 via `/mnt/c/` is slower than native Linux paths; keep lab databases and web roots inside the WSL2 filesystem (`~/lab`) for performance.

## 14. Safe Practical Exercises

All exercises are read-only, local, and defensive. Use only systems you own or control.

### Exercise 7.1 — Inspect local web server configuration

**Kali:** Read `/etc/apache2/apache2.conf` (or Nginx `nginx.conf`) without modifying it. Identify the document root, the listening port, and whether directory listing (`Options Indexes`) is enabled.

**Windows:** Open IIS Manager, select the Default Web Site, and note the physical path and bindings (port, hostname). In PowerShell:

```powershell
Get-WebConfiguration -Filter 'system.webServer/directoryBrowse' -PSPath 'MACHINE/WEBROOT/APPHOST'
```

**Expected output:** Configuration values showing whether directory browsing is enabled or disabled and the document root path.

### Exercise 7.2 — Review local database users and privileges

**Kali (MariaDB/MySQL):** Connect as root and list database accounts:

```bash
sudo mysql -u root -p -e "SELECT User, Host FROM mysql.user;"
```

**Expected output:** A table of database users and the hosts they can connect from. Each account should have only the privileges it needs (least privilege).

### Exercise 7.3 — Exercise a local REST API read-only

Start Example 7.3 on `127.0.0.1:8771`, then inspect responses with `curl` (Kali/WSL2) or `Invoke-RestMethod` (Windows PowerShell):

```bash
# Kali / WSL2
curl -s http://127.0.0.1:8771/api/orders/101 | python3 -m json.tool
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8771/api/orders/999
```

```powershell
# Windows PowerShell
Invoke-RestMethod -Uri http://127.0.0.1:8771/api/orders/101 | ConvertTo-Json
(Invoke-WebRequest -Uri http://127.0.0.1:8771/api/orders/999).StatusCode
```

**Expected output:** Order JSON for an existing ID; `404` for a missing ID. No data beyond what the endpoint intentionally returns should be accessible.

### Exercise 7.4 — Map local application architecture

Draw, by hand or in a text file, the tiers of a web application you installed locally (web server, application code, database). Label each trust boundary and note one defensive control per boundary.

**Expected output:** A diagram or list showing at least three tiers and one defensive control per boundary (e.g., TLS at the client–server boundary, parameterized queries at the application–database boundary).

## 15. Expected Results

- Exercise 7.1: You can state the document root, listening port, and directory-listing state of your local server.
- Exercise 7.2: You can list local database accounts and explain whether each follows least privilege.
- Exercise 7.3: You receive `200` with JSON for existing resources and `404` for missing ones, and no unauthorized data is returned.
- Exercise 7.4: You produce a tier diagram with at least one defensive control labeled at each trust boundary.

## 16. Common Mistakes

- Assuming the web server document root and the application code root are the same directory — they are often different, and confusing them leads to reviewing the wrong files.
- Granting the application database account `db_owner` or `ALL PRIVILEGES` "for convenience" — this removes least-privilege protection and magnifies any injection flaw.
- Relying on client-side validation alone for API requests — attackers call APIs directly, bypassing the browser.
- Returning entire database rows in API responses (excessive data exposure) — include only fields the caller needs.
- Trusting requests from "inside the network" without authentication — lateral movement between tiers is a common real-world pattern.

## 17. Troubleshooting

| Symptom | Likely cause | Remediation |
|---------|--------------|-------------|
| `curl`/`Invoke-RestMethod` returns connection refused | Server not running or bound to a different interface | Check `systemctl status apache2` / IIS Manager; confirm the server listens on `127.0.0.1` |
| Database connection denied | Wrong credentials or the account lacks `CONNECT` from localhost | Verify the user exists in `mysql.user` and grant only needed privileges |
| Port 80 already in use | Another web server (Apache, Nginx, IIS) is bound to port 80 | Stop the conflicting service or configure your lab server on another port (e.g., 8080) |
| PowerShell `Install-WindowsFeature` fails | Not running as Administrator | Launch PowerShell as Administrator and retry |

## 18. Defensive Implementation

### Web server hardening

- Disable directory listing (`Options -Indexes` in Apache; `directoryBrowse enabled="false"` in IIS).
- Remove or disable unused modules and features.
- Set security headers: `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Strict-Transport-Security`.
- Use custom error pages that do not expose stack traces or framework versions.
- Run the web server under a dedicated, unprivileged service account — never as root or SYSTEM.

### Database hardening

- Use parameterized queries for every query that incorporates user input (Example 7.2).
- Create a dedicated application database account with only the privileges it needs (e.g., `SELECT`, `INSERT` on specific tables, never `DROP TABLE`).
- Store database credentials outside source code (environment variables or a secrets manager), never committed to version control.
- Enable encryption at rest and TLS in transit for database connections where supported.

### API defense

- Authenticate every API request (API key, bearer token, or session cookie).
- Authorize every request: verify the caller owns the requested resource (`owner_id = ?` inside the query, Figure 7.3).
- Validate input schema and types; reject malformed requests with `400 Bad Request`.
- Return minimal response fields; do not expose internal IDs, stack traces, or database schema.
- Apply rate limiting at the API gateway or application layer.

### Architecture defense

- Treat each tier as untrusted; validate data at every boundary.
- Place a WAF in front of public web servers to filter known request patterns.
- Segregate tiers on separate network segments where possible; database ports must not be exposed to the public internet.

## 19. Remediation Techniques

- If directory listing is enabled: disable it in the server config, reload the server, and verify with a `curl`/`Invoke-RestMethod` request to a directory URL.
- If a database account has excessive privileges: `REVOKE` unneeded privileges and create a scoped application account.
- If an API lacks authorization: add an ownership check in every handler before returning data.
- If errors expose stack traces: configure custom error pages and set the server to production/error-reporting-off mode.
- If credentials are in source code: remove them, rotate the exposed credentials, and move secrets to environment variables or a secrets manager.

Every remediation step above is performed on your own lab system, tested locally, and documented before being applied anywhere else.

## 20. Security Verification

Verify each defensive control after implementation:

1. **Server hardening** — Request a directory URL (e.g., `http://localhost/`) and confirm you receive `403 Forbidden` or a file listing is not shown; confirm `curl -I` returns security headers.
2. **Parameterized queries** — Attempt to submit a single-quote character (`'`) through a local form field and confirm the query returns an error or empty result rather than database data or a stack trace. This is input-validation observation only, performed on your own lab application.
3. **API authorization** — Call your local API for a resource owned by another user (e.g., change the order ID) and confirm the response is `403 Forbidden` or `404 Not Found`, not the other user's data.
4. **Least privilege** — Confirm the application database account cannot `DROP TABLE` or access tables outside its scope.

Record the before/after results in your research notebook (Chapter 21) with date, tool, command, and output.

## 21. Chapter Summary

Web applications are built from layers — web server, application, database, and API — connected by trust boundaries. Each layer has a distinct role and distinct risks: server misconfiguration, missing authorization, injection through string-built queries, broken API authorization, and excessive trust in the internal network. Defense requires hardening the server, parameterizing database queries, authenticating and authorizing every API call, returning minimal data, and treating every tier boundary as untrusted. All verification in this chapter is local and read-only, performed on systems you own, laying the groundwork for the vulnerability-specific chapters that follow.

## 22. Review Questions (with Answers/Explanations)

**Q1.** What is the document root of a web server, and why does it matter for security?
**A:** The document root is the on-disk directory from which the web server serves files. It matters because files outside it should not be reachable via HTTP; misconfiguration can expose source code or configuration files. (See Section 4.1.)

**Q2.** Name two relational databases and two non-relational databases commonly used in web applications.
**A:** Relational: PostgreSQL, MySQL (also Microsoft SQL Server, SQLite). Non-relational: MongoDB, Redis (also Cassandra). (See Section 4.2.)

**Q3.** What HTTP method is used to create a new resource in a REST API, and what status code indicates successful creation?
**A:** `POST` creates a resource; `201 Created` indicates successful creation. (See Section 4.3.)

**Q4.** Name the three tiers of a typical web application architecture and one trust boundary between them.
**A:** Presentation tier (client), application tier (web server + application code), data tier (database/file storage). Trust boundary: application tier to data tier, where queries must be parameterized and authorized. (See Sections 4.4 and 11, Figure 7.2.)

**Q5.** Why should every API request be authorized, not just authenticated?
**A:** Authentication proves who the caller is; authorization determines whether that caller may perform the requested action on the requested resource. Without authorization, an authenticated user could access another user's data (BOLA/IDOR). (See Sections 4.3, 9, and 11, Figure 7.3.)

**Q6.** What defensive coding practice prevents user input from altering the structure of a SQL query?
**A:** Parameterized queries (prepared statements with bound parameters). (See Example 7.2 and Section 18.)

**Q7.** Name three security headers a hardened web server should send.
**A:** `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `Strict-Transport-Security` (also `X-Frame-Options: DENY`). (See Section 18.)

**Q8.** Why is it unsafe to run a web server as root or SYSTEM?
**A:** If the server process is compromised, the attacker gains the privileges of that account. Running as an unprivileged service account limits the blast radius. (See Section 18.)

## 23. Practical Assignments

**Assignment 7.1.** Install Apache or Nginx on your Kali lab machine, create a single static HTML file under the document root, and verify it is served over `http://localhost/`. Then disable directory listing, reload the server, and confirm a directory request returns `403` or does not list files. Document commands and output.

**Assignment 7.2.** Set up a local SQLite or MariaDB database, create a table, and connect with a dedicated application account that has only `SELECT`, `INSERT`, `UPDATE`, `DELETE` on that table. Confirm the account cannot `DROP TABLE` or list other databases.

**Assignment 7.3.** Extend Example 7.3 to include one additional endpoint (e.g., `/api/health` returning `{"status":"ok"}`). Bind it to `127.0.0.1` only, start it, and call it from both a browser and `curl`/`Invoke-RestMethod`. Record the status codes and response bodies.

**Assignment 7.4.** Draw a tier diagram of a web application you use at work or school (from public information only — do not probe or scan it). Label the presentation, application, and data tiers and one defensive control at each boundary. This is a paper exercise based on known public architecture, not active testing.

**Assignment 7.5.** Review a local configuration file (Apache `httpd.conf`, Nginx `nginx.conf`, or IIS `applicationHost.config`) using Example 7.1 or a manual read. List each security-relevant directive you find and whether it is set defensively. Do not modify the file.

## 24. References (Authoritative RFCs, NIST, OWASP Citations)

1. RFC 9110 — HTTP Semantics. https://www.rfc-editor.org/rfc/rfc9110
2. RFC 9112 — HTTP/1.1. https://www.rfc-editor.org/rfc/rfc9112
3. RFC 7519 — JSON Web Token (JWT). https://www.rfc-editor.org/rfc/rfc7519
4. RFC 6749 — The OAuth 2.0 Authorization Framework. https://www.rfc-editor.org/rfc/rfc6749
5. OWASP Application Security Verification Standard (ASVS) 5.0.0. https://owasp.org/www-project-application-security-verification-standard/
6. OWASP Web Security Testing Guide (WSTG) v4.2. https://owasp.org/www-project-web-security-testing-guide/
7. NIST SP 800-53 Rev. 5 — Security and Privacy Controls for Information Systems and Organizations. https://csrc.nist.gov/publications/detail/sp/800-53/rev-5/final
8. Apache HTTP Server Documentation. https://httpd.apache.org/docs/
9. Nginx Documentation. https://nginx.org/en/docs/
10. Microsoft Learn — IIS documentation. https://learn.microsoft.com/en-us/iis/
11. Microsoft Learn — PowerShell documentation. https://learn.microsoft.com/en-us/powershell/
12. Microsoft Learn — WSL2 documentation. https://learn.microsoft.com/en-us/windows/wsl/
13. SQLite Documentation. https://www.sqlite.org/docs.html
14. Kali Linux Documentation. https://www.kali.org/docs/
