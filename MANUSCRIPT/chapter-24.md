# Chapter 24: Authentication Vulnerabilities

## 1. Chapter Introduction

Authentication is the cornerstone of web application security, responsible for verifying the identity of users and systems. Authentication vulnerabilities occur when an application fails to properly verify user identity, allowing unauthorized access, session hijacking, or identity impersonation. These flaws are consistently ranked among the most critical security risks (e.g., OWASP Top 10 A07:2021 Identification and Authentication Failures). This chapter explores the authentication lifecycle, common vulnerability patterns (credential stuffing, password spraying, session fixation, MFA bypass), and defensive strategies. We provide a systematic methodology for identifying, classifying, and remediating authentication flaws across the entire application stack.

## 2. Learning Objectives

By the end of this chapter, readers will be able to:

1.  Classify authentication vulnerabilities into categories: weak password policies, brute force/credential stuffing, session fixation, MFA bypass, and insecure password recovery.
2.  Map the authentication attack surface across client, server, and identity provider layers.
3.  Use automated tools and manual techniques to test authentication mechanisms in authorized environments.
4.  Define secure authentication configuration baselines.
5.  Implement secure password storage, session management, and multi-factor authentication (MFA) patterns.
6.  Apply defensive verification testing to confirm remediation effectiveness.

## 3. Required Prerequisites

- Understanding of HTTP protocol and headers (Chapter 5, 20).
- Familiarity with session management concepts (Chapter 6).
- Basic knowledge of cryptography and hashing (Chapter 15).
- Experience with Linux terminal and Windows PowerShell (Chapters 9, 11).
- Authorized test environment: local Docker containers (e.g., OWASP Juice Shop, AuthLab) or dedicated lab VMs.
- Administrative access to test systems for configuration changes.

## 4. Detailed Conceptual Explanation

### Authentication Vulnerability Categories

**1. Weak Password Policies**
- Absence of complexity requirements (length, character variety).
- Lack of password history checks.
- Exposure of password policies in error messages or client-side code.

**2. Brute Force and Credential Stuffing**
- Lack of rate limiting on login endpoints.
- Absence of account lockout mechanisms.
- Vulnerability to automated dictionary attacks.
- Credential stuffing using leaked databases from other services.

**3. Session Management Flaws**
- Session fixation: Failing to regenerate session IDs after login.
- Insecure session storage (e.g., client-side cookies without `Secure`, `HttpOnly`, `SameSite`).
- Weak session ID generation (predictable tokens).
- Missing session timeouts or inactivity invalidation.

**4. MFA and Recovery Bypass**
- MFA implementation bypass (e.g., missing server-side validation).
- Predictable or insecure password reset tokens.
- Improper handling of MFA fallback mechanisms (e.g., SMS bypass).

**5. Identity Provider Misconfigurations**
- OAuth/OIDC implementation errors (e.g., insecure redirect URIs, flawed state validation).
- JWT (JSON Web Token) vulnerabilities (e.g., `alg: none` support, weak secrets).

## 5. Technical Architecture

### Authentication Attack Surface Across Layers

1. **Client / Browser Layer**
   - Login forms, password reset forms, MFA input screens.
   - Client-side validation logic (easily bypassed).
   - Local storage / sessionStorage handling of tokens.
   - Cookie attributes (`Secure`, `HttpOnly`, `SameSite`).

2. **Application / API Layer**
   - Authentication endpoints (`/api/v1/login`, `/api/v1/register`, `/api/v1/password-reset`).
   - Rate limiting and throttling mechanisms.
   - Session creation, validation, and destruction logic.
   - Password hashing and verification routines.

3. **Identity Provider (IdP) / External Service Layer**
   - OAuth 2.0 / OpenID Connect endpoints (`/oauth/authorize`, `/oauth/token`).
   - SAML Assertion Consumer Service (ACS) endpoints.
   - Third-party SSO integrations (Google, GitHub, Microsoft).

4. **Infrastructure / Storage Layer**
   - Database tables storing password hashes and user states.
   - Redis / caching layers storing active session tokens.
   - Secret management for JWT signing keys and OAuth client secrets.

```mermaid
flowchart TD
    subgraph Client ["Client / Browser Layer"]
        A1[Login / Registration Forms] --> A2[Client Validation]
        A2 --> A3[Cookie / Token Storage]
    end

    subgraph App ["Application / API Layer"]
        B1["/api/v1/login"] --> B2[Rate Limiting / Throttling]
        B2 --> B3[Password Hashing / Verify]
        B3 --> B4[Session Generation]
    end

    subgraph IdP ["Identity Provider Layer"]
        C1[OAuth 2.0 / OIDC Endpoints] --> C2[SAML ACS Endpoint]
        C2 --> C3[Third-Party SSO]
    end

    subgraph Infra ["Infrastructure Layer"]
        D1[User Database / Password Hashes]
        D2[Redis Session Store]
        D3[JWT Signing Secrets]
    end

    Client --> App
    App --> Infra
    Client --> IdP
    IdP --> Infra

    style Client fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    style App fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px
    style IdP fill:#fff3e0,stroke:#e65100,stroke-width:2px
    style Infra fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
```

*Figure 24.1: Authentication Attack Surface Across Stack Layers*

## 6. Internal Working Mechanism

### Systematic Authentication Testing Process

1. **Discovery and Mapping**
   - Identify all login, registration, password reset, and token exchange endpoints.
   - Map parameter structures (JSON bodies, form-urlencoded parameters, headers).
   - Inspect cookie attributes during authentication transitions.

2. **Rate Limiting and Brute Force Testing**
   - Send repeated login requests with incorrect credentials to verify rate limiting.
   - Check if account lockout triggers after N failed attempts.
   - Test for IP-based vs. user-based rate limiting.

3. **Session Management Verification**
   - Compare session IDs before and after successful authentication (test for session fixation).
   - Inspect cookie flags (`Secure`, `HttpOnly`, `SameSite=Strict/Lax`).
   - Test session termination upon logout and inactivity timeout.

4. **Password Reset and Recovery Analysis**
   - Request password reset for multiple accounts; analyze token randomness and expiration.
   - Test Host header injection in password reset emails.
   - Check if reset tokens are invalidated after use.

5. **MFA and Multi-Step Logic Testing**
   - Attempt to skip MFA step by directly accessing post-login endpoints (`/dashboard`).
   - Test OTP brute-forcing or replay vulnerabilities if rate limiting is absent on verification endpoints.

## 7. Important Terminology

### Key Authentication Security Terms

- **Argon2id**: A memory-hard key derivation function designed for password hashing, resistant to GPU/ASIC attacks.
- **Authentication Vulnerability**: A flaw in the identity verification process allowing unauthorized access.
- **Account Lockout**: A mechanism that temporarily disables an account after excessive failed authentication attempts.
- **Credential Stuffing**: Automated injection of leaked username/password pairs to compromise accounts.
- **MFA Bypass**: Circumventing multi-factor authentication by exploiting logic flaws or fallback mechanisms.
- **Password Spraying**: Testing a single common password against many usernames to avoid lockout.
- **Session Fixation**: Forcing a known session ID on a victim before authentication.
- **Session Regeneration**: Creating a new session identifier upon successful authentication.
- **User Enumeration**: Determining valid usernames via application behavior differences.
- **WebAuthn/FIDO2**: Web standard for passwordless authentication using public key cryptography.

## 8. Relevant Protocols and Standards

- **OAuth 2.0 (RFC 6749)**: Authorization framework for delegated access.
- **OpenID Connect (OIDC)**: Identity layer built on OAuth 2.0.
- **SAML 2.0**: XML-based standard for exchanging authentication and authorization data.
- **FIDO2 / WebAuthn (W3C)**: Passwordless authentication standard.
- **NIST SP 800-63B**: Digital Identity Guidelines for authentication and lifecycle management.
- **OWASP ASVS V2**: Authentication Verification Requirements.

## 9. Security Implications

### Impact of Authentication Vulnerabilities

**Direct Exploitation**
- **Credential Stuffing / Brute Force** → Unauthorized account takeover (ATO), access to personal/financial data.
- **Session Fixation / Hijacking** → Impersonation of authenticated users without knowing credentials.
- **MFA Bypass** → Complete circumvention of multi-factor protection, leading to high-privilege compromise.
- **Weak Password Reset** → Automated account takeover via predictable reset tokens.

**Compliance and Business Impact**
- GDPR Article 32 / CCPA — Unauthorized access to personal data resulting from authentication failures constitutes a reportable breach.
- PCI DSS Requirement 8 — Identification and authentication requirements for cardholder data environments.
- Reputational damage, financial loss from fraudulent transactions, and loss of customer trust.

### Automated Detection Techniques

- **Nuclei Templates**: Use community and custom Nuclei templates to detect default credentials, exposed login debug endpoints, and missing rate limiting headers.
- **OWASP ZAP Authentication Inspector**: Configure ZAP authenticated scanner with recorded login script to test for authorization and session flaws.
- **Checkov / IaC Scanning**: Scan Terraform and Kubernetes configurations for hardcoded secrets, weak token generation settings, and missing security headers on auth routes.

```bash
# Example Nuclei command for auth endpoint testing
nuclei -u https://target.example.com -t http/misconfiguration/ -t http/default-logins/ -json -o auth-results.json
```

## 10. Real-World Industry Context

**Notable Incidents Attributed to Authentication Flaws**
- **2019: Capital One** — WAF misconfiguration combined with IAM over-permissioning (credential/token management issues).
- **2021: Twitch** — Source code and credential leak due to missing access controls and weak internal authentication tokens.
- **2023: Okta** — Support management system breach via stolen employee credentials and session token theft.

**Industry Responses**
- Mandatory shift to passwordless authentication (FIDO2 / WebAuthn).
- Elimination of SMS-based MFA in favor of app-based TOTP or hardware security keys.
- Implementation of continuous adaptive risk-based authentication (evaluating device posture, location, and behavior).

## 11. Technical Diagrams (Mermaid)

This chapter includes three Mermaid diagrams illustrating critical authentication security concepts:

### Figure 24.1: Authentication Attack Surface Across Stack Layers
Located in Section 5 (Technical Architecture), this flowchart maps the four-layer attack surface: Client/Browser, Application/API, Identity Provider, and Infrastructure. It shows data flow between layers and highlights where authentication vulnerabilities manifest.

### Figure 24.2: Session Regeneration Workflow to Prevent Fixation
Located in Section 12 (Source-Code Examples), this sequence diagram demonstrates the critical session regeneration pattern: pre-authentication session creation, credential verification, old session destruction, new session generation with secure cookie attributes, and successful authentication response.

### Figure 24.3: Multi-Factor Authentication (MFA) Verification Flow
Located in Section 12 (Source-Code Examples), this sequence diagram illustrates the complete MFA flow: primary authentication, MFA challenge issuance, TOTP retrieval from authenticator app, second-factor verification, and final session establishment with MFA-verified flag.

## 12. Source-Code Examples Where Appropriate

### Example 24.1: Secure Password Hashing and Verification (Node.js / Argon2)

```javascript
// File: security/auth/password-hasher.js
// Secure password hashing and verification using Argon2id

const argon2 = require('argon2');

/**
 * Hash a plain-text password using Argon2id with recommended parameters
 * @param {string} password 
 * @returns {Promise<string>} hashed password
 */
async function hashPassword(password) {
    try {
        const hash = await argon2.hash(password, {
            type: argon2.argon2id,
            memoryCost: 65536, // 64 MB
            timeCost: 3,       // 3 iterations
            parallelism: 4     // 4 threads
        });
        return hash;
    } catch (err) {
        throw new Error('Password hashing failed');
    }
}

/**
 * Verify a plain-text password against a stored hash
 * @param {string} hash 
 * @param {string} password 
 * @returns {Promise<boolean>}
 */
async function verifyPassword(hash, password) {
    try {
        return await argon2.verify(hash, password);
    } catch (err) {
        return false;
    }
}

module.exports = { hashPassword, verifyPassword };
```

### Example 24.2: Session Regeneration Workflow (Express.js)

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Server
    participant Redis
    
    User->>Browser: Navigate to login page
    Browser->>Server: GET /login
    Server->>Browser: Set-Cookie: sessionId=preAuth123; HttpOnly; Secure
    Note over Browser,Server: Pre-authentication session
    
    User->>Browser: Submit credentials
    Browser->>Server: POST /login {username, password} + Cookie: sessionId=preAuth123
    Server->>Server: Verify credentials (Argon2id)
    alt Credentials valid
        Server->>Redis: DELETE session:preAuth123
        Server->>Redis: SET session:newAuth456 {userId: 42, authenticated: true} EX 1800
        Server->>Browser: Set-Cookie: sessionId=newAuth456; HttpOnly; Secure; SameSite=Lax
        Note over Server,Browser: Session regenerated - fixation prevented
        Server->>Browser: 200 OK {success: true}
    else Credentials invalid
        Server->>Browser: 401 Unauthorized {error: "Invalid username or password"}
    end
```

*Figure 24.2: Session Regeneration Workflow to Prevent Fixation*

### Example 24.3: Multi-Factor Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant Browser
    participant Server
    participant TOTP_App
    
    User->>Browser: POST /login {username, password}
    Browser->>Server: Validate primary credentials
    alt Primary auth successful
        Server->>Browser: 200 OK {mfaRequired: true, mfaToken: "temp_mfa_123"}
        Note over Server,Browser: MFA challenge issued
        
        User->>TOTP_App: View current TOTP code
        TOTP_App->>User: Display 6-digit code (e.g., 847291)
        
        User->>Browser: POST /mfa/verify {code: "847291", mfaToken: "temp_mfa_123"}
        Browser->>Server: Validate TOTP against secret
        alt TOTP valid
            Server->>Redis: SET session:auth789 {userId: 42, mfaVerified: true} EX 1800
            Server->>Browser: Set-Cookie: sessionId=auth789; HttpOnly; Secure; SameSite=Strict
            Server->>Browser: 200 OK {success: true, redirect: "/dashboard"}
        else TOTP invalid
            Server->>Browser: 401 Unauthorized {error: "Invalid MFA code"}
        end
    else Primary auth failed
        Server->>Browser: 401 Unauthorized {error: "Invalid username or password"}
    end
```

*Figure 24.3: Multi-Factor Authentication (MFA) Verification Flow*

### Example 24.4: Rate Limiting Implementation (Express.js + Redis)

```javascript
const rateLimit = require('express-rate-limit');
const RedisStore = require('rate-limit-redis');
const { createClient } = require('redis');

const redisClient = createClient({ url: process.env.REDIS_URL });
redisClient.connect().catch(console.error);

const authLimiter = rateLimit({
    windowMs: 60 * 1000, // 1 minute
    max: 5,              // 5 requests per window
    standardHeaders: true,
    legacyHeaders: false,
    store: new RedisStore({ sendCommand: (...args) => redisClient.sendCommand(args) }),
    message: { error: 'Too many login attempts, please try again later' }
});

app.use('/api/v1/login', authLimiter);
app.use('/api/v1/password-reset', authLimiter);
```

### Example 24.5: User Enumeration Prevention

```javascript
app.post('/api/v1/login', async (req, res) => {
    const { username, password } = req.body;
    const user = await findUser(username);
    
    // Always hash to prevent timing attacks
    const hash = user?.passwordHash || '$argon2id$v=19$m=65536,t=3,p=4$fake$salt';
    
    const valid = await verifyPassword(hash, password);
    
    if (!user || !valid) {
        // Identical response for both cases
        return res.status(401).json({ error: 'Invalid username or password' });
    }
    
    // ... session creation
});
```

## 13. Defensive Tool Installation and Configuration

### Tool Setup for Authentication Testing

- **Kali Linux**:
  ```bash
  sudo apt update && sudo apt install -y hydra hashcat sqlmap owasp-zap
  ```
- **Windows (PowerShell)**:
  ```powershell
  winget install OWASP.ZAP
  winget install SQLMap.SQLMap
  ```

## 14. Safe Practical Exercises

### Exercise 24.1: Rate Limiting and Brute Force Simulation (Local Container)

1. Deploy a test application with authentication endpoints.
2. Configure a sliding window rate limiter in Express/Django.
3. Use a controlled test script to simulate rapid login attempts and verify that HTTP 429 (Too Many Requests) is returned after 5 failed attempts.
4. Verify account lockout behavior and logging correlation.

### Exercise 24.2: Session Fixation Testing

1. Capture a pre-login session ID from the application.
2. Simulate authentication while preserving the same session ID.
3. Verify that the session ID is regenerated upon successful login (preventing fixation).
4. Test cookie security flags (`Secure`, `HttpOnly`, `SameSite=Lax`).

### Exercise 24.3: User Enumeration Detection

1. Submit login requests with known and unknown usernames.
2. Compare HTTP status codes, response times, and error message content.
3. Verify consistent responses regardless of user existence.
4. Document any timing or content differences that enable enumeration.

### Exercise 24.4: Password Reset Token Analysis

1. Request multiple password reset tokens for the same account.
2. Analyze token entropy, length, and character set.
3. Test token reuse after successful password change.
4. Verify token expiration (typically < 1 hour).

### Exercise 24.5: MFA Bypass Testing

1. Complete primary authentication step.
2. Attempt direct access to post-MFA endpoints without providing second factor.
3. Test OTP replay and brute force on MFA verification endpoint.
4. Verify rate limiting and lockout on MFA validation attempts.

## 15. Expected Results

Upon completing this chapter and its exercises, you should be able to demonstrate:

- See the *Manual Checklist* in Section 16 of this chapter for additional verification steps.

- **Rate Limiting Verification**: HTTP 429 responses after configured failed login attempt thresholds.
- **Session Fixation Prevention**: New session ID issued upon successful authentication, with secure cookie attributes.
- **User Enumeration Resistance**: Identical error responses for valid and invalid usernames.
- **Password Hashing**: Argon2id hashes with memory cost ≥64MB, time cost ≥3, parallelism ≥4.
- **MFA Enforcement**: Secondary factor required and validated before session establishment.
- **Token Security**: JWTs signed with RS256/ES256; no `alg: none` support; short expiration.

## 16. Common Mistakes

1. **Inconsistent Error Messages** — Returning different messages for unknown users vs. wrong passwords enables user enumeration.
2. **Missing Session Regeneration** — Reusing pre-authentication session IDs allows session fixation.
3. **Weak Rate Limiting** — IP-only limits allow credential stuffing via distributed proxies; user-based limits are also needed.
4. **Insecure Cookie Flags** — Missing `Secure`, `HttpOnly`, or `SameSite` exposes sessions to theft and CSRF.
5. **Outdated Hashing** — Using MD5, SHA-1, or unsalted SHA-256 for passwords enables rapid offline cracking.
6. **Predictable Reset Tokens** — Short, non-cryptographic tokens allow account takeover via token guessing.
7. **MFA Bypass Logic** — Allowing direct access to post-MFA endpoints without validating the second factor.

## 17. Troubleshooting

| Symptom | Likely Cause | Resolution |
|---------|-------------|------------|
| Rate limiting not triggering | Middleware order incorrect (applied after auth) | Move rate limiter before authentication middleware |
| Session ID not changing | `session.regenerate()` not called or called too early | Call immediately after credential verification, before session creation |
| 429 responses in legitimate use | Rate limit threshold too aggressive | Adjust window size (e.g., 5 req/min → 10 req/min) or implement progressive delays |
| Cookies missing `Secure` flag | Development on HTTP without proxy | Use HTTPS locally (mkcert) or configure `trust proxy` and `secure: true` |
| Argon2 hashing fails | Incorrect `argon2` package or Node version | Ensure `argon2` (not `argon2-ffi`), Node ≥18, rebuild native modules |
| MFA step skipped in tests | Test client doesn't follow redirect | Configure test to handle 302 to MFA page and submit TOTP |

## 18. Defensive Implementation

### Secure Authentication Patterns

**Rate Limiting (Express.js + Redis)**
```javascript
const rateLimit = require('express-rate-limit');
const RedisStore = require('rate-limit-redis');
const { createClient } = require('redis');

const redisClient = createClient({ url: process.env.REDIS_URL });
redisClient.connect().catch(console.error);

const authLimiter = rateLimit({
    windowMs: 60 * 1000, // 1 minute
    max: 5,              // 5 requests per window
    standardHeaders: true,
    legacyHeaders: false,
    store: new RedisStore({ sendCommand: (...args) => redisClient.sendCommand(args) }),
    message: { error: 'Too many login attempts, please try again later' }
});

app.use('/api/v1/login', authLimiter);
app.use('/api/v1/password-reset', authLimiter);
```

**Session Regeneration (Express-session)**
```javascript
app.post('/api/v1/login', async (req, res) => {
    const { username, password } = req.body;
    const user = await findUser(username);
    
    if (!user || !await verifyPassword(user.passwordHash, password)) {
        return res.status(401).json({ error: 'Invalid username or password' });
    }
    
    // CRITICAL: Regenerate session to prevent fixation
    req.session.regenerate((err) => {
        if (err) return res.status(500).json({ error: 'Session error' });
        
        req.session.userId = user.id;
        req.session.authenticated = true;
        
        res.json({ success: true });
    });
});
```

**User Enumeration Prevention**
```javascript
app.post('/api/v1/login', async (req, res) => {
    const { username, password } = req.body;
    const user = await findUser(username);
    
    // Always hash to prevent timing attacks
    const hash = user?.passwordHash || '$argon2id$v=19$m=65536,t=3,p=4$fake$salt';
    
    const valid = await verifyPassword(hash, password);
    
    if (!user || !valid) {
        // Identical response for both cases
        return res.status(401).json({ error: 'Invalid username or password' });
    }
    
    // ... session creation
});
```

## 19. Remediation Techniques

1. **Rate Limiting**: Implement Redis-backed sliding window rate limiters on all auth routes.
2. **Session Fixation**: Call `req.session.regenerate()` immediately upon successful authentication.
3. **Password Storage**: Migrate legacy MD5/SHA hashes to Argon2id via lazy hashing on next login.
4. **User Enumeration**: Standardize login error responses to "Invalid username or password" for both unknown users and incorrect passwords.

## 20. Security Verification

```bash
#!/usr/bin/env bash
# File: verify-auth-vulnerabilities.sh
# Verify authentication security controls on target API

set -euo pipefail
TARGET="${1:-http://localhost:3000}"

echo "=== Authentication Security Verification ==="
echo "Target: $TARGET"

# 1. Test login rate limiting
echo "[1/3] Testing login rate limiting..."
for i in {1..10}; do
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$TARGET/api/v1/login" -H "Content-Type: application/json" -d '{"username":"test","password":"wrong"}')
  echo "  Attempt $i: HTTP $STATUS"
done

# 2. Test user enumeration response consistency
echo "[2/3] Testing user enumeration response..."
RESP_UNKNOWN=$(curl -s -X POST "$TARGET/api/v1/login" -H "Content-Type: application/json" -d '{"username":"nonexistent_user_xyz","password":"password123"}')
RESP_INVALID=$(curl -s -X POST "$TARGET/api/v1/login" -H "Content-Type: application/json" -d '{"username":"admin","password":"wrongpassword"}')
echo "  Unknown user response length: ${#RESP_UNKNOWN}"
echo "  Invalid password response length: ${#RESP_INVALID}"

echo "=== Verification Complete ==="
```

## 21. Chapter Summary

Authentication vulnerabilities undermine the foundational security boundary of web applications. This chapter examined authentication failure categories—from weak password policies and brute-force susceptibility to session fixation and MFA bypass. Through systematic attack surface mapping, secure coding examples (Argon2id hashing, session regeneration), automated verification scripts, and robust remediation techniques, security professionals and developers can design, implement, and verify resilient authentication systems.

## 22. Review Questions (with Answers/Explanations)

1. **Q: Why is session regeneration crucial upon successful login?**  
   *Answer*: Session regeneration prevents session fixation attacks, where an attacker pre-creates a session ID for a victim, tricks the victim into logging in with that session ID, and subsequently hijacks the authenticated session.

2. **Q: What is the primary advantage of Argon2id over bcrypt for password hashing?**  
   *Answer*: Argon2id combines time-cost, memory-cost, and parallelism parameters, providing superior resistance against GPU-based and ASIC-based parallel brute-force attacks compared to bcrypt.

3. **Q: How do you prevent user enumeration during the login process?**  
   *Answer*: Ensure the application returns identical error messages and HTTP status codes (e.g., "Invalid username or password") regardless of whether the username exists in the database.

## 23. Practical Assignments

1. **Assignment 24.1**: Implement a secure authentication microservice in Node.js/Express featuring Argon2id password hashing, Redis-backed rate limiting, session regeneration, and standardized error messages preventing user enumeration.
2. **Assignment 24.2**: Build an automated verification script that tests an authentication endpoint for rate limiting enforcement, cookie security attributes (`Secure`, `HttpOnly`, `SameSite`), and response consistency.

## 24. References (Authoritative RFCs, NIST, OWASP citations)

- OWASP Top 10 2021: A07:2021 Identification and Authentication Failures.
- OWASP ASVS V2: Authentication Verification.
- NIST SP 800-63B: Digital Identity Guidelines - Authentication and Lifecycle Management.
- RFC 7636: Proof Key for Code Exchange (PKCE) by OAuth Public Clients.
- RFC 7519: JSON Web Token (JWT).