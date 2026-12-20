# Chapter 22: Security Misconfiguration

## 1. Chapter Introduction

Security misconfiguration is the most prevalent vulnerability category in web applications and infrastructure. It occurs when security settings are not defined, implemented, or maintained as defaults that expose unnecessary attack surface. Unlike code-level vulnerabilities that require logic flaws, misconfigurations are often the result of omission—leaving debug mode enabled, using default credentials, exposing directory listings, or failing to set security headers. This chapter provides a systematic methodology for identifying, classifying, and remediating security misconfigurations across the entire application stack: web servers, application frameworks, databases, cloud services, and CI/CD pipelines.

Misconfiguration vulnerabilities are particularly dangerous because they often require no specialized exploit code—attackers simply interact with the system as configured and observe the excess information or access granted. The 2021 OWASP Top 10 ranks Security Misconfiguration as A05, noting that it is "frequently the result of insecure default configurations, incomplete or ad hoc configurations, open cloud storage, misconfigured HTTP headers, and verbose error messages containing sensitive information."

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:

1. Classify misconfigurations into categories: default credentials, unnecessary features, verbose errors, missing headers, exposed services, and configuration drift.
2. Map the attack surface of a target application across infrastructure, platform, and application layers.
3. Use automated scanners (Nuclei, Nikto, OWASP ZAP) and manual techniques to detect misconfigurations in authorized environments.
4. Define secure configuration baselines for common technologies (nginx, Apache, IIS, PostgreSQL, MySQL, MongoDB, Redis, Kubernetes, Docker).
5. Implement hardening checklists and infrastructure-as-code linting to prevent configuration drift.
6. Apply defensive verification testing to confirm remediation effectiveness.

---

## 3. Required Prerequisites

- Understanding of HTTP protocol (Chapter 5, Chapter 20).
- Familiarity with web server architectures (Chapter 7).
- Basic knowledge of Docker and containerization (Chapter 14).
- Experience with Linux terminal and Windows PowerShell (Chapters 9, 11).
- Authorized test environment: local Docker containers (OWASP Juice Shop, DVWA, WebGoat) or dedicated lab VMs.
- Administrative access to test systems for configuration changes.

---

## 4. Detailed Conceptual Explanation

### Misconfiguration Categories

**1. Default Credentials and Excessive Permissions**
- Factory-default usernames/passwords (admin/admin, root/root, postgres/postgres).
- Unchanged default ports and service accounts.
- Over-privileged database users (application connecting as root/sa).
- Cloud IAM roles with wildcard permissions (`*` actions on `*` resources).

**2. Unnecessary Features Enabled**
- Directory listing / autoindex on web servers.
- Debug mode, trace endpoints, or profiling interfaces in production.
- Default/example applications and documentation pages (e.g., `/manager`, `/admin`, `/docs`, `/actuator`).
- HTTP methods not required by the application (PUT, DELETE, TRACE, OPTIONS).
- Server-side includes (SSI) or CGI execution in static content directories.

**3. Verbose Error Messages and Information Disclosure**
- Stack traces exposed to users (Java, .NET, PHP, Python, Node.js).
- Database error messages revealing schema, version, or query structure.
- Version disclosure via `Server` header, `X-Powered-By`, or error pages.
- API error responses returning full exception details.

**4. Missing or Insecure HTTP Security Headers**
- Absent `Content-Security-Policy` (CSP).
- Missing `X-Frame-Options` or `X-Content-Type-Options`.
- No `Referrer-Policy`, `Permissions-Policy`, or `Cross-Origin-Opener-Policy`.
- `Strict-Transport-Security` (HSTS) not enforced.
- Cookie flags missing: `Secure`, `HttpOnly`, `SameSite`.

**5. Exposed Services and Network Misconfiguration**
- Administrative interfaces (SSH, RDP, database ports, Redis, MongoDB) exposed to internet.
- Cloud storage buckets with public read/write access.
- Kubernetes API server, etcd, or kubelet exposed without authentication.
- Docker daemon socket (`/var/run/docker.sock`) mounted into containers or exposed via TCP.

**6. Configuration Drift and Inconsistent Environments**
- Development settings (debug=true, verbose logging) deployed to production.
- Infrastructure-as-code not matching running state.
- Manual changes to production systems not tracked in version control.
- Secrets committed to repositories or stored in plaintext config files.

---

## 5. Technical Architecture

```mermaid
flowchart TD
    subgraph "Infrastructure Layer"
        LB[Load Balancer / WAF]
        CDN[CDN / Edge]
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
        CS[Cloud Services: S3, RDS, IAM]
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
```

**Figure 22.1:** *Security Misconfiguration Attack Surface Across Stack Layers.* Shows the four-layer model (Infrastructure, Platform, Application, Cloud/Orchestration) where misconfigurations can exist. Each layer has distinct configuration artifacts: Infrastructure (firewall rules, CDN settings, WAF policies), Platform (web server configs, database settings, message queue ACLs), Application (framework configs, middleware, security headers), Cloud/Orchestration (Kubernetes RBAC, cloud IAM, CI/CD secrets). A misconfiguration at any layer can bypass controls at other layers.

---

## 6. Internal Working Mechanism

### How Misconfigurations Manifest

**Web Server Level (nginx/Apache/IIS)**
- `autoindex on` / `Options Indexes` → directory listing.
- `server_tokens on` / `ServerTokens Full` → version disclosure.
- Missing `add_header X-Frame-Options DENY` → clickjacking.
- `client_max_body_size` too large → DoS via large uploads.
- SSL/TLS: weak ciphers, TLS 1.0/1.1 enabled, missing HSTS.

**Application Framework Level**
- Django: `DEBUG = True`, `ALLOWED_HOSTS = ['*']`, `SECRET_KEY` in repo.
- Spring Boot: `/actuator` endpoints exposed, `management.endpoints.web.exposure.include=*`.
- Express: `app.enable('x-powered-by')`, error handler sending stack traces.
- ASP.NET: `<customErrors mode="Off" />`, `<compilation debug="true" />`.
- Node.js: `NODE_ENV=development` in production.

**Database Level**
- PostgreSQL: `listen_addresses = '*'`, `trust` auth in `pg_hba.conf`, superuser for app.
- MySQL: `skip-networking` off, `bind-address = 0.0.0.0`, root with empty password.
- MongoDB: no auth enabled, binding to `0.0.0.0`, default port 27017 exposed.
- Redis: `bind 0.0.0.0`, no `requirepass`, `protected-mode no`.

**Container / Orchestration Level**
- Docker: running as root, `--privileged`, host network mode, docker.sock mounted.
- Kubernetes: `automountServiceAccountToken: true`, privileged pods, hostPath volumes, default service account with cluster-admin.
- Cloud: S3 bucket ACL `public-read`, IAM policy `Resource: "*"`, security groups `0.0.0.0/0` on port 22/3389/3306.

### Detection Mechanisms

| Technique | Tools | Coverage |
|-----------|-------|----------|
| **Passive Header Analysis** | `curl -I`, `httpie`, browser DevTools | Security headers, server version, cookie flags |
| **Active Scanning** | Nuclei templates, Nikto, OWASP ZAP, Burp Suite | Known misconfig patterns, default files, debug endpoints |
| **Configuration Review** | Checkov, Terrascan, kube-linter, docker-bench-security | IaC, Kubernetes manifests, Dockerfiles |
| **Runtime Analysis** | Lynis, OpenSCAP, custom audit scripts | Live system state, running services, permissions |
| **Cloud Posture** | Prowler, ScoutSuite, CloudSploit, AWS Config Rules | Cloud IAM, storage, networking, logging |

---

## 7. Important Terminology

- **Security Misconfiguration** — A security weakness caused by incorrect or incomplete security settings in software, servers, or cloud resources. Introduced: Chapter 22.
- **Default Credentials** — Factory-set usernames and passwords that remain unchanged after deployment. Introduced: Chapter 22.
- **Configuration Drift** — The divergence of a running system's configuration from its defined baseline (IaC, golden image, policy). Introduced: Chapter 22.
- **Directory Listing** — A web server feature that displays directory contents when no index file is present. Introduced: Chapter 22.
- **Verbose Errors** — Error responses that include stack traces, database queries, or internal implementation details. Introduced: Chapter 22.
- **Security Headers** — HTTP response headers that instruct browsers to enforce security policies (CSP, HSTS, X-Frame-Options, etc.). Introduced: Chapter 22.
- **Attack Surface** — The sum of all points where an unauthorized user can try to enter or extract data from a system. Introduced: Chapter 18.
- **Hardening** — The process of reducing attack surface by disabling unnecessary features, applying least privilege, and configuring secure defaults. Introduced: Chapter 22.
- **Infrastructure-as-Code (IaC)** — Managing and provisioning infrastructure through machine-readable definition files rather than manual processes. Introduced: Chapter 51.
- **Configuration Baseline** — A documented, approved set of secure configuration settings for a system or component. Introduced: Chapter 22.

---

## 8. Relevant Protocols and Standards

- **OWASP ASVS (Application Security Verification Standard) V4.0** — Sections V1 (Architecture), V7 (Error Handling), V9 (Communications), V12 (Configuration).
- **OWASP Top 10 2021: A05 Security Misconfiguration**.
- **CIS Benchmarks** — Hardening guides for: nginx, Apache HTTP Server, Microsoft IIS, PostgreSQL, MySQL, MongoDB, Redis, Docker, Kubernetes, Linux, Windows Server, AWS, Azure, GCP.
- **NIST SP 800-53 Rev. 5** — CM-2 (Baseline Configuration), CM-6 (Configuration Settings), CM-7 (Least Functionality), SC-7 (Boundary Protection).
- **NIST SP 800-123** — *Guide to General Server Security*.
- **RFC 6797** — HTTP Strict Transport Security (HSTS).
- **RFC 6454** — The Web Origin Concept (CORS, CSP context).
- **PCI DSS v4.0** — Requirement 2 (Do not use vendor-supplied defaults), Requirement 6 (Secure systems), Requirement 8 (Identify access).

---

## 9. Security Implications

### Impact of Misconfigurations

**Direct Exploitation**
- **Default credentials** → immediate administrative access.
- **Directory listing** → source code disclosure, backup file discovery, hidden endpoint enumeration.
- **Verbose errors** → technology fingerprinting, database schema extraction, path disclosure for LFI.
- **Missing CSP/HSTS** → XSS, MITM, clickjacking, MIME sniffing attacks.
- **Exposed admin interfaces** → RCE via deserialization, JMX, actuator endpoints.
- **Cloud storage public** → data exfiltration, malware hosting, compliance violations.

**Chained Exploitation**
- Misconfigurations often serve as **enablers** for other vulnerabilities:
  - Verbose error + SQL injection → accelerated exploitation.
  - Directory listing + path traversal → direct file access without guessing.
  - Missing CSP + reflected XSS → reliable exploitation without bypass.
  - Exposed docker.sock + container escape → host compromise.

**Compliance and Business Impact**
- GDPR Article 32 (security of processing) — misconfigured cloud storage = reportable breach.
- PCI DSS Requirement 2 — default passwords = immediate failure.
- SOC 2 CC6.1 — configuration management failures = audit findings.
- Reputational damage from exposed customer data or defaced applications.

### Defense-in-Depth Perspective

No single layer prevents all misconfigurations. Effective defense requires:
1. **Secure defaults** in frameworks and platforms (secure-by-default).
2. **Automated validation** in CI/CD (policy as code).
3. **Runtime monitoring** for drift detection.
4. **Incident response** playbooks for exposed assets.

---

## 10. Real-World Industry Context

**Notable Incidents Attributed to Misconfiguration**

- **2017: Accenture** — Four AWS S3 buckets publicly accessible, exposing API data, authentication credentials, certificates, and customer data.
- **2018: Exactis** — Elasticsearch database exposed on port 9200 without authentication, 340M records leaked.
- **2019: Capital One** — WAF misconfiguration allowed SSRF to reach instance metadata service; IAM role over-permissioned.
- **2020: Microsoft** — Azure Blob storage container misconfigured (SAS token with excessive permissions), 250M customer support records exposed.
- **2021: Twilio** — Employee credentials phished; Okta misconfiguration allowed access to internal systems.
- **2022: Toyota** — GitHub repository with hardcoded access keys to T-Connect database, 296K customer records.
- **2023: MOVEit Transfer** — While primarily a SQL injection, misconfigured error handling exposed stack traces aiding exploitation.

**Industry Responses**

- **Shift-left configuration security**: Checkov, Terrascan, tfsec integrated in PR pipelines.
- **Policy-as-code**: OPA/Gatekeeper for Kubernetes, Sentinel for Terraform, Kyverno for cluster policies.
- **Cloud Security Posture Management (CSPM)**: Wiz, Palo Alto Prisma Cloud, Aqua, Datadog CSPM.
- **Secure defaults movements**: Django `SECURE_*` settings, Spring Boot 3 actuator defaults, Express `helmet()` middleware.

---

## 11. Technical Diagrams (Mermaid)

### Sequence Diagram: Misconfiguration Detection and Remediation Workflow

```mermaid
sequenceDiagram
    participant R as Researcher
    participant S as Scanner (Nuclei/ZAP)
    participant T as Target (Lab)
    participant I as IaC Repo
    participant P as Policy Engine (OPA/Checkov)
    participant C as CI/CD Pipeline

    R->>S: Configure scan profile (tech stack, auth)
    S->>T: Passive header scan
    T-->>S: Headers, server version, cookies
    S->>T: Active scan (Nuclei templates)
    T-->>S: Findings: debug endpoints, dir listing, etc.
    S-->>R: Raw findings (JSON/SARIF)

    R->>I: Review IaC (Dockerfile, K8s manifests, TF)
    I-->>R: Current config state
    R->>P: Define/validate policies
    P-->>R: Policy violations (drift, insecure defaults)

    R->>C: Add verification stage
    C->>T: Deploy hardened config
    C->>S: Post-deploy verification scan
    S-->>C: Pass/Fail gate
    C-->>R: Deployment status
```

**Figure 22.2:** *Misconfiguration Detection and Remediation Workflow.* Shows the end-to-end process: researcher configures scanners for the target technology stack; passive and active scans enumerate misconfigurations; findings are correlated with Infrastructure-as-Code definitions; policy engine (OPA, Checkov) validates against secure baselines; CI/CD pipeline enforces verification gates on deployment. This creates a closed loop where drift is detected and prevented from reaching production.

### Directory Layout: Secure Configuration Baseline Repository

```mermaid
flowchart TD
    baselines[/config-baselines/]
    baselines --> web[web-servers/]
    baselines --> app[app-frameworks/]
    baselines --> db[databases/]
    baselines --> container[containers/]
    baselines --> k8s[kubernetes/]
    baselines --> cloud[cloud/]
    baselines --> cicd[ci-cd/]

    web --> nginx[nginx.conf.hardened]
    web --> apache[apache2.conf.hardened]
    web --> iis[web.config.hardened]

    app --> django[django-settings.yaml]
    app --> spring[spring-boot.yaml]
    app --> express[express-helmet.js]
    app --> dotnet[aspnetcore.json]

    db --> postgres[postgresql.conf.hardened]
    db --> mysql[my.cnf.hardened]
    db --> mongo[mongod.conf.hardened]
    db --> redis[redis.conf.hardened]

    container --> dockerfile[Dockerfile.secure]
    container --> compose[docker-compose.secure.yml]
    container --> bench[docker-bench-security.sh]

    k8s --> rbac[rbac-policies.yaml]
    k8s --> psp[pod-security-standards.yaml]
    k8s --> netpol[network-policies.yaml]
    k8s --> gatekeeper[gatekeeper-policies/]

    cloud --> aws[aws-iam-policies/]
    cloud --> azure[azure-policies/]
    cloud --> gcp[gcp-org-policies/]

    cicd --> checkov[checkov-config.yaml]
    cicd --> semgrep[semgrep-rules/]
    cicd --> gitleaks[gitleaks.toml]
    cicd --> sbom[sbom-generation.yml]
```

**Figure 22.3:** *Secure Configuration Baseline Repository Structure.* Shows a version-controlled repository organizing hardening configurations by technology layer. Each subdirectory contains hardened configuration files, policy definitions, and automation scripts. This repository serves as the single source of truth for secure deployments, enabling drift detection (comparing running state vs. baseline), automated remediation (applying baseline configs), and audit evidence (git history of configuration changes).

---

## 12. Source-Code Examples Where Appropriate

### Example 22.1: Hardened nginx Configuration

```nginx
# File: config-baselines/web-servers/nginx.conf.hardened
# Hardened nginx configuration for production deployment

user www-data;
worker_processes auto;
pid /run/nginx.pid;
include /etc/nginx/modules-enabled/*.conf;

events {
    worker_connections 1024;
    multi_accept on;
    use epoll;
}

http {
    # Basic settings
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    server_tokens off;                    # Hide version
    server_names_hash_bucket_size 64;

    # MIME
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Logging
    access_log /var/log/nginx/access.log combined;
    error_log /var/log/nginx/error.log warn;

    # Gzip
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

    # Security headers (applied to all responses)
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;
    add_header Cross-Origin-Opener-Policy "same-origin" always;
    add_header Cross-Origin-Resource-Policy "same-origin" always;

    # Rate limiting zones
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=login:10m rate=1r/s;
    limit_conn_zone $binary_remote_addr zone=addr:10m;

    # Upstream backend
    upstream backend {
        least_conn;
        server 127.0.0.1:3000 max_fails=3 fail_timeout=30s;
        keepalive 32;
    }

    # HTTP -> HTTPS redirect
    server {
        listen 80;
        listen [::]:80;
        server_name example.com www.example.com;
        return 301 https://$server_name$request_uri;
    }

    # Main HTTPS server
    server {
        listen 443 ssl http2;
        listen [::]:443 ssl http2;
        server_name example.com www.example.com;

        # SSL Configuration (Mozilla Intermediate, 2024)
        ssl_certificate /etc/letsencrypt/live/example.com/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/example.com/privkey.pem;
        ssl_session_timeout 1d;
        ssl_session_cache shared:SSL:10m;
        ssl_session_tickets off;

        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;

        # HSTS (1 year, include subdomains, preload)
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;

        # OCSP Stapling
        ssl_stapling on;
        ssl_stapling_verify on;
        resolver 1.1.1.1 8.8.8.8 valid=300s;
        resolver_timeout 5s;

        # Document root
        root /var/www/example.com;
        index index.html;

        # Security: deny access to hidden files
        location ~ /\. {
            deny all;
            access_log off;
            log_not_found off;
        }

        # Security: deny access to backup/config files
        location ~* \.(bak|config|sql|yml|yaml|env|git|svn|htaccess|htpasswd)$ {
            deny all;
            access_log off;
            log_not_found off;
        }

        # Static assets with caching
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
            access_log off;
        }

        # API endpoints with rate limiting
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            limit_conn addr 10;

            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_cache_bypass $http_upgrade;

            # Hide backend headers
            proxy_hide_header X-Powered-By;
            proxy_hide_header Server;
        }

        # Login endpoint with stricter rate limiting
        location /api/auth/login {
            limit_req zone=login burst=5 nodelay;
            proxy_pass http://backend;
            # ... same proxy settings as above
        }

        # Health check (no rate limit, no auth)
        location /health {
            access_log off;
            proxy_pass http://backend;
        }

        # Block all other methods except GET, HEAD, POST
        if ($request_method !~ ^(GET|HEAD|POST)$ ) {
            return 405;
        }
    }
}
```

### Example 22.2: Kubernetes Pod Security Standards and Network Policies

```yaml
# File: config-baselines/kubernetes/pod-security-standards.yaml
# Pod Security Standards: Restricted profile (equivalent to PSP restricted)
apiVersion: v1
kind: Namespace
metadata:
  name: production
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
---
# NetworkPolicy: Default deny all ingress/egress, then allow explicitly
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: production
spec:
  podSelector: {}
  policyTypes:
    - Ingress
    - Egress
---
# NetworkPolicy: Allow ingress from ingress-nginx namespace
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-ingress-from-ingress-nginx
  namespace: production
spec:
  podSelector: {}
  policyTypes:
    - Ingress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              name: ingress-nginx
      ports:
        - protocol: TCP
          port: 8080
---
# NetworkPolicy: Allow egress to DNS
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns-egress
  namespace: production
spec:
  podSelector: {}
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              name: kube-system
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
---
# NetworkPolicy: Allow egress to database namespace
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-db-egress
  namespace: production
spec:
  podSelector: {}
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              name: database
      ports:
        - protocol: TCP
          port: 5432
```

### Example 22.3: Checkov Policy for Infrastructure-as-Code Scanning

```yaml
# File: config-baselines/ci-cd/checkov-config.yaml
# Checkov configuration for CI/CD pipeline

# Skip specific checks with justification (documented exceptions)
skip_checks:
  - CKV_AWS_18: "S3 bucket versioning handled by lifecycle policy"
  - CKV_K8S_13: "HostPath volumes required for legacy logging agent"

# Custom policies directory
policy_directories:
  - ./custom-policies

# Framework-specific settings
framework:
  - terraform
  - kubernetes
  - dockerfile
  - github_actions
  - gitlab_ci
  - bitbucket_pipelines
  - cloudformation
  - serverless
  - bicep
  - arm_template

# Severity thresholds
severity:
  - CRITICAL
  - HIGH
  - MEDIUM

# Output format
output:
  - cli
  - json
  - sarif
  - junitxml

# Baseline file for tracking known violations (drift detection)
baseline: .checkov.baseline

# Download external modules
download_external_modules: true

# Compact output
compact: true

# Quiet mode (only show failures)
quiet: false
```

```rego
# File: custom-policies/misconfiguration/deny_default_credentials.rego
# Custom OPA/Checkov policy: Deny default credentials in configs

package checkov.custom

deny_default_creds[msg] {
    input.kind == "Secret"
    input.data.password
    password := base64.decode(input.data.password)
    default_passwords := ["admin", "password", "root", "postgres", "mysql", "mongodb", "redis", "changeme", "secret", "123456"]
    password == default_passwords[_]
    msg := sprintf("Default password detected in Secret %s", [input.metadata.name])
}

deny_default_creds[msg] {
    input.kind == "ConfigMap"
    input.data["SPRING_DATASOURCE_PASSWORD"]
    password := input.data["SPRING_DATASOURCE_PASSWORD"]
    default_passwords := ["admin", "password", "root", "postgres", "mysql", "changeme"]
    password == default_passwords[_]
    msg := sprintf("Default database password in ConfigMap %s", [input.metadata.name])
}

deny_public_s3[msg] {
    input.kind == "aws_s3_bucket"
    input.acl
    input.acl == "public-read" or input.acl == "public-read-write"
    msg := sprintf("S3 bucket %s has public ACL: %s", [input.name, input.acl])
}

deny_open_security_group[msg] {
    input.kind == "aws_security_group"
    input.ingress[_].cidr_blocks[_] == "0.0.0.0/0"
    input.ingress[_].from_port <= 22
    input.ingress[_].to_port >= 22
    msg := sprintf("Security group %s allows SSH from 0.0.0.0/0", [input.name])
}

deny_privileged_container[msg] {
    input.kind == "Deployment"
    input.spec.template.spec.containers[_].securityContext.privileged == true
    msg := sprintf("Privileged container in Deployment %s", [input.metadata.name])
}

deny_host_network[msg] {
    input.kind == "Deployment"
    input.spec.template.spec.hostNetwork == true
    msg := sprintf("Host network enabled in Deployment %s", [input.metadata.name])
}

deny_missing_security_headers[msg] {
    input.kind == "nginx_config"
    not input.server_tokens_off
    msg := "nginx: server_tokens not set to off"
}
```

---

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
    openscap-scanner

# Install Nuclei templates (community + custom)
nuclei -update-templates
nuclei -update

# Install OWASP ZAP (headless for automation)
# Download from https://github.com/zaproxy/zaproxy/releases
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
```

---

## 14. Safe Practical Exercises

### Exercise 22.1: Web Server Misconfiguration Detection (nginx/Apache)
1. Deploy a test nginx container with intentional misconfigurations:
   ```bash
   docker run -d -p 8080:80 --name vuln-nginx \
     -v $(pwd)/misconfig/nginx.conf:/etc/nginx/nginx.conf:ro \
     nginx:alpine
   ```
   Misconfig file includes: `server_tokens on; autoindex on;` missing security headers.
2. Run passive header scan: `curl -I http://localhost:8080`
3. Run Nuclei scan: `nuclei -u http://localhost:8080 -t http/misconfiguration/ -json`
4. Run Nikto: `nikto -h http://localhost:8080`
5. Identify findings: version disclosure, directory listing, missing CSP/HSTS/X-Frame-Options.
6. Apply hardened config (Example 22.1), reload nginx, re-scan to verify remediation.

### Exercise 22.2: Application Framework Debug Exposure (Django/Spring/Express)
1. Start OWASP Juice Shop (includes misconfigurations):
   ```bash
   docker run -d -p 3000:3000 --name juice-shop bkimminich/juice-shop
   ```
2. Detect debug endpoints: `nuclei -u http://localhost:3000 -t http/exposures/ -t http/debug/`
3. Check for `/actuator` (Spring), `/debug` (Express), `/admin` (Django) exposure.
4. Review error responses: trigger 500 error, observe stack trace disclosure.
5. Harden: set `DEBUG=False`, disable actuator, remove `x-powered-by`, configure custom error pages.
6. Re-scan to confirm debug endpoints return 404 and errors are generic.

### Exercise 22.3: Database and Redis Misconfiguration
1. Deploy misconfigured PostgreSQL and Redis:
   ```bash
   docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres --name vuln-postgres postgres:16
   docker run -d -p 6379:6379 --name vuln-redis redis:7 --protected-mode no --bind 0.0.0.0
   ```
2. Test PostgreSQL: `psql -h localhost -U postgres -c "SHOW listen_addresses; SHOW password_encryption;"`
3. Test Redis: `redis-cli -h localhost INFO | grep -E '(protected_mode|bind|requirepass)'`
4. Apply hardened configs: `listen_addresses = 'localhost'`, `password_encryption = scram-sha-256`, Redis `requirepass`, `bind 127.0.0.1`, `protected-mode yes`.
5. Verify: connections from localhost work; remote connections rejected; auth required.

### Exercise 22.4: Kubernetes and Docker Misconfiguration
1. Deploy a test cluster (kind or minikube) with intentional issues:
   - Pod with `privileged: true`, `hostNetwork: true`, `hostPath` volume.
   - ServiceAccount with `cluster-admin` ClusterRoleBinding.
   - Ingress without TLS, missing NetworkPolicies.
2. Run kube-linter: `kube-linter lint deployment.yaml`
3. Run kube-hunter: `kube-hunter --remote <cluster-ip>`
4. Run checkov on manifests: `checkov -d ./k8s-manifests --framework kubernetes`
5. Apply Pod Security Standards (restricted), NetworkPolicies (default deny), RBAC least privilege.
6. Re-scan to verify all findings resolved.

### Exercise 22.5: Cloud Storage and IAM Misconfiguration (LocalStack)
1. Start LocalStack (AWS mock):
   ```bash
   docker run -d -p 4566:4566 --name localstack localstack/localstack
   ```
2. Create misconfigured resources via AWS CLI:
   ```bash
   awslocal s3api create-bucket --bucket public-bucket --acl public-read
   awslocal iam create-policy --policy-name OverPermissive --policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Action":"*","Resource":"*"}]}'
   ```
3. Run Prowler: `prowler aws --profile localstack --region us-east-1`
4. Run checkov on Terraform that creates these resources.
5. Remediate: bucket policy deny public access, IAM policy least privilege, enable S3 Block Public Access.
6. Re-scan to confirm compliance.

---

## 15. Expected Results

- **Exercise 22.1**: Nuclei/Nikto detect `server_tokens`, `autoindex`, missing security headers. Hardened config eliminates all findings.
- **Exercise 22.2**: Debug endpoints (`/actuator`, `/debug`, `/trace`) return 200 before hardening; 404 after. Error pages show generic messages without stack traces.
- **Exercise 22.3**: PostgreSQL `listen_addresses` changes from `*` to `localhost`; Redis `protected-mode` enables, `requirepass` set. Remote unauthenticated connections fail.
- **Exercise 22.4**: kube-linter flags privileged containers, hostNetwork, missing NetworkPolicies. Post-remediation: all pods run non-root, drop capabilities, NetworkPolicies enforce default-deny.
- **Exercise 22.5**: Prowler reports S3 public ACL, IAM wildcard policy. After remediation: bucket `PublicAccessBlockConfiguration` enabled, IAM policy scoped to specific actions/resources.

---

## 16. Common Mistakes

- **Scanning production systems**: Only scan authorized lab environments; unauthorized scanning violates RoE and law.
- **Relying solely on default scanner templates**: Custom Nuclei templates and Checkov policies are essential for organization-specific baselines.
- **Ignoring false positives**: Always manually verify findings; scanners report potential issues, not confirmed vulnerabilities.
- **Hardening without testing**: Applying `server_tokens off` or CSP can break applications; test in staging first.
- **Missing cookie flags**: `Secure` and `HttpOnly` on session cookies are frequently overlooked.
- **Inconsistent environments**: Hardening staging but not production (or vice versa) creates drift.
- **Secrets in IaC**: Committing API keys, passwords, or certificates to git repositories.
- **Over-reliance on WAF**: WAFs cannot fix underlying misconfigurations; they only filter some attack vectors.
- **Not automating verification**: Manual checks don't scale; integrate scanners into CI/CD gates.
- **Ignoring supply chain**: Base images, dependencies, and third-party modules can introduce misconfigurations.

---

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

---

## 18. Defensive Implementation

### Secure Configuration Baseline Repository
- Maintain version-controlled baselines for all technologies (Figure 22.3).
- Use Packer/Terraform to build golden images from baselines.
- Implement drift detection: scheduled `checkov` runs against live infrastructure vs. baseline.

### CI/CD Pipeline Gates
```yaml
# .github/workflows/security-config.yml
name: Security Configuration Verification
on: [push, pull_request]
jobs:
  config-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run Checkov
        uses: bridgecrewio/checkov-action@v12
        with:
          directory: .
          framework: terraform,kubernetes,dockerfile,github_actions
          skip_check: CKV_AWS_18,CKV_K8S_13
          output_format: sarif
      - name: Run Nuclei on staged deployment
        run: |
          # Deploy to staging namespace
          kubectl apply -k staging/
          nuclei -u https://staging.example.com -t http/misconfiguration/ -json -o nuclei-results.json
          # Fail on HIGH/CRITICAL
          jq 'select(.info.severity=="high" or .info.severity=="critical")' nuclei-results.json | wc -l | xargs test 0 -eq
      - name: Run Docker Bench on built image
        run: |
          docker build -t app:test .
          docker run --rm ... docker/docker-bench-security
```

### Runtime Drift Detection
- **Infrastructure**: AWS Config Rules, Azure Policy, GCP Organization Policies with remediation.
- **Kubernetes**: Kyverno/ Gatekeeper admission controllers + `kube-linter` cron jobs.
- **Containers**: `docker-bench-security` in nightly cron; Trivy for image config auditing.
- **Application**: Custom health endpoint exposing config hash; alert on mismatch.

### Immutable Infrastructure Pattern
- Never modify running systems; replace via new deployment.
- All changes go through IaC → PR → CI/CD → production.
- Rollback = redeploy previous git commit.

---

## 19. Remediation Techniques

### Web Server Remediation
1. **nginx**: Apply `server_tokens off;`, disable `autoindex`, add security headers, restrict methods, configure TLS per Mozilla Intermediate.
2. **Apache**: `ServerTokens Prod`, `ServerSignature Off`, `Options -Indexes`, `Header always set X-Frame-Options DENY`, `SSLProtocol all -SSLv2 -SSLv3 -TLSv1 -TLSv1.1`.
3. **IIS**: `system.webServer/security/requestFiltering` remove unwanted verbs, `system.webServer/httpProtocol/customHeaders` add security headers, disable directory browsing.

### Application Framework Remediation
- **Django**: `DEBUG=False`, `ALLOWED_HOSTS=['example.com']`, `SECURE_SSL_REDIRECT=True`, `SECURE_HSTS_SECONDS=31536000`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, `SECURE_CONTENT_TYPE_NOSNIFF=True`, `SECURE_REFERRER_POLICY='strict-origin-when-cross-origin'`.
- **Spring Boot**: `management.endpoints.web.exposure.include=health,info`, `management.endpoint.health.show-details=never`, `server.error.include-stacktrace=never`, `server.servlet.session.cookie.secure=true`, `server.servlet.session.cookie.http-only=true`.
- **Express**: `app.disable('x-powered-by')`, `helmet()`, `express-rate-limit`, custom error handler: `app.use((err, req, res, next) => { logger.error(err); res.status(500).json({error: 'Internal server error'}); })`.
- **ASP.NET Core**: `app.UseHsts()`, `app.UseHttpsRedirection()`, `app.UseXContentTypeOptions()`, `app.UseXXssProtection()`, `app.UseCsp()`, custom error page middleware.

### Database Remediation
- **PostgreSQL**: `listen_addresses = 'localhost'`, `password_encryption = 'scram-sha-256'`, `pg_hba.conf` use `scram-sha-256` not `trust`/`md5`, create least-privilege app user, revoke `CREATE` on `public` schema.
- **MySQL**: `bind-address = 127.0.0.1`, `skip-show-database`, `local_infile=0`, create app user with specific DB grants, `FLUSH PRIVILEGES`.
- **MongoDB**: `security.authorization: enabled`, `net.bindIp: 127.0.0.1`, create app user with `readWrite` on specific DB, enable TLS.
- **Redis**: `bind 127.0.0.1`, `protected-mode yes`, `requirepass strong-random-password`, `rename-command FLUSHDB ""`, `rename-command CONFIG ""`.

### Container/Orchestration Remediation
- **Docker**: `USER nonroot`, `COPY --chown=nonroot:nonroot`, `HEALTHCHECK`, no `--privileged`, read-only root filesystem, drop all capabilities (`--cap-drop=ALL`), add only required (`--cap-add=NET_BIND_SERVICE`).
- **Kubernetes**: PodSecurityStandards `restricted`, NetworkPolicy default-deny, RBAC least privilege, `automountServiceAccountToken: false`, `runAsNonRoot: true`, `readOnlyRootFilesystem: true`, `allowPrivilegeEscalation: false`, seccomp/profile.

### Cloud Remediation
- **AWS**: S3 Block Public Access, IAM conditions (`aws:SourceVpce`, `aws:PrincipalOrgID`), Security Groups least privilege, CloudTrail enabled, GuardDuty enabled, Config Rules for drift.
- **Azure**: Storage account `allowBlobPublicAccess=false`, RBAC custom roles, NSG default deny, Policy definitions for compliance, Microsoft Defender for Cloud.
- **GCP**: IAM conditions, VPC Service Controls, Organization Policies (`constraints/iam.disableServiceAccountKeyCreation`), Security Command Center.

---

## 20. Security Verification

### Automated Verification Script

```bash
#!/usr/bin/env bash
# File: verify-misconfig.sh
# Comprehensive misconfiguration verification for a target URL and infrastructure

set -euo pipefail

TARGET_URL="${1:-http://localhost:8080}"
TARGET_HOST="${2:-localhost}"
NAMESPACE="${3:-production}"

echo "=== Security Misconfiguration Verification ==="
echo "Target: $TARGET_URL"
echo "Host: $TARGET_HOST"
echo "Namespace: $NAMESPACE"
echo ""

# 1. Passive header analysis
echo "[1/7] Passive Header Analysis"
curl -sI "$TARGET_URL" | grep -iE '(server|x-powered|x-frame|content-security|strict-transport|x-content|referrer|permissions|cross-origin|set-cookie)' || echo "  No security headers found"

# 2. Nuclei misconfiguration scan
echo "[2/7] Nuclei Misconfiguration Scan"
nuclei -u "$TARGET_URL" -t http/misconfiguration/ -t http/debug/ -t http/exposures/ -t http/security-headers/ -json -o nuclei-results.json 2>/dev/null || true
HIGH_CRIT=$(jq -r 'select(.info.severity=="high" or .info.severity=="critical") | .info.name' nuclei-results.json 2>/dev/null | wc -l)
echo "  High/Critical findings: $HIGH_CRIT"

# 3. Nikto scan (if available)
if command -v nikto &> /dev/null; then
    echo "[3/7] Nikto Scan"
    nikto -h "$TARGET_URL" -Format txt -output nikto-results.txt 2>/dev/null || true
    echo "  Nikto completed"
else
    echo "[3/7] Nikto not installed, skipping"
fi

# 4. SSL/TLS check (if HTTPS)
if [[ "$TARGET_URL" == https://* ]]; then
    echo "[4/7] SSL/TLS Configuration"
    echo | openssl s_client -connect "$TARGET_HOST:443" -servername "$TARGET_HOST" 2>/dev/null | openssl x509 -noout -text | grep -E '(Protocol|Cipher|Signature Algorithm|Public Key Algorithm|Not Before|Not After)'
fi

# 5. Kubernetes configuration (if namespace provided)
if command -v kubectl &> /dev/null && kubectl get namespace "$NAMESPACE" &>/dev/null; then
    echo "[5/7] Kubernetes Configuration Check"
    # Pod Security Standards
    kubectl get namespace "$NAMESPACE" -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}' | xargs -I {} echo "  PSS Enforce: {}"
    # NetworkPolicies
    NP_COUNT=$(kubectl get networkpolicy -n "$NAMESPACE" --no-headers 2>/dev/null | wc -l)
    echo "  NetworkPolicies: $NP_COUNT"
    # Privileged pods
    PRIV_PODS=$(kubectl get pods -n "$NAMESPACE" -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.spec.containers[*].securityContext.privileged}{"\n"}{end}' | grep -c true || true)
    echo "  Privileged containers: $PRIV_PODS"
fi

# 6. Docker configuration (if docker available)
if command -v docker &> /dev/null; then
    echo "[6/7] Docker Configuration Check"
    # Run docker-bench-security (abbreviated)
    docker run --rm --net host --pid host --userns host --cap-add audit_control \
        -v /etc:/etc:ro -v /var/lib:/var/lib:ro -v /var/run/docker.sock:/var/run/docker.sock:ro \
        docker/docker-bench-security 2>/dev/null | grep -E '^(WARN|PASS|INFO)' | head -20
fi

# 7. IaC scan (if directory exists)
if [ -d "./iac" ] || [ -d "./terraform" ] || [ -d "./k8s" ]; then
    echo "[7/7] Infrastructure-as-Code Scan"
    checkov -d . --framework terraform,kubernetes,dockerfile,github_actions --quiet --compact 2>/dev/null | tail -10
fi

echo ""
echo "=== Verification Complete ==="
echo "Review nuclei-results.json, nikto-results.txt for detailed findings"
```

### Manual Verification Checklist

| Check | Command / Method | Expected Result |
|-------|------------------|-----------------|
| Server version hidden | `curl -I https://target` | No `Server` header or generic value |
| Directory listing disabled | `curl https://target/noindex/` | 403/404, not directory listing |
| Security headers present | `curl -I https://target` | CSP, HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy |
| Cookie flags | `curl -I https://target` | `Secure; HttpOnly; SameSite=Lax/Strict` |
| Debug endpoints | `curl https://target/actuator`, `/debug`, `/trace` | 404 Not Found |
| Error handling | Trigger 500 (invalid input) | Generic message, no stack trace |
| TLS configuration | `testssl.sh target:443` | TLS 1.2/1.3 only, strong ciphers, valid cert |
| Kubernetes PSS | `kubectl get ns prod -o yaml` | `pod-security.kubernetes.io/enforce: restricted` |
| NetworkPolicy default-deny | `kubectl get netpol -n prod` | At least one ingress+egress policy |
| Docker non-root | `docker inspect container | grep User` | Non-zero UID |
| S3 public access blocked | `aws s3api get-public-access-block --bucket name` | All four settings `true` |

---

## 21. Chapter Summary

This chapter provided a comprehensive methodology for identifying, classifying, and remediating security misconfigurations across the full application stack. We covered six major misconfiguration categories: default credentials, unnecessary features, verbose errors, missing security headers, exposed services, and configuration drift. The technical architecture (Figure 22.1) illustrated the four-layer attack surface model. The detection and remediation workflow (Figure 22.2) established a closed-loop process integrating scanners, policy-as-code, and CI/CD gates. The baseline repository structure (Figure 22.3) showed how to organize version-controlled hardening configurations. Source-code examples provided production-ready hardened configurations for nginx, Kubernetes, and Checkov/OPA policies. Dual-OS tool installation covered Kali Linux, Windows, and Dockerized scanners. Five safe practical exercises guide hands-on verification in isolated lab environments. The chapter concludes with automated verification scripts and a manual checklist for continuous assurance.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What is the difference between a misconfiguration and a code-level vulnerability?**  
   *Answer*: A misconfiguration is an incorrect or insecure setting in deployed infrastructure/platform/application (e.g., `DEBUG=True`, open S3 bucket), while a code-level vulnerability is a logic flaw in the application source code (e.g., SQL injection, XSS). Misconfigurations require no code change to fix—only configuration change.

2. **Q: Why is `server_tokens off` important in nginx?**  
   *Answer*: It prevents nginx from disclosing its version number in the `Server` header and error pages. Version disclosure helps attackers fingerprint the server and target known CVEs for that specific version.

3. **Q: What does the `restricted` Pod Security Standard enforce in Kubernetes?**  
   *Answer*: It requires: containers run as non-root (`runAsNonRoot: true`), no privilege escalation (`allowPrivilegeEscalation: false`), drop all capabilities (`capabilities.drop: ["ALL"]`), no host namespaces (`hostNetwork: false`, `hostPID: false`, `hostIPC: false`), read-only root filesystem, seccomp profile, and no privileged containers.

4. **Q: How does configuration drift occur, and how do you detect it?**  
   *Answer*: Drift occurs when running infrastructure diverges from its IaC definition (manual changes, emergency fixes, untracked updates). Detection: scheduled `checkov`/`terraform plan`/`kube-linter` runs comparing live state vs. baseline; cloud provider config rules (AWS Config, Azure Policy); runtime agents (Falco, Tetragon).

5. **Q: What is the recommended approach for rolling out a strict Content-Security-Policy without breaking the application?**  
   *Answer*: Start with `Content-Security-Policy-Report-Only` header to collect violation reports without enforcement. Analyze reports, refactor inline scripts/styles to use nonces/hashes, then switch to enforcing `Content-Security-Policy` header. Test thoroughly in staging before production.

---

## 23. Practical Assignments

1. **Assignment 22.1**: Build a "Misconfiguration Detection Pipeline" that runs on every PR. Requirements: (a) Checkov scans all IaC (Terraform, K8s, Dockerfile, GitHub Actions); (b) Nuclei scans a deployed preview environment; (c) Docker Bench Security scans the built image; (d) Pipeline fails on any HIGH/CRITICAL finding; (e) Results posted as PR comments via GitHub Actions annotations. Document the pipeline architecture, false positive handling, and exception process.

2. **Assignment 22.2**: Create a "Secure Baseline Pack" for a three-tier application (nginx → Node.js/Express → PostgreSQL) deployed on Kubernetes. Deliverables: (a) Hardened nginx config with security headers, rate limiting, TLS; (b) Express app with Helmet, rate limiting, generic errors, non-root Dockerfile; (c) PostgreSQL config with SCRAM auth, local bind, least-privilege user; (d) Kubernetes manifests with restricted PSS, NetworkPolicies, RBAC, ResourceQuotas; (e) Checkov custom policies for organization-specific rules; (f) Verification script that validates all controls. Test deployment in kind cluster; run full scanner suite; document any findings and remediation.

---

## 24. References

- OWASP Foundation. (2021). *OWASP Top 10 2021: A05 Security Misconfiguration*.
- OWASP Foundation. (2023). *Application Security Verification Standard (ASVS) 4.0.3*.
- Center for Internet Security. (2024). *CIS Benchmarks: nginx, Apache HTTP Server, Microsoft IIS, PostgreSQL, MySQL, MongoDB, Redis, Docker, Kubernetes, Linux, Windows Server, AWS, Azure, GCP*.
- Mozilla. (2024). *SSL Configuration Generator (Intermediate/Modern)*.
- National Institute of Standards and Technology. (2020). *Security and Privacy Controls for Information Systems and Organizations*. NIST SP 800-53 Rev. 5.
- National Institute of Standards and Technology. (2008). *Guide to General Server Security*. NIST SP 800-123.
- ProjectDiscovery. (2024). *Nuclei Templates Repository*. https://github.com/projectdiscovery/nuclei-templates
- Bridgecrew. (2024). *Checkov Policy Repository*. https://github.com/bridgecrewio/checkov
- Kubernetes Documentation. (2024). *Pod Security Standards*. https://kubernetes.io/docs/concepts/security/pod-security-standards/
- Docker Documentation. (2024). *Docker Bench for Security*. https://github.com/docker/docker-bench-security
- Toniblyx. (2024). *Prowler: Cloud Security Assessment*. https://github.com/toniblyx/prowler
- Microsoft. (2024). *Azure Security Benchmark*. https://learn.microsoft.com/en-us/security/benchmark/azure/
- Google Cloud. (2024). *Security Foundations Blueprint*. https://cloud.google.com/security/foundations