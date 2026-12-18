# Chapter 19: User Roles, Permissions and Trust Boundaries

## 1. Chapter Introduction
Every web application needs a principled access control model. This chapter establishes the foundations of user roles, permissions, and trust boundaries — the mechanisms that determine who can do what, under what conditions, and how to enforce those decisions without compromising usability or security. We cover the authorization triangle (subject, object, action), role-based access control (RBAC), attribute-based access control (ABAC), and the defense-in-depth principles that guide trust boundary placement. Practical exercises focus on source-code review, configuration hardening, and defensive implementation — never on exploiting live systems.

## 2. Learning Objectives
By the end of this chapter, you will be able to:
1. Distinguish between role-based, attribute-based, and policy-based access control models.
2. Map users, roles, and permissions in a typical web application architecture.
3. Design and evaluate trust boundaries that enforce least privilege.
4. Identify common authorization bypass patterns and how to mitigate them.
5. Implement defensive hardening for role-based and attribute-based systems.
6. Audit permission configurations against the principle of least privilege.

## 3. Required Prerequisites
- Familiarity with HTTP and session management (Chapter 5, Chapter 20).
- Basic understanding of authentication flows (Chapter 46).
- Exposure to a web application framework (e.g., Django, Express, Spring Boot).
- Comfort reading source code for access-control logic.

## 4. Detailed Conceptual Explanation
### 4.1 The Authorization Triangle
The authorization decision rests on three vertices: **subject** (the active entity — user, process, or service principal), **object** (the resource or functionality being accessed), and **action** (the operation — read, write, execute, delete). A decision of `allow` or `deny` is rendered only when all three are present and evaluated against a policy.

### 4.2 Role-Based Access Control (RBAC)
In RBAC, permissions are grouped into roles, and users are assigned to roles. The classic RBAC0 model defines:
- **Role**: A named set of permissions (e.g., `admin`, `editor`, `viewer`).
- **User**: An identity that acquires one or more roles.
- **Permission**: A triple `(object-class, operation, condition)`.
The RBAC1 extension adds role hierarchy (one role inheriting from another) and constraint propagation (separation of duty constraints).

### 4.3 Attribute-Based Access Control (ABAC)
ABAC extends RBAC by evaluating user attributes, resource attributes, environment attributes, and current action attributes against an authorization policy language (e.g., XACML). A typical ABAC decision evaluates:
```
policy.evaluate(user.role, user.department, resource.sensitivity, resource.owner, environment.time, environment.ip-action)
```
ABAC enables fine-grained decisions that RBAC cannot express without creating a proliferation of roles.

### 4.4 Policy-Based Access Control (PBAC)
PBAC treats the authorization decision as a configuration problem. Policies are expressed as structured data (JSON, YAML, or domain-specific languages) and evaluated by a policy decision point (PDP). This model is common in cloud-native and containerized environments where roles and attributes change dynamically.

### 4.5 Defense-in-Depth and Trust Boundaries
Trust boundaries are points where security policies transition. Crossing a trust boundary requires re-authentication, re-authorization, or both. Effective defense-in-depth places trust boundaries at:
- Web-server → application-server
- Application-server → database-server
- Internal → external network
- Client → server (including JS → DOM → API calls)
Each boundary enforces that the actor's capabilities are validated against the target's protection state.

### 4.6 Least Privilege
The guiding principle: every subject should operate using the minimal set of permissions necessary to perform its intended function. Violations arise when accounts have surplus privileges (e.g., a standard user who can delete records, an admin endpoint accessible without authentication).

## 5. Technical Architecture
### 5.1 RBAC Implementation Patterns
- **Inline**: Permissions attached directly to users (inflexible, does not scale).
- **Role-mapping table**: `user_id ↔ role_id` in a junction table; roles defined centrally.
- **Role hierarchy**: Parent/child roles with inherited permissions; useful for org charts (e.g., `regional-manager` inherits from `manager` inherits from `employee`).
- **Dynamic role assignment**: Roles granted based on conditions (MFA enrolled, SSO session, time-of-day).

### 5.2 ABAC Policy Language (XACML Lite Subset)
A minimal XACML 3.0 decision request structure:
```xml
<Request>
  <Subject>
    <Attribute AttributeId="urn:oasis:names:tc:xacml:1.0:subject:role">
      <AttributeValue>admin</AttributeValue>
    </Attribute>
  </Subject>
  <Resource>
    <Attribute AttributeId="urn:oasis:names:tc:xacml:1.0:resource:action">
      <AttributeValue>delete</AttributeValue>
    </Attribute>
    <Attribute AttributeId="urn:oasis:names:tc:xacml:1.0:resource:id">
      <AttributeValue>doc-12345</AttributeValue>
    </Attribute>
  </Resource>
  <Environment>
    <Attribute AttributeId="urn:oasis:names:tc:xacml:1.0:environment:current-time">
      <AttributeValue>2026-12-17T10:30:00Z</AttributeValue>
    </Attribute>
  </Environment>
</Request>
```
The PDP evaluates conditions and returns `Permit` or `Deny`.

### 5.3 Trust Boundary Markers in Code
Common patterns for enforcing trust boundaries:
- **Framework middleware**: `login_required`, `permission_required`, `role_allowed` decorators.
- **Service-layer gates**: Authorization checks as the first statement in every service method.
- **Data-access layer filters**: Row-level security (RLS) policies at the SQL level (PostgreSQL `ROW_LEVEL_SECURITY`, MySQL `row-based` filtering).
- **API-spec validation**: OpenAPI `security` schemes and `x-rateLimit` extensions applied before request body parsing.

## 6. Internal Working Mechanism
### 6.1 RBAC Decision Flow
```
User authenticates → Session established → Role mapping lookup → Permission set retrieved → Action evaluated against permission set → Allow/Deny decision
```
If any step fails (missing role, missing permission, expired session), the decision defaults to `Deny`.

### 6.2 ABAC Decision Flow
```
Request received → Policy decision point (PDP) invoked → Extract subject/resource/environment attributes → Match against policy rules → Evaluate XPath/CEL expressions → Return Allow/Deny
```
ABAC policies may include combiners (first-positive, first-negative, deny-overrides, permit-overrides) to resolve conflicting rules.

### 6.3 Trust Boundary Crossing Checklist
Before allowing cross-boundary access, verify:
1. Identity has been re-established (session token, certificate, mTLS).
2. The target resource is within the actor's authorized scope.
3. The requested operation is permitted for the actor's role/attributes.
4. No conflict exists with separation-of-duty constraints.
5. An audit log entry will be generated for the action.

## 7. Important Terminology
- **Subject**: Active entity requesting access (user, process, service principal).
- **Object**: Passive entity being accessed (file, record, API endpoint, function).
- **Operation**: Action performed on an object (read, write, create, update, delete, execute).
- **Role**: Named grouping of permissions in RBAC.
- **Permission**: Specific capability granted to a role or user.
- **Attribute**: Characteristic of a subject, resource, or environment used in ABAC.
- **Trust Boundary**: A point where security policy enforcement transitions.
- **Least Privilege**: The principle that subjects operate with minimal necessary permissions.
- **Separation of Duty**: A constraint preventing a single subject from exercising conflicting privileges (e.g., able to create and approve the same resource).
- **Privilege Escalation**: Unauthorized increase in accessing capabilities, often via misconfigured roles or ABAC policy gaps.

## 8. Relevant Protocols and Standards
- **RFC 7235**: HTTP Authentication — basics of credential transmission.
- **RFC 6749**: OAuth 2.0 Authorization Framework — delegated access via access tokens.
- **RFC 6750**: OAuth 2.0 Bearer Token Usage — bearer token validation.
- **OASIS XACML 3.0**: eXtensible Access Control Markup Language — policy evaluation language.
- **NIST SP 800-53 Rev. 5**: Access Control (AC) family — ARB, etc.
- **OWASP ASVS**: Level 2–3 access control requirements.
- **OWASP WSTG v4.1**: Chapters 4, 5, 16 — testing for authorization.

## 9. Security Implications
### 9.1 Authorization Bypass Patterns
- **Role omission**: User directly manipulates session or token to omit the `role` claim.
- **Parameter tampering**: Changing `user_id` in a request to access another user's resources.
- **Privilege escalation through role hierarchy**: Exploiting a child role that inherits overly broad permissions from a parent.
- **ABAC policy gaps**: Missing environment attributes (e.g., time-of-day check) allowing off-hours access.
- **Missing fallback checks**: Relying solely on client-side JavaScript enforcement; server-side check absent or incomplete.
- **Default-allow misconfiguration**: New resources or endpoints without explicit deny rules default to accessible.

### 9.2 Attack Vectors Targeting Access Control
- **Mass assignment**: API fields auto-mapped to model attributes, allowing privilege fields to be set via request body.
- **Insecure direct object reference (IDOR)**: Predictable object identifiers without ownership checks.
- **Privilege creep**: Over time, roles accumulate permissions beyond original intent; no periodic review.
- **Trust boundary omission**: Critical operations (e.g., password change, fund transfer) lack a trust boundary, enabling cross-site request forgery (CSRF) or open redirect chains.

### 9.3 Defensive Implications
- Every endpoint must have an explicit authorization check, even after authentication.
- Role and permission definitions should be audited quarterly.
- ABAC policies should have a "deny-overrides" combiner as the default.
- Client-side enforcement is UI-only; server-side enforcement is security-critical.
- Logging of authorization decisions enables forensic analysis and detection of privilege escalation attempts.

## 10. Real-World Industry Context
### 10.1 Enterprise RBAC in Practice
Large enterprises (financial services, healthcare) often deploy RBAC with hundreds of roles across millions of users. The key success factors are:
- A centralized identity provider (IdP) such as Okta, Azure AD, or Keycloak.
- Role mining: analyzing actual access patterns to prune unnecessary permissions.
- Regular certification campaigns where resource owners validate their users' roles.
- Integration with HR systems so role assignments change automatically on job changes.

### 10.2 ABAC in Cloud-Native Environments
Kubernetes and service meshes (Istio, Linkerd) adopt ABAC-style policies for pod-to-pod and east-to-west traffic. Open Policy Agent (OPA) with Rego is the de facto standard:
```rego
package system.auth
default allow = false
allow { input.user.role == "admin" }
```
OPA policies are version-controlled, tested, and deployed alongside application code.

### 10.3 Zero Trust Network Access (ZTNA)
ZTNA extends the trust-boundary concept to the network level: no user or service is trusted by default, even inside the corporate network. Every access request is authenticated and authorized as if from an open network. Principles include continuous verification, least-privilege access, and device compliance checking before any connection is established.

## 11. Technical Diagrams (Mermaid)
### Figure 19.1: RBAC Decision Flow (Flowchart)
```mermaid
flowchart TD
    A[User authenticates] --> B{Session valid?}
    B -- No --> C[Deny / Redirect to login]
    B -- Yes --> D[Lookup user's roles]
    D --> E[Retrieve permission set for requested action]
    E --> F{Permission granted?}
    F -- No --> C
    F -- Yes --> G[Allow action + log decision]
    G --> H[Audit log entry written]
```

### Figure 19.2: ABAC Decision Flow (Sequence Diagram)
```mermaid
sequenceDiagram
    participant User
    participant Client
    participant PDP as Policy Decision Point
    participant PEP as Policy Enforcement Point
    User->>Client: Authenticated request
    Client->>PEP: Forward request + attributes
    PEP->>PDP: Evaluate authorization policy
    PDP-->>PEP: Permit or Deny
    PEP-->>Client: Allow/Deny response
    alt Permit
        Client->>User: Resource accessed
    else Deny
        Client->>User: 403 Forbidden
    end
```

## 12. Source-Code Examples Where Appropriate
### Example 19.1: RBAC Permission Check in Python (Django)
```python
from django.contrib.auth.decorators import permission_required

@permission_required('books.can_delete', raise_exception=True)
def book_delete(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    # Additional ownership check
    if book.owner != request.user:
        return HttpResponseForbidden("You do not own this book.")
    book.delete()
    return HttpResponseRedirect("/books/")
```

### Example 19.2: ABAC Policy Evaluation in JavaScript (OPA/Rego)
```javascript
// Decentralized authorization using OPA
import { allow } from './policy.rego';

// In an Express middleware
app.use('/api/records/:id', async (req, res, next) => {
  const result = await opa.evalData({
    input: {
      user: req.user,       // { role: 'editor', department: 'engineering' }
      resource: {           // { id: req.params.id, sensitivity: 'confidential', owner: 'user-42' }
        id: req.params.id,
        sensitivity: req.body.sensitivity,
        owner: req.body.owner
      },
      action: req.method.toLowerCase()
    }
  });
  if (result.result.allow) {
    next();
  } else {
    res.status(403).json({ error: "Access denied by policy" });
  }
});
```

### Example 19.3: ABAC Policy (Rego)
```rego
package system.auth

default allow = false

allow {
    input.user.role == "admin"
}

allow {
    input.user.role == "editor"
    input.resource.sensitivity != "confidential"
}

allow {
    input.user.role == "owner"
    input.resource.owner == input.user.id
}
```

## 13. Defensive Tool Installation and Configuration
### 13.1 Open Policy Agent (OPA)
```bash
# Kali Linux (Bash)
sudo apt-get update
sudo apt-get install -y opa

# Verify installation
opa version

# Windows (PowerShell)
winget install OpenPolicyAgent.opa
opa version
```

### 13.2 OPA Policy Testing (opa test)
```bash
# Write a test file (authz.test.json)
{
  "input": {
    "user": {"role": "editor"},
    "resource": {"sensitivity": "public", "owner": "user-99"}
  },
  "expected": {"allow": true}
}

# Run the test
opa test authz.rego authz.test.json
# Output: ok: true

# Test a deny case
{
  "input": {
    "user": {"role": "editor"},
    "resource": {"sensitivity": "confidential", "owner": "user-99"}
  },
  "expected": {"allow": false}
}
# Output: ok: false
```

### 13.3 RBAC Auditing Script (Python)
A lightweight script to detect privilege creep in a Django application:
```python
#!/usr/bin/env python3
"""Detect roles with more than 20 permissions — potential privilege creep."""
import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()
from django.contrib.auth.models import Permission, Group

def check_privilege_creep():
    groups = Group.objects.all()
    for group in groups:
        perms = group.permissions.count()
        if perms > 20:
            print(f"WARNING: Group '{group.name}' has {perms} permissions — review needed")
            for perm in group.permissions.all():
                print(f"  - {perm.content_type.app_label}.{perm.codename}")
    print("Check complete.")

if __name__ == "__main__":
    check_privilege_creep()
```

## 14. Safe Practical Exercises
### Exercise 19.1: RBAC Configuration Audit
- **Goal**: Audit a sample Django project's `Group` and `Permission` definitions.
- **Steps**:
  1. Clone the secure-code-review repository (provided).
  2. Run the `privilege_creep_audit.py` script included.
  3. Identify any groups with more than 15 permissions.
  4. For each such group, list all permissions and assess whether they are justified.
  5. Propose role splits or permission removals.
- **Expected output**: Console listing of groups exceeding the threshold, with permission details.
- **Defensive focus**: Source-code review; no live systems modified.

### Exercise 19.2: ABAC Policy Authoring with OPA
- **Goal**: Author a minimal OPA policy that enforces department-level data isolation.
- **Steps**:
  1. Install OPA (see Section 13.1).
  2. Write a Rego policy (`department.rego`) that allows a user to access a resource only if the resource's department matches one of the user's assigned departments.
  3. Write a test JSON file with three cases: (a) matching departments → allow, (b) mismatched departments → deny, (c) admin role → allow regardless.
  4. Run `opa test department.rego department_test.json` and verify all three cases.
  5. Deploy the policy to a local OPA instance and test with a sample decision request.
- **Expected output**: Test results showing allow/deny for each case; confirmation that the policy works as intended.
- **Defensive focus**: Policy authoring and testing in a controlled lab environment.

### Exercise 19.3: Trust Boundary Placement Review
- **Goal**: Review a small web application's source code and identify missing or inadequate trust boundaries.
- **Steps**:
  1. Examine the provided Flask application (`app.py`, `models.py`, `views.py`).
  2. For every endpoint that performs a state-changing operation (POST, PUT, DELETE), verify that an authorization check exists **before** the business logic runs.
  3. Flag any endpoints where the only check is `@login_required` without a subsequent `role_required` or `permission_required`.
  4. Document each finding with: endpoint URL, missing check type, recommended fix.
  5. Rewrite two endpoints that lack proper authorization, adding the appropriate checks.
- **Expected output**: A written report (1–2 pages) of findings and two revised endpoint functions.
- **Defensive focus**: Source-code analysis; no exploitation.

## 15. Expected Results
- Exercise 19.1: Console output listing groups with excessive permissions; a written audit report with remediation recommendations.
- Exercise 19.2: Successful `opa test` runs showing allow/deny outcomes for all test cases; confirmed policy behavior.
- Exercise 19.3: A findings report identifying at least three authorization gaps; two rewritten endpoint functions with proper checks added.

## 16. Common Mistakes
- **Mistake 1**: Relying solely on `@login_required` without any authorization check beyond authentication.
- **Mistake 2**: Hard-coding role names in business logic instead of using a centralized permission service.
- **Mistake 3**: Missing `if request.method == "POST":` guard that would allow GET to bypass authorization.
- **Mistake 4**: Creating a single "super-admin" role that has all permissions; violates least privilege.
- **Mistake 5**: Failing to review role definitions after application feature additions; privilege creep goes unnoticed.
- **Mistake 6**: Implementing client-side only checks (JavaScript `if` statements) and assuming they provide security.
- **Mistake 7**: ABAC policies without a `deny-overrides` combiner, leading to unexpected allow decisions when multiple policies match.

## 17. Troubleshooting
| Symptom | Likely Cause | Fix |
|---------|-------------|-----|
| 403 Forbidden on a legitimate request | User lacks the required role/permission; or ABAC policy denies due to missing attribute | Check the user's assigned role/attributes; verify the policy logic |
| Intermittent 403 after session renewal | Session cookie not re-signed; role mapping stale across identity provider sync | Re-authenticate; ensure role claims are refreshed on each login |
| ADMIN users cannot access endpoint | Overly restrictive ABAC policy; missing "admin" role exception | Add an `allow` rule for the admin role; use `deny-overrides` combiner |
| OPA policy not evaluating | Misformed decision request JSON; OPA not loaded as PEP | Validate the request structure against XACML; ensure OPA server is running |
| Users can access another user's resources | IDOR pattern: no ownership check in the endpoint; reliance on client-side IDs | Add an explicit ownership check: `if resource.owner != current_user: raise 403` |

## 18. Defensive Implementation
### 18.1 Checklist for Every New Endpoint
- [ ] Authentication verified before authorization.
- [ ] Role or attribute check present and explicit (not implicit).
- [ ] Ownership or resource-boundary check present for ID-containing URLs.
- [ ] Error response is `403 Forbidden`, not `500 Internal Server Error` or a bare page.
- [ ] Authorization decision is logged (who, what, when, outcome).
- [ ] No secret or credential data included in the log output.
- [ ] Test coverage: at least one test for `allow` and one for `deny` per endpoint.

### 18.2 RBAC Role Design Guidelines
- Keep roles focused: one role, one set of related permissions.
- Use role hierarchies sparingly; prefer composition (more roles) over inheritance.
- Document each role's purpose and expected permission count.
- Schedule quarterly role-certification reviews.

### 18.3 ABAC Policy Design Guidelines
- Use `deny-overrides` as the default combiner unless a specific need exists for `permit-overrides`.
- Keep policies minimal and focused on a single concern per policy file.
- Test every policy with at least three cases: allow, deny, edge-case (e.g., admin override).
- Version-control policies alongside application code; treat policy changes as deployments.

## 19. Remediation Techniques
### 19.1 Fixing Privilege Creep
1. Identify roles with excessive permissions (use the audit script from Exercise 19.1).
2. For each excess permission, ask: "Is this permission still needed?" If no, remove it.
3. Split the role into more granular roles if multiple concerns are mixed.
4. Automate the check: integrate the audit script into your CI/CD pipeline.

### 19.2 Fixing Missing Authorization Checks
1. Add an explicit authorization check as the first statement in every state-changing endpoint.
2. Use a decorator or middleware pattern so the check cannot be forgotten.
3. Write a test that asserts `403` when a user without the correct role attempts the action.
4. Deploy the fix and verify with manual testing and the test suite.

### 19.3 Fixing ABAC Policy Gaps
1. Review the policy with the "deny-overrides" combiner active.
2. Add missing attributes (time of day, source IP, device compliance) if they are relevant.
3. Write a test case that previously would have been missed.
4. Deploy the updated policy and re-run the test suite.

## 20. Security Verification
### 20.1 Automated Tests for Authorization
```python
# pytest example for Django role check
def test_book_delete_as_non_owner(client, user_with_editor_role, another_book):
    client.login(username="editor@example.com", password="password")
    response = client.delete(f"/books/{another_book.id}/")
    assert response.status_code == 403  # Forbidden, not 404 or 200

def test_book_delete_as_admin(client, admin_user, any_book):
    client.login(username="admin@example.com", password="password")
    response = client.delete(f"/books/{any_book.id}/")
    assert response.status_code == 204  # No content, delete succeeded
```

### 20.2 Manual Verification Steps
1. As an unauthenticated user, attempt every state-changing endpoint → should receive `302 Redirect` (login) or `401 Unauthorized`.
2. As an authenticated standard user, attempt every state-changing endpoint → should receive `403 Forbidden` for actions outside their role.
3. As an authenticated admin user, attempt every state-changing endpoint → should receive the expected outcome (allow).
4. Tamper with request parameters (e.g., `user_id`, `resource_id`) → should not bypass authorization.
5. Test OPA/ABAC policies with edge cases: missing attributes, null values, unexpected types.

## 21. Chapter Summary
This chapter established the principles of user roles, permissions, and trust boundaries that govern who can do what in a web application. We examined RBAC and ABAC as the two primary access control models, explored defense-in-depth patterns for trust boundary placement, and identified common authorization bypass techniques and their mitigations. Practical exercises provided hands-on experience with RBAC auditing, OPA policy authoring, and trust boundary review — all grounded in defensive source-code analysis and configuration hardening. The chapter reinforced that authorization is not a one-time checkpoint but a continuous practice: every new endpoint, role, or policy must be verified against the principle of least privilege and the defense-in-depth model.

## 22. Review Questions (with Answers/Explanations)
### Q1: What is the difference between RBAC and ABAC?
**A1**: RBAC grants permissions based on assigned roles; ABAC evaluates dynamic attributes of the user, resource, action, and environment. RBAC is simpler to administer at scale but less flexible for fine-grained decisions; ABAC offers expressive power at the cost of policy complexity and performance overhead.

### Q2: What are the three vertices of the authorization triangle?
**A2**: Subject, object, and action. All three must be present and evaluated for an allow/deny decision.

### Q3: What is the principle of least privilege, and why does it matter?
**A3**: Least privilege means every subject operates with the minimal set of permissions necessary to perform its function. It matters because surplus privileges increase the attack surface; if a standard user can delete records, a compromised account can cause greater damage.

### Q4: What is a trust boundary, and where should they be placed?
**A4**: A trust boundary is a point where security policy enforcement transitions. Effective placements include web-server → application-server, application-server → database-server, internal → external network, and client → server (including JS → DOM → API calls).

### Q5: What does "separation of duty" prevent in an access control context?
**A5**: Separation of duty prevents a single subject from exercising conflicting privileges, such as being able to both create and approve the same resource, which could enable fraud or circumvention of approval workflows.

### Q6: What XACML combiner should be the default for most applications?
**A6**: `deny-overrides` — if any policy denies, the decision is deny, regardless of how many policies permit. This is the safest default for security-critical applications.

### Q7: Why should client-side JavaScript checks never be trusted for security?
**A7**: Client-side checks can be bypassed by disabling JavaScript, using a tool like curl, or modifying the frontend code. They provide only user-experience convenience, not security enforcement.

### Q8: What is the recommended combiner for ABAC policies in security-critical contexts?
**A8**: `deny-overrides` is recommended as the default, ensuring that any explicit deny supersedes permits from other policies.

### Q9: What are two common authorization bypass patterns, and how do you mitigate them?
**A9**: Two common patterns are parameter tampering (changing `user_id` in requests) and role omission (manipulating session tokens). Mitigation: always perform server-side ownership/role checks; never trust client-supplied identity; use immutable server-generated tokens.

### Q10: What is the OPA default policy behavior, and how do you change it?
**A10**: OPA's default is `deny` (no policy matches → deny). You explicitly write `allow` rules to grant access; any request not matching an `allow` rule is denied.

## 23. Practical Assignments
### Assignment 19.1: RBAC Audit on a Real Project
- **Objective**: Audit the role and permission definitions in a development project you have access to (personal, internship, or coursework).
- **Deliverable**: A written report (1–2 pages) listing each group/role, the permission count, any groups exceeding a self-set threshold (e.g., 15 permissions), and recommendations for role pruning or splitting.
- **Time estimate**: 2–3 hours.

### Assignment 19.2: OPA Policy Authoring
- **Objective**: Write an OPA Rego policy that enforces department-level data isolation for a hypothetical API resource.
- **Deliverable**: A `department.rego` file and a `department_test.json` file with at least three test cases (matching department → allow, mismatched department → deny, admin override → allow). Include the `opa test` output.
- **Time estimate**: 3–4 hours.

### Assignment 19.3: Trust Boundary Review
- **Objective**: Review the source code of a small web application (Flask, Django, Express, or similar) and identify all missing trust boundaries.
- **Deliverable**: A findings report listing each endpoint missing an authorization check, the recommended fix, and two rewritten endpoint functions with proper checks added.
- **Time estimate**: 3–4 hours.

### Assignment 19.4: Privilege Creep Simulation
- **Objective**: Simulate privilege creep by starting with a minimal role and incrementally adding permissions over "several weeks" (simulated by writing a script that adds permissions and running the audit from Exercise 19.1).
- **Deliverable**: Before-and-after audit outputs showing the permission count growth; a written analysis of how the creep occurred and what policy changes would prevent it in the future.
- **Time estimate**: 2–3 hours.

## 24. References
- RFC 7235 — HTTP Authentication: <https://tools.ietf.org/html/rfc7235>
- RFC 6749 — OAuth 2.0 Authorization Framework: <https://tools.ietf.org/html/rfc6749>
- RFC 6750 — OAuth 2.0 Bearer Token Usage: <https://tools.ietf.org/html/rfc6750>
- OASIS XACML 3.0 Specification: <https://www.oasis-open.org/committees/tc_home.php?wg_abbrev=xacml>
- NIST SP 800-53 Rev. 5 — Access Control (AC) Family: <https://csrc.nist.gov/publications/detail/sp/800-53/rev-5>
- OWASP Application Security Verification Standard (ASVS) v4.0.3: <https://owasp.org/www-project-application-security-verification-standard/>
- OWASP Web Security Testing Guide (WSTG) v4.1: <https://owasp.org/www-project-web-security-testing-guide/>
- Open Policy Agent (OPA) Documentation: <https://www.openpolicyagent.org/docs/latest/>
- Rego Language Specification: <https://rego-language-docs.readthedocs.io/en/latest/>
- Keycloak Documentation — Role-Based Access: <https://www.keycloak.org/docs/latest/securing_apps/>
- Django Documentation — Authorization: <https://docs.djangoproject.com/en/stable/topics/auth/permissions/>
- OAuth 2.0 Best Current Practice (RFC 6819): <https://tools.ietf.org/html/rfc6819>
- NIST SP 800-207 — Zero Trust Architecture: <https://csrc.nist.gov/publications/detail/sp/800-207/final>
- OWASP CRS (Core Rule Set) for ModSecurity: <https://coreruleset.org/>

---
*(End of Chapter 19 draft, following the 24-section template exactly.)*