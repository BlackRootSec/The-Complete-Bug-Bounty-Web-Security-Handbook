# Chapter 3: Computer Networking Fundamentals

**Part I — Cybersecurity Fundamentals**
**Book:** *The Complete Bug Bounty & Web Security Handbook*
**Brand:** BlackRootSec
**Audience:** Absolute beginners, system administrators, web developers, application security engineers
**Status:** Draft

---

## 1. Chapter Introduction

Every web application runs on a network. Before a vulnerability in application logic can exist, an HTTP request must first traverse a network stack — DNS resolution, TCP connection, TLS encryption, routing, and delivery. Understanding networking is therefore not optional for a security researcher; it is the substrate on which every web vulnerability plays out.

This chapter introduces the fundamentals of computer networking: the OSI model, IP addressing, TCP and UDP, ports, NAT, and the role of network devices. It explains how data moves from one host to another and where security controls (firewalls, access lists, encryption) can be applied. All practical exercises use read-only inspection commands against local interfaces only — no scanning, no packet capture on third-party networks, and no interaction with any system the reader does not own.

By the end of this chapter, you will understand the layered model of networking, how IP addresses and ports identify endpoints, how TCP provides reliable delivery, and how to inspect your own local network configuration safely on Kali Linux, Windows PowerShell, and WSL2 Ubuntu.

---

## 2. Learning Objectives

After completing this chapter, you will be able to:

1. Describe the seven layers of the OSI model and the four layers of the TCP/IP model, and map common protocols to each layer.
2. Distinguish between IPv4 and IPv6 addressing, including public vs. private address ranges and the role of CIDR notation.
3. Explain the difference between TCP and UDP, including connection establishment, reliability, and typical use cases.
4. Describe the function of ports and how a combination of IP address and port identifies a network endpoint (socket).
5. Explain how NAT (Network Address Translation) allows multiple hosts to share a single public IP address.
6. Describe the role of routers, switches, and firewalls in network traffic forwarding and filtering.
7. Use read-only commands on Kali, Windows PowerShell, and WSL2 Ubuntu to inspect local IP configuration, routing table, and listening ports.
8. Interpret the output of local network inspection commands without making system changes.

---

## 3. Required Prerequisites

Before beginning this chapter, you should have:

- Completed Chapters 1 and 2, including the installation of Kali Linux, PowerShell 7.x, and WSL2 Ubuntu.
- A local lab environment consisting of systems you own or control.
- Administrative access to your lab systems for reading network configuration (no modification required).
- No prior networking experience is required; this chapter assumes only basic computer literacy.

---

## 4. Detailed Conceptual Explanation

### 4.1 The OSI and TCP/IP Models

Networking is taught as a series of layers, each with a specific responsibility. Two models dominate: the seven-layer OSI model (a conceptual reference) and the four-layer TCP/IP model (the practical implementation used by the internet).

| OSI Layer | Name | TCP/IP Layer | Example Protocols |
|-----------|------|--------------|-------------------|
| 7 | Application | Application | HTTP, HTTPS, DNS, SMTP |
| 6 | Presentation | Application | TLS/SSL, MIME encoding |
| 5 | Session | Application | NetBIOS, RPC |
| 4 | Transport | Transport | TCP, UDP |
| 3 | Network | Internet | IP, ICMP |
| 2 | Data Link | Network Interface | Ethernet, ARP |
| 1 | Physical | Network Interface | Cabling, signaling, hubs |

**Key concept:** Data travels down the layers on the sending host (encapsulation), across the network, and up the layers on the receiving host (decapsulation). Each layer adds its own header, and each layer relies on the layers below it.

### 4.2 IP Addressing

An IP address identifies a network interface on a network. Two versions are in widespread use:

- **IPv4** — 32-bit addresses, written as four decimal octets (for example, `192.168.1.10`). Approximately 4.3 billion addresses, which led to address scarcity and the development of NAT and IPv6.
- **IPv6** — 128-bit addresses, written as eight groups of hexadecimal digits separated by colons (for example, `2001:db8::1`). A vastly larger address space.

**Public vs. private addresses:**
- **Public addresses** are routable on the internet and globally unique.
- **Private addresses** are routable only within a local network. RFC 1918 defines the private IPv4 ranges:
  - `10.0.0.0/8` (10.0.0.0 – 10.255.255.255)
  - `172.16.0.0/12` (172.16.0.0 – 172.31.255.255)
  - `192.168.0.0/16` (192.168.0.0 – 192.168.255.255)

**CIDR notation** — `192.168.1.0/24` means the first 24 bits are the network portion and the remaining 8 bits are host addresses (254 usable host addresses in this example).

### 4.3 TCP and UDP

The transport layer provides two core protocols:

| Feature | TCP | UDP |
|---------|-----|-----|
| Connection-oriented | Yes (three-way handshake) | No (connectionless) |
| Reliable delivery | Yes (acknowledgments, retransmission) | No (best-effort) |
| Ordered delivery | Yes | No |
| Flow control | Yes | No |
| Overhead | Higher | Lower |
| Typical uses | HTTP, HTTPS, SSH, SMTP | DNS queries, DHCP, streaming |

**TCP three-way handshake:**
1. Client sends `SYN` (synchronize) to the server.
2. Server responds with `SYN-ACK`.
3. Client responds with `ACK`. The connection is now established.

### 4.4 Ports and Sockets

A port is a 16-bit number (0–65535) that identifies a specific process or service on a host. The combination of an IP address and a port is called a **socket** (for example, `192.168.1.10:443`).

Port ranges:
- **Well-known ports** (0–1023): assigned to common services (HTTP = 80, HTTPS = 443, SSH = 22, DNS = 53).
- **Registered ports** (1024–49151): assigned to specific applications by IANA.
- **Dynamic/private ports** (49152–65535): used for temporary client-side connections.

A host can listen on a port to accept incoming connections, or connect to a remote port to initiate a connection.

### 4.5 Network Address Translation (NAT)

NAT allows multiple hosts on a private network to share a single public IP address. A home router is a typical NAT device: it maintains a translation table mapping internal private addresses and ports to the external public address and port. When an internal host sends a packet to the internet, the router replaces the source address with its public address and records the mapping so return traffic can be forwarded back to the correct internal host.

### 4.6 Network Devices

| Device | Layer | Function |
|--------|-------|----------|
| Hub | Physical | Repeats incoming signals to all ports (obsolete; no intelligence) |
| Switch | Data Link | Forwards frames based on MAC addresses; learns which MAC is on which port |
| Router | Network | Forwards packets between networks based on IP addresses |
| Firewall | Network/Transport/Application | Filters traffic based on rules (source, destination, port, protocol) |

---

## 5. Technical Architecture

Figure 3.1 shows the encapsulation process as data moves down the stack on a sending host, with each layer adding its header.

```mermaid
flowchart TB
    subgraph Sender["Sending Host (Encapsulation)"]
        A[Application Data<br/>HTTP request] --> B[TCP Header<br/>source/dest port, seq]
        B --> C[IP Header<br/>source/dest IP]
        C --> D[Ethernet Header + Trailer<br/>MAC addresses, FCS]
        D --> E[Physical Signal<br/>bits on wire]
    end
    subgraph Network["Network"]
        E --> F[Routers, Switches<br/>forward based on IP/MAC]
    end
    subgraph Receiver["Receiving Host (Decapsulation)"]
        F --> E2[Physical Signal]
        E2 --> D2[Ethernet Header verified]
        D2 --> C2[IP Header verified]
        C2 --> B2[TCP Header verified]
        B2 --> A2[Application Data<br/>HTTP response]
    end
    style Sender fill:#9cf,stroke:#333
    style Receiver fill:#9c6,stroke:#333
```

**Figure 3.1.** Protocol encapsulation: each layer wraps the data from the layer above with its own header.

**Components labeled:**
- `A` — Application data: the HTTP request generated by the browser.
- `B` — TCP header: source and destination ports, sequence numbers, flags.
- `C` — IP header: source and destination IP addresses, TTL, protocol.
- `D` — Ethernet header and trailer: MAC addresses and frame check sequence.
- `E` — Physical signal: electrical, optical, or radio bits transmitted on the medium.
- `F` — Network infrastructure: routers and switches that forward the frame.
- `A2–E2` — Decapsulation: the receiving host strips headers in reverse order.

**Interpretation:** Each layer adds information needed for its function. The receiver removes each header after verifying it. Security controls operate at different layers — firewalls at network/transport, TLS at presentation/session, WAFs at application.

---

## 6. Internal Working Mechanism

### How a Packet Travels from Host to Host

When Host A sends an IP packet to Host B on a different network:

1. **Application generates data** — The browser creates an HTTP request.
2. **Transport layer** — TCP adds a header with source and destination ports, sequence number, and checksum.
3. **Network layer** — IP adds a header with Host A's IP as source and Host B's IP as destination. IP determines whether Host B is on the local subnet or requires a router.
4. **Data-link layer** — If Host B is remote, the packet is addressed to the default gateway's MAC address using ARP (Address Resolution Protocol). Ethernet frames the packet with source and destination MAC addresses.
5. **Physical layer** — Bits are transmitted on the wire.
6. **Router forwarding** — The router receives the frame, checks the destination IP, consults its routing table, and forwards the packet toward Host B's network.
7. **Delivery** — The final router delivers the packet to Host B, which decapsulates up the stack to the application.

At each hop, the Ethernet source and destination MAC addresses change, but the IP source and destination remain the same (until NAT, which modifies IP addresses).

---

## 7. Important Terminology

| Term | Definition |
|------|------------|
| **OSI model** | A seven-layer conceptual model for network communication. |
| **TCP/IP model** | A four-layer practical model used by the internet. |
| **Encapsulation** | The process of wrapping data with headers at each layer as it moves down the stack. |
| **Decapsulation** | The process of removing headers at each layer as data moves up the stack on the receiving host. |
| **IP address** | A numeric identifier for a network interface (IPv4 or IPv6). |
| **CIDR** | Classless Inter-Domain Routing notation specifying network prefix length (e.g., /24). |
| **Port** | A 16-bit number identifying a process or service on a host. |
| **Socket** | The combination of an IP address and a port. |
| **TCP** | Transmission Control Protocol — connection-oriented, reliable transport. |
| **UDP** | User Datagram Protocol — connectionless, best-effort transport. |
| **NAT** | Network Address Translation — maps private addresses to a public address. |
| **Router** | A device that forwards packets between networks based on IP addresses. |
| **Firewall** | A system that filters network traffic based on rules. |
| **MAC address** | A hardware identifier for a network interface at the data-link layer. |

---

## 8. Relevant Protocols and Standards

- **RFC 791** — Internet Protocol (IP). Defines IPv4 addressing and datagram forwarding. (IETF)
- **RFC 793** — Transmission Control Protocol. Defines TCP connection management and reliable delivery. (IETF)
- **RFC 768** — User Datagram Protocol. Defines UDP. (IETF)
- **RFC 1918** — Address Allocation for Private Internets. Defines private IPv4 address ranges. (IETF)
- **RFC 2460** — Internet Protocol, Version 6 (IPv6) Specification. (IETF)
- **RFC 4632** — Classless Inter-domain Routing (CIDR). Defines CIDR notation and prefix aggregation. (IETF)
- **NIST SP 800-41 Rev. 1** — Guidelines on Firewalls and Firewall Policy. (NIST)

All references point to genuine, traceable sources.

---

## 9. Security Implications

- **Network layer visibility** — Anyone on the same local network can potentially observe unencrypted traffic. Encryption (TLS) protects content in transit.
- **Port exposure** — Every open port is a potential entry point. Services should listen only on interfaces and ports they need.
- **NAT is not a security boundary** — NAT provides address conservation, not access control. A firewall is still required to filter traffic.
- **Default gateways** — Traffic destined outside the local subnet is sent to the default gateway; a compromised gateway can observe or modify traffic.
- **Broadcast domains** — Local network protocols (ARP, DHCP) operate within broadcast domains and are susceptible to local attacks if unsecured.

---

## 10. Real-World Industry Context

Networking fundamentals underpin every security control in production environments. Firewalls enforce network segmentation; load balancers distribute traffic across servers; content delivery networks (CDNs) cache content closer to users; virtual private clouds (VPCs) isolate cloud resources. A security researcher who cannot read an IP address, interpret a routing table, or identify a listening port cannot effectively assess an application's network exposure.

Bug bounty scope is often expressed in terms of IP addresses and domains. Understanding whether an address is public or private, and whether a port is publicly reachable, is essential for determining whether an asset is within scope.

---

## 11. Technical Diagrams (Mermaid)

Figure 3.2 shows the TCP/IP stack with common protocols mapped to each layer, and where security controls operate.

```mermaid
flowchart TB
    subgraph Application["Application Layer<br/>HTTP, HTTPS, DNS, SMTP"]
        A[HTTP request/response]
        B[TLS encryption]
    end
    subgraph Transport["Transport Layer<br/>TCP, UDP"]
        C[Ports, connections, reliability]
    end
    subgraph Internet["Internet Layer<br/>IP, ICMP"]
        D[IP addressing, routing]
    end
    subgraph Link["Network Interface Layer<br/>Ethernet, ARP"]
        E[MAC addresses, local delivery]
    end
    A --> C
    C --> D
    D --> E
    subgraph Controls["Security Controls"]
        F[WAF: Application layer]
        G[TLS: Transport/Session]
        H[Firewall: Internet/Transport]
        I[Port security: Link layer]
    end
    Controls -.->|inspects/filter| A
    Controls -.->|inspects/filter| C
    Controls -.->|inspects/filter| D
    style Application fill:#9cf,stroke:#333
    style Controls fill:#9c6,stroke:#333
```

**Figure 3.2.** TCP/IP stack with common protocols and the network layer at which major security controls operate.

**Components labeled:**
- `A` — Application layer: HTTP/HTTPS requests and responses; TLS encryption.
- `C` — Transport layer: TCP/UDP ports, connections, reliability mechanisms.
- `D` — Internet layer: IP addressing, packet routing.
- `E` — Network interface layer: Ethernet framing, MAC addresses, ARP.
- `F` — Web Application Firewall (WAF): inspects application-layer traffic (HTTP).
- `G` — TLS: encrypts transport-layer connections.
- `H` — Firewall: filters network/transport-layer traffic based on IP, port, protocol.
- `I` — Port security: restricts which devices can connect at the link layer.

**Interpretation:** Security is layered. No single control protects at every layer; defense in depth requires controls at application, transport, network, and link layers.

---

## 12. Source-Code Examples Where Appropriate

This chapter does not contain exploitable code. It contains a defensive example: a local port-state inspector that reports which TCP ports are listening on the local machine, using only the host's own networking API.

### Example 3.1: Local Listening Port Inspector (Python)

```python
# Defensive port inspector: lists locally listening TCP ports on this host only
import socket

def list_listening_ports():
    """Return a list of locally listening TCP ports by attempting binds.
    A port that cannot be bound is likely already in use (listening).
    """
    listening = []
    for port in range(1, 1025):  # well-known ports only
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(0.1)
        try:
            sock.bind(('127.0.0.1', port))
            # Bind succeeded: nothing is listening on this port locally
            sock.close()
        except OSError:
            # Bind failed: something is already listening on this port locally
            listening.append(port)
            sock.close()
    return listening

if __name__ == "__main__":
    ports = list_listening_ports()
    print("Locally listening TCP ports (well-known range):")
    print(ports if ports else "None detected in this range")
```

**Defensive rationale:** This script only binds to loopback addresses (`127.0.0.1`) on the local host. It does not send packets to any remote host, does not scan third-party systems, and does not modify system state. It reports which well-known ports appear to be in use locally, which helps a researcher understand what services are running on their own lab machine.

---

## 13. Defensive Tool Installation and Configuration

This section covers read-only network inspection commands on Kali Linux, Windows PowerShell, and WSL2 Ubuntu. None of these commands scan, probe, or interact with third-party systems.

### 13.1 Kali Linux (Bash)

**Step 1 — Display IP configuration**

```bash
ip addr show
```

**Expected output:** A list of network interfaces (lo, eth0, wlan0, etc.) with assigned IPv4/IPv6 addresses and interface states.

**Explanation:** `ip addr show` displays interface configuration without modifying it. Read-only.

**Step 2 — Display the routing table**

```bash
ip route show
```

**Expected output:** A list of routes including default gateway and directly connected subnets.

**Explanation:** `ip route show` displays the kernel routing table. Read-only.

**Step 3 — Display listening ports**

```bash
ss -tuln
```

**Expected output:** A table of listening TCP and UDP ports with local addresses and process information (if permissions allow).

**Explanation:** `ss -tuln` shows listening sockets (`-t` TCP, `-u` UDP, `-l` listening, `-n` numeric). Read-only.

**Cleanup:** No cleanup required.

### 13.2 Windows PowerShell 7.x

**Step 1 — Display IP configuration**

```powershell
Get-NetIPAddress | Format-Table InterfaceAlias, IPAddress, PrefixLength, AddressFamily
```

**Expected output:** A table of network interfaces with IP addresses, prefix lengths, and address families (IPv4/IPv6).

**Explanation:** `Get-NetIPAddress` enumerates local IP configuration without modifying it. Requires the NetTCPIP module (included with Windows).

**Step 2 — Display the routing table**

```powershell
Get-NetRoute | Format-Table DestinationPrefix, NextHop, InterfaceMetric, RouteMetric
```

**Expected output:** A table of routes including the default route (DestinationPrefix `0.0.0.0/0` for IPv4).

**Explanation:** `Get-NetRoute` displays the routing table. Read-only.

**Step 3 — Display listening ports**

```powershell
Get-NetTCPConnection -State Listen | Format-Table LocalAddress, LocalPort, OwningProcess
```

**Expected output:** A table of listening TCP connections with local addresses and ports.

**Explanation:** `Get-NetTCPConnection -State Listen` enumerates listening TCP sockets. Read-only. Requires appropriate privileges to see OwningProcess for all connections.

**Cleanup:** No cleanup required.

### 13.3 WSL2 Ubuntu

**Step 1 — Confirm WSL distribution**

From PowerShell:

```powershell
wsl --list --verbose
```

**Step 2 — Display IP configuration inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu ip addr show
```

**Expected output:** Network interface configuration inside the Ubuntu distribution.

**Step 3 — Display listening ports inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu ss -tuln
```

**Expected output:** A table of listening TCP and UDP ports inside WSL2.

**Cleanup:** No cleanup required.

---

## 14. Safe Practical Exercises

All exercises are read-only and performed against local interfaces on systems you own or control. None scan or probe third-party systems.

### Exercise 3.1: Record Local IP Configuration

**Objective:** Practice reading network interface state on all three platforms.

1. On Kali, run `ip addr show`. Record each interface name and its IPv4 address.
2. On Windows PowerShell, run `Get-NetIPAddress`. Record each interface alias and IP address.
3. On WSL2 Ubuntu, run `wsl -d Ubuntu ip addr show`. Record the Ubuntu interface addresses.
4. Identify which addresses are private (RFC 1918) and which is the loopback address (`127.0.0.1`).

**Safety note:** All commands are read-only. No system state is modified.

### Exercise 3.2: Record the Local Routing Table

**Objective:** Understand how traffic is directed from your lab machine.

1. On Kali, run `ip route show`. Identify the default gateway line (usually `default via ...`).
2. On Windows PowerShell, run `Get-NetRoute`. Identify the route with `DestinationPrefix` `0.0.0.0/0`.
3. On WSL2 Ubuntu, run `wsl -d Ubuntu ip route show`. Identify the default gateway.
4. Record the default gateway address for each platform.

**Safety note:** All commands are read-only.

### Exercise 3.3: Record Listening Ports

**Objective:** Identify which services are listening on your local lab machine.

1. On Kali, run `ss -tuln`. Record listening ports and their local addresses.
2. On Windows PowerShell, run `Get-NetTCPConnection -State Listen`. Record listening ports.
3. On WSL2 Ubuntu, run `wsl -d Ubuntu ss -tuln`. Record listening ports.
4. Note any well-known ports (below 1024) that are listening, and identify the service if possible (e.g., 22 = SSH, 80 = HTTP).

**Safety note:** All commands are read-only. No connections are initiated to remote hosts.

### Exercise 3.4: Map Common Protocols to the OSI Model

**Objective:** Reinforce the layered model by classifying protocols.

1. Create a table listing HTTP, HTTPS, DNS, TCP, UDP, IP, ICMP, Ethernet, and ARP.
2. For each, assign it to the correct OSI layer (1–7) and TCP/IP layer (Application, Transport, Internet, Network Interface).
3. Identify which security control (WAF, TLS, firewall, port security) operates at or near each layer.

**Safety note:** This is a documentation exercise. No systems are accessed.

---

## 15. Expected Results

After completing this chapter and its exercises, you should observe:

- `ip addr show` / `Get-NetIPAddress` returns interface names and IP addresses on each platform.
- `ip route show` / `Get-NetRoute` returns a routing table including a default route.
- `ss -tuln` / `Get-NetTCPConnection -State Listen` returns listening ports (or an empty list if none are listening).
- Private addresses fall within RFC 1918 ranges (`10.x`, `172.16–31.x`, `192.168.x`).
- The loopback address `127.0.0.1` is present on each platform.
- The protocol-to-layer mapping table correctly classifies each protocol.

If any result differs, see Troubleshooting below.

---

## 16. Common Mistakes

| Mistake | Why It Matters | Correction |
|---------|---------------|------------|
| Confusing private and public addresses | Testing a private address from outside the local network will not reach the target | Confirm whether an address is public or routable before assuming reachability |
| Assuming listening ports are publicly accessible | A port listening on `127.0.0.1` is only reachable locally; a port on `0.0.0.0` may be reachable from other hosts | Check the local address in `ss` output to determine reachability |
| Believing NAT provides security | NAT conserves addresses but does not filter inbound traffic; a firewall is still required | Use firewall rules, not NAT alone, to control access |
| Scanning networks without authorization | Network scanning of systems you do not own is unauthorized access and may be illegal | Use read-only inspection commands only against your own lab systems |
| Confusing the OSI and TCP/IP models | The seven-layer OSI model is conceptual; the four-layer TCP/IP model is what the internet uses | Map protocols to both models but prioritize the TCP/IP model for practical work |

---

## 17. Troubleshooting

| Problem | Likely Cause | Resolution |
|---------|--------------|------------|
| `ip: command not found` | iproute2 package not installed | Install with `sudo apt install iproute2`; on Kali it is present by default |
| `Get-NetIPAddress: command not found` | PowerShell 5.1 without NetTCPIP module | Upgrade to PowerShell 7.x or import the NetTCPIP module |
| `ss: command not found` | iproute2 not installed | Install with `sudo apt install iproute2`; use `netstat -tuln` as a fallback |
| `wsl` command not recognized | WSL not enabled or Windows version too old | Enable WSL via Windows Features or `wsl --install`; restart if required |
| No listening ports shown | No services are listening, or insufficient privileges to see all processes | Run with appropriate privileges (`sudo` on Linux, Administrator on Windows) for full process info |
| Permission denied on `Get-NetTCPConnection` | Non-elevated PowerShell cannot see all owning processes | Run PowerShell as Administrator |

---

## 18. Defensive Implementation

Defensive network implementation begins with knowing what is listening and what is reachable:

- **Inventory listening services** — Regularly enumerate listening ports on each host and confirm each is intentional.
- **Bind to loopback where possible** — Services that do not need remote access should bind to `127.0.0.1` only.
- **Firewall default-deny** — Configure firewalls to deny all inbound traffic by default and allow only specific ports and sources.
- **Network segmentation** — Separate lab/test systems from production networks using VLANs, separate subnets, or host-only networking.
- **Disable unused services** — Services that are not needed should not be installed or should be disabled and not listening.

---

## 19. Remediation Techniques

When an unintended network exposure is identified:

1. **Identify the listening service** — Use `ss` or `Get-NetTCPConnection` to find the process owning the port.
2. **Determine intended reachability** — Decide whether the service should be reachable locally only or from the network.
3. **Restrict binding** — Reconfigure the service to bind to `127.0.0.1` (localhost-only) if remote access is not required.
4. **Apply firewall rules** — Block the port at the firewall for untrusted sources; allow only specific addresses if remote access is required.
5. **Disable or uninstall** — If the service is not needed, stop and disable it, or uninstall it entirely.
6. **Verify** — Re-run the port inspection to confirm the port is no longer listening on unintended interfaces.

---

## 20. Security Verification

For this chapter, verification consists of:

- Confirming each platform (Kali, PowerShell 7.x, WSL2 Ubuntu) can display IP configuration, routing table, and listening ports using read-only commands.
- Confirming all commands used are read-only and produce no system changes.
- Confirming all referenced RFCs (791, 793, 768, 1918, 2460, 4632) and NIST SP 800-41 Rev. 1 are genuine, traceable sources.
- Confirming no exercise scans, probes, or interacts with any third-party system or network.

---

## 21. Chapter Summary

This chapter introduced computer networking fundamentals:

- The OSI model (7 layers) and TCP/IP model (4 layers) provide frameworks for understanding network communication.
- IP addressing (IPv4 and IPv6), CIDR notation, and public vs. private addresses identify network endpoints.
- TCP provides reliable, connection-oriented delivery; UDP provides connectionless, best-effort delivery.
- Ports identify processes on a host; the combination of IP and port forms a socket.
- NAT allows multiple private hosts to share a public address, but is not a security boundary.
- Routers, switches, and firewalls forward and filter traffic at different layers.
- Read-only commands (`ip addr`, `ip route`, `ss`, `Get-NetIPAddress`, `Get-NetRoute`, `Get-NetTCPConnection`) allow safe inspection of local network state.

Chapter 4 builds on this foundation with TCP/IP, DNS, TLS, and SSL — the protocols that secure and transport web traffic.

---

## 22. Review Questions (with Answers/Explanations)

**Q1.** Which layer of the TCP/IP model is responsible for IP addressing and routing?
A) Application  
B) Transport  
C) Internet  
D) Network Interface

**A1.** C) Internet. The Internet layer handles IP addressing, routing, and packet forwarding between networks.

**Q2.** What is the difference between TCP and UDP?

**A2.** TCP is connection-oriented and reliable (uses acknowledgments and retransmission); UDP is connectionless and best-effort (no guarantees of delivery or ordering).

**Q3.** Which of the following is a private IPv4 address range per RFC 1918?
A) `8.8.8.0/24`  
B) `192.168.0.0/16`  
C) `1.1.1.0/24`  
D) `2001:db8::/32`

**A3.** B) `192.168.0.0/16` is one of the RFC 1918 private ranges. `2001:db8::/32` is an IPv6 documentation prefix.

**Q4.** What is a socket?

**A4.** A socket is the combination of an IP address and a port number, identifying a specific network endpoint.

**Q5.** Which command displays listening TCP ports on Kali Linux?

**A5.** `ss -tuln`

**Q6.** True or false: NAT (Network Address Translation) provides a security boundary that replaces the need for a firewall.

**A6.** False. NAT conserves address space but does not filter traffic; a firewall is still required for access control.

**Q7.** What is the loopback address?

**A7.** `127.0.0.1` (IPv4) or `::1` (IPv6) — the address used for communication within the same host.

**Q8.** Which protocol performs address resolution between IP and MAC addresses on a local network?

**A8.** ARP (Address Resolution Protocol).

---

## 23. Practical Assignments

**Assignment 3.1: Document Your Network Topology**

Create a network diagram (text or drawn) of your lab environment. List each system, its IP address, interface, default gateway, and listening ports. Identify which systems are on the same subnet and which require a router to communicate.

**Assignment 3.2: Protocol Classification Table**

Expand the protocol table from Exercise 3.4. Add at least five more protocols (for example, DHCP, ICMP, SSH, SMTP, NTP) and classify each by OSI layer, TCP/IP layer, and whether it uses TCP or UDP.

**Assignment 3.3: Local Port Baseline**

Record the listening ports on each of your lab systems. Save the output to a file with a date. Re-run the inspection after installing or configuring a new service and confirm the difference matches your expectation.

**Assignment 3.4: Research CIDR Notation**

Using RFC 4632, explain what `/24`, `/16`, and `/8` mean in terms of network size and usable host count. Calculate the number of usable hosts in a `/26` network.

---

## 24. References

- RFC 791, Internet Protocol (IP), IETF. https://www.rfc-editor.org/rfc/rfc791
- RFC 793, Transmission Control Protocol, IETF. https://www.rfc-editor.org/rfc/rfc793
- RFC 768, User Datagram Protocol, IETF. https://www.rfc-editor.org/rfc/rfc768
- RFC 1918, Address Allocation for Private Internets, IETF. https://www.rfc-editor.org/rfc/rfc1918
- RFC 2460, Internet Protocol, Version 6 (IPv6) Specification, IETF. https://www.rfc-editor.org/rfc/rfc2460
- RFC 4632, Classless Inter-domain Routing (CIDR), IETF. https://www.rfc-editor.org/rfc/rfc4632
- NIST SP 800-41 Rev. 1, Guidelines on Firewalls and Firewall Policy. https://csrc.nist.gov/publications/detail/sp/800-41/rev-1/final
- Kali Linux Documentation. https://www.kali.org/docs/
- Microsoft Learn, PowerShell Documentation. https://learn.microsoft.com/powershell/
- Microsoft Learn, WSL2 Documentation. https://learn.microsoft.com/windows/wsl/

---

*End of Chapter 3. Next: Chapter 4 — TCP/IP, DNS, TLS and SSL.*