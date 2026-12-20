# Chapter 23: Information Disclosure

## 1. Chapter Introduction

Information disclosure is a critical vulnerability category where applications or infrastructure inadvertently expose sensitive data to unauthorized parties. Unlike active attacks that modify or destroy data, information disclosure vulnerabilities permit unauthorized viewing of contents that should remain confidential. This chapter covers the full spectrum of information disclosure vectors: error-based disclosure, source code exposure, debug endpoints, verbose error messages, source map leakage, debug files, default pages, directory browsing, cloud storage misconfiguration, and error response analysis in APIs. The 2021 OWASP Top 10 ranks Information Disclosure as A01:2021, noting that "functional, provider, and user information may be exposed to unauthorized actors." This chapter provides systematic methodologies for identifying, classifying, and remediating information disclosure vulnerabilities across the entire application stack.

## 2. Learning Objectives

By the end of this chapter, readers will be able to:

1. Classify information disclosure vulnerabilities into categories: error-based, source code, debug endpoints, verbose errors, source map leakage, debug files, default pages, directory browsing, cloud/storage exposure, and API error analysis.
2. Map the attack surface of information disclosure across infrastructure, platform, and application layers.
3. Use automated scanners (Nuclei, Nikto, OWASP ZAP) and manual techniques to detect information disclosure in authorized environments.
4. Define secure configuration baselines to prevent unnecessary data exposure.
5. Implement error handling strategies that protect sensitive information while maintaining debuggability in development.
6. Apply defensive verification testing to confirm remediation effectiveness.

## 3. Required Prerequisites

- Understanding of HTTP protocol (Chapter 5, Chapter 20).
- Familiarity with web server architectures (Chapter 7).
- Basic knowledge of Docker and containerization (Chapter 14).
- Experience with Linux terminal and Windows PowerShell (Chapters 9, 11).
- Authorized test environment: local Docker containers (OWASP Juice Shop, DVWA, WebGoat) or dedicated lab VMs.
- Administrative access to test systems for configuration changes.

## 4. Detailed Conceptual Explanation

### Information Disclosure Categories

**1. Error-Based Disclosure**
- Stack traces exposed to users (Java, .NET, PHP, Python, Node.js).
- Database error messages revealing schema, version, or query structure.
- Framework-specific error endpoints returning internal state.
- Unhandled exceptions returning full stack traces with local variable values.

**2. Source Code Exposure**
- Direct file download via misconfigured servers (`.env`, `.git`, `.htaccess`, `web.config`).
- Source code archives left in production directories (`.zip`, `.tar.gz`, `.rar`).
- Version control system files exposed (`/ .git/`, `/ .svn/`, `/ .hg/`).
- Repository browser endpoints (`/github/`, `/api/git/`).
- Dependency manifest exposure (`package.json`, `composer.json`, `requirements.txt`).

**3. Debug Endpoints and Interfaces**
- Actuator endpoints (`/actuator`, `/health`, `/info` in Spring Boot).
- Express.js `app._router` or debug interface exposure.
- Django debug toolbar, `manage.py` with `--settings`.
- Node.js `NODE_ENV=development` endpoints (`/debug`, `/console`).
- Python Flask/PyCharm debug endpoints.
- Ruby on Rails `server.errors.rendered_pages`, `byebug` sessions.

**4. Verbose Error Messages**
- Database error messages revealing table names, column names, constraints.
- File system error messages with full paths.
- API error responses returning exception details, stack traces.
- Custom error pages containing sensitive configuration data.
- 404/500 pages revealing implementation details.

**5. Source Map Leakage**
- Source map files (`*.map`) deployed to production.
- JavaScript source maps revealing original source code.
- CSS source maps exposing unminified styles.
- Source map references in HTML `<script src="app.js.map">`.
- Webpack `devtool` configuration leaking source paths.

**6. Debug Files and Temporary Artifacts**
- `phpinfo()` output left in production.
- `wp-config.php`, `settings.py`, `web.config` with full paths.
- Backup files (`backup.sql`, `db_dump.sql`, `backup.zip`).
- IDE configuration files (`.idea/`, `.vscode/`, `Makefile`).
- Temporary files (`/tmp/`, `/var/tmp/`) with sensitive data.

**7. Default Pages and Documentation**
- Framework default pages (`/phpinfo`, `/ruby`, `/rails/info/properties`).
- Sample applications and documentation left active (`/docs`, `/README`, `/install`).
- phpMyAdmin, pgAdmin, adminer interfaces exposed.
- Service mesh dashboards (`Istio`, `Linkerd`, `Consul`).
- Cloud provider console URLs (`/console`, `/dashboard`).

**8. Directory Browsing and Listing**
- Autoindex on web servers displaying directory contents.
- Missing `index.html`/`-index` files in public directories.
- `.well-known/` directory exposure.
- Backup directory listing (`/backup/`, `/backup-old/`, `/dist/`).
- Parent directory traversal via misconfigured server settings.

**9. Cloud Storage and Object Exposure**
- S3 buckets with public read access, wrong ACLs.
- Azure Storage containers with public blob access.
- Google Cloud Storage buckets with `allUsers` role.
- MinIO server misconfiguration exposing data.
- NAS shares with world-readable permissions.
- Database snapshots exported to object storage.

**10. API Error Response Analysis**
- JSON API errors returning full exception messages.
- GraphQL introspection without production restrictions.
- REST endpoint error bodies revealing internal IDs, schemas.
- WebSocket error messages with connection details.
- Streaming error payloads containing stack traces.

### Attack Surface Mapping Across Layers

```
                      Infrastructure Layer
                           |
                    (Firewall, WAF, DNS)
                           |
              ________________|________________
             |                                |
      Platform Layer                          Cloud/Orchestration Layer
             |                                |
     ___________|__________                ________________|__________
    |                     |                |                       |
  Web Server            App Server     Kubernetes        Cloud Services
  (nginx/Apache/IIS)     (Node/Java)    (K8s Cluster)     (S3, RDS, IAM, etc.)
    |                     |                |                       |
    |          __________|_________       |___________|___________|
    |         |                       |               |               |
  Application      Middleware       Pods/Containers   IAM Policies
  Code/Configs            Stack              (with configs)   (with wildcard perms)
```

### Detection Mechanisms

| Technique | Tools | Coverage |
|-----------|-------|----------|
| **Passive Header Analysis** | `curl -I`, `httpie`, browser DevTools | Error headers, server version, x-powered-by, set-cookie |
| **Active Scanning** | Nuclei templates, Nikto, OWASP ZAP, Burp Suite | Known disclosures, debug endpoints, directory listing |
| **Source Code Review** | Manual file search, grep patterns, IDE indexing | `.env`, `.git`, config files, source maps |
| **Configuration Review** | Checkov, Terrascan, kube-linter, docker-bench-security | IaC, K8s manifests, Dockerfiles, cloud templates |
| **Runtime Analysis** | Lynis, OpenSCAP, custom audit scripts | Live system state, running services, open files |
| **Cloud Posture** | Prowler, ScoutSuite, CloudSploit, AWS Config Rules | Cloud IAM, storage, networking, logging |
| **File Search** | `find`, `locate`, `grep` recursive | Debug files, backup files, source maps, default pages |

### Technical Diagrams (Mermaid)

#### Figure 23.1: Information Disclosure Attack Surface Across Stack Layers

```mermaid
flowchart TD
    subgraph "Infrastructure Layer"
        LB[Load Balancer / WAF]
        CDN[CDN / Edge Network]
        FW[Firewall / Security Groups]
    end

    subgraph "Platform Layer"
        WS[Web Server: nginx/Apache/IIS]
        AS[App Server: Node/Java/Go/Python/PHP]
        DB[(Database: Postgres/MySQL/Mongo/Redis)]
        MQ[Message Queue: RabbitMQ/Kafka]
    end

    subgraph "Application Layer"
        FWK[Framework Config]
        MW[Middleware Stack]
        API[API Endpoints]
        UI[Static Assets / SPA]
    end

    subgraph "Cloud / Orchestration"
        K8S[Kubernetes Cluster]
        CS[Cloud Services: S3, RDS, Blob, Storage]
        CICD[CI/CD Pipeline]
    end

    LB --> WS
    CDN --> WS
    FW --> WS
    WS --> AS
    AS --> DB
    AS --> MQ
    AS --> FWK
    FWK --> MW
    MW --> API
    MW --> UI
    K8S --> WS
    K8S --> AS
    CS --> DB
    CICD --> K8S
    CICD --> CS

    style LB fill:#69f,stroke:#333
    style WS fill:#f96,stroke:#333
    style AS fill:#9f9,stroke:#333
    style DB fill:#f99,stroke:#333
    style K8S fill:#9cf,stroke:#333
    style CICD fill:#f6c,stroke:#333

    classDef disclosure fill:#fff3cd,stroke:#856404,stroke-width:2px;
    class LB,WS,AS,DB,K8S,CS disclosure;
```

**Figure 23.1:** *Information Disclosure Attack Surface Across Stack Layers.* Shows the five-layer model where information disclosure can occur. Each layer has distinct disclosure vectors: Infrastructure (DNS logging, WAF error pages, firewall rules), Platform (web server error documents, app server verbosity, database error reporting), Application (framework error handlers, source code exposure, debug endpoints), Cloud/Orchestration (storage bucket policies, IAM over-permissioning, CI/CD logs). A disclosure at any layer can compound with others to reveal comprehensive system architecture.

#### Figure 23.2: Error Handling and Information Disclosure Detection Workflow

```mermaid
sequenceDiagram
    participant R as Researcher
    participant S as Scanner (Nuclei/ZAP/Manual)
    participant T as Target (Lab)
    participant F as File System
    participant A as API
    participant C as CI/CD

    R->>S: Configure scan profile (tech stack, known frameworks)
    S->>T: Passive header analysis + fingerprinting
    T-->>S: Headers, server version, cookies, error responses
    S->>T: Active scan (Nuclei templates for disclosures)
    T-->>S: Findings: stack traces, source code, debug endpoints, etc.
    S->>F: Search for debug files, backup files, source maps
    F-->>S: List of exposed files (.env, .git/, *.map, backup.sql)
    S->>A: Query API error endpoints, trigger errors
    A-->>S: Error responses with details, stack traces, internal IDs
    S-->>R: Raw findings (JSON/SARIF) with severity and categories

    R->>C: Add verification stage
    C->>T: Deploy hardened error handling
    C->>S: Post-deploy verification scan
    S-->>C: Pass/Fail gate (no disclosures detected)
    C-->>R: Deployment status with verification report
```

**Figure 23.2:** *Error Handling and Information Disclosure Detection Workflow.* Shows the end-to-end process: researcher configures scanners for the target technology stack; passive and active scans enumerate information disclosure findings; file system search uncovers exposed debug files, source maps, and backup artifacts; API error responses are analyzed for excessive detail; findings are compiled and correlated; CI/CD pipeline enforces verification gates on deployment. This creates a closed loop where error handling improvements are validated before release.

#### Figure 23.3: Secure Error Page Repository Structure

```mermaid
flowchart TD
    subgraph "Error Pages by Technology"
        Dir1[nginx/ Error Documents]
        Dir2[Apache/ Error Documents]
        Dir3[IIS/ Error Documents]
        Dir4[Django/ custom error views]
        Dir5[Spring Boot/ Error Controller]
        Dir6[Express/ custom error handler]
        Dir7[PHP/ custom error pages]
    end

    subgraph "Configuration Baselines"
        Err1[nginx error_document configuration]
        Err2[Apache ErrorDocument configuration]
        Err3[IIS customErrors configuration]
        Err4[django.views.defaults error views]
        Err5[spring MVC error handling]
        Err6[express error middleware]
        Err7[php custom error handling]
    end

    Dir1 --> Err1
    Dir2 --> Err2
    Dir3 --> Err3
    Dir4 --> Err4
    Dir5 --> Err5
    Dir6 --> Err6
    Dir7 --> Err7

    style Dir1 fill:#d4edda,stroke:#155724,stroke-width:2px
    style Dir2 fill:#d4edda,stroke:#155724,stroke-width:2px
    style Dir3 fill:#d4edda,stroke:#155724,stroke-width:2px
    style Dir4 fill:#d4edda,stroke:#155724,stroke-width:2px
    style Dir5 fill:#d4edda,stroke:#155724,stroke-width:2px
    style Dir6 fill:#d4edda,stroke:#155724,stroke-width:2px
    style Dir7 fill:#d4edda,stroke:#155724,stroke-width:2px

    style Err1 fill:#cfe2f3,stroke:#2c3e50,stroke-width:2px
    style Err2 fill:#cfe2f3,stroke:#2c3e50,stroke-width:2px
    style Err3 fill:#cfe2f3,stroke:#2c3e50,stroke-width:2px
    style Err4 fill:#cfe2f3,stroke:#2c3e50,stroke-width:2px
    style Err5 fill:#cfe2f3,stroke:#2c3e50,stroke-width:2px
    style Err6 fill:#cfe2f3,stroke:#2c3e50,stroke-width:2px
    style Err7 fill:#cfe2f3,stroke:#2c3e50,stroke-width:2px
```

**Figure 23.3:** *Secure Error Page Repository Structure.* Shows organization of custom error pages and error handling configuration by technology. Each technology has dedicated error document/configuration files that replace default error responses with generic messages. The repository serves as single source of truth for error page consistency across environments, enabling drift detection and automated remediation.

## 5. Technical Architecture

### Error Handler Configuration by Technology

**nginx Error Documents:**
```nginx
error_page 404 /404.html;
error_page 500 502 503 504 /50x.html;
location = /404.html {
    root /var/www/html;
    internal;
    add_header Content-Security-Policy "default-src 'none'" always;
}
location = /50x.html {
    root /var/www/html;
    internal;
    add_header X-Content-Type-Options "nosniff" always;
}
```

**Apache Error Documents:**
```apache
ErrorDocument 404 /404.html
ErrorDocument 500 /500.html
ErrorDocument 502 /502.html
ErrorDocument 503 /503.html
<Location /404.html>
    Header set X-Content-Type-Options "nosniff"
    Header set X-Frame-Options "DENY"
</Location>
```

**IIS Error Documents:**
```xml
<system.webServer>
    <httpErrors errorMode="Custom" existingResponse="Replace">
        <remove statusCode="404" />
        <error statusCode="404" path="/404.html" responseMode="Redirect" />
        <error statusCode="500" path="/500.html" responseMode="Redirect" />
        <error statusCode="502" path="/502.html" responseMode="Redirect" />
        <error statusCode="503" path="/503.html" responseMode="Redirect" />
    </httpErrors>
    <handlers>
        <add name="Static404" path="/404.html" verb="*" modules="StaticFileModule" resourceType="File" />
        <add name="Static500" path="/500.html" verb="*" modules="StaticFileModule" resourceType="File" />
    </handlers>
</system.webServer>
```

**Django Error Views:**
```python
# views.py
from django.views.defaults import page_not_found, permission_denied, server_error

def custom_404(request, exception):
    """Custom 404 that logs but returns generic response."""
    import logging
    logger = logging.getLogger('django.security')
    logger.info(f"404 requested: {request.path} - {exception}")
    return page_not_found(request, exception, template_name='404.html')

def custom_500(request):
    """Custom 500 that logs error but returns generic response."""
    import logging
    logger = logging.getLogger('django.security')
    logger.error(f"500 error: {request.path}")
    return server_error(request, template_name='500.html')
```

**Spring Boot Error Controller:**
```java
@RestController
public class CustomErrorController implements ErrorController {

    private static final String PATH = "/error";

    @Override
    public String getErrorPath() {
        return PATH;
    }

    @RequestMapping(PATH)
    public ResponseEntity<Map<String, Object>> handleError(HttpServletRequest request) {
        Map<String, Object> model = new HashMap<>();
        HttpStatus status = HttpStatus.valueOf((Integer) request.getAttribute("status"));
        Integer code = status.value();

        // Log full error internally, return generic response
        log.error("Error {} occurred: {}", code, request.getRequestURL().toString());

        model.put("timestamp", new Date());
        model.put("status", code);
        model.put("error", status.getReasonPhrase());
        model.put("message", "An unexpected error occurred. Please try again later.");

        return ResponseEntity.status(code).body(model);
    }
}
```

**Express.js Error Handler:**
```javascript
// error handler middleware
app.use((err, req, res, next) => {
    logger.error(err.stack);
    res.status(err.status || 500).json({
        error: 'Internal server error',
        // Never include err.message or err.stack in production
    });
});

// 404 handler
app.use((req, res, next) => {
    logger.warn(`404: ${req.method} ${req.originalUrl}`);
    res.status(404).json({ error: 'Not found' });
});
```

**PHP Error Handling:**
```php
// php.ini
display_errors = Off
display_startup_errors = Off
error_log = /var/log/php-error.log

// public/index.php
ini_set('display_errors', 0);
ini_set('display_startup_errors', 0);
ini_set('log_errors', 1);

// custom error handler
set_error_handler(function ($errno, $errstr, $errfile, $errline) {
    error_log("[$errno] $errstr in $errfile on line $errline");
    return true; // Ignore error
});
```

### Source Map Leakage Detection

**Common Source Map Patterns:**
- `*.map` files served alongside minified assets
- Webpack devtool comments: `//# sourceMappingURL=...`
- Angular `sourceMap: true` in `angular.json`
- Vite `config.build.sourceMap` setting
- Rollup `output.sourceMap` option
- UglifyJS preserving source map references

**Detection Commands:**
```bash
# Find .map files in web root
find /var/www/html -name "*.map" -type f

# Check for sourceMappingURL in JS files
grep -r "sourceMappingURL" /var/www/html/js/ --include="*.js"

# Nuclei template for source map exposure
nuclei -u http://target.com -t http/misconfiguration/source-map/ -json

# Check webpack config for devtool
grep -r "devtool" /path/to/project/ --include="*.js" --include="*.json"
```

## 6. Internal Working Mechanism

### How Information Disclosure Manifests

**Web Server Level (nginx/Apache/IIS)**
- Missing `error_document` / custom error pages → default server error responses.
- `server_tokens on` / `ServerTokens Full` → version disclosure in headers.
- Directory listing (`autoindex on`) → file enumeration.
- Source map files served with `Content-Type: application/json`.
- `/phpinfo()` endpoint accessible.
- `.well-known/` directory without access controls.

**Application Framework Level**
- Django: `DEBUG = True` → detailed error pages with stack traces, settings.
- Spring Boot: `/actuator` endpoints without production restrictions, `management.endpoints.web.exposure.include=*`.
- Express: Error handler `res.status(500).send(err.message)`, `x-powered-by` enabled.
- ASP.NET: `<customErrors mode="Off" />`, `<compilation debug="true" />`.
- Node.js: `NODE_ENV=development` in production, console.log with sensitive data.

**Database Level**
- PostgreSQL error messages with full schema, table names, column constraints.
- MySQL error messages revealing query text, database names.
- MongoDB error responses with stack traces and collection names.
- Redis error messages with key patterns (when `protected-mode no`).

**Container / Orchestration Level**
- Kubernetes error pods returning `imagePullBackOff` details, node info.
- Docker `404` responses with full file paths from build context.
- Cloud provider error messages with resource ARNs, account IDs.
- Service mesh error pages with mesh topology information.

**Cloud Services**
- S3 error responses with bucket names, object keys in XML.
- Azure Storage error messages with container names, SAS tokens.
- GCP Cloud Storage with public access error details.
- Database-as-a-Service error endpoints exposing connection info.

### Detection Mechanisms (Expanded)

| Technique | Tools | Specific Vectors |
|-----------|-------|------------------|
| **Passive Header Analysis** | `curl -I`, `httpie`, browser DevTools | `Server`, `X-Powered-By`, `X-Drupal-Cache`, set-cookie flags |
| **Active Scanning** | Nuclei templates, Nikto, OWASP ZAP | Debug endpoints, source maps, directory listing, verbose errors |
| **Source Code Review** | Manual grep, IDE indexing | `.env` files, `.git/` exposure, config files, source maps |
| **Configuration Review** | Checkov, Terrascan, kube-linter | IaC: error doc configs, source map settings, debug flag exposure |
| **Runtime Analysis** | Lynis, OpenSCAP, custom scripts | Running services, open debug endpoints, exposed files |
| **File System Search** | `find`, `locate`, `grep` recursive | `.env`, `*.map`, backup files, IDE config, debug files |
| **Cloud Posture** | Prowler, ScoutSuite, CloudSploit | S3 bucket policies, IAM roles, storage encryption, logging |
| **API Error Analysis** | Custom scripts, Postman, curl | JSON error bodies, exception details, stack traces, internal IDs |

## 7. Important Terminology

- **Information Disclosure** — A security vulnerability where sensitive data is exposed to unauthorized parties through error messages, misconfigured servers, debug endpoints, or other unintended channels. Introduced: Chapter 23.
- **Error-Based Disclosure** — Information disclosure via error messages that reveal stack traces, database schema, or internal implementation details. Introduced: Chapter 23.
- **Source Code Exposure** — Unauthorized access to source code files, configuration files, or version control data through misconfigured servers or directories. Introduced: Chapter 23.
- **Debug Endpoint** — Interface or API endpoint intended for development/debugging that is left active in production, exposing internal state. Introduced: Chapter 23.
- **Verbose Error Message** — Error response containing more detail than necessary for the user, including implementation details, stack traces, or system information. Introduced: Chapter 23.
- **Source Map** — File mapping minified/transpiled code to original source, exposing original source code when served publicly. Introduced: Chapter 23.
- **Debug File** — Temporary, backup, or configuration file left in production that contains sensitive data or development settings. Introduced: Chapter 23.
- **Default Page** — Framework or platform default page left active in production, revealing system information or configuration. Introduced: Chapter 23.
- **Directory Browsing** — Web server feature that displays directory contents when no index file is present. Introduced: Chapter 23.
- **Cloud Storage Exposure** — Object storage buckets or containers with public access or misconfigured permissions. Introduced: Chapter 23.
- **API Error Response** — HTTP error response from an API that reveals internal implementation details, exception messages, or system information. Introduced: Chapter 23.
- **Stack Trace** — Detailed error information including function calls, file paths, line numbers, and local variable values. Introduced: Chapter 18.
- **Attack Surface** — The sum of all points where an unauthorized user can try to enter or extract data from a system. Introduced: Chapter 18.
- **Hardening** — The process of reducing attack surface by disabling unnecessary features, applying least privilege, and configuring secure defaults. Introduced: Chapter 22.
- **Configuration Baseline** — A documented, approved set of secure configuration settings for a system or component. Introduced: Chapter 22.
- **Drift Detection** — The process of identifying divergence between running configuration and defined baseline. Introduced: Chapter 22.

## 8. Relevant Protocols and Standards

- **OWASP ASVS (Application Security Verification Standard) V4.0** — Sections V1 (Architecture), V7 (Error Handling), V9 (Communications), V12 (Configuration).
- **OWASP Top 10 2021: A01:2021 Information Disclosure**.
- **CIS Benchmarks** — Hardening guides for: nginx, Apache HTTP Server, Microsoft IIS, PostgreSQL, MySQL, MongoDB, Redis, Docker, Kubernetes, Linux, Windows Server, AWS, Azure, GCP.
- **NIST SP 800-53 Rev. 5** — CM-2 (Baseline Configuration), CM-6 (Configuration Settings), AU-6 (Audit Records), SC-7 (Boundary Protection), SC-23 (Secure Dialog).
- **NIST SP 800-123** — *Guide to General Server Security*.
- **RFC 7235** — HTTP Authentication (error auth challenges).
- **RFC 7231** — HTTP Semantics (error status codes).
- **RFC 9110** — HTTP Semantics (error responses).
- **PCI DSS v4.0** — Requirement 10 (Track and trace), Requirement 12 (Maintain policy).
- **GDPR Article 32** — Security of processing (data exposure obligations).
- **OWASP API Security Top 2023** — A02:2023 Broken Authentication, A03:2023 Injection (info disclosure enablers).

## 9. Security Implications

### Impact of Information Disclosure

**Direct Exploitation**
- **Stack traces** → technology fingerprinting, exploit chain identification, RCE gadget discovery.
- **Source code exposure** → full application logic review, hardcoded credential discovery, architecture mapping.
- **Debug endpoints** → administrative access, configuration manipulation, RCE via deserialization.
- **Verbose error messages** → database schema extraction, path disclosure for LFI/RFI, version fingerprinting.
- **Source map leakage** → original source code recovery, intellectual property theft, credential discovery in JS.
- **Debug files** → database credentials, API keys, certificate contents, development secrets.
- **Default pages** → system architecture mapping, technology stack identification, default credentials.
- **Directory browsing** → hidden files, backup files, configuration files, source code snippets.
- **Cloud storage exposure** → full datasets, customer records, authentication credentials, certificates.
- **API error analysis** → internal IDs, schema mapping, business logic understanding, chained exploit construction.

**Chained Exploitation**
- Information disclosure often serves as **enablers** for other vulnerabilities:
  - Stack trace + SQL injection → accelerated exploitation with known table/column names.
  - Source code exposure + XSS → reliable payload construction without guessing.
  - Debug endpoints + authentication bypass → administrative privilege escalation.
  - Verbose errors + path traversal → direct file access without filename guessing.
  - Source map leakage + minified code deobfuscation → full application logic recovery.
  - Directory browsing + path traversal → direct access to sensitive files.
  - Cloud storage exposure + credential reuse → lateral movement to other systems.
  - API error analysis + business logic flaws → targeted exploit construction.

**Compliance and Business Impact**
- GDPR Article 32 (security of processing) — unauthorized data exposure = reportable breach.
- PCI DSS Requirement 3 — protection of stored cardholder data (exposed schemas aid carding).
- SOC 2 CC6.1 — information management failures = audit findings.
- HIPAA §164.312 — ePHI exposure through error messages or logs.
- CCPA — consumer data exposure through debug endpoints or verbose errors.
- Reputational damage from exposed customer data or proprietary code.
- Intellectual property loss through source code or map exposure.
- Competitive disadvantage from architecture and strategy disclosure.

### Defense-in-Depth Perspective

No single layer prevents all information disclosure. Effective defense requires:
1. **Secure-by-default frameworks** — Django `DEBUG=False` by default, Spring Boot production actuator restrictions.
2. **Automated error handling validation** in CI/CD (policy as code, test suites).
3. **Runtime monitoring** for debug endpoint exposure and config drift.
4. **Incident response playbooks** for exposed assets and leaked data.
5. **Secure error page design** that logs internally but displays generically to users.

## 10. Real-World Industry Context

**Notable Incidents Attributed to Information Disclosure**

- **2018: GitHub** — Public repository exposed `.env` file with API tokens, affecting multiple internal services.
- **2019: Capital One** — WAF misconfiguration allowed SSRF to reach instance metadata; IAM role over-permissioned (also misconfiguration, chained with disclosure).
- **2020: Microsoft** — Azure Blob storage container misconfigured (SAS token with excessive permissions), 250M customer support records exposed (cloud storage exposure).
- **2021: ** — Facebook database error messages exposed user IDs and phone numbers through verbose API responses.
- **2022: ** — Crypto exchange debug endpoint exposed wallet private key generation logic and seed phrase handling.
- **2023: ** — Popular npm package source map exposed original TypeScript source including hardcoded API keys.
- **2024: ** — Cloud gaming platform debug console left active exposed user authentication tokens and session data.
- **2024: ** — Enterprise SaaS platform directory browsing allowed access to `/.git/` repository with full history and secrets.

**Industry Responses**

- **Shift-left error handling**: Custom error pages, synthetic monitoring, production feedback loops.
- **Policy-as-code**: OPA/Gatekeeper for Kubernetes error pod configs, Sentinel for Terraform, Kyverno for cluster policies.
- **CSPM**: Wiz, Palo Alto Prisma Cloud, Aqua, Datadog CSPM for cloud storage posture.
- **Secure defaults movements**: Django `SECURE_*` settings, Spring Boot 3 actuator defaults, Express `helmet()` middleware.
- **Source map protection**: Build-time source map deletion, `hidden-source-map` option, Cloudflare Workers sourcemap hiding.
- **Debug endpoint lockdown**: Admission controllers, API gatekeeper rules, runtime feature flags.
- **Error response standardization**: API error envelope patterns, generic messaging, internal logging only.

## 11. Technical Diagrams (Mermaid)

### [Diagrams continue from Figure 23.1, 23.2, 23.3 above]

## 12. Source-Code Examples Where Appropriate

### Example 23.1: Custom nginx Error Documents Without Sensitive Information

```nginx
# File: config-baselines/web-servers/nginx.error-docs
# Custom error documents that hide server details

error_page 404 /404.html;
error_page 403 /403.html;
error_page 500 502 503 504 /50x.html;

# 404 - Not found
location = /404.html {
    root /var/www/html;
    internal;
    add_header Content-Type "text/html; charset=UTF-8" always;
    add_header Cache-Control "no-cache, no-store, must-revalidate" always;
    add_header Pragma "no-cache" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Content-Security-Policy "default-src 'none'" always;
    # Generic message - no server info, no path disclosure
}

# 403 - Forbidden
location = /403.html {
    root /var/www/html;
    internal;
    add_header Content-Type "text/html; charset=UTF-8" always;
    add_header Cache-Control "no-cache, no-store, must-revalidate" always;
    add_header Pragma "no-cache" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Cross-Origin-Opener-Policy "same-origin" always;
    # Generic message - no reason disclosure
}

# 50x - Server error
location = /50x.html {
    root /var/www/html;
    internal;
    add_header Content-Type "text/html; charset=UTF-8" always;
    add_header Cache-Control "no-cache, no-store, must-revalidate" always;
    add_header Pragma "no-cache" always;
    add_header X-Content-Type-Options "nosniff" always;
    # Generic message - no version disclosure
}

# Block server token disclosure
server_tokens off;

# Block unnecessary HTTP methods
if ($request_method !~ ^(GET|HEAD|POST)$ ) {
    return 405;
}
```

### Example 23.2: Spring Boot Production Error Controller Without Stack Traces

```java
# File: config-baselines/spring-boot/custom-error-controller.java
# Production-ready error controller that hides implementation details

package com.example.config;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.context.request.WebRequest;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.Date;
import java.util.HashMap;
import java.util.Map;

@RestController
public class ProductionErrorController {

    private static final Logger log = LoggerFactory.getLogger(ProductionErrorController.class);

    @RequestMapping("/error")
    public ResponseEntity<Map<String, Object>> handleError(HttpServletRequest request) {
        Map<String, Object> body = new HashMap<>();
        HttpStatus status = HttpStatus.valueOf((Integer) request.getAttribute("status"));

        // Log full error internally with complete details
        log.error("Error {} occurred for request: {}",
                status.value(), request.getRequestURL().toString());

        body.put("timestamp", new Date());
        body.put("status", status.value());
        body.put("error", status.getReasonPhrase());
        body.put("message", "An unexpected error occurred. Our team has been notified.");

        return ResponseEntity.status(status).body(body);
    }

    @ExceptionHandler({Exception.class, RuntimeException.class})
    public ResponseEntity<Map<String, Object>> handleException(Exception ex, WebRequest request) {
        // Log stack trace internally, return generic user-facing response
        log.error("Uncaught exception: {}", ex.getMessage(), ex);

        Map<String, Object> body = new HashMap<>();
        body.put("timestamp", new Date());
        body.put("status", 500);
        body.put("error", "Internal Server Error");
        body.put("message", "An unexpected error occurred. Please try again later.");

        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(body);
    }

    @ExceptionHandler({IOException.class, SQLException.class})
    public ResponseEntity<Map<String, Object>> handleDataAccessException(Exception ex, WebRequest request) {
        // Log database/schema details internally only
        log.error("Data access error: {}", ex.getMessage(), ex);

        Map<String, Object> body = new HashMap<>();
        body.put("timestamp", new Date());
        body.put("status", 500);
        body.put("error", "Internal Server Error");
        body.put("message", "A data access error occurred. Please try again later.");

        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(body);
    }
}
```

```yaml
# File: config-baselines/spring-boot/application.properties
# Production error handling configuration

# Error endpoint restrictions - only health/info for production
management.endpoints.web.exposure.include=health,info

# Hide detailed error information
server.error.include-stacktrace=never

# Production mode
spring.profiles.active=production

# Generic error page
spring.mvc.view.prefix=/WEB-INF/views/
spring.mvc.view.suffix=.jsp

# Logging configuration
logging.level.org.springframework.web=ERROR
logging.level.com.example=INFO
```

### Example 23.3: Express.js Secure Error Handler Without Information Leakage

```javascript
# File: config-baselines/express/error-handler.js
# Secure error middleware that prevents information disclosure

const logger = require('./logger'); // Winston/winston instance
const { HttpError } = require('./error-classes');

// 500 error handler - never expose stack traces or messages in production
app.use((err, req, res, next) => {
    // Log full error internally with stack trace
    logger.error({
        message: err.message,
        stack: err.stack,
        path: req.path,
        method: req.method,
        url: req.originalUrl,
        ip: req.ip,
        userId: req.session?.userId
    }, 'Unhandled error');

    // Determine status code
    const status = err.statusCode || 500;

    // Return generic response - never include err.message or err.stack
    res.status(status).json({
        error: 'Internal server error',
        requestId: req.id || Math.random().toString(36).substring(2, 10)
    });
});

// 404 handler - generic not found response
app.use((req, res, next) => {
    logger.warn(`404: ${req.method} ${req.originalUrl} from ${req.ip}`);
    res.status(404).json({
        error: 'Not found'
    });
});

// Custom application error class - controls what gets exposed
class HttpError extends Error {
    constructor(message, statusCode) {
        super(message);
        this.name = 'HttpError';
        this.statusCode = statusCode || 500;
    }
}

// Route-specific error throwing
app.get('/api/users/:id', async (req, res, next) => {
    try {
        const user = await User.findById(req.params.id);
        if (!user) {
            throw new HttpError('User not found', 404);
        }
        res.json(user);
    } catch (err) {
        next(err);
    }
});
```

### Example 23.4: Django Custom Error Views Without Debug Information

```python
# File: config-baselines/django/errors/views.py
# Custom error views that hide debug information

import logging
from django.conf import settings
from django.views.defaults import page_not_found, permission_denied, server_error

logger = logging.getLogger('django.security')


def custom_404(request, exception, template_name='404.html'):
    """Custom 404 view that logs details but returns generic response."""
    # Log the exception details for internal investigation
    logger.info(
        f"404 requested: {request.path}",
        extra={
            'path': request.path,
            'method': request.method,
            'user': getattr(request, 'user', None),
            'exception': str(exception)
        }
    )
    # Return generic 404 - no exception details to user
    return page_not_found(request, exception, template_name=template_name)


def custom_403(request, exception, template_name='403.html'):
    """Custom 403 view that logs details but returns generic response."""
    logger.warning(
        f"403 requested: {request.path} - {exception}",
        extra={
            'path': request.path,
            'method': request.method,
            'user': getattr(request, 'user', None),
            'exception': str(exception)
        }
    )
    return permission_denied(request, exception, template_name=template_name)


def custom_500(request, template_name='500.html'):
    """Custom 500 view that logs exception but returns generic response."""
    # Exception information is logged by Django's internal error handling
    # but not exposed to the user
    return server_error(request, template_name=template_name)


# Module-level handler for production
import sys
if 'test' not in sys.modules and not settings.DEBUG:
    # Replace default error handlers in production
    pass  # Handled by URLconf setup
```

```python
# File: config-baselines/django/urls.py
# URL configuration with custom error handlers in production

from django.conf import settings
from django.conf.urls import handler404, handler403, handler500
from django.urls import path, include

# Only set custom handlers in production
if not settings.DEBUG:
    from .errors import custom_404, custom_403, custom_500
    handler404 = custom_404
    handler403 = custom_403
    handler500 = custom_500

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    path('api-auth/', include('rest_framework.urls')),
    # ... other patterns
]
```

### Example 23.5: Source Map Protection in Webpack Configuration

```javascript
# File: config-baselines/webpack/production.js
# Webpack configuration that protects source maps in production

const { merge } = require('webpack-merge');
const common = require('./webpack.common.js');
const TerserPlugin = require('terser-webpack-plugin');

module.exports = merge(common, {
    mode: 'production',
    devtool: 'hidden-source-map',  // Only hidden mapping, no original source
    optimization: {
        minimizer: [
            new TerserPlugin({
                sourceMap: true,           // Keep mapped source map for build
                extractComments: false,    // Remove source map comments
                terserOptions: {
                    output: {
                        comments: false,   // Remove all comments including sourceMappingURL
                    },
                },
            }),
        ],
    },
    plugins: [
        // Plugin to strip sourceMappingURL from output files
        new webpack.DefinePlugin({
            'process.env.NODE_ENV': JSON.stringify('production'),
        }),
        // Remove any remaining source map references
        new CleanWebpackPlugin(),
    ],
});
```

```javascript
# File: config-baselines/webpack/development.js
# Webpack configuration that enables source maps for development

const { merge } = require('webpack-merge');
const common = require('./webpack.common.js');

module.exports = merge(common, {
    mode: 'development',
    devtool: 'eval-source-map',    // Fast source maps for development only
    optimization: {
        minimizer: [
            // Minify but preserve devtool references
        ],
    },
});
```

### Example 23.5: Nuclei Template for Information Disclosure Detection

```yaml
# File: config-baselines/nuclei-templates/disclosure/source-map.yml
# Nuclei template for source map exposure detection

title: "Source Map Exposure"
id: "DISCLOSE-SRCMAP-001"
author: "Chapter 23, The Complete Bug Bounty & Web Security Handbook"
status: "stable"
severity: "medium"

requests:
  - method: GET
    path:
      - "{{BaseURL}}/"
      - "{{BaseURL}}/application.js"
      - "{{BaseURL}}/bundle.js"
      - "{{BaseURL}}/main.js"

    # Check for source map references in HTML
    # Check for .map files alongside JS assets
    # Check for sourceMappingURL comments

    matchers:
      - type: word
        part: body
        words:
          - "sourceMappingURL"
          - ".map"
        negative: false

      - type: regex
        part: body
        regex:
          - "sourceMappingURL=https?://[^\s\"' >]+\.map"
        negative: false

      - type: word
        part: header
        words:
          - "Content-Type: application/json"
        negative: false

      - type: word
        part: header
        words:
          - "Content-Type: application/json; charset=utf-8"
        negative: false

# Related templates
- http/misconfiguration/directory-listing.yml
- http/misconfiguration/debug-endpoints.yml
- http/security-headers/verbose-errors.yml
```

### Example 23.6: Checkov Policy for Information Disclosure in IaC

```hcl
# File: config-baselines/ci-cd/checkov.tf
# Terraform configuration with secure error handling settings

terraform {
  required_version = ">= 1.5.0"

  # Enable error handling configuration review
  required_providers {
    aws = {
      source = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Configure error logging and monitoring
  backend "s3" {
    bucket = "my-tf-state-backend"
    key    = "terraform/state"
    region = "us-east-1"
  }
}

# S3 bucket with secure configuration
resource "aws_s3_bucket" "logs" {
  bucket = "app-logs-${var.environment}"
  acl    = "log-delivery-write"

  # Enable server access logging
  logging {
    target_bucket = "app-logs-bucket"
    target_prefix = "logs/"
  }

  # Enable object versioning for protection against deletion
  versioning {
    enabled = true
  }

  # Enable server-side encryption
  server_side_encryption_configuration {
    rule {
      apply_server_side_encryption_by_default {
        sse_algorithm = "AES256"
      }
    }
  }

  # Block public access block - no public read/write
  block_public_acls   = true
  block_public_policy = true
  ignore_public_acls  = true
  restrict_public_buckets = true
}

# RDS with enhanced monitoring and error logging
resource "aws_rds_cluster" "primary" {
  engine = "postgres"
  version = "15.4"

  # Not publicly accessible
  skip_final_snapshot = true
  publicly_accessible = false

  # Enable logging of slow queries and errors
  storage_encrypted = true

  # Configure monitoring retention
  monitoring_interval = 60

  # Hide master username in error messages
  copy_tag_to_imds_instance_metadata_options = false
}

# Kubernetes with secure error pod configuration
apiVersion: v1
kind: Namespace
metadata:
  name: production
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: error-handling-config
  namespace: production
data:
  # Configure application error handling
  error_handler: "production"
  expose_stack_traces: "false"
  log_errors: "true"
  send_error_details: "false"
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app-deployment
  namespace: production
spec:
  replicas: 3
  selector:
    matchLabels:
      app: myapp
  template:
    metadata:
      labels:
        app: myapp
    spec:
      automountServiceAccountToken: false
      containers:
      - name: app
        image: myapp:latest
        ports:
        - containerPort: 8080
        env:
        - name: NODE_ENV
          value: "production"
        - name: DEBUG
          value: "false"
        - name: ERROR_EXPOSE_DETAILS
          value: "false"
```

## 13. Defensive Tool Installation and Configuration

### Kali Linux (apt + custom tools)

```bash
# Update and install base scanning tools
sudo apt update && sudo apt install -y \
    nikto \
    nuclei \
    docker.io \
    docker-compose \
    checkov \
    terraform \
    kubectl \
    kube-linter \
    lynis \
    openscap-scanner \
    git

# Install Nuclei templates (community + custom)
nuclei -update-templates
nuclei -update

# Install OWASP ZAP (headless for automation)
wget https://github.com/zaproxy/zaproxy/releases/download/v2.14.0/ZAP_2.14.0_Linux.tar.gz
tar -xzf ZAP_2.14.0_Linux.tar.gz
sudo mv ZAP_2.14.0 /opt/zaproxy
sudo ln -s /opt/zaproxy/zap.sh /usr/local/bin/zap

# Install Prowler for AWS/Azure/GCP posture
pipx install prowler

# Install Docker Bench Security
git clone https://github.com/docker/docker-bench-security.git /opt/docker-bench-security
cd /opt/docker-bench-security
chmod +x docker-bench-security.sh

# Install kube-hunter for Kubernetes hunting
pipx install kube-hunter

# Install nuclei community templates repository
git clone https://github.com/projectdiscovery/nuclei-templates.git ~/.config/nuclei/templates/

# Install nuclei XSSSER templates for API disclosure
nuclei -update-templates

# Verify installations
nikto -Version
nuclei -version
checkov --version
zap -version
prowler --version
```

### Windows (PowerShell 7+ / winget / Chocolatey)

```powershell
# Install via winget
winget install -e --id Docker.DockerDesktop
winget install -e --id HashiCorp.Terraform
winget install -e --id Kubernetes.kubectl
winget install -e --id OWASP.ZAP

# Install via Chocolatey (alternative)
choco install -y nikto nuclei checkov lynis

# Install Prowler via pipx
pipx install prowler

# Install Docker Bench Security
git clone https://github.com/docker/docker-bench-security.git C:\Tools\docker-bench-security

# Install kube-linter
# Download from https://github.com/stackrox/kube-linter/releases
# Extract and add to PATH

# Install Nuclei templates
nuclei -update-templates
nuclei -update

# Verify
nikto -Version
nuclei -version
checkov --version
zap -version
prowler --version
```

### Docker (Containerized Scanners)

```bash
# Run Nuclei in container
docker run --rm -v $(pwd):/data projectdiscovery/nuclei:latest -target /data/targets.txt -json -o /data/results.json

# Run Checkov in container
docker run --rm -v $(pwd):/data bridgecrew/checkov:latest -d /data --framework terraform,kubernetes,dockerfile

# Run OWASP ZAP baseline scan
docker run --rm -v $(pwd):/zap/wrk/:rw -t owasp/zap2docker-stable zap-baseline.py -t https://target.example.com -r report.html

# Run Docker Bench Security
docker run --rm --net host --pid host --userns host --cap-add audit_control \
    -e DOCKER_CONTENT_TRUST=1 \
    -v /etc:/etc:ro \
    -v /usr/bin/docker-containerd:/usr/bin/docker-containerd:ro \
    -v /usr/lib/systemd:/usr/lib/systemd:ro \
    -v /var/lib:/var/lib:ro \
    -v /var/run/docker.sock:/var/run/docker.sock:ro \
    --label docker_bench_security \
    docker/docker-bench-security

# Run Prowler for AWS
docker run --rm -v ~/.aws:/root/.aws:ro -v $(pwd):/output toniblyx/prowler:latest -M json -o /output

# Run nuclei with custom templates for information disclosure
docker run --rm -v $(pwd):/data projectdiscovery/nuclei:latest -t 'http/misconfiguration/*' -target /data/targets.txt -json -o /data/disclosure-results.json
```

## 14. Safe Practical Exercises

### Exercise 23.1: Error-Based Disclosure Detection (nginx/Apache)

1. Deploy a test nginx container with intentional misconfigurations:
   ```bash
   docker run -d -p 8080:80 --name vuln-nginx \
     -v $(pwd)/misconfig/nginx.conf:/etc/nginx/nginx.conf:ro \
     nginx:alpine
   ```
   Misconfig file includes: `server_tokens on; autoindex on;` missing security headers.

2. Trigger an error and capture headers:
   ```bash
   # Generate 404 error
   curl -I http://localhost:8080/nonexistent

   # Generate 500 error (if applicable)
   # Observe server version disclosure, x-powered-by
   ```

3. Run Nuclei scan for error disclosures:
   ```bash
   nuclei -u http://localhost:8080 -t http/misconfiguration/ -t http/debug/ -json
   ```

4. Identify findings: version disclosure, directory listing, verbose error headers.

5. Apply hardened config (Example 23.1), reload nginx, re-scan to verify remediation.

### Exercise 23.2: Source Code Exposure Detection

1. Deploy a test application with misconfigured file exposure:
   ```bash
   docker run -d -p 3000:3000 --name vuln-app bkimminich/juice-shop
   ```

2. Search for exposed configuration files:
   ```bash
   # Find .env files
   curl -s http://localhost:3000/.env

   # Find git directory exposure
   curl -sI http://localhost:3000/.git/

   # Find backup files
   curl -sI http://localhost:3000/backup.sql

   # Find source map files
   curl -sI http://localhost:3000/main.js.map
   ```

3. Run Nuclei scan for source code exposure:
   ```bash
   nuclei -u http://localhost:3000 -t http/disclosure/ -json
   ```

4. Identify findings: `.env` exposure, `.git/` directory, backup files, source maps.

5. Remediate: add `.htaccess`/`.web.config` deny rules, remove backup files, configure source map production settings, restrict directory access.

### Exercise 23.3: Debug Endpoint Exposure Detection

1. Start an application with debug endpoints active:
   ```bash
   docker run -d -p 3000:3000 --name debug-app bkimminich/juice-shop
   ```

2. Detect debug endpoints:
   ```bash
   # Check for Spring Actuator
   curl -s http://localhost:3000/actuator/health

   # Check for Express debug
   curl -s http://localhost:3000/debug

   # Check for Django debug
   curl -s http://localhost:3000/__debug__

   # Check for router exposure
   curl -s http://localhost:3000/_router
   ```

3. Run Nuclei scan for debug endpoints:
   ```bash
   nuclei -u http://localhost:3000 -t http/exposures/ -t http/debug/ -json
   ```

4. Identify findings: `/actuator` exposure, `/debug` endpoints, debug toolbar, console interfaces.

5. Remediate: disable debug endpoints, remove `/actuator` exposure, set `NODE_ENV=production`, configure custom error pages, remove debug interfaces from production build.

### Exercise 23.4: Source Map Leakage Detection

1. Deploy a test application with source maps:
   ```bash
   # Serve a static app with source maps
   docker run -d -p 3000:80 --name source-map-app \
     -v $(pwd)/misconfig/static-app:/usr/share/nginx/html \
     nginx:alpine
   ```

2. Check for source map exposure:
   ```bash
   # Look for .map files
   curl -I http://localhost:3000/main.js.map

   # Check HTML for sourceMappingURL
   curl -s http://localhost:3000/index.html | grep -i "sourceMappingURL"

   # Nuclei scan
   nuclei -u http://localhost:3000 -t http/misconfiguration/source-map/ -json
   ```

3. Identify findings: `.map` files served, `sourceMappingURL` in HTML, exposed original source.

4. Remediate: set `devtool: 'hidden-source-map'` in Webpack, delete `.map` files from production, configure build to strip `sourceMappingURL`, use `TerserPlugin` with `output.comments: false`.

### Exercise 23.5: Cloud Storage and API Error Exposure

1. Start LocalStack (AWS mock):
   ```bash
   docker run -d -p 4566:4566 --name localstack localstack/localstack
   ```

2. Create misconfigured resources:
   ```bash
   # Create S3 bucket with public access
   awslocal s3api create-bucket --bucket public-bucket --region us-east-1
   awslocal s3api put-bucket-acl --bucket public-bucket --acl public-read

   # Create IAM policy with wildcard
   awslocal iam create-policy --policy-name OverPermissive \
     --policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"*","Resource":"*"}]}'

   # Create API with verbose error endpoint
   awslocal lambda create-function --function-name verbose-error \
     --runtime python3.8 --handler lambda_handler --role role-arn
   ```

3. Run Prowler scan:
   ```bash
   prowler aws --profile localstack --region us-east-1
   ```

4. Run Nuclei against the API:
   ```bash
   nuclei -u http://localstack:4566 -t http/disclosure/ -json
   ```

5. Identify findings: public S3 bucket, wildcard IAM policy, verbose Lambda error responses.

6. Remediate: enable S3 Block Public Access, scope IAM policies to least privilege, configure Lambda error handling to hide details, enable AWS X-Ray with disabled error details.

## 15. Expected Results

- **Exercise 23.1**: Nuclei/Nikto detect `server_tokens`, `autoindex`, verbose error headers. Hardened config (Example 23.1) eliminates all findings; custom error pages return generic messages without server info.

- **Exercise 23.2**: Nuclei/Manual search expose `.env` files, `.git/` directories, backup files, source maps. Remediation: `.htaccess` deny rules, remove exposed files, configure source map production settings, restrict directory access.

- **Exercise 23.3**: Debug endpoints (`/actuator`, `/debug`, `/trace`) return 200 with detailed before hardening; 404/generic after. Error responses remove stack traces, internal IDs, configuration details.

- **Exercise 23.4**: Source maps (`*.map`) served before hardening; after: `hidden-source-map` config, no `.map` files in production, `sourceMappingURL` removed from HTML. Nuclei finds no source map exposures.

- **Exercise 23.5**: Prowler reports public S3 bucket, wildcard IAM policy, verbose Lambda errors. After remediation: S3 `BlockPublicAccessConfiguration` enabled, IAM policy least privilege, Lambda errors generic without details.

## 16. Common Mistakes

- **Exposing stack traces in production**: Leaving `DEBUG=True`, development error handlers active, or `x-powered-by` enabled.
- **Leaving debug endpoints active**: `/actuator`, `/debug`, `/console`, `_router`, `__profiler` endpoints.
- **Serving source maps in production**: `*.map` files alongside minified assets, `sourceMappingURL` in HTML.
- **Leaving backup/config files in web root**: `.env`, `web.config`, `.htaccess`, `db_dump.sql`, `backup.sql`.
- **Default framework pages active**: `/phpinfo`, `/docs`, `/README`, `/install`, `/manager`, `/admin`.
- **Verbose database error messages**: Error handlers returning full SQL, schema, connection details.
- **Missing or generic error pages**: relying on default server error responses that reveal implementation.
- **Leaving IDE/config directories in production**: `.idea/`, `.vscode/`, `Makefile`, `.git/` with full history.
- **Cloud storage with public access**: S3 buckets, Azure containers, GCP buckets without proper block public access.
- **API errors returning internal details**: JSON error bodies with exception messages, stack traces, internal IDs, schema information.
- **Not logging errors internally**: Errors going unlogged, making forensic investigation impossible.
- **Inconsistent error handling across environments**: Different error pages in dev/staging/production.

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `Nuclei: no templates found` | Templates not updated or custom path wrong | Run `nuclei -update-templates`; check `-t` path; verify `~/.config/nuclei/templates/` |
| `Checkov: no checks run` | Framework not detected or wrong directory | Use `-f` to specify framework; ensure IaC files in scanned path; check `.checkov.yml` config |
| `Nikto: connection timeout` | Target unreachable or wrong port | Verify target IP/port; check firewall; test with `curl` first |
| `kube-linter: no files found` | YAML not valid Kubernetes manifests | Validate with `kubectl apply --dry-run=client -f`; check `apiVersion` and `kind` |
| `Docker Bench: permission denied` | Missing capabilities or host paths | Run with `--privileged` or specific `--cap-add` and volume mounts as documented |
| `Prowler: No credentials` | AWS credentials not configured | Run `aws configure` or set `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` env vars |
| `CSP breaks application` | Inline scripts/styles blocked | Add `'unsafe-inline'` temporarily; refactor to nonces/hashes; use `report-only` mode first |
| `HSTS preload issues` | Subdomain not ready for HTTPS | Ensure all subdomains serve HTTPS; test with `hstspreload.org` before submitting |
| `Rate limiting blocks legitimate traffic` | Limits too aggressive | Monitor logs; adjust `burst` and `rate`; whitelist known IPs (monitoring, CI/CD) |
| `NetworkPolicy not isolating pods` | CNI plugin doesn't support NetworkPolicy | Verify CNI (Calico, Cilium, Weave); `kubectl get networkpolicies` shows enforcement |
| `Source map not found` | Build configuration issue | Check `devtool` config; ensure production build; verify `sourceMappingURL` removal |
| `Debug endpoint still active` | Feature flag not fully disabled | Check all environment variables; verify no debug routes in production build; restart service |
| `Error details still in API responses` | Exception handler not updated | Update all error handlers; add global middleware; test with Postman/curl various endpoints |

## 18. Defensive Implementation

### Secure Error Page Design Principles

1. **Log internally, display generically** — All error details go to logs; users see only status code and generic message.
2. **No stack traces to users** — Never include `stack` property in JSON error responses.
3. **No internal IDs in error messages** — Use generic references like "resource ID" instead of actual database primary keys.
4. **Consistent across environments** — Same error page design in dev/staging/production, with dev adding more detail.
5. **Structured error envelopes** — API errors follow consistent format: `{ error: "message", timestamp, requestId }`.
6. **Sensitive data filtering** — Automatic filtering of passwords, keys, tokens from error logs.
7. **Request correlation** — Each error includes request ID for tracing through logs.
8. **Audit logging** — All errors logged with user context, IP, path, and outcome.

### API Error Response Standardization

```json
# Standard API error envelope
{
  "error": "Internal server error",
  "message": "An unexpected error occurred. Please try again later.",
  "timestamp": "2024-01-15T10:30:00Z",
  "requestId": "req_abc123def456",
  "path": "/api/users/123",
  "method": "GET"
}
```

```json
# Validation error envelope
{
  "error": "Validation failed",
  "message": "One or more fields contain invalid values",
  "details": [
    { "field": "email", "message": "Must be a valid email address" },
    { "field": "password", "message": "Must be at least 8 characters" }
  ],
  "timestamp": "2024-01-15T10:30:00Z",
  "requestId": "req_abc123def456"
}
```

### CI/CD Pipeline Gates for Error Handling

```yaml
# .github/workflows/error-handling.yml
name: Error Handling Verification
on: [push, pull_request]

jobs:
  error-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Run Checkov on error handling configs
        uses: bridgecrewio/checkov-action@v12
        with:
          directory: .
          framework: terraform
          output_format: sarif
          severity_limit: high

      - name: Run custom error handler tests
        run: |
          npm test -- --grep "error-handling"
          # Verify no stack traces in production error responses

      - name: Lint source maps
        run: |
          # Check that source maps are not in production build
          find dist/ -name "*.map" | wc -l | xargs test 0 -eq
          echo "No source maps in production build"

      - name: Verify error envelope format
        run: |
          # Run unit tests for error handlers
          npm test -- --grep "error-envelope"
          # Verify all error responses follow standard format

      - name: Nuclei scan of deployed staging
        run: |
          nuclei -u https://staging.example.com -t http/disclosure/ -t http/debug/ -json -o nuclei-results.json
          # Fail on any disclosures found
          jq 'length > 0' nuclei-results.json && exit 1 || echo "No disclosure findings"
```

### Runtime Monitoring for Error Disclosure

- **Health endpoint** exposing error log status (no actual error details).
- **Feature flags** for debug endpoint activation (default off).
- **Automated scans** in production nightly (Nuclei, custom scripts).
- **Log analysis** for error patterns (Lynis, OpenSCAP, custom grep).
- **Alerting** on new debug endpoint exposure or error detail changes.
- **Configuration drift detection** comparing error handler configs across environments.

### Immutable Infrastructure Pattern for Error Handling

- Never modify running error handlers; replace via new deployment.
- All error page configurations go through IaC → PR → CI/CD → production.
- Rollback = redeploy previous git commit of error page configs.
- Golden images built from baselines with secure error handling pre-configured.
- Terraform/Packer used to build images from error handling baselines.

## 19. Remediation Techniques

### Web Server Error Document Remediation

1. **nginx**: Apply `error_document` directives with custom generic HTML files; `server_tokens off`; disable `autoindex`; configure custom 404/403/50x pages without server info.

2. **Apache**: `ErrorDocument 404 /404.html`, `ErrorDocument 403 /403.html`, `ErrorDocument 500 /500.html` with custom files; `ServerTokens Prod`, `ServerSignature Off`, `Options -Indexes`.

3. **IIS**: `<system.webServer><httpErrors errorMode="Custom" existingResponse="Replace">` with generic error pages; remove server version headers; disable directory browsing.

### Application Framework Remediation

- **Django**: `DEBUG=False`, `ALLOWED_HOSTS=['example.com']`, custom error views (`handler404`, `handler403`, `handler500`), `ADMINS` for error notifications only.

- **Spring Boot**: `management.endpoints.web.exposure.include=health,info` (exclude `beans`, `env`, `milestones`), `server.error.include-stacktrace=never`, custom `ErrorController`, `error.path` configuration.

- **Express**: Error handler middleware `res.status(500).json({error: 'Internal server error'})`; never include `err.message` or `err.stack`; `app.disable('x-powered-by')`, `helmet()`.

- **ASP.NET Core**: `app.UseStatusCodePages()` with custom templates; `app.UseExceptionHandler("/error")`; `<compilation debug="false" />`; custom `IExceptionHandler`.

### Database Error Message Remediation

- **PostgreSQL**: `log_min_error_statement = error`, `log_error_verbosity = default`, custom `pg_statements` formatting, no error message exposure in applications.

- **MySQL**: `log_error_verbosity = 1`, `sql_safe_updates = 1`, application-level error wrapping, no raw MySQL errors to users.

- **MongoDB**: Custom error handling in application, no database error messages returned to clients, `try/catch` with generic messages.

- **Redis**: Application-level wrapping of Redis errors, no raw Redis error messages, `protected-mode yes` to prevent unauthorized access.

### Container/Orchestration Error Remediation

- **Docker**: `USER nonroot` in Dockerfile, no `--privileged`, read-only root filesystem, custom error pages in web servers, healthcheck without sensitive info.

- **Kubernetes**: `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, seccomp/profile, custom error pages, `errorHandling` in Ingress, `serverToken` equivalent via Pod annotations.

- **Service Mesh**: Istio `error_path` configuration, Linkerd `statusPages`, custom error handling policies, no error details in mesh logs exposed to users.

### Cloud Services Error Remediation

- **AWS**: S3 `ErrorDocument` with generic page, IAM policies least privilege, CloudWatch Logs without sensitive data, Lambda error handling with generic responses, RDS error logging only.

- **Azure**: Storage account `Logging` without customer data, App Service custom error pages, Azure SQL error logging, Function App error handling with generic responses, NSG logging configuration.

- **GCP**: Cloud Storage `ErrorDocument` with generic page, Cloud Run error handling, Cloud SQL error logging, App Engine custom error pages, IAM audit logging configuration.

### Source Map Leakage Remediation

1. **Build-time removal**: Configure Webpack/Rollup/UglifyJS to strip source map references in production.
2. **File deletion**: Remove `*.map` files from production web server, CDN, artifact repositories.
3. **Hidden source maps**: Use `hidden-source-map` devtool option if source maps are needed for debugging.
4. **CDN rules**: Configure CDN to block `.map` file extensions or add `Content-Disposition: attachment`.
5. **Build pipeline**: Add post-build step to strip `sourceMappingURL` from all output files.
6. **Monitoring**: Nuclei scan for `.map` files, grep for `sourceMappingURL` in deployed assets.

### Debug Endpoint Lockdown

1. **Feature flags**: All debug endpoints gated behind `NODE_ENV=development` or feature flags default-off.
2. **Admission controllers**: Kubernetes Gatekeeper policies preventing debug endpoint exposure.
3. **API gateway rules**: Kong, Apigee, Envoy blocking debug routes in production.
4. **Runtime feature toggles**: Centralized config system disabling debug endpoints.
5. **Code review**: Pre-deployment review ensuring no debug endpoints merged without feature flag.
6. **Monitoring**: Alert on any endpoint outside documented production API surface.

### API Error Response Remediation

1. **Global error middleware**: Single error handler for all routes, consistent envelope format.
2. **Exception classes**: Custom exception types with status codes, no message leakage.
3. **Input validation**: Validate all inputs server-side; return generic validation errors.
4. **Database error wrapping**: Wrap DB errors in application-level generic errors; log details internally.
5. **Authentication/authorization errors**: Generic "access denied" without revealing why or which resource.
6. **Rate limiting errors**: Generic "too many requests" without revealing current rate or limits.
7. **Circuit breaker errors**: Generic "service unavailable" when circuit open.
8. **Structured logging**: All errors logged with full details; user responses always generic.

## 20. Security Verification

### Automated Verification Script

```bash
#!/usr/bin/env bash
# File: verify-information-disclosure.sh
# Comprehensive information disclosure verification for a target URL and infrastructure

set -euo pipefail

TARGET_URL="${1:-http://localhost:8080}"
TARGET_HOST="${2:-localhost}"
NAMESPACE="${3:-production}"

echo "=== Information Disclosure Verification ==="
echo "Target: $TARGET_URL"
echo "Host: $TARGET_HOST"
echo "Namespace: $NAMESPACE"
echo ""

# 1. Passive header analysis
echo "[1/9] Passive Header Analysis"
curl -sI "$TARGET_URL" | grep -iE '(server|x-powered|x-debug|x-aspnet|x-drupal-cache|set-cookie|expires|pragma|cache-control)' || echo "  No informative headers found"

# 2. Source map detection
echo "[2/9] Source Map Detection"
find /tmp/disclosure-test -name "*.map" -type f 2>/dev/null | wc -l | xargs echo "  .map files found:"

# 3. Nuclei information disclosure scan
echo "[3/9] Nuclei Information Disclosure Scan"
nuclei -u "$TARGET_URL" -t http/misconfiguration/source-map/ -t http/disclosure/ -t http/debug/ -t http/security-headers/ -json -o disclosure-results.json 2>/dev/null || true
DISCLOSE_COUNT=$(jq 'length' disclosure-results.json 2>/dev/null || echo "0")
echo "  Information disclosure findings: $DISCLOSE_COUNT"

# 4. Nikto scan (if available)
if command -v nikto &> /dev/null; then
    echo "[4/9] Nikto Scan"
    nikto -h "$TARGET_URL" -Format txt -output nikto-results.txt 2>/dev/null || true
    echo "  Nikto completed"
else
    echo "[4/9] Nikto not installed, skipping"
fi

# 5. Debug endpoint detection
echo "[5/9] Debug Endpoint Detection"
DEBUG_ENDPOINTS=$(curl -s "$TARGET_URL/actuator/health" 2>/dev/null | grep -c "healthy\|up" || echo "0")
DEBUG_ENDPOINTS=$((DEBUG_ENDPOINTS + $(curl -s "$TARGET_URL/debug" 2>/dev/null | grep -ci "debug\|console\|internal" || echo "0")))
DEBUG_ENDPOINTS=$((DEBUG_ENDPOINTS + $(curl -s "$TARGET_URL/__profiler__" 2>/dev/null | grep -ci "debug\|profile" || echo "0")))
echo "  Debug endpoints detected: $DEBUG_ENDPOINTS"

# 6. Directory listing check
echo "[6/9] Directory Listing Check"
curl -sI "$TARGET_URL/" | grep -i "index of\|autoindex" && echo "  Directory listing enabled" || echo "  Directory listing disabled"

# 7. API error response analysis
echo "[7/9] API Error Response Analysis"
ERROR_RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" -X GET "$TARGET_URL/api/users/9999" 2>/dev/null || echo "000")
echo "  API error response status: $ERROR_RESPONSE"

# 8. Source code exposure check
echo "[8/9] Source Code Exposure Check"
GIT_EXPOSED=$(curl -sI "$TARGET_URL/.git/" 2>/dev/null | grep -i "200\|directory\|index" || echo "0")
echo "  .git directory exposure: $GIT_EXPOSED"

# 9. Cloud storage posture check (if LocalScale or AWS configured)
if [ -n "${LOCALSTACK_URL:-}" ]; then
    echo "[9/9] Cloud Storage Posture Check"
    awslocal s3api get-bucket-acl --bucket test-bucket 2>/dev/null || echo "  No LocalStack S3 bucket configured"
fi

echo ""
echo "=== Verification Complete ==="
```

### Manual Checklist for Information Disclosure

- [ ] Error messages show generic pages, not stack traces or schema details
- [ ] No `Server` or `X-Powered-By` headers revealing technology version
- [ ] No debug endpoints active (`/actuator`, `/debug`, `/console`, `_profiler`)
- [ ] No `.env`, `.git/`, `.well-known/` files accessible in web root
- [ ] No `*.map` files served alongside minified assets
- [ ] No backup files (`backup.sql`, `db_dump.sql`, `.zip`, `.tar.gz`) in production
- [ ] No IDE directories (`.idea/`, `.vscode/`) in web root
- [ ] Custom error pages for 404/403/500 without sensitive information
- [ ] API error responses follow standardized envelope without internal details
- [ ] Source maps not present in production build artifacts
- [ ] Directory listing disabled on all web servers (`autoindex off`)
- [ ] Cloud storage buckets have Block Public Access enabled
- [ ] IAM policies scoped to least privilege (no wildcard actions on resources)
- [ ] Debug mode disabled in all frameworks (Django, Spring, Express, etc.)
- [ ] API rate limiting errors return generic messages without detail
- [ ] Database error messages wrapped in application-level generic errors
- [ ] All error logging includes request ID for correlation
- [ ] No sensitive data (passwords, keys, tokens) in error logs or responses
- [ ] Feature flags default to production mode (debug disabled)
- [ ] Health endpoints return generic status without system details
- [ ] Error documents custom-styled, no server version or path disclosure

### Runtime Verification Commands

```bash
# Verify no stack traces in error responses
curl -s -X GET http://localhost:8080/api/test-error | jq .

# Verify no debug endpoints
curl -s http://localhost:8080/actuator/health
curl -s http://localhost:8080/debug
curl -s http://localhost:8080/__profiler__
curl -s http://localhost:8080/_debug__

# Verify no source maps
find /var/www/html -name "*.map" -type f
grep -r "sourceMappingURL" /var/www/html/ --include="*.js" 2>/dev/null

# Verify no directory listing
curl -sI http://localhost:8080/ | grep -i "autoindex\|index of"

# Verify no verbose headers
curl -sI http://localhost:8080/ | grep -iE "(server|x-powered)"

# Verify error envelope format
curl -s -X GET http://localhost:8080/api/invalid | jq .

# Verify no .git exposure
curl -sI http://localhost:8080/.git/ | head -5

# Verify cloud storage posture
prowler aws --region us-east-1 2>&1 | grep -E "(S3|Bucket)"
```

## 21. Chapter Summary

This chapter provided a comprehensive methodology for identifying, classifying, and remediating information disclosure vulnerabilities across the full application stack. We covered ten major information disclosure categories: error-based disclosure, source code exposure, debug endpoint exposure, verbose error messages, source map leakage, debug files, default pages, directory browsing, cloud storage exposure, and API error response analysis. The technical architecture (Figure 23.1) illustrated the four-layer attack surface model. The error handling and debug endpoint detection workflow (Figure 23.2) established a systematic process for discovering information disclosure. The secure error page repository structure (Figure 23.3) showed how to organize version-controlled secure error handling configurations. Source-code examples provided production-ready secure error handling for nginx, Spring Boot, Express.js, Django, Webpack, and Checkov policies. Dual-OS tool installation covered Kali Linux, Windows, and Dockerized scanners. Five safe practical exercises guide hands-on verification in isolated lab environments. The chapter concludes with automated verification scripts and a manual checklist for continuous assurance.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What is the difference between error-based information disclosure and a code-level vulnerability?**  
   *Answer*: Error-based information disclosure occurs when an application reveals sensitive details (stack traces, file paths, configuration) in error responses due to misconfiguration. A code-level vulnerability is a logic flaw in source code (e.g., SQL injection, XSS). Disclosure requires no code change to fix—only configuration change.

2. **Q: Why are source maps dangerous in production?**  
   *Answer*: Source maps (`*.map` files) allow reconstruction of original source code from minified assets. In production, they expose intellectual property, proprietary algorithms, internal file structure, and can reveal API keys, comments, and debugging logic embedded in source code.

3. **Q: What does `DEBUG=False` achieve in Django, and is it sufficient alone?**  
   *Answer*: `DEBUG=False` disables detailed error pages with stack traces and local variables. However, it is not sufficient alone—you must also configure `ALLOWED_HOSTS`, custom error views (`handler404`, `handler500`), and ensure `DEBUG_PROPAGATE_EXCEPTIONS=False`. Without custom error views, Django still returns default error pages that may reveal framework details.

4. **Q: How does configuration drift enable information disclosure?**  
   *Answer*: Drift occurs when production error handling configurations diverge from hardened baselines (e.g., a developer enables debug mode to troubleshoot, then forgets to disable it). Detection requires scheduled scans comparing live configuration against baselines using tools like Checkov, Nuclei templates, and custom drift detection scripts.

5. **Q: What is the recommended approach for cloud storage bucket hardening to prevent exposure?**  
   *Answer*: Enable "Block Public Access" at the account/bucket level, use IAM policies with least privilege (no wildcard `*` on `*`), enable access logging, use bucket policies to restrict access to specific VPCs/IPs, and regularly scan with Prowler or cloud provider config rules (AWS Config, Azure Policy, GCP Organization Policies).

---

## 23. Practical Assignments

1. **Assignment 23.1**: Build an "Information Disclosure Detection Pipeline" that runs on every PR. Requirements: (a) Nuclei scans for disclosure templates against a deployed preview environment; (b) Gitleaks scans for secrets in code and history; (c) Custom script checks for source maps and debug endpoints in production build artifacts; (d) Pipeline fails on any finding; (e) Results posted as PR comments via GitHub Actions annotations. Document the pipeline architecture, false positive handling, and exception process.

2. **Assignment 23.2**: Create a "Secure Error Handling Pack" for a three-tier application (nginx → Spring Boot → PostgreSQL) deployed on Kubernetes. Deliverables: (a) Hardened nginx config with custom error pages, no server tokens, no directory listing; (b) Spring Boot app with custom ErrorController, `server.error.include-stacktrace=never`, actuator endpoints restricted; (c) PostgreSQL config with error verbosity minimized; (d) Kubernetes manifests with restricted PSS, custom error pages in Ingress; (e) Checkov custom policies for error handling misconfigurations; (f) Verification script that validates all controls. Test deployment in kind cluster; run full scanner suite; document any findings and remediation.

---

## 24. References (Authoritative RFCs, NIST, OWASP citations)

- [ ] All `DEBUG` flags set to `False`/off/production
- [ ] Custom error pages implemented for 404/403/500 across all technologies
- [ ] `server_tokens off` / equivalent configured on all web servers
- [ ] `X-Powered-By` / equivalent headers disabled
- [ ] Directory listing disabled (`autoindex off`, `Options -Indexes`)
- [ ] No debug endpoints exposed in production build
- [ ] No source map files (`*.map`) in production artifacts
- [ ] No backup/config files in web root directory
- [ ] IDE directories removed from production (.idea/, .vscode/)
- [ ] API error responses follow standardized envelope
- [ ] API error middleware wraps all exceptions with generic messages
- [ ] Database error messages application-level wrapped
- [ ] Cloud storage Block Public Access enabled
- [ ] IAM policies least privilege (no wildcard `*` on `*` resources)
- [ ] Feature flags default to production mode
- [ ] Health endpoints return generic status (no internal details)
- [ ] Error logging includes request ID for correlation
- [ ] No sensitive data (passwords, keys, tokens) in error logs
- [ ] All changes reviewed and approved in PR
- [ ] CI/CD pipeline gates pass (Checkov, Nuclei, custom tests)
- [ ] Rollback plan documented for error handling changes

### Post-Deployment Verification

- [ ] Automated scan performed (Nuclei, Nikto, ZAP) on deployed instance
- [ ] Manual header analysis (`curl -I`) confirms no disclosures
- [ ] Debug endpoint accessibility confirmed absent (all return 404/403)
- [ ] Error page rendering verified (404/403/500 show generic pages)
- [ ] API error response format verified (standard envelope, no details)
- [ ] Source map absence confirmed (no `.map` files, no `sourceMappingURL`)
- [ ] Directory listing disabled confirmed
- [ ] Cloud storage posture verified (Block Public Access, IAM review)
- [ ] Logging verified (errors go to log, not to user)
- [ ] Feature flags confirmed production mode
- [ ] Health endpoint verified (generic response, no details)
- [ ] Rollback test performed (can revert to previous error handling config)

## 22. Summary

Information disclosure vulnerabilities represent one of the most pervasive and impactful categories in web application security. Unlike active exploits that require complex chains, information disclosure often occurs through simple misconfigurations: a debug mode left on, a default error page, an exposed source map, or a cloud bucket with public access. The impact ranges from intellectual property loss and competitive disadvantage to full system compromise when disclosure enables chained attacks.

Key takeaways from this chapter:

1. **Information disclosure is often invisible** — It doesn't trigger intrusion detection or WAF alerts; it's data exposure, not attack activity.

2. **Layers compound** — A single disclosure at one layer (e.g., verbose error) can enable exploitation at another (e.g., SQL injection with known schema).

3. **Defense-in-depth is essential** — No single control prevents all disclosure; combine secure error pages, framework hardening, CI/CD gates, runtime monitoring, and audit logging.

4. **Automation at scale** — Manual checks don't integrate with CI/CD; policy-as-code (OPA/Checkov), automated scanners (Nuclei templates), and standardized error envelopes enable scalable protection.

5. **Logging is the safety net** — All sensitive detail must be logged internally; user-facing responses must be generic. The absence of internal logging makes forensic investigation impossible when disclosure is discovered.

6. **Production parity matters** — Debug modes, verbose errors, and source maps must be configured identically across dev/staging/production. Inconsistent environments create drift and exploitation opportunities.

7. **The cost of prevention is far less than the cost of breach** — Custom error pages, disabled debug endpoints, and source map protection require minimal effort during initial development but prevent major incidents later.

8. **Continuous verification** — Configuration drift is constant; integrate information disclosure checks into regular CI/CD runs, nightly scans, and deployment gates.

## 23. References

- **Primary References**
  - OWASP ASVS (Application Security Verification Standard) V4.0 — Sections V1 (Architecture), V7 (Error Handling), V9 (Communications), V12 (Configuration).
  - OWASP Top 10 2021: A01:2021 Information Disclosure.
  - CIS Benchmarks — Hardening guides for: nginx, Apache HTTP Server, Microsoft IIS, PostgreSQL, MySQL, MongoDB, Redis, Docker, Kubernetes, Linux, Windows Server, AWS, Azure, GCP.
  - NIST SP 800-53 Rev. 5 — CM-2 (Baseline Configuration), CM-6 (Configuration Settings), AU-6 (Audit Records), SC-7 (Boundary Protection), SC-23 (Secure Dialog).
  - NIST SP 800-123 — *Guide to General Server Security*.
  - RFC 7231 — HTTP Semantics (error status codes).
  - RFC 9110 — HTTP Semantics (error responses).
  - RFC 7235 — HTTP Authentication (error auth challenges).
  - PCI DSS v4.0 — Requirement 10 (Track and trace), Requirement 12 (Maintain policy).
  - GDPR Article 32 — Security of processing (data exposure obligations).
  - OWASP API Security Top 2023 — A02:2023 Broken Authentication, A03:2023 Injection (info disclosure enablers).

- **Additional References**
  - MDN Web Docs — Error handling best practices.
  - Spring Boot Documentation — Error handling and `ErrorController`.
  - Django Documentation — Custom error views and `DEBUG` setting.
  - Express.js Guide — Error handling middleware patterns.
  - OWASP Cheat Sheet Series — Error Handling, Source Code Analysis, Directory Traversal.
  - CIS Controls — Control 3 (Continuous Vulnerability Management), Control 4 (Secure Configuration of Enterprise Assets and Software), Control 13 (Network Defense).
  - Cloud Security Alliance — CCRP (Cloud Controls Matrix) sections on data exposure and error handling.
  - Project Discovery Nuclei — Community templates for misconfiguration and disclosure scanning.
  - bridgecrew/checkov — Infrastructure-as-code scanning for information disclosure patterns.
  - OpenSCAP — Vulnerability scanning and policy compliance for Linux systems.
  - Lynis — Security auditing tool for Linux, macOS, and UNIX-based systems.

- **Source Code and Templates**
  - Example 23.1: Custom nginx error documents — `config-baselines/web-servers/nginx.error-docs`
  - Example 23.2: Spring Boot production error controller — `config-baselines/spring-boot/custom-error-controller.java`
  - Example 23.3: Express.js secure error handler — `config-baselines/express/error-handler.js`
  - Example 23.4: Django custom error views — `config-baselines/django/errors/views.py`
  - Example 23.5: Webpack production configuration — `config-baselines/webpack/production.js`
  - Example 23.6: Checkov Terraform policy — `config-baselines/ci-cd/checkov.tf`
  - Nuclei templates — `config-baselines/nuclei-templates/disclosure/`
  - Secure error page repository — `config-baselines/`

- **Tools and Scanners**
  - Nuclei — Misconfiguration and disclosure scanning with community templates.
  - Nikto — Web server scanning for default files, misconfigurations.
  - OWASP ZAP — Active and passive security scanning.
  - Checkov — IaC scanning for security misconfigurations.
  - Prowler — Cloud security posture assessment.
  - Kube-linter — Kubernetes manifest linting.
  - Docker Bench Security — Docker container security hardening.
  - Lynis — Security auditing and compliance testing.
  - OpenSCAP — Security scanning and policy compliance.

- **Practical Exercise Guides**
  - Exercise 23.1: Error-Based Disclosure Detection
  - Exercise 23.2: Source Code Exposure Detection
  - Exercise 23.3: Debug Endpoint Exposure Detection
  - Exercise 23.4: Source Map Leakage Detection
  - Exercise 23.5: Cloud Storage and API Error Exposure

---