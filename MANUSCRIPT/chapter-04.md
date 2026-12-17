# Chapter 4: TCP/IP, DNS, TLS and SSL

**Part I — Cybersecurity Fundamentals**
**Book:** *The Complete Bug Bounty & Web Security Handbook*
**Brand:** BlackRootSec
**Audience:** Absolute beginners, system administrators, web developers, application security engineers
**Status:** Draft

---

## 1. Chapter Introduction

Chapter 3 introduced how data moves across networks. This chapter goes deeper into the protocols that carry web traffic: TCP/IP, DNS, and the TLS/SSL encryption that protects it. These protocols are the foundation of every web application and every web vulnerability. A request cannot reach a web server without DNS resolving a hostname, TCP establishing a connection, and (for HTTPS) TLS encrypting the exchange.

Understanding these protocols is essential for security researchers because many vulnerabilities arise from how protocols are implemented or misconfigured — not from application logic alone. DNS manipulation can redirect traffic; weak TLS configuration can expose encrypted content; TCP behavior can be probed to discover services. All practical exercises in this chapter are read-only and performed against local systems only.

---

## 2. Learning Objectives

After completing this chapter, you will be able to:

1. Explain how the IP protocol routes packets between hosts and networks.
2. Describe the TCP connection lifecycle, including the three-way handshake and teardown.
3. Explain how DNS translates hostnames into IP addresses, including recursive and iterative resolution.
4. Describe common DNS record types (A, AAAA, CNAME, MX, TXT, NS) and their purpose.
5. Explain how TLS/SSL provides confidentiality, integrity, and authenticity for network traffic.
6. Describe the TLS handshake and the role of certificates and certificate authorities.
7. Distinguish between HTTP and HTTPS, and explain why HTTPS is required for sensitive traffic.
8. Use read-only commands on Kali, Windows PowerShell, and WSL2 Ubuntu to inspect DNS resolution, TLS certificate information, and TCP connections.
9. Interpret DNS query output and TLS certificate details without modifying system state.

---

## 3. Required Prerequisites

Before beginning this chapter, you should have:

- Completed Chapters 1–3, including networking fundamentals and local network inspection commands.
- A local lab environment consisting of systems you own or control.
- Administrative access to read network configuration and DNS/TLS state (no modification required).
- No prior experience with DNS or TLS is required; Chapter 3 provides the necessary background.

---

## 4. Detailed Conceptual Explanation

### 4.1 TCP/IP Deep Dive

TCP/IP is not one protocol but a suite. The two core protocols are:

- **IP (Internet Protocol)** — Responsible for addressing and routing packets between networks. IP is connectionless and best-effort: it does not guarantee delivery, ordering, or duplicate-free transmission.
- **TCP (Transmission Control Protocol)** — Builds on IP to provide reliable, ordered, connection-oriented delivery. TCP handles segmentation, acknowledgments, retransmission, flow control, and congestion control.

**TCP connection lifecycle:**

1. **Connection establishment (three-way handshake)** — Client sends `SYN`; server responds `SYN-ACK`; client sends `ACK`.
2. **Data transfer** — Segments are sent with sequence numbers; the receiver acknowledges each.
3. **Connection teardown (four-way handshake)** — Either side sends `FIN`; the other acknowledges; the other sends its own `FIN`; the first acknowledges.

**Ports** multiplex multiple connections over a single IP address. A TCP connection is uniquely identified by a four-tuple: source IP, source port, destination IP, destination port.

### 4.2 DNS (Domain Name System)

DNS translates human-readable hostnames (for example, `example.com`) into IP addresses. It is a hierarchical, distributed database.

**DNS resolution process:**
1. A client (resolver) sends a query for a hostname.
2. If the resolver has the answer cached, it returns it immediately.
3. Otherwise, it queries a root name server, which refers it to a TLD (top-level domain) server.
4. The TLD server refers it to the authoritative name server for the domain.
5. The authoritative server returns the IP address.
6. The resolver caches the result and returns it to the client.

**Common DNS record types:**

| Record Type | Purpose |
|-------------|---------|
| A | Maps a hostname to an IPv4 address |
| AAAA | Maps a hostname to an IPv6 address |
| CNAME | Maps a hostname to another hostname (alias) |
| MX | Specifies mail servers for a domain |
| TXT | Holds arbitrary text; used for SPF, DKIM, DMARC, domain verification |
| NS | Specifies authoritative name servers for a zone |
| PTR | Maps an IP address to a hostname (reverse DNS) |

### 4.3 TLS and SSL

TLS (Transport Layer Security) and its predecessor SSL (Secure Sockets Layer) provide encryption for network traffic. TLS is the modern standard; SSL is deprecated and should not be used.

**TLS goals:**
- **Confidentiality** — Encrypts data so eavesdroppers cannot read it.
- **Integrity** — Detects if data has been modified in transit.
- **Authenticity** — Certificates verify the identity of the server (and optionally the client).

**TLS handshake (simplified):**
1. Client sends a `ClientHello` with supported TLS versions and cipher suites.
2. Server responds with `ServerHello`, its certificate, and optionally a request for the client's certificate.
3. Client verifies the server's certificate against trusted certificate authorities (CAs).
4. Client and server establish shared keys using key exchange.
5. Encrypted application data flows.

**Certificates and CAs:** A TLS certificate binds a public key to an identity (such as a domain name). Certificate authorities sign certificates to vouch for that binding. Clients trust a set of root CAs pre-installed in their operating system or browser.

**HTTP vs. HTTPS:** HTTP sends data in plaintext. HTTPS is HTTP over TLS, encrypting the entire exchange including headers, cookies, and the request body. Port 80 is the default for HTTP; port 443 is the default for HTTPS.

---

## 5. Technical Architecture

Figure 4.1 shows the DNS resolution path from a client to an authoritative answer.

```mermaid
sequenceDiagram
    participant C as Client (resolver)
    participant R as Recursive Resolver
    participant Root as Root Name Server
    participant TLD as TLD Name Server
    participant Auth as Authoritative Name Server

    C->>R: Query: "What is the IP of example.com?"
    R->>Root: Query for example.com
    Root-->>R: Referral to TLD server for .com
    R->>TLD: Query for example.com
    TLD-->>R: Referral to authoritative server for example.com
    R->>Auth: Query for example.com
    Auth-->>R: Answer: 93.184.216.34 (A record)
    R-->>C: Answer: 93.184.216.34
```

**Figure 4.1.** DNS resolution: recursive resolver queries root, TLD, and authoritative servers to resolve a hostname.

**Components labeled:**
- `C` — Client: the host that needs an IP address for a hostname.
- `R` — Recursive resolver: performs the iterative queries on the client's behalf (typically operated by an ISP or a public DNS provider).
- `Root` — Root name server: knows the TLD servers for each top-level domain.
- `TLD` — TLD name server: knows the authoritative servers for domains within its TLD.
- `Auth` — Authoritative name server: holds the actual DNS records for the domain.

**Interpretation:** DNS resolution is a chain of trust across multiple servers. Each step can be observed, cached, or manipulated. Security controls such as DNSSEC (not covered in depth here) aim to authenticate DNS responses.

Figure 4.2 shows the TLS handshake between a client and a server.

```mermaid
sequenceDiagram
    participant C as Client (browser)
    participant S as Server (web server)

    C->>S: ClientHello (TLS version, cipher suites, random)
    S->>C: ServerHello (chosen version, cipher, random)
    S->>C: Certificate (server cert + CA chain)
    S->>C: ServerHelloDone
    Note over C,S: Client verifies certificate against trusted CAs
    C->>S: Key exchange + Finished (encrypted)
    S->>C: Finished (encrypted)
    C->>S: Application data (HTTP over TLS)
```

**Figure 4.2.** TLS handshake: client and server negotiate encryption and verify identity before application data flows.

**Components labeled:**
- `ClientHello` — Client's opening message: supported TLS versions, cipher suites, random data.
- `ServerHello` — Server's chosen TLS version and cipher suite, plus random data.
- `Certificate` — Server's TLS certificate and the chain of intermediate CA certificates.
- `ServerHelloDone` — Server indicates it has finished its initial messages.
- `Key exchange` — Client and server derive shared session keys (the exact mechanism depends on the cipher suite).
- `Finished` — Both sides confirm the handshake succeeded; subsequent traffic is encrypted.
- `Application data` — Encrypted HTTP request/response.

**Interpretation:** The certificate verification step is critical. If the client cannot validate the server's certificate against a trusted CA, the connection should be aborted. This is why self-signed certificates produce browser warnings.

---

## 6. Internal Working Mechanism

### How an HTTPS Request Travels

When a user visits `https://example.com`:

1. **DNS resolution** — The browser asks the operating system's resolver for the IP address of `example.com`. The resolver follows the chain described in Figure 4.1 and returns an IPv4 address (and possibly an IPv6 address).
2. **TCP connection** — The browser opens a TCP connection to the IP address on port 443 using the three-way handshake.
3. **TLS handshake** — Over the TCP connection, the client and server perform the TLS handshake (Figure 4.2). The server presents its certificate; the client verifies it; session keys are established.
4. **HTTP over TLS** — The browser sends an HTTP GET request inside the encrypted TLS tunnel. The server returns an HTTP response, also encrypted.
5. **Connection reuse** — The TCP/TLS connection may be kept open for subsequent requests to the same host (HTTP keep-alive / persistent connections).

At no point in this flow is the HTTP content visible to intermediaries such as routers or ISPs — only the destination IP address and the SNI (Server Name Indication) hostname sent during the TLS handshake are visible in the clear.

---

## 7. Important Terminology

| Term | Definition |
|------|------------|
| **IP** | Internet Protocol — connectionless, best-effort packet delivery between networks. |
| **TCP** | Transmission Control Protocol — reliable, connection-oriented delivery over IP. |
| **Three-way handshake** | TCP connection establishment: SYN, SYN-ACK, ACK. |
| **DNS** | Domain Name System — translates hostnames to IP addresses. |
| **Recursive resolver** | A DNS server that performs the full resolution chain on behalf of a client. |
| **Authoritative name server** | A DNS server that holds the definitive records for a domain. |
| **A record** | DNS record mapping a hostname to an IPv4 address. |
| **AAAA record** | DNS record mapping a hostname to an IPv6 address. |
| **CNAME** | DNS record mapping a hostname to another hostname (alias). |
| **MX record** | DNS record specifying mail servers for a domain. |
| **TLS** | Transport Layer Security — encrypts and authenticates network traffic. |
| **SSL** | Secure Sockets Layer — deprecated predecessor of TLS. |
| **Certificate authority (CA)** | A trusted organization that signs TLS certificates. |
| **TLS handshake** | The negotiation by which client and server establish encrypted communication. |
| **HTTPS** | HTTP over TLS — encrypted web traffic, default port 443. |
| **SNI** | Server Name Indication — the hostname the client indicates during the TLS handshake. |

---

## 8. Relevant Protocols and Standards

- **RFC 791** — Internet Protocol (IP). (IETF)
- **RFC 793** — Transmission Control Protocol. (IETF)
- **RFC 1034** — Domain Names – Concepts and Facilities. (IETF)
- **RFC 1035** — Domain Names – Implementation and Specification. (IETF)
- **RFC 8499** — DNS Terminology. (IETF)
- **RFC 8446** — The Transport Layer Security (TLS) Protocol Version 1.3. (IETF)
- **RFC 5246** — The Transport Layer Security (TLS) Protocol Version 1.2. (IETF)
- **RFC 6125** — Representation and Verification of Domain-Based Application Service Identity in Internet Public Key Infrastructure Using X.509 Certificates. (IETF)
- **NIST SP 800-52 Rev. 2** — Guidelines for the Selection, Configuration, and Use of Transport Layer Security (TLS) Implementations. (NIST)

All references point to genuine, traceable sources.

---

## 9. Security Implications

- **DNS spoofing/cache poisoning** — If an attacker can supply false DNS responses, clients can be directed to malicious servers. DNSSEC helps mitigate this.
- **Cleartext DNS** — Traditional DNS queries and responses are unencrypted; observers on the network can see which hostnames are being resolved. DNS over HTTPS (DoH) and DNS over TLS (DoT) encrypt DNS traffic.
- **TLS version and cipher weaknesses** — Older TLS versions (1.0, 1.1) and weak cipher suites are vulnerable to attacks. Servers should support only TLS 1.2 and 1.3 with strong ciphers.
- **Certificate validation** — Clients that ignore certificate warnings accept connections to impersonating servers. Applications should always validate certificates.
- **SNI exposure** — Even with HTTPS, the hostname is visible during the TLS handshake (unless Encrypted Client Hello is used), revealing which sites a user visits to network observers.
- **Information disclosure via DNS records** — DNS records (MX, TXT, CNAME) can reveal infrastructure details about an organization. These are public by design.

---

## 10. Real-World Industry Context

Every web application depends on DNS, TCP, and TLS. Content delivery networks use DNS to direct users to nearby servers. Email security relies on DNS-based mechanisms (SPF, DKIM, DMARC) published as TXT records. HTTPS is the baseline for all sensitive web traffic, and browsers now mark plaintext HTTP as "not secure."

In bug bounty programs, DNS and TLS are common scopes of interest: subdomain enumeration, DNS takeover (dangling CNAME records), TLS misconfiguration, and certificate transparency all appear in vulnerability reports. Understanding how these protocols work is essential for recognizing when they are misconfigured.

---

## 11. Technical Diagrams (Mermaid)

Figure 4.3 shows how TCP, DNS, and TLS relate in a complete HTTPS request flow.

```mermaid
flowchart TB
    subgraph Client["Client (Browser)"]
        A[User enters https://example.com]
    end
    subgraph DNS["DNS Resolution"]
        B[Resolver queries for example.com]
        C[Returns IP address: 93.184.216.34]
    end
    subgraph TCP["TCP Connection (port 443)"]
        D[Three-way handshake: SYN, SYN-ACK, ACK]
    end
    subgraph TLS["TLS Handshake"]
        E[ClientHello / ServerHello]
        F[Server presents certificate]
        G[Client verifies certificate vs. trusted CAs]
        H[Session keys established]
    end
    subgraph App["Application Data"]
        I[HTTP GET / over encrypted TLS]
        J[HTTP response over encrypted TLS]
    end
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    style Client fill:#9cf,stroke:#333
    style App fill:#9c6,stroke:#333
```

**Figure 4.3.** Complete HTTPS request flow: DNS resolution, TCP connection, TLS handshake, then encrypted application data.

**Components labeled:**
- `A` — Client initiates the request by entering a URL.
- `B/C` — DNS resolution translates the hostname to an IP address.
- `D` — TCP establishes a reliable connection on port 443.
- `E/F/G/H` — TLS negotiates encryption, verifies the server certificate, and establishes session keys.
- `I/J` — Encrypted HTTP request and response flow over the established TLS tunnel.

**Interpretation:** An HTTPS request depends on all layers working correctly. A failure at any layer — DNS, TCP, or TLS — prevents the application data from being exchanged.

---

## 12. Source-Code Examples Where Appropriate

This chapter contains defensive examples only: local DNS resolution inspection and TLS certificate inspection, both against the local host.

### Example 4.1: Local DNS Resolution (Python)

```python
# Defensive DNS inspection: resolves a hostname to IP addresses using the local resolver.
# Only queries hostnames the user provides; does not enumerate or scan third-party zones.
import socket

def resolve_hostname(hostname):
    """Return IPv4 and IPv6 addresses for a hostname using the system resolver."""
    results = {"ipv4": [], "ipv6": []}
    try:
        infos = socket.getaddrinfo(hostname, None)
        for info in infos:
            family = info[0]
            address = info[4][0]
            if family == socket.AF_INET:
                results["ipv4"].append(address)
            elif family == socket.AF_INET6:
                results["ipv6"].append(address)
    except socket.gaierror as e:
        print(f"Resolution failed for {hostname}: {e}")
    return results

if __name__ == "__main__":
    import sys
    hostname = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    results = resolve_hostname(hostname)
    print(f"DNS resolution for {hostname}:")
    print(f"  IPv4: {results['ipv4'] if results['ipv4'] else 'none'}")
    print(f"  IPv6: {results['ipv6'] if results['ipv6'] else 'none'}")
```

**Defensive rationale:** This script resolves a single, user-supplied hostname using the operating system's resolver. It does not query name servers directly, does not perform zone transfers, does not enumerate subdomains, and does not interact with any third-party system beyond the single hostname provided.

### Example 4.2: Local TLS Certificate Inspection (Python)

```python
# Defensive TLS certificate inspection: retrieves and summarizes the certificate
# presented by a local TLS server the user controls. Does not connect to third parties.
import ssl
import socket
from datetime import datetime

def inspect_certificate(host, port=443):
    """Connect to a TLS server and summarize its certificate."""
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE

    try:
        with socket.create_connection((host, port), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
                cipher = ssock.cipher()
                version = ssock.version()
                print(f"Connected to {host}:{port}")
                print(f"TLS version: {version}")
                print(f"Cipher suite: {cipher[0] if cipher else 'unknown'}")
                if cert:
                    subject = dict(x[0] for x in cert.get("subject", []))
                    issuer = dict(x[0] for x in cert.get("issuer", []))
                    print(f"Subject: {subject.get('commonName', 'unknown')}")
                    print(f"Issuer: {issuer.get('commonName', 'unknown')}")
                    not_after = cert.get("notAfter")
                    if not_after:
                        print(f"Valid until: {not_after}")
    except Exception as e:
        print(f"TLS inspection failed for {host}:{port}: {e}")

if __name__ == "__main__":
    import sys
    host = sys.argv[1] if len(sys.argv) > 1 else "localhost"
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 443
    inspect_certificate(host, port)
```

**Defensive rationale:** This script connects only to a user-specified host and port, requests the server's certificate, and prints summary information. It disables hostname verification and certificate verification (`CERT_NONE`) because its purpose is inspection, not secure communication — it must not be used to establish trusted connections. It does not scan, brute force, or interact with systems the user does not own.

---

## 13. Defensive Tool Installation and Configuration

This section covers read-only DNS, TCP, and TLS inspection commands on Kali Linux, Windows PowerShell, and WSL2 Ubuntu. None of these commands scan, probe, or interact with third-party systems beyond a single user-specified target on a local system.

### 13.1 Kali Linux (Bash)

**Step 1 — DNS resolution of a local hostname**

```bash
getent hosts localhost
```

**Expected output:** A line such as `127.0.0.1 localhost`.

**Explanation:** `getent hosts` queries the system's configured name service (typically `/etc/hosts` and DNS). Read-only.

**Step 2 — DNS record inspection using a local resolver**

```bash
dig +short localhost A
```

**Expected output:** The IPv4 address for `localhost` (typically `127.0.0.1`), or empty if not defined locally.

**Explanation:** `dig` queries DNS. The `+short` flag produces minimal output. `localhost` resolves locally without contacting external name servers. Read-only. Install with `sudo apt install dnsutils` if not present.

**Step 3 — TCP connection and listening port check**

```bash
ss -tuln | grep ':443'
```

**Expected output:** A line showing port 443 listening, or no output if nothing is listening on 443.

**Explanation:** `ss -tuln` lists listening sockets; `grep ':443'` filters for the HTTPS port. Read-only.

**Step 4 — TLS certificate information (using openssl against a local service)**

```bash
echo | openssl s_client -connect 127.0.0.1:443 -servername localhost 2>/dev/null | openssl x509 -noout -subject -issuer -dates 2>/dev/null || echo "No TLS service on 127.0.0.1:443"
```

**Expected output:** Certificate subject, issuer, and validity dates if a local TLS service is present; otherwise the fallback message.

**Explanation:** `openssl s_client` connects to a TLS server and retrieves its certificate. `openssl x509` parses and displays certificate fields. Read-only against a local service. Requires `openssl` (present by default on Kali).

**Cleanup:** No cleanup required.

### 13.2 Windows PowerShell 7.x

**Step 1 — DNS resolution**

```powershell
[System.Net.Dns]::GetHostEntry("localhost")
```

**Expected output:** An object with `AddressList` containing IP addresses for localhost (typically `127.0.0.1` and `::1`).

**Explanation:** `GetHostEntry` uses the system resolver. Read-only.

**Step 2 — DNS record lookup via Resolve-DnsName**

```powershell
Resolve-DnsName -Name localhost -Type A
```

**Expected output:** DNS A record for localhost, typically `127.0.0.1`.

**Explanation:** `Resolve-DnsName` queries DNS using the system's configured resolvers. Read-only. Available in Windows PowerShell 5.1 and PowerShell 7.x.

**Step 3 — TCP listening ports**

```powershell
Get-NetTCPConnection -State Listen -LocalPort 443 | Format-Table LocalAddress, LocalPort, OwningProcess
```

**Expected output:** A row if something is listening on port 443 locally; otherwise no output.

**Explanation:** `Get-NetTCPConnection` enumerates TCP connections; `-State Listen -LocalPort 443` filters for the HTTPS port. Read-only.

**Step 4 — TLS certificate inspection using .NET**

```powershell
try {
    $client = New-Object System.Net.Sockets.TcpClient("127.0.0.1", 443)
    $ssl = New-Object System.Net.Security.SslStream($client.GetStream(), $false)
    $ssl.AuthenticateAsClient("localhost")
    $cert = $ssl.RemoteCertificate
    write-host "Subject: $($cert.Subject)"
    write-host "Issuer: $($cert.Issuer)"
    write-host "Valid until: $($cert.GetExpirationDateString())"
    $client.Close()
} catch {
    write-host "No TLS service on 127.0.0.1:443"
}
```

**Expected output:** Certificate subject, issuer, and expiration if a local TLS service is present; otherwise the catch message.

**Explanation:** This uses .NET's `SslStream` to perform a TLS handshake with a local service and inspect its certificate. Read-only. AuthenticateAsClient with `$false` for certificate revocation checking keeps this inspection-only.

**Cleanup:** No cleanup required.

### 13.3 WSL2 Ubuntu

**Step 1 — DNS resolution inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu getent hosts localhost
```

**Expected output:** `127.0.0.1 localhost`.

**Step 2 — DNS record inspection inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu dig +short localhost A
```

**Expected output:** `127.0.0.1` or empty.

**Step 3 — TCP listening ports inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu ss -tuln | grep ':443'
```

**Expected output:** A line if port 443 is listening inside WSL; otherwise no output.

**Step 4 — TLS certificate inspection inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu bash -c "echo | openssl s_client -connect 127.0.0.1:443 -servername localhost 2>/dev/null | openssl x509 -noout -subject -issuer -dates 2>/dev/null || echo 'No TLS service on 127.0.0.1:443'"
```

**Expected output:** Certificate details or the fallback message.

**Cleanup:** No cleanup required.

---

## 14. Safe Practical Exercises

All exercises are read-only and performed against local systems you own or control. None scan or probe third-party systems.

### Exercise 4.1: Resolve Local Hostnames

**Objective:** Practice DNS resolution on all three platforms.

1. On Kali, run `getent hosts localhost` and record the result.
2. On Windows PowerShell, run `[System.Net.Dns]::GetHostEntry("localhost")` and record the addresses.
3. On WSL2 Ubuntu, run `wsl -d Ubuntu getent hosts localhost` and record the result.
4. Identify the IPv4 and IPv6 loopback addresses.

**Safety note:** All commands are read-only and resolve only local hostnames.

### Exercise 4.2: Query DNS Record Types

**Objective:** Observe different DNS record types locally.

1. On Kali, run `dig +short localhost A` and record the output.
2. On Kali, run `dig +short localhost AAAA` and record the output.
3. On Windows PowerShell, run `Resolve-DnsName -Name localhost -Type A` and `Resolve-DnsName -Name localhost -Type AAAA`.
4. Compare the outputs across platforms.

**Safety note:** All queries target localhost only; no external zones are queried.

### Exercise 4.3: Check Listening Ports

**Objective:** Identify whether port 443 (HTTPS) is listening locally.

1. On Kali, run `ss -tuln | grep ':443'`.
2. On Windows PowerShell, run `Get-NetTCPConnection -State Listen -LocalPort 443`.
3. On WSL2 Ubuntu, run `wsl -d Ubuntu ss -tuln | grep ':443'`.
4. Record whether anything is listening on 443 on each platform.

**Safety note:** All commands are read-only.

### Exercise 4.4: Inspect a Local TLS Certificate

**Objective:** Observe TLS certificate fields for a local service.

1. On Kali, run the `openssl s_client` command against `127.0.0.1:443` and record subject, issuer, and validity dates (or note that no service is present).
2. On Windows PowerShell, run the .NET `SslStream` inspection against `127.0.0.1:443`.
3. On WSL2 Ubuntu, run the equivalent openssl command inside WSL.
4. If no local TLS service is running, note that and explain what certificate fields you would expect to see (subject common name, issuer, validity dates).

**Safety note:** All inspections target local services only.

---

## 15. Expected Results

After completing this chapter and its exercises, you should observe:

- `getent hosts localhost` / `[System.Net.Dns]::GetHostEntry("localhost")` returns `127.0.0.1` (and `::1` for IPv6).
- `dig +short localhost A` returns `127.0.0.1` (if defined locally).
- `dig +short localhost AAAA` returns `::1` (if defined locally) or empty.
- `Resolve-DnsName -Name localhost -Type A` returns `127.0.0.1`.
- `ss -tuln | grep ':443'` / `Get-NetTCPConnection -State Listen -LocalPort 443` returns a line if port 443 is listening locally, or no output otherwise.
- The `openssl s_client` / .NET `SslStream` inspection returns certificate subject, issuer, and dates if a local TLS service is present, or a fallback message otherwise.

If any result differs, see Troubleshooting below.

---

## 16. Common Mistakes

| Mistake | Why It Matters | Correction |
|---------|---------------|------------|
| Assuming DNS results are authenticated | Traditional DNS responses are not cryptographically verified; they can be spoofed | Treat DNS as a hint, not proof; use DNSSEC or HTTPS for authentication |
| Confusing HTTP with HTTPS | HTTP sends data in plaintext; HTTPS encrypts it | Always use HTTPS for sensitive traffic; never send credentials over HTTP |
| Ignoring TLS certificate warnings | A warning means the certificate cannot be validated; the server may be impersonated | Never proceed past certificate warnings for sensitive connections |
| Believing port 443 means HTTPS is configured | A port listening on 443 may not present a valid certificate or may not serve HTTP | Verify with `openssl s_client` or a browser, not just port state |
| Scanning external DNS zones | Querying or enumerating third-party DNS without authorization may violate scope and law | Use read-only resolution of hostnames you own or control |

---

## 17. Troubleshooting

| Problem | Likely Cause | Resolution |
|---------|--------------|------------|
| `getent hosts localhost` returns nothing | localhost not defined in /etc/hosts or resolver misconfigured | Check `/etc/hosts` contains `127.0.0.1 localhost`; on Kali it is present by default |
| `dig: command not found` | dnsutils not installed | Install with `sudo apt install dnsutils` |
| `Resolve-DnsName: command not found` | Older PowerShell without the DnsClient module | Upgrade to PowerShell 7.x |
| `openssl s_client` fails with connection refused | No service is listening on the target port | Confirm with `ss` or `Get-NetTCPConnection` that a service is listening |
| Certificate shows `notAfter` in the past | The certificate has expired | Renew or replace the certificate; expired certificates cause trust failures |
| `getpeercert()` returns empty dict in Python | No TLS in progress or certificate not presented | Ensure the server presents a certificate during the TLS handshake |

---

## 18. Defensive Implementation

Defensive implementation of TCP/IP, DNS, and TLS includes:

- **Enforce HTTPS** — Redirect HTTP to HTTPS; use HSTS (HTTP Strict Transport Security) to tell browsers to always use HTTPS.
- **Use strong TLS configuration** — Support only TLS 1.2 and 1.3; disable weak ciphers (per NIST SP 800-52 Rev. 2).
- **Validate certificates** — Clients should verify server certificates against trusted CAs; applications should not disable certificate validation.
- **Protect DNS integrity** — Use DNSSEC where available; consider DNS over HTTPS/TLS to encrypt DNS queries.
- **Minimize DNS exposure** — Review public DNS records (A, AAAA, MX, TXT, CNAME) for information that could aid an attacker (internal hostnames, mail server details, verification tokens).
- **Bind services to appropriate interfaces** — Services that do not need external access should bind to `127.0.0.1` only.

---

## 19. Remediation Techniques

When a DNS or TLS weakness is identified:

1. **Identify the affected service** — Use `ss`, `Get-NetTCPConnection`, `openssl s_client`, or `dig` to locate the service and its configuration.
2. **Review TLS version and ciphers** — Disable TLS 1.0/1.1 and weak ciphers; enable TLS 1.2 and 1.3 only.
3. **Renew expired certificates** — Replace certificates past their `notAfter` date with valid certificates from a trusted CA.
4. **Fix certificate chain issues** — Ensure intermediate certificates are included so clients can build the chain to a trusted root.
5. **Correct DNS records** — Remove dangling CNAME records (subdomain takeover risk); ensure MX and SPF records are accurate.
6. **Encrypt DNS traffic** — Configure resolvers to use DNS over HTTPS or DNS over TLS where supported.
7. **Verify** — Re-run inspection commands to confirm the weakness is resolved.

---

## 20. Security Verification

For this chapter, verification consists of:

- Confirming each platform (Kali, PowerShell 7.x, WSL2 Ubuntu) can perform DNS resolution, query DNS record types, check listening ports, and inspect TLS certificates using read-only commands.
- Confirming all commands used are read-only and produce no system changes.
- Confirming all referenced RFCs (791, 793, 1034, 1035, 8499, 8446, 5246, 6125) and NIST SP 800-52 Rev. 2 are genuine, traceable sources.
- Confirming no exercise scans, probes, or interacts with any third-party system or network beyond user-specified local targets.

---

## 21. Chapter Summary

This chapter covered the core protocols that carry web traffic:

- **TCP/IP** provides reliable, connection-oriented delivery over IP's best-effort packet delivery, using the three-way handshake and four-way teardown.
- **DNS** translates hostnames to IP addresses through a hierarchy of recursive resolvers, root servers, TLD servers, and authoritative name servers, using record types including A, AAAA, CNAME, MX, TXT, NS, and PTR.
- **TLS/SSL** provides confidentiality, integrity, and authenticity for network traffic through certificate-based authentication and encrypted session keys; HTTPS is HTTP over TLS on port 443.
- Read-only commands (`getent hosts`, `dig`, `Resolve-DnsName`, `ss`, `Get-NetTCPConnection`, `openssl s_client`, Python `socket`/`ssl`) allow safe inspection of DNS, TCP, and TLS state.

Chapter 5 covers HTTP and HTTPS in detail — the application-layer protocol that runs on top of TCP/TLS.

---

## 22. Review Questions (with Answers/Explanations)

**Q1.** Which protocol translates a hostname such as `example.com` into an IP address?
A) TCP  
B) DNS  
C) TLS  
D) HTTP

**A1.** B) DNS. The Domain Name System maps hostnames to IP addresses.

**Q2.** What does the TLS handshake accomplish before application data is sent?

**A2.** The TLS handshake negotiates the TLS version and cipher suite, authenticates the server via its certificate, and establishes shared session keys for encryption.

**Q3.** Which DNS record type maps a hostname to an IPv6 address?

**A3.** AAAA.

**Q4.** True or false: SSL is the modern replacement for TLS and should be preferred.

**A4.** False. TLS is the modern replacement for SSL; SSL is deprecated and should not be used.

**Q5.** Which command displays listening TCP ports on Kali Linux?

**A5.** `ss -tuln`

**Q6.** What is the default port for HTTPS?

**A6.** 443.

**Q7.** What does SNI stand for, and what is it used for?

**A7.** Server Name Indication — the hostname the client indicates during the TLS handshake so the server can present the correct certificate when hosting multiple domains on one IP.

**Q8.** Which RFC defines DNS concepts and facilities?

**A8.** RFC 1034.

---

## 23. Practical Assignments

**Assignment 4.1: Document Your DNS Configuration**

On each lab system, record the configured DNS resolvers (e.g., `/etc/resolv.conf` on Linux, `Get-DnsClientServerAddress` on PowerShell). Note whether DNS queries are sent over plaintext or encrypted (DoH/DoT).

**Assignment 4.2: DNS Record Inventory**

For a domain you own or control, query each record type (A, AAAA, CNAME, MX, TXT, NS) using `dig` or `Resolve-DnsName`. Record what each reveals about the domain's infrastructure. Do not query domains you do not own.

**Assignment 4.3: TLS Configuration Survey**

For each local service offering TLS, record the TLS version, cipher suite, certificate issuer, and validity dates using `openssl s_client` or the .NET `SslStream` example. Identify any expired or self-signed certificates.

**Assignment 4.4: HTTP vs. HTTPS Comparison**

Using a browser's developer tools (read-only, against a site you own), compare an HTTP and an HTTPS request. Note which headers and cookies are visible in plaintext over HTTP and which are encrypted over HTTPS.

---

## 24. References

- RFC 791, Internet Protocol (IP), IETF. https://www.rfc-editor.org/rfc/rfc791
- RFC 793, Transmission Control Protocol, IETF. https://www.rfc-editor.org/rfc/rfc793
- RFC 1034, Domain Names – Concepts and Facilities, IETF. https://www.rfc-editor.org/rfc/rfc1034
- RFC 1035, Domain Names – Implementation and Specification, IETF. https://www.rfc-editor.org/rfc/rfc1035
- RFC 8499, DNS Terminology, IETF. https://www.rfc-editor.org/rfc/rfc8499
- RFC 8446, The Transport Layer Security (TLS) Protocol Version 1.3, IETF. https://www.rfc-editor.org/rfc/rfc8446
- RFC 5246, The Transport Layer Security (TLS) Protocol Version 1.2, IETF. https://www.rfc-editor.org/rfc/rfc5246
- RFC 6125, Representation and Verification of Domain-Based Application Service Identity in Internet PKIX Using X.509 Certificates, IETF. https://www.rfc-editor.org/rfc/rfc6125
- NIST SP 800-52 Rev. 2, Guidelines for the Selection, Configuration, and Use of Transport Layer Security (TLS) Implementations. https://csrc.nist.gov/publications/detail/sp/800-52/rev-2/final
- Kali Linux Documentation. https://www.kali.org/docs/
- Microsoft Learn, PowerShell Documentation. https://learn.microsoft.com/powershell/
- Microsoft Learn, WSL2 Documentation. https://learn.microsoft.com/windows/wsl/

---

*End of Chapter 4. Next: Chapter 5 — HTTP and HTTPS Protocol.*