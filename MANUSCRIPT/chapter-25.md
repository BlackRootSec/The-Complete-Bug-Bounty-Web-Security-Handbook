# Chapter 25: Session Management Vulnerabilities

## 1. Chapter Introduction

Session management is the mechanism by which web applications maintain state across stateless HTTP requests. After successful authentication, the server issues a session identifier (session ID or token) that the client presents on subsequent requests to prove continuity. When session management is flawed—weak token generation, improper validation, insufficient expiration, or insecure storage—attackers can hijack active sessions, escalate privileges, or bypass authentication entirely.

This chapter covers the five primary categories of session management vulnerabilities: **weak session token generation**, **session fixation**, **session hijacking via token leakage**, **improper session expiration and invalidation**, and **insecure session storage and transmission**. Each category includes the attack surface, detection methodology, secure baselines, and defensive implementations.

All practical activities in this chapter are limited to authorized, local environments: source code review, static analysis, safe Docker containers for testing, secure coding refactoring, and configuration hardening. No credential theft, session hijacking against live targets, or unauthorized access is permitted.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:

1. Identify the five categories of session management vulnerabilities and their root causes.
2. Analyze session token generation for entropy, predictability, and cryptographic strength.
3. Detect session fixation, hijacking, and improper expiration flaws through code review and local testing.
4. Implement secure session baselines: cryptographically random tokens, secure cookie attributes, rotation on privilege change, and absolute/time-based expiration.
5. Apply defensive configurations for cookie storage (Secure, HttpOnly, SameSite), token binding, and server-side session stores.
6. Conduct safe practical exercises in authorized Docker environments to verify session security controls.

---

## 3. Required Prerequisites

- Understanding of HTTP/HTTPS protocol (Chapter 20) including cookies, headers, and stateless request-response.
- Familiarity with authentication vulnerabilities (Chapter 24) including Argon2id, MFA, and session regeneration.
- Working knowledge of web application architecture (Chapter 7): client, application server, session store (Redis, database), load balancer.
- Docker installed (Chapter 14) for local containerized testing environments.
- Basic JavaScript/Node.js or Python/Flask/Django for source-code examples.
- Administrative access to a local Kali Linux or Windows (WSL2) environment for tooling.

---

## 4. Detailed Conceptual Explanation

### Session Management Fundamentals

A **session** is a server-side data structure associated with a unique **session identifier** (session ID). The client stores the session ID (typically in a cookie) and sends it with each request. The server uses the session ID to look up session data: user identity, privileges, CSRF tokens, shopping cart, etc.

**Session lifecycle**:
1. **Creation**: User authenticates → server generates session ID, creates session record, returns Set-Cookie.
2. **Active use**: Client presents session ID → server validates, updates last-access timestamp, serves request.
3. **Renewal/Rotation**: On privilege change (login, role elevation) or periodically → server issues new session ID, destroys old.
4. **Expiration**: Idle timeout (e.g., 15 min) or absolute timeout (e.g., 8 hours) → server invalidates session.
5. **Invalidation**: Explicit logout, security event, or admin revocation → server destroys session record.

### Five Categories of Session Management Vulnerabilities

| Category | Root Cause | Impact |
|----------|------------|--------|
| **Weak Token Generation** | Low entropy, predictable algorithms (time-based, incremental, weak PRNG) | Token guessing, brute force, session prediction |
| **Session Fixation** | Server accepts externally supplied session ID; fails to rotate on authentication | Attacker sets victim's session ID, waits for login, hijacks authenticated session |
| **Token Leakage / Hijacking** | Tokens exposed via Referer, logs, URL parameters, network sniffing, XSS | Attacker steals valid token, impersonates user |
| **Improper Expiration/Invalidation** | No idle timeout, no absolute timeout, logout doesn't destroy server session | Stolen tokens remain valid indefinitely; concurrent sessions not revoked |
| **Insecure Storage/Transmission** | Missing Secure/HttpOnly/SameSite; tokens in localStorage accessible to XSS; transmitted over HTTP | Client-side theft, network interception, cross-site request leakage |

---

## 5. Technical Architecture

```mermaid
flowchart TD
    subgraph "Client/Browser Layer"
    A[Login Form] --> B[Session Cookie Storage]
    B --> C[Cookie: session_id=xyz; Secure; HttpOnly; SameSite=Lax]
    C --> D[Automatic Inclusion on Requests]
    end

    subgraph "Application/API Layer"
    E[/api/v1/login] --> F[Validate Credentials]
    F --> G[Generate Cryptographic Session Token]
    G --> H[Session Store: Create Record]
    H --> I[Set-Cookie Response]
    I --> J[Protected Endpoints: /dashboard, /api/*]
    J --> K[Session Middleware: Validate Token]
    K --> L[Session Store: Lookup & Refresh TTL]
    end

    subgraph "Session Store Layer"
    M[(Redis / Database)]
    H --> M
    L --> M
    N[TTL Management: Idle + Absolute] --> M
    O[Invalidation: Logout / Revoke] --> M
    end

    subgraph "Infrastructure Layer"
    P[TLS Termination]
    Q[Load Balancer: Sticky Sessions / Token Forwarding]
    R[WAF: Cookie Attribute Validation]
    end

    D --> P
    P --> Q
    Q --> E
    Q --> J
    R -.-> C

    style A fill:#e1f5fe,stroke:#01579b
    style M fill:#e8f5e9,stroke:#1b5e20
    style P fill:#fff3e0,stroke:#e65100
    style R fill:#f3e5f5,stroke:#4a148c
```

**Figure 25.1:** *Session Management Architecture Across Stack Layers.* Shows the four-layer session management architecture: Client/Browser Layer (login form, cookie storage with Secure/HttpOnly/SameSite attributes, automatic inclusion) feeding into Application/API Layer (authentication endpoints, cryptographic token generation, session middleware validation) which connects to Session Store Layer (Redis/Database with TTL management for idle/absolute expiration, invalidation on logout/revoke) and Infrastructure Layer (TLS termination, load balancer sticky sessions, WAF cookie validation). Color coding: Client (light blue #e1f5fe), Application (light green #e8f5e9), Session Store (light orange #fff3e0), Infrastructure (light purple #f3e5f5).

---

## 6. Internal Working Mechanism

### Session Token Generation

A secure session token must be:
- **Cryptographically random**: Generated via CSPRNG (e.g., `crypto.randomBytes`, `secrets.token_urlsafe`, `os.urandom`).
- **Sufficient entropy**: Minimum 128 bits (16 bytes); 256 bits (32 bytes) recommended.
- **Opaque**: No embedded structure, timestamps, or user identifiers.
- **URL-safe**: Base64url or hex encoding for cookie/header transport.

**Example secure generation (Node.js)**:
```javascript
const crypto = require('crypto');
const sessionId = crypto.randomBytes(32).toString('base64url'); // 256 bits
```

**Example secure generation (Python)**:
```python
import secrets
session_id = secrets.token_urlsafe(32)  # 256 bits, URL-safe base64
```

### Session Validation Flow

```
Request → Extract Cookie/Header → Lookup in Store → Validate:
  1. Token exists in store
  2. Not expired (idle < idle_timeout, created < absolute_timeout)
  3. Binding checks (IP, User-Agent, TLS fingerprint) if enabled
  4. CSRF token match for state-changing requests
→ Success: Update last_access, extend idle TTL, attach session to request
→ Failure: Reject (401), clear client cookie, log security event
```

### Session Rotation on Privilege Change

**Critical**: On authentication success, role elevation, or MFA completion:
1. Destroy old session record (if any).
2. Generate new cryptographically random session ID.
3. Create new session record with updated privileges.
4. Return new Set-Cookie (overwrites old cookie).

This prevents **session fixation** and ensures post-authentication tokens are unguessable.

---

## 7. Important Terminology

- **Session Identifier (Session ID)** — A unique, opaque token issued by the server to identify a specific session record. Introduced: Chapter 25.
- **Session Fixation** — An attack where the attacker forces a known session ID on the victim before authentication; after the victim logs in, the attacker uses the same session ID to hijack the authenticated session. Introduced: Chapter 25.
- **Session Hijacking** — The act of stealing a valid session token (via network sniffing, XSS, Referer leakage, log exposure) and using it to impersonate the victim. Introduced: Chapter 25.
- **Idle Timeout** — Maximum period of inactivity after which a session is automatically invalidated (e.g., 15 minutes). Introduced: Chapter 25.
- **Absolute Timeout** — Maximum session lifetime regardless of activity, after which re-authentication is required (e.g., 8 hours). Introduced: Chapter 25.
- **Session Rotation** — The practice of issuing a new session ID and destroying the old one upon privilege change (login, role elevation, MFA completion). Introduced: Chapter 25.
- **Secure Cookie Attribute** — Cookie flag that ensures the cookie is only transmitted over HTTPS connections. Introduced: Chapter 25.
- **HttpOnly Cookie Attribute** — Cookie flag that prevents client-side JavaScript access (document.cookie), mitigating XSS-based token theft. Introduced: Chapter 25.
- **SameSite Cookie Attribute** — Cookie flag controlling cross-site request behavior: `Strict` (no cross-site), `Lax` (top-level navigations), `None` (cross-site with Secure). Introduced: Chapter 25.
- **Token Binding** — Cryptographic binding of a session token to a specific TLS connection or client certificate, preventing token replay on different connections. Introduced: Chapter 25.
- **Concurrent Session Control** — Limiting the number of active sessions per user and providing session revocation capabilities. Introduced: Chapter 25.

---

## 8. Relevant Protocols and Standards

- **RFC 6265bis** — *HTTP Cookie Standard* (cookie syntax, Secure, HttpOnly, SameSite, cookie prefixes `__Host-`, `__Secure-`).
- **RFC 7235** — *HTTP Authentication: Framework* (Bearer tokens, WWW-Authenticate).
- **RFC 7519** — *JSON Web Token (JWT)* (stateless session alternative; covered in Chapter 46).
- **OWASP Session Management Cheat Sheet** — Industry best practices for session ID generation, validation, expiration, and cookie configuration.
- **NIST SP 800-63B** — *Digital Identity Guidelines: Authentication and Lifecycle Management* (session requirements for authenticators).
- **PCI DSS v4.0 Requirement 8.2** — Session timeout limits (15 min idle, re-auth for sensitive actions).
- **ISO/IEC 27001 Annex A.9.4** — Use of privileged utility programs (session management controls).

---

## 9. Security Implications

### Weak Token Generation

Predictable session IDs enable **offline brute force** and **session prediction**. An attacker who observes a few tokens can infer the algorithm (e.g., timestamp + weak PRNG) and generate valid tokens for other users. **Impact**: Full account takeover without credentials.

**Mitigation**: Use CSPRNG only. Never use `Math.random()`, `rand()`, `Date.now()`, UUID v1/v4 without crypto, or custom algorithms.

### Session Fixation

If the application accepts a session ID from the client (via cookie, URL parameter, or header) and does not rotate it on login, an attacker can:
1. Obtain a valid session ID from the application (visit login page).
2. Trick victim into using that session ID (phishing link with `?sessionid=attacker_token`, or subdomain cookie injection).
3. Victim logs in → session now authenticated.
4. Attacker uses same session ID → full access.

**Mitigation**: Always rotate session ID on authentication (destroy old, create new). Never accept session IDs from URL parameters.

### Token Leakage / Hijacking

Session tokens leak via:
- **Referer header**: Token in URL (`/dashboard?session=xyz`) sent to third-party resources.
- **Logs**: Application/server logs recording full URLs or cookies.
- **Network sniffing**: Unencrypted HTTP (mitigated by TLS).
- **XSS**: `document.cookie` access when HttpOnly missing.
- **localStorage/sessionStorage**: Accessible to any script on origin (no HttpOnly equivalent).

**Mitigation**: Keep tokens out of URLs (use cookies only). Enforce Secure + HttpOnly + SameSite=Lax/Strict. Implement Content Security Policy (Chapter 37) to mitigate XSS impact. Use token binding for high-value sessions.

### Improper Expiration/Invalidation

Sessions without idle timeout remain valid indefinitely. Stolen tokens work forever. Logout that only clears client cookie leaves server session active. No concurrent session limits allow unlimited parallel access.

**Mitigation**: Enforce idle timeout (15–30 min) and absolute timeout (4–8 hours). Destroy server session on logout. Implement concurrent session limits with revocation UI.

### Insecure Storage/Transmission

Missing `Secure` → token sent over HTTP. Missing `HttpOnly` → XSS steals token. `SameSite=None` without `Secure` → CSRF and cross-site leakage. `localStorage` tokens accessible to any XSS.

**Mitigation**: Always set `Secure; HttpOnly; SameSite=Lax` (or `Strict` for high-security). Use `__Host-` prefix for additional guarantees. Avoid localStorage for session tokens.

---

## 10. Real-World Industry Context

- **GitHub (2018)**: Session fixation via subdomain cookie injection; fixed by rotation on login and `__Host-` prefix.
- **Slack (2019)**: Session tokens in URL parameters leaked via Referer; migrated to cookie-only with SameSite=Lax.
- **Parler (2021)**: No session invalidation on password change; compromised tokens remained valid after credential reset.
- **OWASP Top 10 2021**: A07:2021 – Identification and Authentication Failures includes session management flaws.
- **Framework defaults**: Express `express-session` (secure cookies off by default), Django `SESSION_COOKIE_SECURE=True` required in production, Spring Session `server.servlet.session.cookie.same-site=lax`, ASP.NET Core `Cookie.SameSite = SameSiteMode.Lax`.

**Enterprise baselines** (CIS, NIST, PCI):
- Session ID: 128+ bits entropy, CSPRNG.
- Idle timeout: ≤15 minutes for sensitive apps; ≤30 minutes general.
- Absolute timeout: ≤8 hours; ≤1 hour for privileged operations.
- Cookie attributes: Secure, HttpOnly, SameSite=Lax minimum.
- Rotation: Mandatory on authentication, privilege change, MFA completion.
- Logging: Session creation, rotation, invalidation events (no token values).
- Concurrent sessions: Limit (e.g., 5); user-visible session management dashboard.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
sequenceDiagram
    participant U as User (Browser)
    participant A as Application
    participant S as Session Store (Redis)
    participant L as Load Balancer / WAF

    Note over U,A: Initial Authentication
    U->>A: POST /api/v1/login {username, password}
    A->>A: Verify credentials (Argon2id)
    A->>S: DESTROY old session (if any)
    A->>A: Generate new session ID (crypto.randomBytes 32)
    A->>S: SET session:new_id {user_id, roles, created, last_access, idle_ttl=900, abs_ttl=28800}
    A-->>U: 200 OK\nSet-Cookie: session=new_id; Secure; HttpOnly; SameSite=Lax; Path=/; __Host-

    Note over U,A: Access Protected Resource
    U->>L: GET /dashboard Cookie: session=new_id
    L->>A: Forward request + cookie
    A->>S: GET session:new_id
    S-->>A: Session data (valid, not expired)
    A->>S: EXPIRE session:new_id 900 (refresh idle TTL)
    A-->>U: 200 OK (Dashboard HTML)

    Note over U,A: Logout
    U->>A: POST /api/v1/logout Cookie: session=new_id
    A->>S: DEL session:new_id
    A-->>U: 200 OK\nSet-Cookie: session=; Expires=Thu, 01 Jan 1970 00:00:00 GMT; Secure; HttpOnly; SameSite=Lax; Path=/

    Note over U,A: Session Fixation Attempt (Blocked)
    U->>A: GET /login?sessionid=attacker_token
    A->>A: Ignore sessionid parameter; no pre-session created
    A->>U: 200 OK (Login page, no Set-Cookie)
```

**Figure 25.2:** *Secure Session Lifecycle and Fixation Prevention (Sequence Diagram).* Illustrates the complete secure session lifecycle: initial authentication with credential verification, old session destruction, cryptographic session ID generation, session store creation with idle/absolute TTLs, and secure cookie issuance with `__Host-` prefix. Shows protected resource access with session validation and idle TTL refresh. Demonstrates logout with server-side session destruction and cookie clearing. Finally shows session fixation attempt blocked by ignoring client-supplied session IDs and not creating pre-authentication sessions. Participants: User (Browser), Application, Session Store (Redis), Load Balancer/WAF. Color coding: Authentication flow (blue), Resource access (green), Logout (orange), Fixation prevention (red).

```mermaid
flowchart TD
    subgraph "Session Security Decision Flow"
    A[Request Received] --> B{Session Cookie<br/>Present?}
    B -->|No| C[Anonymous Request\nNo Session Required]
    B -->|Yes| D[Extract Session ID]
    D --> E{Valid Format?\n(Base64url, 32+ bytes)}
    E -->|No| F[Reject: 401 Invalid Token\nLog Security Event]
    E -->|Yes| G[Lookup in Session Store]
    G --> H{Session Exists?}
    H -->|No| I[Reject: 401 Not Found\nClear Client Cookie]
    H -->|Yes| J{Expired?\nIdle > idle_ttl OR\nCreated > abs_ttl}
    J -->|Yes| K[Destroy Session\nReject: 401 Expired]
    J -->|No| L{Binding Checks\nEnabled?}
    L -->|Yes| M{IP / UA / TLS\nFingerprint Match?}
    M -->|No| N[Destroy Session\nReject: 401 Binding Failed\nLog Security Event]
    M -->|Yes| O[Valid Session]
    L -->|No| O
    O --> P[Update last_access\nRefresh Idle TTL]
    P --> Q[Attach Session to Request\nProceed to Handler]
    end

    subgraph "Privilege Change → Rotation"
    R[Auth Success /\nRole Elevation /\nMFA Complete] --> S[Destroy Current Session]
    S --> T[Generate New Crypto Token]
    T --> U[Create New Session Record\nwith Updated Privileges]
    U --> V[Issue New Set-Cookie\n__Host- Prefix]
    end

    style F fill:#f99,stroke:#c00
    style I fill:#f99,stroke:#c00
    style K fill:#f99,stroke:#c00
    style N fill:#f99,stroke:#c00
    style Q fill:#9f9,stroke:#060
    style V fill:#9f9,stroke:#060
```

**Figure 25.3:** *Session Validation and Rotation Decision Flow (Flowchart).* Shows the complete session validation decision tree: request receipt → cookie presence check → format validation → session store lookup → existence check → expiration checks (idle and absolute) → optional binding validation (IP, User-Agent, TLS fingerprint) → success with TTL refresh. Rejection paths (red) for invalid format, missing session, expiration, and binding failure all destroy the session and log security events. Separate privilege change rotation flow (green) shows mandatory session destruction, new cryptographic token generation, new session record creation with updated privileges, and new `__Host-` prefixed cookie issuance.

---

## 12. Source-Code Examples Where Appropriate

### Example 25.1: Secure Session Middleware (Node.js/Express with Redis)

```javascript
// File: middleware/session.js
// Secure session management for Express with Redis store
// Requires: npm install express-session connect-redis ioredis

const session = require('express-session');
const RedisStore = require('connect-redis').default;
const { createClient } = require('redis');
const crypto = require('crypto');

// Redis client with TLS for production
const redisClient = createClient({
  url: process.env.REDIS_URL || 'redis://localhost:6379',
  socket: {
    tls: process.env.NODE_ENV === 'production',
    rejectUnauthorized: process.env.NODE_ENV === 'production'
  }
});
redisClient.connect().catch(console.error);

const sessionStore = new RedisStore({
  client: redisClient,
  prefix: 'sess:',
  // TTL handled by session middleware options
});

function generateSessionId() {
  // 256 bits (32 bytes) cryptographically random, URL-safe base64
  return crypto.randomBytes(32).toString('base64url');
}

const sessionMiddleware = session({
  store: sessionStore,
  genid: generateSessionId,        // Custom CSPRNG generator
  name: '__Host-session',          // __Host- prefix: Secure, Path=/, no Domain
  secret: process.env.SESSION_SECRET, // 32+ byte random string for signing
  resave: false,                   // Don't save unmodified sessions
  saveUninitialized: false,        // Don't create sessions until needed
  rolling: true,                   // Refresh cookie/TTL on every response
  cookie: {
    secure: true,                  // HTTPS only (enforced by __Host-)
    httpOnly: true,                // No JavaScript access
    sameSite: 'lax',               // CSRF protection for top-level nav
    maxAge: 15 * 60 * 1000,        // 15 min idle (browser-side hint)
    path: '/'                      // Required for __Host-
  }
});

// Session validation helper (adds absolute timeout, binding checks)
async function validateSession(req, res, next) {
  if (!req.sessionID) return next(); // No session, continue anonymously

  const sessionData = await redisClient.hGetAll(`sess:${req.sessionID}`);
  if (!sessionData || Object.keys(sessionData).length === 0) {
    // Session not in store - clear cookie
    res.clearCookie('__Host-session', { path: '/', secure: true, httpOnly: true, sameSite: 'lax' });
    return res.status(401).json({ error: 'Session not found' });
  }

  const now = Math.floor(Date.now() / 1000);
  const created = parseInt(sessionData.created, 10);
  const lastAccess = parseInt(sessionData.last_access, 10);
  const idleTTL = parseInt(sessionData.idle_ttl, 10) || 900;
  const absTTL = parseInt(sessionData.abs_ttl, 10) || 28800;

  // Absolute timeout check
  if (now - created > absTTL) {
    await redisClient.del(`sess:${req.sessionID}`);
    res.clearCookie('__Host-session', { path: '/', secure: true, httpOnly: true, sameSite: 'lax' });
    return res.status(401).json({ error: 'Session expired (absolute timeout)' });
  }

  // Idle timeout check
  if (now - lastAccess > idleTTL) {
    await redisClient.del(`sess:${req.sessionID}`);
    res.clearCookie('__Host-session', { path: '/', secure: true, httpOnly: true, sameSite: 'lax' });
    return res.status(401).json({ error: 'Session expired (idle timeout)' });
  }

  // Optional: Binding checks (IP, User-Agent, TLS fingerprint)
  if (process.env.SESSION_BINDING === 'strict') {
    const clientIP = req.ip || req.connection.remoteAddress;
    const clientUA = req.get('User-Agent') || '';
    // In production, use TLS fingerprint (JA3) from reverse proxy header
    if (sessionData.bind_ip !== clientIP || sessionData.bind_ua !== clientUA) {
      await redisClient.del(`sess:${req.sessionID}`);
      res.clearCookie('__Host-session', { path: '/', secure: true, httpOnly: true, sameSite: 'lax' });
      // Log security event
      console.warn(`[SECURITY] Session binding mismatch: ${req.sessionID} IP=${clientIP} UA=${clientUA}`);
      return res.status(401).json({ error: 'Session binding validation failed' });
    }
  }

  // Update last_access and refresh Redis TTL
  await redisClient.hSet(`sess:${req.sessionID}`, {
    last_access: now.toString()
  });
  await redisClient.expire(`sess:${req.sessionID}`, idleTTL);

  // Attach session data to request
  req.session = {
    id: req.sessionID,
    userId: sessionData.user_id,
    roles: JSON.parse(sessionData.roles || '[]'),
    created: created,
    lastAccess: now
  };

  next();
}

async function rotateSession(req, res, newUserData) {
  // Called on login, role change, MFA completion
  const oldSessionId = req.sessionID;

  // Destroy old session
  if (oldSessionId) {
    await redisClient.del(`sess:${oldSessionId}`);
  }

  // Generate new session
  const newSessionId = generateSessionId();
  const now = Math.floor(Date.now() / 1000);

  await redisClient.hSet(`sess:${newSessionId}`, {
    user_id: newUserData.id,
    roles: JSON.stringify(newUserData.roles || []),
    created: now.toString(),
    last_access: now.toString(),
    idle_ttl: '900',
    abs_ttl: '28800',
    bind_ip: req.ip || req.connection.remoteAddress,
    bind_ua: req.get('User-Agent') || ''
  });
  await redisClient.expire(`sess:${newSessionId}`, 900);

  // Set new cookie (overwrites old)
  res.cookie('__Host-session', newSessionId, {
    secure: true,
    httpOnly: true,
    sameSite: 'lax',
    maxAge: 15 * 60 * 1000,
    path: '/'
  });

  req.sessionID = newSessionId;
  req.session = { id: newSessionId, ...newUserData, created: now, lastAccess: now };
}

module.exports = { sessionMiddleware, validateSession, rotateSession, redisClient };
```

### Example 25.2: Secure Session Configuration (Django)

```python
# File: settings/security.py
# Django session security settings (production)

import os

# Session engine: use cache (Redis) for performance and distributed sessions
SESSION_ENGINE = 'django.contrib.sessions.backends.cache'
SESSION_CACHE_ALIAS = 'default'

# Redis cache configuration (configured in CACHES setting)
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': os.environ.get('REDIS_URL', 'redis://localhost:6379/1'),
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'SOCKET_CONNECT_TIMEOUT': 5,
            'SOCKET_TIMEOUT': 5,
            'CONNECTION_POOL_KWARGS': {'max_connections': 50},
            'SSL': os.environ.get('REDIS_SSL', 'false').lower() == 'true',
        },
        'KEY_PREFIX': 'sess',
    }
}

# Session cookie security
SESSION_COOKIE_NAME = '__Host-session'  # __Host- prefix enforces Secure, Path=/, no Domain
SESSION_COOKIE_SECURE = True            # HTTPS only
SESSION_COOKIE_HTTPONLY = True          # No JavaScript access
SESSION_COOKIE_SAMESITE = 'Lax'         # CSRF protection
SESSION_COOKIE_PATH = '/'               # Required for __Host-
SESSION_COOKIE_AGE = 15 * 60            # 15 minutes idle timeout (browser hint)

# Server-side session expiration (enforced by middleware)
SESSION_EXPIRE_AT_BROWSER_CLOSE = False  # Use server-side TTL instead

# Custom session serializer for security (JSON, not pickle)
SESSION_SERIALIZER = 'django.contrib.sessions.serializers.JSONSerializer'

# Rotate session on authentication (handled by auth views)
# See: django.contrib.auth.views.LoginView uses rotate_token()
```

```python
# File: middleware/session_security.py
# Custom middleware for absolute timeout, binding checks, and rotation

import time
import json
from django.utils.deprecation import MiddlewareMixin
from django.conf import settings
from django.core.cache import cache
from django.http import JsonResponse

class SessionSecurityMiddleware(MiddlewareMixin):
    """
    Enforces:
    - Absolute session timeout (8 hours default)
    - Idle timeout (from SESSION_COOKIE_AGE)
    - Optional binding checks (IP, User-Agent)
    - Session rotation on privilege change
    """
    
    ABSOLUTE_TIMEOUT = getattr(settings, 'SESSION_ABSOLUTE_TIMEOUT', 8 * 3600)  # 8 hours
    IDLE_TIMEOUT = getattr(settings, 'SESSION_COOKIE_AGE', 15 * 60)  # 15 minutes
    BINDING_ENABLED = getattr(settings, 'SESSION_BINDING', False)
    
    def process_request(self, request):
        session_key = request.COOKIES.get(settings.SESSION_COOKIE_NAME)
        if not session_key:
            return None  # Anonymous request
        
        # Load session from cache
        session_data = cache.get(f"{settings.CACHES['default']['KEY_PREFIX']}:{session_key}")
        if not session_data:
            # Session not found - clear cookie
            response = JsonResponse({'error': 'Session not found'}, status=401)
            self._clear_session_cookie(response)
            return response
        
        now = int(time.time())
        created = session_data.get('created', now)
        last_access = session_data.get('last_access', now)
        
        # Absolute timeout
        if now - created > self.ABSOLUTE_TIMEOUT:
            cache.delete(f"{settings.CACHES['default']['KEY_PREFIX']}:{session_key}")
            response = JsonResponse({'error': 'Session expired (absolute timeout)'}, status=401)
            self._clear_session_cookie(response)
            return response
        
        # Idle timeout
        if now - last_access > self.IDLE_TIMEOUT:
            cache.delete(f"{settings.CACHES['default']['KEY_PREFIX']}:{session_key}")
            response = JsonResponse({'error': 'Session expired (idle timeout)'}, status=401)
            self._clear_session_cookie(response)
            return response
        
        # Binding checks
        if self.BINDING_ENABLED:
            client_ip = self._get_client_ip(request)
            client_ua = request.META.get('HTTP_USER_AGENT', '')
            if session_data.get('bind_ip') != client_ip or session_data.get('bind_ua') != client_ua:
                cache.delete(f"{settings.CACHES['default']['KEY_PREFIX']}:{session_key}")
                response = JsonResponse({'error': 'Session binding validation failed'}, status=401)
                self._clear_session_cookie(response)
                # Log security event
                import logging
                logging.warning(f'Session binding mismatch: {session_key} IP={client_ip}')
                return response
        
        # Update last_access and refresh TTL
        session_data['last_access'] = now
        cache.set(
            f"{settings.CACHES['default']['KEY_PREFIX']}:{session_key}",
            session_data,
            timeout=self.IDLE_TIMEOUT
        )
        
        # Attach to request
        request.session_data = session_data
        return None
    
    def _clear_session_cookie(self, response):
        response.delete_cookie(
            settings.SESSION_COOKIE_NAME,
            path=settings.SESSION_COOKIE_PATH,
            samesite=settings.SESSION_COOKIE_SAMESITE,
            secure=settings.SESSION_COOKIE_SECURE,
            httponly=settings.SESSION_COOKIE_HTTPONLY
        )
    
    def _get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR', '')


def rotate_session(request, user):
    """
    Call on login, role change, MFA completion.
    Destroys old session, creates new one with updated privileges.
    """
    from django.contrib.sessions.backends.cache import SessionStore
    
    # Delete old session
    old_key = request.COOKIES.get(settings.SESSION_COOKIE_NAME)
    if old_key:
        cache.delete(f"{settings.CACHES['default']['KEY_PREFIX']}:{old_key}")
    
    # Create new session
    session = SessionStore()
    session['user_id'] = user.id
    session['roles'] = [g.name for g in user.groups.all()]
    session['created'] = int(time.time())
    session['last_access'] = int(time.time())
    session['bind_ip'] = SessionSecurityMiddleware._get_client_ip(None, request)
    session['bind_ua'] = request.META.get('HTTP_USER_AGENT', '')
    session.save()
    
    # Set new cookie on response (caller must attach to response)
    return session.session_key
```

### Example 25.3: Session Security Headers and Cookie Validation (Go/Chi)

```go
// File: middleware/session.go
// Secure session management for Go with Chi router and Redis

package middleware

import (
	"context"
	"crypto/rand"
	"encoding/base64"
	"fmt"
	"net/http"
	"strings"
	"time"

	"github.com/go-chi/chi/v5/middleware"
	"github.com/redis/go-redis/v9"
)

const (
	SessionCookieName = "__Host-session"
	SessionPrefix     = "sess:"
	IdleTimeout       = 15 * time.Minute
	AbsoluteTimeout   = 8 * time.Hour
	SessionIDBytes    = 32 // 256 bits
)

type SessionData struct {
	UserID    string    `json:"user_id"`
	Roles     []string  `json:"roles"`
	Created   int64     `json:"created"`
	LastAccess int64    `json:"last_access"`
	BindIP    string    `json:"bind_ip,omitempty"`
	BindUA    string    `json:"bind_ua,omitempty"`
}

type SessionManager struct {
	redis     *redis.Client
	binding   bool
	cookiePath string
}

func NewSessionManager(redisAddr string, binding bool) (*SessionManager, error) {
	client := redis.NewClient(&redis.Options{
		Addr: redisAddr,
		TLSConfig: nil, // Configure for production
	})
	
	// Test connection
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancel()
	if err := client.Ping(ctx).Err(); err != nil {
		return nil, fmt.Errorf("redis connection failed: %w", err)
	}
	
	return &SessionManager{
		redis:      client,
		binding:    binding,
		cookiePath: "/",
	}, nil
}

func (sm *SessionManager) GenerateSessionID() (string, error) {
	b := make([]byte, SessionIDBytes)
	if _, err := rand.Read(b); err != nil {
		return "", err
	}
	// URL-safe base64 (no padding)
	return base64.RawURLEncoding.EncodeToString(b), nil
}

func (sm *SessionManager) CreateSession(ctx context.Context, userID string, roles []string, req *http.Request) (string, error) {
	sessionID, err := sm.GenerateSessionID()
	if err != nil {
		return "", err
	}
	
	now := time.Now().Unix()
	data := SessionData{
		UserID:     userID,
		Roles:      roles,
		Created:    now,
		LastAccess: now,
	}
	
	if sm.binding {
		data.BindIP = getClientIP(req)
		data.BindUA = req.UserAgent()
	}
	
	// Store in Redis with idle TTL
	key := SessionPrefix + sessionID
	if err := sm.redis.Set(ctx, key, data, IdleTimeout).Err(); err != nil {
		return "", err
	}
	
	return sessionID, nil
}

func (sm *SessionManager) ValidateSession(ctx context.Context, sessionID string, req *http.Request) (*SessionData, error) {
	key := SessionPrefix + sessionID
	
	var data SessionData
	err := sm.redis.Get(ctx, key).Scan(&data)
	if err == redis.Nil {
		return nil, fmt.Errorf("session not found")
	}
	if err != nil {
		return nil, err
	}
	
	now := time.Now().Unix()
	
	// Absolute timeout
	if now-data.Created > int64(AbsoluteTimeout.Seconds()) {
		sm.redis.Del(ctx, key)
		return nil, fmt.Errorf("session expired (absolute timeout)")
	}
	
	// Idle timeout
	if now-data.LastAccess > int64(IdleTimeout.Seconds()) {
		sm.redis.Del(ctx, key)
		return nil, fmt.Errorf("session expired (idle timeout)")
	}
	
	// Binding checks
	if sm.binding {
		clientIP := getClientIP(req)
		clientUA := req.UserAgent()
		if data.BindIP != clientIP || data.BindUA != clientUA {
			sm.redis.Del(ctx, key)
			return nil, fmt.Errorf("session binding validation failed")
		}
	}
	
	// Update last_access and refresh TTL
	data.LastAccess = now
	if err := sm.redis.Set(ctx, key, data, IdleTimeout).Err(); err != nil {
		return nil, err
	}
	
	return &data, nil
}

func (sm *SessionManager) DestroySession(ctx context.Context, sessionID string) error {
	key := SessionPrefix + sessionID
	return sm.redis.Del(ctx, key).Err()
}

func (sm *SessionManager) RotateSession(ctx context.Context, oldSessionID, userID string, roles []string, req *http.Request) (string, error) {
	// Destroy old
	if oldSessionID != "" {
		sm.DestroySession(ctx, oldSessionID)
	}
	// Create new
	return sm.CreateSession(ctx, userID, roles, req)
}

// Cookie helpers
func (sm *SessionManager) SetSessionCookie(w http.ResponseWriter, sessionID string) {
	cookie := &http.Cookie{
		Name:     SessionCookieName,
		Value:    sessionID,
		Path:     sm.cookiePath,
		Secure:   true,
		HttpOnly: true,
		SameSite: http.SameSiteLaxMode,
		MaxAge:   int(IdleTimeout.Seconds()),
	}
	http.SetCookie(w, cookie)
}

func (sm *SessionManager) ClearSessionCookie(w http.ResponseWriter) {
	cookie := &http.Cookie{
		Name:     SessionCookieName,
		Value:    "",
		Path:     sm.cookiePath,
		Secure:   true,
		HttpOnly: true,
		SameSite: http.SameSiteLaxMode,
		MaxAge:   -1,
		Expires:  time.Unix(0, 0),
	}
	http.SetCookie(w, cookie)
}

func getClientIP(req *http.Request) string {
	// Check X-Forwarded-For (from trusted proxy only)
	if xff := req.Header.Get("X-Forwarded-For"); xff != "" {
		parts := strings.Split(xff, ",")
		return strings.TrimSpace(parts[0])
	}
	if xri := req.Header.Get("X-Real-IP"); xri != "" {
		return xri
	}
	// Fallback to RemoteAddr
	ip := req.RemoteAddr
	if idx := strings.LastIndex(ip, ":"); idx != -1 {
		ip = ip[:idx]
	}
	return ip
}

// SessionMiddleware validates session on each request
func (sm *SessionManager) SessionMiddleware(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		cookie, err := r.Cookie(SessionCookieName)
		if err != nil {
			// No session cookie - continue anonymously
			next.ServeHTTP(w, r)
			return
		}
		
		ctx := r.Context()
		data, err := sm.ValidateSession(ctx, cookie.Value, r)
		if err != nil {
			// Invalid/expired session - clear cookie and return 401
			sm.ClearSessionCookie(w)
			http.Error(w, "Unauthorized: "+err.Error(), http.StatusUnauthorized)
			return
		}
		
		// Attach session data to context
		ctx = context.WithValue(ctx, "session", data)
		ctx = context.WithValue(ctx, "session_id", cookie.Value)
		next.ServeHTTP(w, r.WithContext(ctx))
	})
}
```

### Example 25.4: Concurrent Session Limiting and Revocation (Redis Lua Script)

```lua
-- File: scripts/session_limit.lua
-- Atomic concurrent session limiting and revocation using Redis Lua scripting
-- Call from application: redis.eval(script, 1, user_key, max_sessions, new_session_id, ttl)

-- KEYS[1] = user_sessions:{user_id} (sorted set: session_id -> created_timestamp)
-- ARGV[1] = max_sessions (e.g., 5)
-- ARGV[2] = new_session_id
-- ARGV[3] = created_timestamp (unix seconds)
-- ARGV[4] = idle_ttl_seconds (for session key TTL)

local user_key = KEYS[1]
local max_sessions = tonumber(ARGV[1])
local new_session_id = ARGV[2]
local created_ts = tonumber(ARGV[3])
local idle_ttl = tonumber(ARGV[4])

-- Add new session to user's sorted set
redis.call('ZADD', user_key, created_ts, new_session_id)

-- Get count
local count = redis.call('ZCARD', user_key)

-- If over limit, remove oldest sessions (lowest score)
if count > max_sessions then
    local excess = count - max_sessions
    local oldest = redis.call('ZRANGE', user_key, 0, excess - 1)
    -- Delete session data for revoked sessions
    for _, session_id in ipairs(oldest) do
        redis.call('DEL', 'sess:' .. session_id)
    end
    -- Remove from user's session set
    redis.call('ZREM', user_key, unpack(oldest))
end

-- Set expiry on user's session index (e.g., absolute timeout + buffer)
redis.call('EXPIRE', user_key, 8 * 3600 + 3600)

return {new_session_id, count}
```

```javascript
// File: utils/sessionLimit.js
// Node.js wrapper for concurrent session limiting

const redis = require('redis');

const LIMIT_SCRIPT = `
-- (Lua script from above)
`;

async function enforceSessionLimit(redisClient, userId, newSessionId, maxSessions = 5) {
  const userKey = `user_sessions:${userId}`;
  const now = Math.floor(Date.now() / 1000);
  const idleTTL = 900; // 15 minutes
  
  const script = redisClient.defineCommand('enforcelimit', {
    numberOfKeys: 1,
    lua: LIMIT_SCRIPT
  });
  
  const result = await redisClient.enforcelimit(
    userKey,
    maxSessions.toString(),
    newSessionId,
    now.toString(),
    idleTTL.toString()
  );
  
  return {
    sessionId: result[0],
    activeCount: parseInt(result[1], 10)
  };
}

async function revokeAllSessions(redisClient, userId) {
  const userKey = `user_sessions:${userId}`;
  const sessionIds = await redisClient.zRange(userKey, 0, -1);
  
  if (sessionIds.length > 0) {
    const keys = sessionIds.map(id => `sess:${id}`);
    keys.push(userKey);
    await redisClient.del(keys);
  }
}

async function revokeSession(redisClient, userId, sessionId) {
  const userKey = `user_sessions:${userId}`;
  await redisClient.zRem(userKey, sessionId);
  await redisClient.del(`sess:${sessionId}`);
}

module.exports = { enforceSessionLimit, revokeAllSessions, revokeSession };
```

### Example 25.5: Secure Logout and Session Invalidation (Express Route)

```javascript
// File: routes/auth.js
// Secure logout with server-side session destruction and cookie clearing

const express = require('express');
const router = express.Router();
const { redisClient } = require('../middleware/session');

// POST /api/v1/logout
router.post('/logout', async (req, res) => {
  const sessionId = req.sessionID;
  
  if (sessionId) {
    // Destroy server-side session
    await redisClient.del(`sess:${sessionId}`);
    
    // Remove from user's session index
    if (req.session?.userId) {
      await redisClient.zRem(`user_sessions:${req.session.userId}`, sessionId);
    }
  }
  
  // Clear client cookie with same attributes as creation
  res.clearCookie('__Host-session', {
    path: '/',
    secure: true,
    httpOnly: true,
    sameSite: 'lax'
  });
  
  // Security logging
  console.info(`[AUTH] Logout: session=${sessionId} user=${req.session?.userId} ip=${req.ip}`);
  
  res.json({ success: true, message: 'Logged out successfully' });
});

// POST /api/v1/logout-all (revoke all user sessions)
router.post('/logout-all', async (req, res) => {
  if (!req.session?.userId) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  
  const userId = req.session.userId;
  const currentSessionId = req.sessionID;
  
  // Get all session IDs for user
  const sessionIds = await redisClient.zRange(`user_sessions:${userId}`, 0, -1);
  
  // Destroy all session data
  if (sessionIds.length > 0) {
    const keys = sessionIds.map(id => `sess:${id}`);
    await redisClient.del(keys);
  }
  
  // Clear user's session index
  await redisClient.del(`user_sessions:${userId}`);
  
  // Clear current cookie
  res.clearCookie('__Host-session', {
    path: '/',
    secure: true,
    httpOnly: true,
    sameSite: 'lax'
  });
  
  console.info(`[AUTH] Logout all: user=${userId} sessions_revoked=${sessionIds.length} ip=${req.ip}`);
  
  res.json({ 
    success: true, 
    message: 'All sessions revoked',
    revokedCount: sessionIds.length
  });
});

// GET /api/v1/sessions (list active sessions for current user)
router.get('/sessions', async (req, res) => {
  if (!req.session?.userId) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  
  const userId = req.session.userId;
  const currentSessionId = req.sessionID;
  
  const sessionIds = await redisClient.zRange(`user_sessions:${userId}`, 0, -1);
  
  const sessions = [];
  for (const sessionId of sessionIds) {
    const data = await redisClient.hGetAll(`sess:${sessionId}`);
    if (Object.keys(data).length > 0) {
      sessions.push({
        id: sessionId,
        current: sessionId === currentSessionId,
        created: new Date(parseInt(data.created) * 1000).toISOString(),
        lastAccess: new Date(parseInt(data.last_access) * 1000).toISOString(),
        ip: data.bind_ip,
        userAgent: data.bind_ua
      });
    }
  }
  
  res.json({ sessions });
});

// DELETE /api/v1/sessions/:sessionId (revoke specific session)
router.delete('/sessions/:sessionId', async (req, res) => {
  if (!req.session?.userId) {
    return res.status(401).json({ error: 'Not authenticated' });
  }
  
  const userId = req.session.userId;
  const targetSessionId = req.params.sessionId;
  
  // Verify ownership
  const isOwn = await redisClient.zScore(`user_sessions:${userId}`, targetSessionId);
  if (isOwn === null) {
    return res.status(404).json({ error: 'Session not found' });
  }
  
  // Prevent self-revocation via this endpoint (use /logout instead)
  if (targetSessionId === req.sessionID) {
    return res.status(400).json({ error: 'Use /logout to end current session' });
  }
  
  await redisClient.zRem(`user_sessions:${userId}`, targetSessionId);
  await redisClient.del(`sess:${targetSessionId}`);
  
  console.info(`[AUTH] Session revoked: user=${userId} target=${targetSessionId} by=${req.sessionID}`);
  
  res.json({ success: true, message: 'Session revoked' });
});

module.exports = router;
```

---

## 13. Defensive Tool Installation and Configuration

### Redis Session Store (Ubuntu/Debian/Kali)

```bash
# Install Redis with TLS support
sudo apt update && sudo apt install -y redis-server

# Configure Redis for session store (append to redis.conf)
sudo tee -a /etc/redis/redis.conf << 'EOF'

# Session store optimizations
maxmemory 256mb
maxmemory-policy allkeys-lru
save ""  # Disable RDB persistence for session data (volatile)
appendonly no

# Network
bind 127.0.0.1 ::1
port 6379
timeout 300
tcp-keepalive 60

# Security
requirepass "$(openssl rand -base64 32)"  # Set strong password
# For TLS (production):
# tls-port 6380
# tls-cert-file /etc/redis/tls/redis.crt
# tls-key-file /etc/redis/tls/redis.key
# tls-ca-cert-file /etc/redis/tls/ca.crt
# tls-auth-clients no
EOF

# Restart Redis
sudo systemctl restart redis-server
sudo systemctl enable redis-server

# Verify
redis-cli -a "$(grep requirepass /etc/redis/redis.conf | cut -d' ' -f2)" ping
# Should return PONG
```

### Redis Session Store (Windows via WSL2/Docker)

```bash
# Docker-based Redis (recommended for Windows)
docker run -d \
  --name redis-session \
  -p 127.0.0.1:6379:6379 \
  -v redis-session-data:/data \
  redis:7-alpine \
  redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru --save "" --appendonly no --requirepass "$(openssl rand -base64 32)"

# Get password
docker exec redis-session grep requirepass /usr/local/etc/redis/redis.conf

# Test
docker exec -it redis-session redis-cli -a "<password>" ping
```

### OWASP ZAP Session Analysis (Cross-platform)

```bash
# Install ZAP (Chapter 54)
# Windows (winget)
winget install -e --id OWASP.ZAP

# Linux
sudo apt update && sudo apt install -y zaproxy

# macOS
brew install --cask owasp-zap

# Session analysis script (run against LOCAL test app only)
cat > zap-session-scan.py << 'EOF'
#!/usr/bin/env python3
# ZAP session management scan for local testing only
# Usage: python3 zap-session-scan.py http://localhost:3000

import sys
import time
from zapv2 import ZAPv2

if len(sys.argv) != 2:
    print(f"Usage: {sys.argv[0]} <target-url>")
    sys.exit(1)

target = sys.argv[1]
zap = ZAPv2(apikey='local-test-only', proxies={'http': 'http://127.0.0.1:8080', 'https': 'http://127.0.0.1:8080'})

print(f"[+] Starting ZAP session scan against {target}")

# Spider to discover endpoints
print("[+] Spidering...")
spider_id = zap.spider.scan(target)
while int(zap.spider.status(spider_id)) < 100:
    time.sleep(2)

# Active scan with session management rules
print("[+] Active scanning...")
scan_id = zap.ascan.scan(target)
while int(zap.ascan.status(scan_id)) < 100:
    time.sleep(5)

# Check for session-related alerts
alerts = zap.core.alerts(baseurl=target)
session_alerts = [a for a in alerts if any(kw in a['alert'].lower() for kw in 
    ['session', 'cookie', 'authentication', 'csrf', 'httponly', 'secure', 'samesite'])]

print(f"\n[+] Found {len(session_alerts)} session-related alerts:")
for alert in session_alerts:
    print(f"  - {alert['risk']}: {alert['alert']} ({alert['url']})")
    print(f"    {alert['description'][:200]}...")

# Generate report
report = zap.core.htmlreport()
with open('zap-session-report.html', 'w') as f:
    f.write(report)
print("\n[+] Report saved to zap-session-report.html")
EOF

chmod +x zap-session-scan.py
# Run against LOCAL test application only
# python3 zap-session-scan.py http://localhost:3000
```

### Cookie Security Linter (Node.js)

```bash
# Install cookie security checker
npm install -g cookie-security-linter

# Or use as library in project
npm install cookie-security-linter --save-dev
```

```javascript
// File: scripts/check-cookies.js
// Cookie security validation for local testing

const { checkCookies } = require('cookie-security-linter');
const http = require('http');

async function checkTargetCookies(url) {
  return new Promise((resolve, reject) => {
    http.get(url, (res) => {
      const cookies = res.headers['set-cookie'] || [];
      const results = checkCookies(cookies, { url });
      
      console.log(`\nCookie Security Analysis for ${url}:`);
      results.forEach(r => {
        const status = r.secure ? '✓' : '✗';
        console.log(`  ${status} ${r.name}: Secure=${r.secure} HttpOnly=${r.httpOnly} SameSite=${r.sameSite} Path=${r.path} Domain=${r.domain}`);
        if (r.issues.length > 0) {
          r.issues.forEach(issue => console.log(`      Issue: ${issue}`));
        }
      });
      resolve(results);
    }).on('error', reject);
  });
}

// Usage: node check-cookies.js http://localhost:3000
checkTargetCookies(process.argv[2] || 'http://localhost:3000');
```

---

## 14. Safe Practical Exercises

### Exercise 25.1: Session Token Entropy Analysis
1. Create a test application (Node.js/Express or Python/Flask) that generates session tokens using three methods:
   - `Math.random()` / `random.random()` (insecure)
   - `crypto.randomBytes(16).toString('hex')` / `secrets.token_hex(16)` (128-bit secure)
   - `crypto.randomBytes(32).toString('base64url')` / `secrets.token_urlsafe(32)` (256-bit secure)
2. Generate 10,000 tokens from each method.
3. Analyze entropy using `ent` tool: `ent -b tokens.bin`
4. Observe: Insecure method shows patterns/low entropy; secure methods show ~1.0 entropy/bit.
5. **Expected**: Only CSPRNG methods pass entropy test; document why `Math.random()` fails.

### Exercise 25.2: Session Fixation Vulnerability and Fix
1. Deploy a vulnerable app (Docker) that accepts `sessionid` URL parameter and uses it without rotation:
   ```dockerfile
   # Dockerfile.vuln
   FROM node:20-alpine
   WORKDIR /app
   COPY vuln-server.js .
   EXPOSE 3000
   CMD ["node", "vuln-server.js"]
   ```
2. Test fixation: 
   - Attacker visits `/login?sessionid=ATTACKER_TOKEN` → gets Set-Cookie with that token.
   - Victim clicks attacker's link, logs in.
   - Attacker uses `ATTACKER_TOKEN` → accesses victim's account.
3. Apply fix: Modify to ignore client-supplied session ID, rotate on login (destroy old, generate new).
4. Re-test: Fixation attempt fails; new cryptographic token issued on login.
5. **Expected**: Vulnerable version allows fixation; fixed version blocks it with rotation.

### Exercise 25.3: Cookie Attribute Verification
1. Run a test server with various cookie configurations:
   - Insecure: `Set-Cookie: session=abc; Path=/`
   - Secure only: `Set-Cookie: session=abc; Secure; Path=/`
   - Secure + HttpOnly: `Set-Cookie: session=abc; Secure; HttpOnly; Path=/`
   - Full: `Set-Cookie: __Host-session=abc; Secure; HttpOnly; SameSite=Lax; Path=/`
2. Use browser DevTools (Application → Cookies) and `curl -I` to inspect.
3. Test cross-site request behavior with SameSite variations (Lax vs Strict vs None).
4. Verify `__Host-` prefix enforcement (requires Secure, Path=/, no Domain).
5. **Expected**: Only full configuration with `__Host-` prefix passes all security checks.

### Exercise 25.4: Session Expiration and Rotation Testing
1. Configure test app with:
   - Idle timeout: 1 minute (for testing)
   - Absolute timeout: 5 minutes
   - Rotation on login/role change
2. Login → wait 70 seconds → request protected resource → should get 401 (idle timeout).
3. Login → wait 6 minutes → request → should get 401 (absolute timeout).
4. Login → elevate role (admin) → verify new session ID issued, old destroyed.
5. Logout → verify server session destroyed, cookie cleared.
6. **Expected**: All timeout and rotation behaviors work correctly; no stale sessions persist.

### Exercise 25.5: Concurrent Session Limiting and Revocation
1. Implement concurrent session limit (max 3) using Redis sorted sets (Example 25.4).
2. Login from 4 different browser profiles / containers → 4th login should revoke oldest.
3. Use `/api/v1/sessions` endpoint to list active sessions.
4. Revoke a specific session via `/api/v1/sessions/:id` → verify it's destroyed.
5. Use `/api/v1/logout-all` → verify all sessions destroyed.
6. **Expected**: Limit enforced; revocation works; user visibility into active sessions.

---

## 15. Expected Results

- **Exercise 25.1**: CSPRNG-generated tokens (128-bit and 256-bit) show entropy ≈1.0; `Math.random()` tokens show significant bias and predictable patterns.
- **Exercise 25.2**: Vulnerable app allows session fixation via URL parameter; fixed app ignores client-supplied IDs, rotates on authentication, and issues new cryptographic tokens.
- **Exercise 25.3**: Only cookies with `Secure; HttpOnly; SameSite=Lax; Path=/` and `__Host-` prefix meet all security requirements; missing attributes fail verification.
- **Exercise 25.4**: Idle timeout (1 min) and absolute timeout (5 min) correctly invalidate sessions; rotation on privilege change issues new session ID and destroys old; logout destroys server session and clears cookie.
- **Exercise 25.5**: Concurrent session limit (3) enforced via Redis Lua script; oldest session revoked on 4th login; manual revocation and logout-all work correctly; session listing shows accurate state.

---

## 16. Common Mistakes

- **Using `Math.random()` or `Date.now()` for session IDs**: Predictable; always use CSPRNG (`crypto.randomBytes`, `secrets.token_urlsafe`, `os.urandom`).
- **Accepting session IDs from URL parameters or headers**: Enables fixation; only accept from cookie (or Authorization header for Bearer tokens).
- **Failing to rotate session ID on authentication**: Allows fixation; destroy old session, generate new ID on every login, role change, MFA completion.
- **Missing `Secure` attribute on cookies**: Tokens transmitted over HTTP; always set `Secure` (enforced by `__Host-` prefix).
- **Missing `HttpOnly` attribute**: XSS can steal tokens via `document.cookie`; always set `HttpOnly`.
- **Using `SameSite=None` without `Secure`**: Invalid combination; `None` requires `Secure`. Prefer `Lax` or `Strict`.
- **Storing session tokens in `localStorage`/`sessionStorage`**: Accessible to XSS; no HttpOnly equivalent. Use cookies only.
- **No idle timeout**: Stolen tokens valid indefinitely; enforce 15–30 minute idle timeout server-side.
- **No absolute timeout**: Sessions never force re-authentication; enforce 4–8 hour absolute timeout.
- **Logout only clears client cookie**: Server session remains active; always destroy server-side session record on logout.
- **No concurrent session limits**: Unlimited parallel sessions; implement limits with user-facing revocation UI.
- **Logging session IDs in plaintext**: Logs become token theft vectors; never log session IDs, use hashed references if needed.
- **Binding to IP only**: Breaks mobile/roaming users; use binding as optional signal, not hard requirement, or use token binding (TLS).

---

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `Session cookie not set` | Missing `Secure` on HTTP, or `__Host-` prefix requirements not met | Use HTTPS (localhost: `mkcert` for local TLS); ensure `Path=/`, no `Domain`, `Secure=true` |
| `Cookie blocked by browser` | `SameSite=None` without `Secure`, or `__Host-` on non-HTTPS | Use `SameSite=Lax` for same-site; `None` only with `Secure`; `__Host-` requires HTTPS |
| `Session lost on every request` | `resave: false` + `saveUninitialized: false` but session not modified | Ensure session data is written (`req.session.x = y`); check Redis connectivity |
| `Redis connection refused` | Redis not running, wrong port, auth failed | `systemctl status redis` / `docker ps`; check `redis.conf` bind/port/password |
| `Idle timeout not working` | TTL not refreshed on each request (`rolling: true` missing) | Set `rolling: true` in session options; verify Redis `EXPIRE` called on access |
| `Absolute timeout not enforced` | Only cookie `maxAge` set (client-side), no server-side check | Implement server-side `created` timestamp check in validation middleware |
| `Session fixation still works` | Application reads `sessionid` from query/body and uses it | Remove all client-supplied session ID handling; always generate server-side |
| `Concurrent sessions not limited` | Lua script not atomic, or user session index not updated | Use Redis Lua script (Example 25.4) for atomic check-and-add; update index on create/destroy |
| `Logout doesn't work` | Only `res.clearCookie()` called, server session not destroyed | Call `redisClient.del(`sess:${sessionId}`)` and remove from user session index |

---

## 18. Defensive Implementation

- **Session Token Generation Policy**: Mandate CSPRNG (Node: `crypto.randomBytes(32)`, Python: `secrets.token_urlsafe(32)`, Go: `crypto/rand.Read`, Java: `SecureRandom`). Ban `Math.random`, `Random`, `uuid.v4()` without crypto.
- **Cookie Configuration Baseline**: `__Host-` prefix + `Secure` + `HttpOnly` + `SameSite=Lax` (or `Strict` for high-security) + `Path=/`. No `Domain` attribute. Enforce via linting/CI.
- **Server-Side Session Store**: Redis with TTL (idle + absolute). Cluster mode for HA. TLS for Redis connections in production. Password/ACL authentication.
- **Session Rotation Enforcement**: Middleware/filters that destroy old session and issue new on: successful authentication, privilege elevation, MFA completion, password change, security setting change.
- **Expiration Enforcement**: Dual TTL — idle (15–30 min) refreshed on each request; absolute (4–8 hours) fixed at creation. Both enforced server-side.
- **Concurrent Session Control**: Per-user sorted set in Redis (session_id → created_ts). Atomic limit enforcement via Lua script. User-facing session dashboard with revocation.
- **Binding/Token Binding**: Optional IP/User-Agent binding (configurable). For high-value: TLS token binding (RFC 8471) or mTLS client certificates.
- **Security Logging**: Structured logs for session create, rotate, destroy, expire, binding failure, limit exceeded. Never log session IDs — use truncated hash (first 8 chars) for correlation.
- **CSP and XSS Mitigation**: Deploy strict CSP (Chapter 37) to reduce XSS impact on session cookies. `HttpOnly` is primary defense; CSP is defense-in-depth.
- **Automated Verification**: CI pipeline checks: cookie attributes on all Set-Cookie headers, session rotation on auth endpoints, expiration enforcement, no session IDs in URLs/logs.

---

## 19. Remediation Techniques

If a session management vulnerability is discovered in production:

1. **Immediate Containment**:
   - Invalidate all active sessions: `FLUSHDB` on session Redis namespace (or mass `DEL` via `SCAN`).
   - Force re-authentication for all users.
   - Rotate session signing secret (`SESSION_SECRET`).
   - Deploy emergency patch for root cause (rotation, expiration, cookie attributes).

2. **Forensic Preservation**:
   - Snapshot session store before invalidation (`BGSAVE` or Redis replication).
   - Export session access logs (last 30 days) for anomaly analysis.
   - Identify compromised accounts via unusual session patterns (geo-velocity, concurrent count, binding failures).

3. **Root Cause Remediation**:
   - Fix token generation (replace with CSPRNG).
   - Add session rotation on all privilege changes.
   - Enforce cookie attributes via middleware/framework config.
   - Implement server-side idle/absolute expiration.
   - Add concurrent session limits with revocation UI.

4. **Verification**:
   - Run automated session security test suite (Exercise 25.1–25.5).
   - Penetration test session management in staging.
   - Code review all session-related middleware.

5. **User Notification** (if compromise confirmed):
   - Notify affected users per breach notification laws.
   - Recommend password reset and MFA enrollment.
   - Provide session history for review.

---

## 20. Security Verification

```bash
#!/usr/bin/env bash
# File: scripts/verify-session-security.sh
# Session security verification for local test application
# Usage: ./verify-session-security.sh http://localhost:3000

set -euo pipefail

TARGET="${1:-http://localhost:3000}"
COOKIE_JAR="/tmp/session-verify-cookies.txt"
PASS=0
FAIL=0

check() {
    local name="$1"
    local condition="$2"
    if eval "$condition"; then
        echo "  [PASS] $name"
        ((PASS++))
    else
        echo "  [FAIL] $name"
        ((FAIL++))
    fi
}

echo "=== Session Security Verification for $TARGET ==="
echo

# 1. Login and capture cookie
echo "[1] Testing login and cookie attributes..."
LOGIN_RESPONSE=$(curl -s -i -c "$COOKIE_JAR" -X POST "$TARGET/api/v1/login" \
  -H "Content-Type: application/json" \
  -d '{"username":"testuser","password":"TestPass123!"}')

# Extract Set-Cookie header
SET_COOKIE=$(echo "$LOGIN_RESPONSE" | grep -i '^set-cookie:' | head -1 | sed 's/^set-cookie: //i')
echo "    Set-Cookie: $SET_COOKIE"

check "Cookie has Secure attribute" 'echo "$SET_COOKIE" | grep -qi "secure"'
check "Cookie has HttpOnly attribute" 'echo "$SET_COOKIE" | grep -qi "httponly"'
check "Cookie has SameSite=Lax or Strict" 'echo "$SET_COOKIE" | grep -qi "samesite=lax\|samesite=strict"'
check "Cookie uses __Host- prefix" 'echo "$SET_COOKIE" | grep -q "^__Host-"'
check "Cookie Path=/" 'echo "$SET_COOKIE" | grep -qi "path=/"'
check "Cookie has no Domain attribute" '! echo "$SET_COOKIE" | grep -qi "domain="'

# 2. Test session validation
echo
echo "[2] Testing session validation..."
SESSION_COOKIE=$(grep '__Host-session' "$COOKIE_JAR" | awk '{print $7"="$8}')
DASHBOARD_RESPONSE=$(curl -s -b "$COOKIE_JAR" -w "\n%{http_code}" "$TARGET/dashboard")
HTTP_CODE=$(echo "$DASHBOARD_RESPONSE" | tail -1)
check "Authenticated request returns 200" '[ "$HTTP_CODE" = "200" ]'

# 3. Test idle timeout (requires short timeout config)
echo
echo "[3] Testing session fixation prevention..."
FIXATION_RESPONSE=$(curl -s -i -c /tmp/fixation.txt "$TARGET/login?sessionid=ATTACKER_TOKEN_123")
FIXATION_COOKIE=$(echo "$FIXATION_RESPONSE" | grep -i '^set-cookie:' | head -1)
check "Fixation attempt does not set attacker token" '! echo "$FIXATION_COOKIE" | grep -q "ATTACKER_TOKEN_123"'

# 4. Test logout destroys session
echo
echo "[4] Testing logout..."
LOGOUT_RESPONSE=$(curl -s -i -b "$COOKIE_JAR" -c /tmp/logout.txt -X POST "$TARGET/api/v1/logout")
LOGOUT_COOKIE=$(echo "$LOGOUT_RESPONSE" | grep -i '^set-cookie:' | head -1)
check "Logout returns 200" 'echo "$LOGOUT_RESPONSE" | grep -q "HTTP/1.1 200"'
check "Logout clears cookie (expires past)" 'echo "$LOGOUT_COOKIE" | grep -qi "expires=thu, 01 jan 1970"'

# 5. Test session destroyed after logout
echo
echo "[5] Testing session invalidation after logout..."
AFTER_LOGOUT=$(curl -s -b /tmp/logout.txt -w "\n%{http_code}" "$TARGET/dashboard")
AFTER_CODE=$(echo "$AFTER_LOGOUT" | tail -1)
check "Request after logout returns 401" '[ "$AFTER_CODE" = "401" ]'

echo
echo "=== Summary ==="
echo "Passed: $PASS"
echo "Failed: $FAIL"
if [ $FAIL -gt 0 ]; then
    exit 1
fi
```

```bash
# Run verification
chmod +x scripts/verify-session-security.sh
./scripts/verify-session-security.sh http://localhost:3000
```

---

## 21. Chapter Summary

This chapter provided a comprehensive examination of session management vulnerabilities, covering the five primary categories: weak token generation, session fixation, token leakage/hijacking, improper expiration/invalidation, and insecure storage/transmission. We detailed the secure session lifecycle—from cryptographic token generation (256-bit CSPRNG) through validation with dual TTLs (idle and absolute), rotation on privilege change, and secure destruction on logout. The chapter established defensive baselines: `__Host-` prefixed cookies with `Secure; HttpOnly; SameSite=Lax`; server-side Redis session store with atomic operations; concurrent session limits with user-facing revocation; and optional binding/token binding for high-value sessions. Five practical exercises in authorized Docker environments verify entropy, fixation prevention, cookie attributes, expiration/rotation, and concurrent session control. All implementations follow dual-OS parity (Kali Linux via apt, Windows via WSL2/Docker) and defensive-only scope.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: Why must session IDs be generated using a CSPRNG rather than `Math.random()` or `Date.now()`?**
   *Answer*: `Math.random()` and `Date.now()` are predictable. `Math.random()` in V8 uses XorShift128+ which can be reverse-engineered from a few outputs. `Date.now()` has low entropy (millisecond precision). CSPRNGs (e.g., `crypto.randomBytes`) draw from OS entropy pool ( `/dev/urandom`, `BCryptGenRandom`, `getrandom()`) providing cryptographic unpredictability.

2. **Q: What is the difference between idle timeout and absolute timeout, and why are both needed?**
   *Answer*: **Idle timeout** (e.g., 15 min) expires sessions after inactivity, limiting exposure from stolen tokens on unattended devices. **Absolute timeout** (e.g., 8 hours) forces re-authentication regardless of activity, limiting long-term token validity and enforcing periodic credential verification. Both are needed: idle catches abandonment; absolute catches persistent sessions.

3. **Q: How does the `__Host-` cookie prefix improve security over manually setting `Secure; HttpOnly; SameSite=Lax`?**
   *Answer*: The `__Host-` prefix is a browser-enforced contract (RFC 6265bis) requiring: `Secure` (HTTPS only), `Path=/` (entire origin), and **no `Domain` attribute** (prevents subdomain leakage). Browsers reject cookies with this prefix that violate these rules, making misconfiguration impossible. Manual attributes can be omitted or misconfigured without browser enforcement.

4. **Q: Why is session rotation on authentication critical for preventing session fixation?**
   *Answer*: Without rotation, an attacker can supply a known session ID to a victim (via URL parameter, subdomain cookie, or phishing). When the victim authenticates, the server associates the attacker's session ID with the victim's identity. Rotation destroys any pre-authentication session and issues a new, unguessable cryptographic token, breaking the attacker's link.

5. **Q: What are the risks of storing session tokens in `localStorage` instead of `HttpOnly` cookies?**
   *Answer*: `localStorage` is accessible to any JavaScript on the origin (no `HttpOnly` equivalent). An XSS vulnerability allows immediate token theft via `localStorage.getItem('token')`. Cookies with `HttpOnly` are invisible to JavaScript, so XSS cannot directly steal them (though it can still make authenticated requests). `localStorage` also lacks automatic inclusion on requests, requiring manual header management.

---

## 23. Practical Assignments

1. **Assignment 25.1**: Build a "Session Security Audit Tool" that connects to a target application (local test only) and performs automated checks:
   - Session token entropy analysis (collect 1000 tokens, run `ent` statistical tests).
   - Cookie attribute verification (Secure, HttpOnly, SameSite, `__Host-` prefix, Path, Domain).
   - Fixation test (attempt to set session via URL/header, verify rotation on login).
   - Expiration test (measure idle/absolute timeout behavior).
   - Concurrent session limit test (login N+1 times, verify oldest revoked).
   - Output: JSON report with PASS/FAIL per check and remediation guidance.
   - Implement in Node.js, Python, or Go. Containerize with Docker.

2. **Assignment 25.2**: Implement a complete session management library for your chosen framework (Express, Django, FastAPI, Chi, Spring Boot, ASP.NET Core) that enforces all baselines from this chapter:
   - CSPRNG token generation (256-bit).
   - `__Host-` prefixed cookies with full attributes.
   - Redis session store with idle/absolute TTL.
   - Rotation on auth, role change, MFA, password change.
   - Concurrent session limit (configurable, default 5) with Lua script.
   - Session dashboard API (list, revoke, revoke-all).
   - Binding options (IP, UA, TLS fingerprint).
   - Structured security logging (no token values).
   - Comprehensive test suite (unit + integration).
   - Publish as internal package with documentation.

---

## 24. References

- OWASP. (2024). *Session Management Cheat Sheet*. https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- OWASP. (2021). *Top 10 2021: A07 – Identification and Authentication Failures*. https://owasp.org/Top10/A07_2021-Identification_and_Authentication_Failures/
- IETF. (2024). *HTTP Cookies (RFC 6265bis)*. https://httpwg.org/specs/rfc6265bis.html
- IETF. (2019). *RFC 8471 – The Token Binding Protocol Version 1.0*. https://tools.ietf.org/html/rfc8471
- NIST. (2017). *SP 800-63B: Digital Identity Guidelines – Authentication and Lifecycle Management*. https://pages.nist.gov/800-63-3/sp800-63b.html
- PCI SSC. (2022). *PCI DSS v4.0 Requirement 8.2*. https://www.pcisecuritystandards.org/
- Microsoft. (2024). *ASP.NET Core Session Management*. https://learn.microsoft.com/aspnet/core/fundamentals/app-state
- Django Software Foundation. (2024). *Django Sessions Documentation*. https://docs.djangoproject.com/en/stable/topics/http/sessions/
- Express.js. (2024). *express-session Middleware*. https://github.com/expressjs/session
- Redis. (2024). *Redis as a Session Store*. https://redis.io/docs/latest/develop/use/patterns/session-management/