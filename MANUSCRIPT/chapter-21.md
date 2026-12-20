# Chapter 21: Research Notes, Evidence and Reproducibility

## 1. Chapter Introduction

Professional bug bounty research demands more than finding vulnerabilities—it requires documenting every step so findings can be verified, reproduced, and communicated effectively to program triagers and developers. A well-documented research trail transforms a raw discovery into an actionable report, reduces back-and-forth with triage teams, and protects the researcher by establishing a clear timeline of authorized activity. This chapter covers the end-to-end workflow for capturing, organizing, and preserving research evidence: from initial reconnaissance notes through proof-of-concept development to final report artifacts. We address tooling for structured note-taking, evidence integrity (hashing, signing, timestamping), reproducibility via automation scripts, and the chain-of-custody practices that make evidence defensible in both bug bounty and legal contexts.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:

1. Design a structured research notebook system that captures reconnaissance, analysis, and exploitation steps with timestamps and context.
2. Apply cryptographic integrity controls (hashes, digital signatures, RFC 3161 timestamps) to evidence files.
3. Create reproducible proof-of-concept scripts that triagers can execute without manual recreation.
4. Implement chain-of-custody logging for evidence handling from discovery to report submission.
5. Organize evidence packages per program requirements (JSON, Markdown, PDF, video) with metadata.
6. Automate evidence collection pipelines using CI/CD concepts adapted for research workflows.
7. Differentiate between evidence types (observational, computational, testimonial) and their weight in reports.

---

## 3. Required Prerequisites

- Completion of Chapter 16 (Understanding Bug Bounty Programs) and Chapter 17 (Scope, Rules of Engagement and Exclusions).
- Familiarity with command-line tools: `git`, `gpg`, `sha256sum`, `openssl`, `jq`, `ffmpeg`/`asciinema`.
- Basic understanding of JSON, Markdown, and YAML for structured evidence formats.
- Access to a Git repository (local or remote) for version-controlled research notes.
- GPG key pair for signing evidence (generate with `gpg --full-generate-key`).
- Optional: RFC 3161 timestamp authority access (e.g., FreeTSA, DigiStamp) or local `openssl ts` setup.

---

## 4. Detailed Conceptual Explanation

### The Research Lifecycle

Bug bounty research follows an iterative cycle:

```
Reconnaissance → Analysis → Hypothesis → Testing → Verification → Documentation → Reporting
```

Each phase produces artifacts. Without systematic capture, details are lost: the exact request that triggered a WAF bypass, the parameter encoding that led to SSRF, the race condition window measured in milliseconds. Professional researchers treat every interaction as potential evidence.

### Evidence Classification

| Type | Description | Examples | Verification Method |
|------|-------------|----------|---------------------|
| **Observational** | Directly observed system behavior | Screenshots, terminal output, HTTP logs | Hash + timestamp; witness if possible |
| **Computational** | Derived from code execution | PoC script output, fuzzer results, diff | Reproducible execution; deterministic seed |
| **Testimonial** | Statements from tools or services | Scanner reports, API responses, vendor advisories | Tool version pinning; signed attestations |
| **Environmental** | Context of the test environment | Software versions, network topology, config | Immutable infra snapshot (Docker image digest, VM snapshot hash) |

### Integrity and Non-Repudiation

Three cryptographic primitives protect evidence:

1. **Hashing (SHA-256/Blake3)**: Detects any modification. Every evidence file gets a manifest entry: `sha256sum evidence/ > manifest.sha256`.
2. **Digital Signatures (GPG/PGP)**: Binds evidence to researcher identity. `gpg --clearsign manifest.sha256` produces `manifest.sha256.asc`.
3. **Trusted Timestamps (RFC 3161)**: Proves evidence existed at a specific time. `openssl ts -query -data manifest.sha256 -cert -out manifest.tsq` → submit to TSA → `openssl ts -reply -in manifest.tsr -out manifest.tsr`.

Combined, these establish: *this exact content existed at this time, created by this key holder*.

### Reproducibility Standards

A reproducible PoC must:
- **Pin dependencies**: Exact tool versions (`nuclei@3.2.1`, `ffuf@2.1.0`), container image digests (`sha256:abc123...`).
- **Parameterize targets**: No hardcoded URLs; accept base URL, headers, auth via environment or config.
- **Be idempotent**: Safe to run multiple times; no destructive actions on target.
- **Produce machine-readable output**: JSON Lines or structured JSON for parsing.
- **Include cleanup**: Revert any state changes (e.g., delete created test accounts).

---

## 5. Technical Architecture

```mermaid
flowchart TD
    subgraph "Research Workstation"
    A[Researcher] --> B[Structured Notebook<br/>Obsidian/Logseq/Joplin + Git]
    A --> C[Evidence Collector<br/>Custom Scripts / CI Pipeline]
    B --> D[Git Repository<br/>Commits = Timeline]
    C --> E[Evidence Store<br/>Files + Manifest + Signatures]
    D --> F[Report Generator<br/>Pandoc / Custom Template]
    E --> F
    end

    subgraph "Integrity Layer"
    G[SHA-256 Manifest]
    H[GPG Clearsign]
    I[RFC 3161 Timestamp]
    G --> H
    H --> I
    E --> G
    end

    subgraph "Reproducibility Layer"
    J[PoC Scripts<br/>Parametrized, Pinned]
    K[Container Images<br/>Docker/Podman]
    L[Environment Lock<br/>requirements.lock / Cargo.lock]
    J --> K
    K --> L
    F --> J
    end

    style B fill:#69f,stroke:#333
    style E fill:#f96,stroke:#333
    style G fill:#9f9,stroke:#333
    style J fill:#9f9,stroke:#333
```

**Figure 21.1:** *Research Evidence Architecture.* Shows the three-layer architecture: Research Workstation (notebook, evidence collector, git timeline, report generator), Integrity Layer (manifest hashing → GPG signing → RFC 3161 timestamp), and Reproducibility Layer (parametrized PoC scripts → pinned container images → environment lock files). Evidence flows from collection through integrity protection into the final report.

---

## 6. Internal Working Mechanism

### Git-Backed Notebook Workflow

Each research engagement gets a dedicated Git repository:

```
engagement-<program>-<date>/
├── .git/
├── notebook/              # Markdown notes, one file per session
│   ├── 2024-01-15-recon.md
│   ├── 2024-01-16-api-analysis.md
│   └── 2024-01-17-idor-poc.md
├── evidence/              # Raw evidence files
│   ├── http-logs/
│   ├── screenshots/
│   ├── poc-output/
│   └── tool-output/
├── poc/                   # Reproducible proof-of-concept scripts
│   ├── idor-user-enum.py
│   └── ssrf-cloud-metadata.sh
├── manifests/
│   ├── manifest.sha256
│   ├── manifest.sha256.asc
│   └── manifest.tsr
├── report/
│   ├── findings.yaml      # Structured finding data
│   ├── report.md
│   └── report.pdf
└── environment.lock       # Pinned dependencies
```

**Commit discipline**: One commit per research session. Commit message format:
```
[<phase>] <brief description> — <finding-ref if any>

- Detail 1
- Detail 2

Evidence: evidence/http-logs/session-003.har
```

### Evidence Manifest Generation

```bash
#!/usr/bin/env bash
# generate-manifest.sh — Creates integrity manifest for evidence/

set -euo pipefail
EVIDENCE_DIR="evidence"
MANIFEST_DIR="manifests"
TIMESTAMP_AUTH="https://freetsa.org/tsr"

mkdir -p "$MANIFEST_DIR"

# 1. Hash all evidence files (recursive, sorted for determinism)
find "$EVIDENCE_DIR" -type f -print0 | sort -z | xargs -0 sha256sum > "$MANIFEST_DIR/manifest.sha256"

# 2. GPG clearsign (requires GPG key in keyring)
gpg --clearsign --output "$MANIFEST_DIR/manifest.sha256.asc" "$MANIFEST_DIR/manifest.sha256"

# 3. Request RFC 3161 timestamp
openssl ts -query -data "$MANIFEST_DIR/manifest.sha256" -cert -sha256 -out "$MANIFEST_DIR/manifest.tsq"
curl -s -H "Content-Type: application/timestamp-query" --data-binary @"$MANIFEST_DIR/manifest.tsq" "$TIMESTAMP_AUTH" > "$MANIFEST_DIR/manifest.tsr"

# 4. Verify timestamp
openssl ts -verify -data "$MANIFEST_DIR/manifest.sha256" -in "$MANIFEST_DIR/manifest.tsr" -CAfile ca-certs.pem
```

### Reproducible PoC Structure

Every PoC script follows this template:

```python
#!/usr/bin/env python3
"""
PoC: <Vulnerability Type> in <Target Component>
Program: <Program Name>
Date: <YYYY-MM-DD>
Author: <Researcher Handle>
Scope: <In-scope asset URL pattern>

REQUIRES: Python 3.11+, requests==2.31.0, urllib3==2.1.0
USAGE: export TARGET_BASE="https://api.example.com" && export AUTH_TOKEN="..." && python3 poc.py
OUTPUT: JSON Lines to stdout, one finding per line
"""

import os
import sys
import json
import hashlib
import argparse
from typing import Dict, Any, Generator
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- Configuration (environment-driven) ---
TARGET_BASE = os.environ.get("TARGET_BASE")
AUTH_TOKEN = os.environ.get("AUTH_TOKEN")
if not TARGET_BASE or not AUTH_TOKEN:
    sys.stderr.write("ERROR: TARGET_BASE and AUTH_TOKEN must be set\n")
    sys.exit(1)

# Pinned session with deterministic behavior
SESSION = requests.Session()
SESSION.headers.update({"Authorization": f"Bearer {AUTH_TOKEN}", "User-Agent": "BugBountyPoC/1.0"})
retries = Retry(total=3, backoff_factor=0.5, status_forcelist=[500, 502, 503, 504])
SESSION.mount("https://", HTTPAdapter(max_retries=retries))

def make_finding(vuln_type: str, url: str, evidence: Dict[str, Any], severity: str) -> Dict[str, Any]:
    """Construct standardized finding object."""
    return {
        "type": vuln_type,
        "url": url,
        "evidence": evidence,
        "severity": severity,
        "timestamp": __import__("datetime").datetime.utcnow().isoformat() + "Z",
        "reproducible": True,
        "poc_hash": hashlib.sha256(open(__file__, "rb").read()).hexdigest()[:16],
    }

def test_idor_user_enum() -> Generator[Dict[str, Any], None, None]:
    """Test for IDOR on /api/v1/users/{id} endpoint."""
    for uid in range(1000, 1010):  # Limited range for safety
        resp = SESSION.get(f"{TARGET_BASE}/api/v1/users/{uid}", timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            # Check if response contains data for different user than authenticated
            if data.get("id") != uid:  # Simplified check
                yield make_finding(
                    vuln_type="IDOR",
                    url=f"{TARGET_BASE}/api/v1/users/{uid}",
                    evidence={"response_status": resp.status_code, "response_body": data},
                    severity="HIGH"
                )

def main():
    parser = argparse.ArgumentParser(description="IDOR PoC for user enumeration")
    parser.add_argument("--output", choices=["jsonl", "json"], default="jsonl")
    args = parser.parse_args()

    findings = list(test_idor_user_enum())
    if args.output == "jsonl":
        for f in findings:
            print(json.dumps(f))
    else:
        print(json.dumps(findings, indent=2))

if __name__ == "__main__":
    main()
```

---

## 7. Important Terminology

- **Chain of Custody** — Chronological documentation of evidence handling, showing who collected, accessed, transferred, or modified evidence and when. Introduced: Chapter 21.
- **Evidence Manifest** — A cryptographic inventory listing every evidence file with its hash (typically SHA-256), enabling tamper detection. Introduced: Chapter 21.
- **GPG Clearsign** — A digital signature format that wraps the signed data in plaintext alongside the signature, allowing verification without extracting the original. Introduced: Chapter 21.
- **Idempotent PoC** — A proof-of-concept script that produces the same result when run multiple times without causing unintended side effects on the target. Introduced: Chapter 21.
- **Machine-Readable Output** — Structured output (JSON, JSONL, CSV) from tools or PoCs that can be parsed programmatically for report generation. Introduced: Chapter 21.
- **Parameterized PoC** — A proof-of-concept that accepts target-specific configuration (URLs, tokens, parameters) via environment variables or config files, not hardcoded values. Introduced: Chapter 21.
- **Pinned Dependency** — An explicitly versioned library, tool, or container image (by digest) ensuring reproducible execution across environments. Introduced: Chapter 21.
- **RFC 3161 Timestamp** — A trusted timestamp token from a Time Stamping Authority (TSA) proving a datum existed at a specific time, per IETF RFC 3161. Introduced: Chapter 21.
- **Reproducibility** — The property that an independent party can re-run a PoC or test and obtain the same result using only the provided artifacts and instructions. Introduced: Chapter 21.
- **Research Notebook** — A structured, version-controlled log of research activities, observations, hypotheses, and results, typically maintained in Markdown with Git. Introduced: Chapter 21.
- **Trusted Timestamping Authority (TSA)** — A service that issues RFC 3161 timestamps; examples include FreeTSA, DigiStamp, and Sectigo. Introduced: Chapter 21.

---

## 8. Relevant Protocols and Standards

- **RFC 3161**: *Internet X.509 Public Key Infrastructure Time-Stamp Protocol (TSP)* — Defines the protocol for trusted timestamping.
- **RFC 4880 / RFC 9580**: *OpenPGP Message Format* — Standard for GPG/PGP signatures used in evidence signing.
- **NIST SP 800-86**: *Guide to Integrating Forensic Techniques into Incident Response* — Covers evidence handling, hashing, and chain of custody.
- **NIST SP 800-101 Revision 1**: *Guideline on Mobile Device Forensics* — Principles applicable to evidence collection from mobile/web targets.
- **ISO/IEC 27037**: *Guidelines for identification, collection, acquisition, and preservation of digital evidence* — International standard for digital evidence handling.
- **OWASP WSTG v4.2**: *Information Gathering (WSTG-INFO-*) and *Reporting (WSTG-REPT-*)* — Testing guide sections relevant to documentation.
- **JSON Lines (JSONL)**: *IETF Draft* — Newline-delimited JSON for streaming structured output.
- **ASDF / mise / direnv**: *Version managers* — Tools for pinning runtime versions in reproducibility lockfiles.

---

## 9. Security Implications

### Evidence Tampering Risk

Without integrity controls, a malicious actor (or honest mistake) can alter evidence:
- **Log injection**: Modifying HTTP logs to hide/forge requests.
- **Screenshot manipulation**: Editing images to show false positives.
- **Timestamp backdating**: Claiming earlier discovery for priority.

**Mitigation**: Hash + sign + timestamp immediately upon creation. Store manifests in append-only Git history.

### Reproducibility Failure

Non-reproducible PoCs waste triager time and damage researcher credibility:
- **Environment drift**: Different library versions behave differently (e.g., `requests` cookie handling changes).
- **Stateful targets**: PoC modifies target state (creates user, changes config), breaking re-runs.
- **Timing dependencies**: Race conditions that only manifest under specific load.

**Mitigation**: Pin all dependencies; design idempotent PoCs; document required target state.

### Chain-of-Custody Gaps

In legal or high-stakes bounty contexts (e.g., VDP with legal safe harbor), gaps in custody documentation can invalidate evidence:
- **Unlogged access**: Evidence files copied/viewed without record.
- **Transfer without receipt**: Sending evidence to program without acknowledgment.
- **Storage on untrusted media**: Cloud drives without encryption or access logs.

**Mitigation**: Log every access/transfer in notebook; use encrypted, access-controlled storage; request signed receipt from triage.

### Sensitive Data in Evidence

Evidence may contain PII, credentials, or proprietary data:
- **HTTP logs**: Authorization headers, session cookies, personal data in responses.
- **Screenshots**: Visible customer data, internal tooling.
- **PoC output**: Extracted database records, API keys.

**Mitigation**: Redact sensitive fields in evidence copies for report; keep full evidence in encrypted archive; follow program data handling requirements.

---

## 10. Real-World Industry Context

### Bug Bounty Platform Expectations

- **HackerOne**: Requires "clear steps to reproduce" with "supporting evidence (screenshots, videos, logs)." Structured JSON findings via API encouraged.
- **Bugcrowd**: "Reproducibility is critical"; recommends "cURL commands or scripts" and "video walkthroughs."
- **Intigriti**: Emphasizes "detailed reproduction steps" and "impact demonstration."
- **YesWeHack**: Accepts "automated PoC scripts" and "request/response pairs."

### Enterprise Vulnerability Disclosure

Large vendors (Google, Microsoft, Apple) publish **Vulnerability Reporting Guidelines** specifying:
- Required evidence format (often Markdown + HTTP archives).
- PGP key for encrypted submission.
- Expected timeline for acknowledgment and triage.
- Coordination for public disclosure timing.

### Legal and Compliance

- **Computer Fraud and Abuse Act (CFAA) / UK Computer Misuse Act**: Authorized testing scope must be documented; evidence of staying in scope protects researcher.
- **GDPR / CCPA**: Personal data in evidence must be handled per regulation; minimization and pseudonymization required.
- **Chain of custody**: In litigation (e.g., vulnerability exploited in breach), research evidence may be subpoenaed; proper handling withstands scrutiny.

### Tooling Ecosystem

- **Note-taking**: Obsidian (local Markdown + Git), Logseq (outliner + Git), Joplin (E2E encrypted), VS Code + Markdown extensions.
- **HTTP archiving**: HAR (HTTP Archive) format via browser DevTools, `mitmproxy`, `httpx -json`, `curl --trace-ascii`.
- **Screen recording**: `asciinema` (terminal), `ffmpeg`/`obs` (GUI), `vhs` (terminal GIFs).
- **Signing/timestamping**: `gpg`, `cosign` (Keyless signing with Fulcio/Rekor), `openssl ts`, `sigstore` tooling.
- **Report generation**: `pandoc` (Markdown → PDF/HTML/DOCX), custom Jinja2 templates, `drone-ci`/`github-actions` for automated builds.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
sequenceDiagram
    participant R as Researcher
    participant N as Notebook (Git)
    participant E as Evidence Store
    participant M as Manifest + Sign + Timestamp
    participant T as TSA (RFC 3161)
    participant P as Program/Triage

    Note over R, P: Discovery Phase
    R->>N: Write session notes (commit)
    R->>E: Save raw evidence (HAR, screenshots, logs)
    R->>M: Run generate-manifest.sh
    M->>T: Submit timestamp query (TSQ)
    T-->>M: Return timestamp token (TSR)
    M->>N: Commit manifest.sha256, .asc, .tsr

    Note over R, P: PoC Development
    R->>N: Document hypothesis & test plan
    R->>E: Save PoC script (poc/)
    R->>E: Run PoC → save output (poc-output/)
    R->>M: Regenerate manifest (includes new files)
    M->>T: Timestamp updated manifest
    M->>N: Commit updated manifest

    Note over R, P: Reporting
    R->>N: Draft finding in findings.yaml
    R->>N: Generate report.md via template
    R->>P: Submit report + evidence package
    P->>R: Acknowledgment (receipt)
    R->>N: Log receipt in notebook
```

**Figure 21.2:** *Evidence Lifecycle Sequence Diagram.* Shows the end-to-end flow from discovery through reporting. Researcher writes notes to Git-backed notebook, saves raw evidence, generates manifest with hashes, signs with GPG, timestamps via RFC 3161 TSA. PoC development follows same pattern. Final report submitted to program with evidence package; program acknowledgment logged in notebook for chain of custody.

```mermaid
flowchart LR
    subgraph "Evidence Package Structure"
    A[engagement-<prog>-<date>/]
    A --> B[notebook/]
    A --> C[evidence/]
    A --> D[poc/]
    A --> E[manifests/]
    A --> F[report/]
    A --> G[environment.lock]

    B --> B1[YYYY-MM-DD-phase.md]
    C --> C1[http-logs/*.har]
    C --> C2[screenshots/*.png]
    C --> C3[tool-output/*.json]
    D --> D1[<vuln>-<target>.py]
    D --> D2[<vuln>-<target>.sh]
    E --> E1[manifest.sha256]
    E --> E2[manifest.sha256.asc]
    E --> E3[manifest.tsr]
    F --> F1[findings.yaml]
    F --> F2[report.md]
    F --> F3[report.pdf]
    end

    style A fill:#69f,stroke:#333
    style E fill:#f96,stroke:#333
    style D fill:#9f9,stroke:#333
```

**Figure 21.3:** *Standardized Evidence Package Directory Layout.* Shows the recommended folder structure for a research engagement. Each top-level directory has a specific purpose: notebook for chronological notes, evidence for raw artifacts, poc for reproducible scripts, manifests for integrity proofs, report for deliverables, and environment.lock for pinned dependencies.

---

## 12. Source-Code Examples Where Appropriate

### Example 21.1: Research Session Note Template (Markdown)

```markdown
---
session: 2024-01-15-001
program: example-corp
phase: reconnaissance
target: api.example.com
scope_ref: "https://bugcrowd.com/example-corp#scope"
tags: [recon, api, graphql]
---

# Session 2024-01-15-001 — API Reconnaissance

## Objective
Map GraphQL API attack surface on `api.example.com` per program scope.

## Tools
- `nuclei -t nuclei-templates/ -u https://api.example.com/graphql -jsonl`
- `graphql-cop` (introspection)
- `httpx -json` for endpoint discovery

## Actions & Observations

### 14:32 UTC — Introspection Query
```bash
curl -X POST https://api.example.com/graphql \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"__schema { types { name fields { name type { name kind ofType } } } }"}'
```
- **Result**: Full schema returned (200 OK). No introspection disable.
- **Evidence**: `evidence/http-logs/2024-01-15-1432-introspection.har`

### 14:45 UTC — Nuclei Scan
```bash
nuclei -t ~/nuclei-templates/ -u https://api.example.com/graphql \
  -H "Authorization: Bearer $TOKEN" -jsonl > evidence/tool-output/nuclei-20240115.jsonl
```
- **Findings**: 3 info, 1 low (GraphQL introspection enabled), 0 medium/high.
- **Note**: Low finding expected; not in scope for bounty but documented.

### 15:10 UTC — Mutation Enumeration
Extracted 47 mutations from schema. Notable:
- `createUser(input: CreateUserInput!)` — requires admin role?
- `updateProfile(input: UpdateProfileInput!)` — potential IDOR vector.
- `deleteAsset(id: ID!)` — potential authorization bypass.

## Hypotheses Generated
1. **H1**: `updateProfile` lacks ownership check → IDOR on user profiles.
2. **H2**: `deleteAsset` lacks authorization → horizontal privilege escalation.

## Next Steps
- Test H1 with two test accounts (create via program-provided sandbox).
- Test H2 with asset IDs from different users.

## Evidence Index
| File | Hash (SHA-256) | Description |
|------|----------------|-------------|
| evidence/http-logs/2024-01-15-1432-introspection.har | `a1b2c3d4...` | Full introspection request/response |
| evidence/tool-output/nuclei-20240115.jsonl | `e5f6g7h8...` | Nuclei JSONL output |
| evidence/screenshots/2024-01-15-1510-schema.png | `i9j0k1l2...` | GraphQL schema visualization |

## Commit
```bash
git add notebook/2024-01-15-recon.md evidence/http-logs/2024-01-15-1432-introspection.har evidence/tool-output/nuclei-20240115.jsonl evidence/screenshots/2024-01-15-1510-schema.png
git commit -m "[recon] GraphQL introspection & mutation enumeration — H1, H2 generated"
```
```

### Example 21.2: Evidence Collection Automation (GitHub Actions)

```yaml
# .github/workflows/evidence-collection.yml
# Runs on every push to engagement repo; builds evidence package

name: Evidence Collection & Verification

on:
  push:
    branches: [main]
  workflow_dispatch:

env:
  GPG_KEY_ID: ${{ secrets.GPG_KEY_ID }}
  TSA_URL: "https://freetsa.org/tsr"

jobs:
  build-evidence-package:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write  # For keyless signing with cosign/sigstore

    steps:
      - name: Checkout engagement repo
        uses: actions/checkout@v4
        with:
          fetch-depth: 0  # Full history for manifest

      - name: Install tools
        run: |
          sudo apt-get update && sudo apt-get install -y gnupg openssl jq
          # cosign for keyless signing (optional)
          curl -sSL https://github.com/sigstore/cosign/releases/latest/download/cosign-linux-amd64 -o /usr/local/bin/cosign
          chmod +x /usr/local/bin/cosign

      - name: Generate manifest
        id: manifest
        run: |
          mkdir -p manifests
          find evidence -type f -print0 | sort -z | xargs -0 sha256sum > manifests/manifest.sha256
          echo "manifest_path=manifests/manifest.sha256" >> $GITHUB_OUTPUT

      - name: GPG clearsign manifest
        if: env.GPG_KEY_ID != ''
        run: |
          echo "${{ secrets.GPG_PRIVATE_KEY }}" | gpg --import --batch --yes
          gpg --clearsign --output manifests/manifest.sha256.asc manifests/manifest.sha256

      - name: RFC 3161 Timestamp
        run: |
          openssl ts -query -data manifests/manifest.sha256 -cert -sha256 -out manifests/manifest.tsq
          curl -s -H "Content-Type: application/timestamp-query" \
            --data-binary @manifests/manifest.tsq \
            "${{ env.TSA_URL }}" > manifests/manifest.tsr
          # Verify
          openssl ts -verify -data manifests/manifest.sha256 -in manifests/manifest.tsr -CAfile /etc/ssl/certs/ca-certificates.crt

      - name: Commit manifests
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add manifests/
          git commit -m "[auto] Update evidence manifests $(date -u +%Y-%m-%dT%H:%M:%SZ)" || echo "No changes"
          git push

      - name: Build evidence package artifact
        run: |
          tar -czf evidence-package-$(date -u +%Y%m%d-%H%M%S).tar.gz \
            notebook/ evidence/ poc/ manifests/ report/ environment.lock
          echo "package_path=evidence-package-$(date -u +%Y%m%d-%H%M%S).tar.gz" >> $GITHUB_OUTPUT

      - name: Upload evidence package
        uses: actions/upload-artifact@v4
        with:
          name: evidence-package
          path: ${{ steps.build-evidence-package.outputs.package_path }}
          retention-days: 90
```

### Example 21.3: Report Generation from Structured Findings (Python)

```python
#!/usr/bin/env python3
"""
generate-report.py — Render findings.yaml to report.md and report.pdf
Uses Jinja2 template + Pandoc for PDF.
"""

import yaml
import jinja2
import subprocess
import sys
from pathlib import Path
from datetime import datetime

TEMPLATE = """# Vulnerability Report: {{ program }}

**Researcher**: {{ researcher }}
**Date**: {{ date }}
**Program**: {{ program }}
**Scope**: {{ scope }}

---

{% for finding in findings %}
## {{ loop.index }}. {{ finding.title }}

| Field | Value |
|-------|-------|
| **Type** | {{ finding.type }} |
| **Severity** | {{ finding.severity }} |
| **Target** | {{ finding.target }} |
| **Status** | {{ finding.status }} |
| **CVSS 4.0** | {{ finding.cvss_vector \| default('N/A') }} |
| **Discovery Date** | {{ finding.discovered }} |

### Description
{{ finding.description }}

### Steps to Reproduce
{% for step in finding.reproduction_steps %}
{{ loop.index }}. {{ step }}
{% endfor %}

### Proof of Concept
```bash
{{ finding.poc_command }}
```

### Evidence
{% for ev in finding.evidence %}
- **{{ ev.label }}**: `{{ ev.path }}` (SHA-256: `{{ ev.hash }}`)
{% endfor %}

### Impact
{{ finding.impact }}

### Remediation
{{ finding.remediation }}

### References
{% for ref in finding.references %}
- {{ ref }}
{% endfor %}

---
{% endfor %}

## Appendix: Evidence Manifest
See `manifests/manifest.sha256.asc` for signed integrity manifest with RFC 3161 timestamp.

## Appendix: Chain of Custody
{% for entry in custody_log %}
- **{{ entry.timestamp }}**: {{ entry.action }} by {{ entry.actor }}
{% endfor %}
"""

def main():
    findings_path = Path("report/findings.yaml")
    if not findings_path.exists():
        sys.stderr.write("ERROR: report/findings.yaml not found\n")
        sys.exit(1)

    data = yaml.safe_load(findings_path.read_text())

    # Render Markdown
    template = jinja2.Template(TEMPLATE)
    report_md = template.render(**data, date=datetime.utcnow().strftime("%Y-%m-%d"))
    Path("report/report.md").write_text(report_md)

    # Render PDF via Pandoc
    try:
        subprocess.run([
            "pandoc", "report/report.md",
            "-o", "report/report.pdf",
            "--pdf-engine=weasyprint",
            "--toc", "--number-sections",
            "-V", "geometry:margin=1in",
            "-V", "fontsize=11pt"
        ], check=True)
        print("[+] Generated report/report.pdf")
    except (subprocess.CalledProcessError, FileNotFoundError) as e:
        sys.stderr.write(f"WARNING: PDF generation failed: {e}\n")

if __name__ == "__main__":
    main()
```

---

## 13. Defensive Tool Installation and Configuration

### Kali Linux (Bash)

```bash
# Core tooling for evidence workflow
sudo apt update && sudo apt install -y \
  git gnupg openssl jq curl ffmpeg asciinema \
  python3 python3-pip python3-venv \
  pandoc weasyprint \
  shellcheck  # for PoC script linting

# Python packages (user install, or use pipx)
pipx install nuclei ffuf httpx nuclei-templates
pipx install graphql-cop
pipx install yq  # YAML processor

# GPG key generation (run once)
gpg --full-generate-key
# Choose: RSA/RSA, 4096 bits, no expiry (or 2y), real name + email
# Export public key for program submission
gpg --armor --export "your@email.com" > gpg-public-key.asc

# Configure Git for signing commits
git config --global user.name "Researcher Handle"
git config --global user.email "your@email.com"
git config --global commit.gpgsign true
git config --global user.signingkey $(gpg --list-secret-keys --keyid-format=long | grep sec | head -1 | awk '{print $2}' | cut -d'/' -f2)
```

### Windows (PowerShell 7+ / WSL2)

```powershell
# Windows native (PowerShell 7+)
winget install -e --id Git.Git
winget install -e --id GnuPG.GnuPG
winget install -e --id OpenSSL.OpenSSL
winget install -e --id jqlang.jq
winget install -e --id FFmpeg.FFmpeg
winget install -e --id Python.Python.3.11
winget install -e --id Pandoc.Pandoc

# Python packages via pipx
pipx install nuclei ffuf httpx
pipx install graphql-cop
pipx install yq

# GPG key generation
gpg --full-generate-key
# Export public key
gpg --armor --export "your@email.com" > gpg-public-key.asc

# Git signing config
git config --global user.name "Researcher Handle"
git config --global user.email "your@email.com"
git config --global commit.gpgsign true
$keyId = (gpg --list-secret-keys --keyid-format=long | Select-String 'sec').ToString().Split()[1].Split('/')[1]
git config --global user.signingkey $keyId

# WSL2 Ubuntu (run inside WSL)
# sudo apt update && sudo apt install -y git gnupg openssl jq curl ffmpeg asciinema python3 python3-pip pandoc weasyprint
# pipx install nuclei ffuf httpx graphql-cop yq
```

### Container-Based Reproducible Environment (Docker/Podman)

```dockerfile
# Dockerfile.evidence — Pinned environment for PoC execution
FROM python:3.11.9-slim-bookworm AS base

# Install system tools (pinned versions via apt)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git=1:2.39.5-0+deb12u1 \
    gnupg=2.2.40-1.1 \
    openssl=3.0.14-1~deb12u1 \
    jq=1.6-2.1 \
    curl=7.88.1-10+deb12u5 \
    ffmpeg=7:5.1.6-0+deb12u1 \
    pandoc=2.19.2-1 \
    && rm -rf /var/lib/apt/lists/*

# Install Python tools via pipx (pinned)
RUN pip install --no-cache-dir pipx==1.5.0 && \
    pipx install nuclei==3.2.1 && \
    pipx install ffuf==2.1.0 && \
    pipx install httpx==1.6.2 && \
    pipx install graphql-cop==1.0.0 && \
    pipx install yq==3.4.1 && \
    pipx ensurepath

# Create non-root user
RUN useradd -m -s /bin/bash researcher
USER researcher
WORKDIR /home/researcher

# Entrypoint for interactive use
ENTRYPOINT ["/bin/bash"]
```

Build and use:
```bash
# Build (produces deterministic image digest)
docker build -t evidence-env:2024.01 -f Dockerfile.evidence .
# Run with evidence mounted
docker run -it --rm -v $(pwd):/workspace evidence-env:2024.01
# Inside container: run PoCs, generate manifests
```

---

## 14. Safe Practical Exercises

### Exercise 21.1: Initialize a Research Engagement Repository
1. Create directory: `mkdir engagement-example-corp-20240115 && cd $_`
2. Initialize Git: `git init && git commit --allow-empty -m "chore: init engagement repo"`
3. Create folder structure: `mkdir -p notebook evidence/http-logs evidence/screenshots evidence/tool-output poc manifests report`
4. Create first session note using Example 21.1 template.
5. Commit: `git add . && git commit -m "[init] Engagement structure and first session note"`
6. Generate GPG key if not exists; configure Git signing.
7. Sign the commit: `git commit --amend --no-edit -S`
8. Verify: `git log --show-signature -1`

### Exercise 21.2: Capture and Hash HTTP Evidence
1. Start a local test server: `python3 -m http.server 8080` (in separate terminal)
2. Capture request/response with curl: `curl -v http://localhost:8080/ 2>&1 | tee evidence/http-logs/test-request.log`
3. Save as HAR using `httpx`: `httpx -u http://localhost:8080 -json -o evidence/http-logs/test-request.json`
4. Generate manifest: `find evidence -type f -print0 | sort -z | xargs -0 sha256sum > manifests/manifest.sha256`
5. GPG clearsign: `gpg --clearsign --output manifests/manifest.sha256.asc manifests/manifest.sha256`
6. Verify signature: `gpg --verify manifests/manifest.sha256.asc`
7. Commit evidence and manifest.

### Exercise 21.3: Create a Parameterized, Reproducible PoC
1. Write a Python PoC script following the template in Section 6 (use a harmless test: check for security headers on a target).
2. Pin dependencies in `environment.lock`: `pip freeze > environment.lock` (or `pip-compile`).
3. Test with `TARGET_BASE=http://localhost:8080 AUTH_TOKEN=dummy python3 poc.py`
4. Verify output is JSON Lines.
5. Run twice; confirm idempotent (no side effects on target).
6. Add to `poc/` and commit.

### Exercise 21.4: RFC 3161 Timestamp a Manifest
1. Generate manifest as in Exercise 21.2.
2. Create timestamp query: `openssl ts -query -data manifests/manifest.sha256 -cert -sha256 -out manifests/manifest.tsq`
3. Submit to FreeTSA: `curl -s -H "Content-Type: application/timestamp-query" --data-binary @manifests/manifest.tsq https://freetsa.org/tsr > manifests/manifest.tsr`
4. Verify: `openssl ts -verify -data manifests/manifest.sha256 -in manifests/manifest.tsr -CAfile /etc/ssl/certs/ca-certificates.crt`
5. Check output: "Verification: OK"
6. Commit timestamp token.

### Exercise 21.5: Generate a Report from Structured Findings
1. Create `report/findings.yaml` with one sample finding (use template from Example 21.3).
2. Run `python3 generate-report.py`.
3. Verify `report/report.md` and `report/report.pdf` are created.
4. Open PDF; confirm formatting, evidence links, chain of custody section.
5. Commit report artifacts.

---

## 15. Expected Results

- **Exercise 21.1**: Initialized Git repo with signed commits, proper folder structure, first session note committed.
- **Exercise 21.2**: HTTP evidence captured in HAR/log format; manifest generated with SHA-256 hashes; GPG clearsign verified.
- **Exercise 21.3**: PoC script runs with environment variables, outputs JSONL, is idempotent, dependencies pinned in `environment.lock`.
- **Exercise 21.4**: RFC 3161 timestamp token obtained from FreeTSA; verification passes; token committed.
- **Exercise 21.5**: Markdown and PDF reports generated from `findings.yaml`; includes all findings, evidence references, manifest appendix, chain-of-custody log.

---

## 16. Common Mistakes

- **Committing unsigned commits**: Breaks chain of custody; always sign (`-S`) or configure `commit.gpgsign true`.
- **Hardcoding targets in PoCs**: Makes PoC non-reusable; always parameterize via environment/config.
- **Forgetting to pin dependencies**: `requests` version drift breaks PoCs; use `pip freeze`/`pip-compile`/`uv lock`.
- **Manifest doesn't cover all evidence**: Missing files = gaps in integrity; run manifest generation on *entire* `evidence/` tree.
- **Using screenshot-only evidence**: Screenshots lack request/response detail; always pair with HAR/logs.
- **No timestamp on manifest**: Without trusted timestamp, creation time is unverifiable; always RFC 3161 stamp.
- **Storing secrets in repo**: API tokens, credentials in notebooks/evidence; use `.gitignore` and environment variables.
- **Single large commit per engagement**: Loses timeline granularity; commit per session.
- **Ignoring program evidence format requirements**: Some programs require specific JSON schema; check before submitting.
- **Not logging program acknowledgment**: Chain of custody incomplete without triage receipt.

---

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `gpg: signing failed: No secret key` | GPG key not generated or not in keyring | Run `gpg --full-generate-key`; verify with `gpg --list-secret-keys`; configure `user.signingkey`. |
| `gpg --verify` shows "BAD signature" | Manifest file modified after signing | Regenerate manifest from current evidence, re-sign. Never edit signed manifest. |
| `openssl ts -verify` fails with "verification failed" | TSA certificate not in trust store or manifest changed | Add TSA root CA to `/etc/ssl/certs/` or use `-CAfile`; ensure manifest matches timestamped data. |
| `pandoc: weasyprint not found` | PDF engine missing | Install `weasyprint` (`pipx install weasyprint`) or use `--pdf-engine=wkhtmltopdf`. |
| `nuclei: command not found` | Tool not in PATH | Ensure `pipx ensurepath` run; restart shell; or use full path `~/.local/bin/nuclei`. |
| `docker build` produces different digest each time | Non-deterministic build (timestamps, apt cache) | Use `--no-cache` or pin base image digest; avoid `apt-get update` in Dockerfile without fixed package versions. |
| `PoC works locally but fails in CI` | Environment differences (network, DNS, secrets) | Use same container image; inject secrets via CI secrets; mock external dependencies in tests. |
| `Git push rejected: non-fast-forward` | Force-pushed or history rewritten | Avoid rewriting shared history; if solo repo, `git push --force-with-lease` after verifying. |

---

## 18. Defensive Implementation

- **Automated Integrity Pipeline**: CI/CD workflow (Example 21.2) runs on every commit: generates manifest → signs → timestamps → commits manifests. Prevents unsigned evidence from accumulating.
- **Immutable Evidence Storage**: Store evidence packages in append-only storage (WORM S3 bucket, Git with protected branches, IPFS with pinning). Disable deletion/modification via IAM policy.
- **Redaction Pipeline**: Automated redaction of sensitive fields (Authorization headers, PII) from evidence copies used in reports. Tool: custom script + `jq` filters run in CI before packaging.
- **Dependency Pinning Enforcement**: Pre-commit hook runs `pip check` and verifies `environment.lock` matches `pip freeze`; fails commit if drift detected.
- **PoC Regression Testing**: CI runs all PoCs in `poc/` against a local test target (e.g., Juice Shop in container) on every push; fails if output schema changes or PoC errors.
- **Chain-of-Custody Ledger**: Append-only JSONL log (`custody.log`) recording every evidence access/transfer with timestamp, actor, action. Signed and timestamped daily.
- **Program-Specific Evidence Templates**: Maintain per-program `findings.yaml` schema and report template; CI validates findings against schema before report generation.

---

## 19. Remediation Techniques

If evidence integrity is questioned:

1. **Verify Manifest**: `gpg --verify manifests/manifest.sha256.asc` → confirms manifest unchanged since signing.
2. **Verify Timestamp**: `openssl ts -verify -data manifests/manifest.sha256 -in manifests/manifest.tsr -CAfile ca-certs.pem` → proves existence at timestamp time.
3. **Verify Individual Files**: `sha256sum -c manifests/manifest.sha256` → confirms each evidence file matches manifest.
4. **Git History Audit**: `git log --oneline --show-signature` → shows signed commit chain; any unsigned commit is a gap.
5. **Re-run PoC**: Execute PoC from `poc/` with same environment (`docker run evidence-env:2024.01`); compare output to `evidence/poc-output/`.
6. **Program Receipt**: Present program acknowledgment email/ticket with timestamp matching custody log.

If sensitive data leaked in evidence:
1. Rotate any exposed credentials immediately.
2. Notify program per their disclosure policy.
3. Redact leaked data from all distributed copies (report, evidence package).
4. Document incident in custody log.

---

## 20. Security Verification

```bash
#!/usr/bin/env bash
# verify-evidence.sh — Full integrity verification for engagement repo

set -euo pipefail

echo "[+] Verifying GPG signatures on commits..."
git log --show-signature --oneline -20 | grep -E '(Good signature|Bad signature|no signature)' || true

echo "[+] Verifying manifest signature..."
if [[ -f manifests/manifest.sha256.asc ]]; then
    gpg --verify manifests/manifest.sha256.asc manifests/manifest.sha256
else
    echo "  [-] No manifest signature found"
fi

echo "[+] Verifying RFC 3161 timestamp..."
if [[ -f manifests/manifest.tsr ]]; then
    openssl ts -verify -data manifests/manifest.sha256 -in manifests/manifest.tsr -CAfile /etc/ssl/certs/ca-certificates.crt
else
    echo "  [-] No timestamp token found"
fi

echo "[+] Verifying evidence file hashes..."
if [[ -f manifests/manifest.sha256 ]]; then
    sha256sum -c manifests/manifest.sha256
else
    echo "  [-] No manifest found"
fi

echo "[+] Verifying PoC reproducibility..."
for poc in poc/*.py poc/*.sh; do
    [[ -f "$poc" ]] || continue
    echo "  Testing $poc..."
    # Run in container for isolation (requires Dockerfile.evidence built)
    # docker run --rm -v $(pwd):/workspace evidence-env:2024.01 bash -c "cd /workspace && $poc" > /tmp/poc-out.jsonl 2>&1 || echo "    FAILED"
done

echo "[+] Verifying environment lock..."
if [[ -f environment.lock ]]; then
    pip freeze | diff -u environment.lock - || echo "  [!] Environment drift detected"
else
    echo "  [-] No environment.lock found"
fi

echo "[+] Verification complete."
```

---

## 21. Chapter Summary

This chapter established a complete framework for professional bug bounty research documentation. We covered the research lifecycle from reconnaissance through reporting, evidence classification (observational, computational, testimonial, environmental), and the three-pillar integrity model: cryptographic hashing (SHA-256), digital signatures (GPG clearsign), and trusted timestamping (RFC 3161). The Git-backed notebook workflow provides an immutable, timestamped timeline. Reproducible PoCs require parameterization, dependency pinning, idempotency, and machine-readable output. The standardized evidence package structure (notebook, evidence, poc, manifests, report, environment.lock) ensures all artifacts are organized, verifiable, and program-ready. Automation via CI/CD pipelines enforces integrity checks, regression testing, and report generation. Chain-of-custody logging completes the picture for legal defensibility.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What three cryptographic primitives combine to provide evidence integrity, authenticity, and trusted timing?**  
   **Answer**: SHA-256 hashing (integrity), GPG clearsign (authenticity/non-repudiation), RFC 3161 timestamp (trusted timing). Hash detects modification; signature binds to identity; timestamp proves existence at a specific time.

2. **Q: Why must a PoC script be parameterized rather than hardcoding the target URL and credentials?**  
   **Answer**: Parameterization allows the triager to run the PoC against their own environment (staging, different endpoint) without modifying the script. It also prevents accidental credential leakage in the repo and enables CI testing against controlled targets.

3. **Q: What is the difference between a Git commit timestamp and an RFC 3161 timestamp, and why do you need both?**  
   **Answer**: Git commit timestamp is local and mutable (can be rebased, amended, or clock-skewed). RFC 3161 timestamp is from an independent TSA with a trusted certificate chain, providing cryptographic proof of existence at a specific time that cannot be forged by the researcher.

4. **Q: How does a manifest.sha256 file enable detection of evidence tampering?**  
   **Answer**: The manifest lists every evidence file with its SHA-256 hash. Any modification to any file changes its hash, causing `sha256sum -c manifest.sha256` to fail. The manifest itself is signed and timestamped, so it cannot be silently replaced.

5. **Q: What should you do if a program requires a specific evidence format (e.g., HackerOne's structured JSON) that differs from your standard package?**  
   **Answer**: Maintain your canonical evidence package internally. Use a CI job or script to transform `findings.yaml` into the program's required format at submission time. Never mutate your source evidence to match a platform's schema.

---

## 23. Practical Assignments

1. **Assignment 21.1**: Build a complete engagement repository for a past or simulated bug bounty target (use a local vulnerable app like Juice Shop or DVWA). Include: 5+ session notes spanning recon → analysis → PoC → verification, 10+ evidence files (HAR, screenshots, tool output), 2 parameterized PoC scripts (one Python, one Bash), signed manifests with RFC 3161 timestamps, a generated PDF report, and a custody log. Verify end-to-end with `verify-evidence.sh`.

2. **Assignment 21.2**: Create a GitHub Actions workflow (extending Example 21.2) that: (a) runs on every push, (b) spins up a test target (Juice Shop container), (c) executes all PoCs in `poc/` against it, (d) compares output to committed `evidence/poc-output/` (fail on diff), (e) regenerates manifests, signs, timestamps, (f) builds PDF report, (g) uploads evidence package as artifact. Test by introducing a breaking change to a PoC and confirming CI fails.

---

## 24. References

- National Institute of Standards and Technology (NIST). (2006). *Guide to Integrating Forensic Techniques into Incident Response*. NIST SP 800-86.
- National Institute of Standards and Technology (NIST). (2014). *Guideline on Mobile Device Forensics*. NIST SP 800-101 Revision 1.
- International Organization for Standardization (ISO). (2012). *Information technology — Security techniques — Guidelines for identification, collection, acquisition, and preservation of digital evidence*. ISO/IEC 27037.
- Internet Engineering Task Force (IETF). (2001). *Internet X.509 Public Key Infrastructure Time-Stamp Protocol (TSP)*. RFC 3161.
- Internet Engineering Task Force (IETF). (2024). *OpenPGP Message Format*. RFC 9580 (obsoletes RFC 4880).
- OWASP Foundation. (2023). *Web Security Testing Guide v4.2*. Sections: WSTG-INFO-*, WSTG-REPT-*.
- HackerOne. (2024). *Vulnerability Disclosure Guidelines: Writing a Great Report*.
- Bugcrowd. (2024). *Researcher Resources: Writing a Good Bug Report*.
- Sigstore Project. (2024). *Keyless Signing with Cosign and Fulcio*. https://docs.sigstore.dev/
- FreeTSA. (2024). *Free Time Stamping Authority*. https://freetsa.org/
- Pandoc. (2024). *Pandoc User's Guide*. https://pandoc.org/MANUAL.html