# Chapter 12: WSL2 and Linux–Windows Integration

## 1. Chapter Introduction

The Windows Subsystem for Linux version 2 (WSL2) represents a fundamental architectural shift from its predecessor: it runs a genuine Linux kernel inside a lightweight utility virtual machine (VM) managed by the Windows hypervisor (Hyper-V), rather than translating Linux system calls to Windows NT kernel APIs. This design delivers full system call compatibility, native Linux filesystem performance, and seamless interoperability between Windows and Linux toolchains.

For a security researcher, WSL2 eliminates the historical friction of maintaining separate physical or heavy VM environments. It enables running Linux-native security tools (nmap, masscan, ffuf, sqlmap, Burp Suite, OWASP ZAP) directly on Windows while accessing Windows files via `/mnt/c/` and invoking Windows executables (PowerShell, `cmd.exe`, Sysinternals) from Bash. This chapter covers the architecture, installation, configuration, networking, filesystem interoperability, and security hardening of WSL2—specifically tailored for a bug bounty and web security workflow.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:
1. Explain the WSL2 architecture: Hyper-V utility VM, Linux kernel, init system, and plan9 (9P) filesystem protocol.
2. Install and configure WSL2 with a security-focused Linux distribution (Kali Linux, Ubuntu) using `wsl --install` and manual methods.
3. Configure networking modes (NAT, Mirrored, Bridged) and understand localhost forwarding, VPN compatibility, and firewall implications.
4. Manage filesystem interoperability: Linux root filesystem (`\\wsl$\<distro>\`), Windows mount points (`/mnt/c`), performance characteristics, and case sensitivity.
5. Harden WSL2: disable default user namespace mapping, configure `/etc/wsl.conf` and `.wslconfig`, restrict interop, and apply kernel command-line parameters.
6. Integrate GUI applications via Wayland/WSLg and Win-Kex for Kali Linux.
7. Automate environment provisioning with `wsl --export` / `--import` for reproducible, snapshottable research environments.

---

## 3. Required Prerequisites

- Windows 10 version 1903+ (Build 18362+) or Windows 11 with **Virtual Machine Platform** and **WSL** optional features enabled.
- Hardware virtualization support (Intel VT-x / AMD-V) enabled in UEFI/BIOS.
- Administrative privileges for `wsl --install`, feature enablement, and Hyper-V configuration.
- Familiarity with Linux filesystem hierarchy (Chapter 9) and Windows security architecture (Chapter 10).

---

## 4. Detailed Conceptual Explanation

### Architecture: From Translation to Virtualization
**WSL1** implemented a kernel-mode driver (`lxss.sys`, `lxcore.sys`) that translated Linux system calls (e.g., `open`, `read`, `fork`, `execve`) to Windows NT kernel equivalents in real time. This incurred overhead and incomplete compatibility (no `ptrace`, no `inotify`, no Docker).

**WSL2** replaces the translation layer with a **real Linux kernel** (maintained by Microsoft, based on kernel.org LTS releases) running inside a **Lightweight Utility VM**. The VM boots in ~1 second, uses a minimal init process (`/init` as PID 1), and communicates with the Windows host via:
- **VMBus**: High-performance paravirtualized channel for device emulation and management.
- **9P/Plan 9 (virtio-9p)**: Filesystem protocol for mounting the Windows host filesystem (`/mnt/c`) inside Linux and exposing the Linux root (`\\wsl$\<distro>`) to Windows via SMB.

### The Init System and Process Namespace
WSL2 uses a custom `/init` (PID 1) that:
- Sets up the mount namespace (plan9 mounts for `/mnt/*`).
- Configures `/etc/resolv.conf` and `/etc/hosts` based on Windows network state.
- Handles Windows interop (launching `.exe` from Bash).
- Reaps zombie processes.

Unlike a standard Linux init (systemd), WSL2's `/init` does not manage services by default. **Systemd support** (opt-in via `systemd=true` in `/etc/wsl.conf`) brings full service management, `systemctl`, and cgroup v2 hierarchy.

### Networking Modes
| Mode | Description | Use Case |
|------|-------------|----------|
| **NAT (Default)** | WSL2 VM has a private IP; Windows host forwards localhost ports. | General development; simple localhost access. |
| **Mirrored** (Windows 11 22H2+) | WSL2 mirrors host network interfaces; shares host IP, DNS, VPN, firewall. | VPN compatibility; direct LAN access; tool parity. |
| **Bridged** (via Hyper-V switch) | WSL2 gets own IP on physical LAN via external vSwitch. | Network service exposure; container hosting. |

### Filesystem Interoperability
- **Linux root (`/`)**: Ext4 on virtual disk (`ext4.vhdx`), accessible from Windows at `\\wsl$\<distro>\`. **Fastest** for Linux tools.
- **Windows mounts (`/mnt/c`, `/mnt/d`)**: Plan9 (9P) over VMBus. **Slower** (metadata overhead); case-insensitive by default; no Linux permissions.
- **`/mnt/wsl`**: Mount point for other WSL2 distros' roots.
- **Performance rule**: Keep source code, tool caches, and databases in the Linux root (`~/projects`). Access Windows files only when necessary.

---

## 5. Technical Architecture

```mermaid
flowchart TD
    A[Windows Host] --> B[Hyper-V / VMBus]
    B --> C[WSL2 Utility VM]
    C --> D[Linux Kernel (Microsoft LTS)]
    D --> E[/init PID 1]
    E --> F[User Namespace: Bash/Zsh]
    E --> G[Plan9/9P Server]
    
    G --> H[/mnt/c (Windows C:)]
    G --> I[/mnt/d (Windows D:)]
    
    C -.-> J[\\wsl$\\Distro\\ (SMB)]
    J --> K[Windows Explorer / VS Code / PowerShell]
    
    subgraph "Networking"
    L[NAT Mode] --> M[Host localhost forwarding]
    N[Mirrored Mode] --> O[Shared Host IP / VPN / DNS]
    end
    
    C -.-> L
    C -.-> N
    
    style C fill:#f96,stroke:#333
    style D fill:#69f,stroke:#333
```

**Figure 12.1:** *WSL2 Architecture: Hyper-V Utility VM with Linux Kernel and Plan9 Filesystem Integration.* Shows the host-hypervisor-VM boundary, the Linux kernel/init, user namespace, 9P filesystem server for Windows mounts, and SMB exposure of the Linux root. Networking modes (NAT vs Mirrored) are depicted as optional configurations.

---

## 6. Internal Working Mechanism

### VM Lifecycle and Resource Management
The WSL2 VM is **demand-started**: the first `wsl` command or Linux binary invocation spins up the VM. It shuts down after a configurable idle timeout (default 15 minutes, controlled by `wsl --shutdown` or `.wslconfig` `kernelCommandLine` / `guiApplications` settings).

Resources (vCPU, memory, swap) are governed by **`%UserProfile%\.wslconfig`** (global, applies to all distros):
```ini
[wsl2]
memory=8GB
processors=4
swap=2GB
localhostForwarding=true
kernelCommandLine=vsyscall=emulate
```

Per-distro settings live in **`/etc/wsl.conf`** (inside the Linux root):
```ini
[boot]
systemd=true
command=/sbin/init

[network]
generateResolvConf=false
generateHosts=false

[interop]
enabled=true
appendWindowsPath=false
```

### Windows Interop Mechanism
When a Linux process executes a Windows binary (e.g., `powershell.exe`, `cmd.exe`, `notepad.exe`):
1. The Linux kernel traps the `execve` via the `binfmt_misc` handler registered for `WSL_INTEROP`.
2. The WSL2 init (`/init`) forwards the request over VMBus to the **WSL Interop Server** running on the Windows host (inside `vmwp.exe` or dedicated host process).
3. The host launches the Windows process, attaching its stdio to the Linux terminal via a virtual tty.
4. Environment variables are translated (e.g., `WSLENV`, `PATH` conversion).

---

## 7. Important Terminology

- **Utility VM** — A lightweight Hyper-V virtual machine optimized for fast boot and low overhead, used by WSL2 to run the Linux kernel. Introduced: Chapter 12.
- **Plan9 / 9P** — A network filesystem protocol (virtio-9p) used by WSL2 to expose Windows drives (`/mnt/c`) inside Linux and Linux roots (`\\wsl$`) to Windows via SMB. Introduced: Chapter 12.
- **WSLg** — Windows Subsystem for Linux GUI, a system enabling Wayland/X11 graphical applications in WSL2 without a separate X server. Introduced: Chapter 12.
- **Mirrored Networking** — A WSL2 networking mode (Windows 11 22H2+) where the Linux VM mirrors the host's network interfaces, IP addresses, DNS, and VPN state. Introduced: Chapter 12.
- **binfmt_misc** — A Linux kernel feature that registers handlers for non-native executable formats; WSL2 uses it to intercept Windows `.exe` execution from Bash. Introduced: Chapter 12.
- **VMBus** — The high-performance paravirtualized communication channel between Hyper-V host and guest VMs, used by WSL2 for device emulation and interop. Introduced: Chapter 12.
- **WSL_INTEROP** — The binfmt_misc handler name that enables transparent execution of Windows executables from the Linux shell. Introduced: Chapter 12.

---

## 8. Relevant Protocols and Standards

- **Plan 9 / 9P2000.L (virtio-9p)**: Filesystem protocol specification (Linux kernel documentation).
- **Hyper-V VMBus Protocol**: Microsoft specification for paravirtualized device communication.
- **Wayland Protocol**: Display server protocol used by WSLg for GUI forwarding.
- **RFC 1034/1035 (DNS)**: Applied to WSL2 `/etc/resolv.conf` generation behavior.
- **NIST SP 800-53 Rev. 5 (SC-7, SC-32)**: Boundary protection and system partitioning (applies to VM isolation).
- **Microsoft Learn: WSL2 Architecture and Configuration**: Official documentation.

---

## 9. Security Implications

### Attack Surface Expansion
WSL2 introduces a **Linux kernel** and **userland** into the Windows trust boundary. Vulnerabilities in the Linux kernel (CVE-2022-0847 "Dirty Pipe", CVE-2023-0386 "OverTheAir") or userspace tools (sudo, polkit) are now locally exploitable on Windows workstations.

### Interop as a Pivot Vector
Malware executing in WSL2 (Linux ELF) can invoke Windows executables (`powershell.exe`, `rundll32.exe`, `wscript.exe`) via `binfmt_misc` / `WSL_INTEROP`. Conversely, Windows malware can access the Linux filesystem via `\\wsl$\<distro>\` (SMB) and plant Linux binaries for persistence.

### Network Exposure
- **NAT mode**: `localhostForwarding=true` (default) exposes Linux services on `127.0.0.1` on the Windows host. A vulnerable web app in WSL2 is reachable from Windows browsers.
- **Mirrored mode**: The Linux VM shares the host's IP and VPN tunnel. Internal corporate resources accessible from Windows are **also accessible from WSL2** without additional configuration.

### Filesystem Permissions Mismatch
Windows files mounted at `/mnt/c` are **case-insensitive** and lack POSIX permissions. A Linux tool writing to `/mnt/c/Users/...` may create files with unexpected ACLs. Linux root (`\\wsl$`) is exposed over SMB; ensure the Windows firewall profile for "WSL" or "Hyper-V" restricts inbound SMB to trusted subnets only.

---

## 10. Real-World Industry Context

In enterprise environments, WSL2 is increasingly **managed via Intune/MDM** with policies controlling:
- Allowed distributions (blocking unapproved distros).
- `systemd` enablement.
- Networking mode (forcing Mirrored for VPN compliance).
- Interop disablement (`appendWindowsPath=false`, `enabled=false` in `/etc/wsl.conf`).

Security teams use **Microsoft Defender for Endpoint (MDE)** which inspects both Windows and WSL2 processes. MDE's Linux sensor (MDE for Linux) can be deployed inside WSL2 distros for unified EDR coverage.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
sequenceDiagram
    participant User as Analyst (Windows Terminal)
    participant Host as Windows Host (vmwp.exe / WSL Host)
    participant VMBus as VMBus Channel
    participant VM as WSL2 Utility VM
    participant Kernel as Linux Kernel
    participant Init as /init (PID 1)
    participant Plan9 as 9P Filesystem Server
    participant Interop as WSL Interop Server

    User->>Host: wsl -d kali "ls /mnt/c/Tools"
    Host->>VMBus: Start VM (if stopped)
    VMBus->>VM: Boot Linux Kernel
    Kernel->>Init: Start /init
    Init->>Plan9: Mount /mnt/c (virtio-9p)
    Init->>Kernel: Register binfmt_misc WSL_INTEROP
    User->>VM: Execute command
    Kernel->>Plan9: Read /mnt/c/Tools
    Plan9->>VMBus: 9P Request (READDIR)
    VMBus->>Host: Forward to NTFS
    Host-->>VMBus: Directory entries
    VMBus-->>Plan9: 9P Response
    Plan9-->>Kernel: Directory data
    Kernel-->>User: Output via pty
```

**Figure 12.2:** *WSL2 Command Execution and Filesystem Access Sequence.* Traces a `wsl` command from Windows Terminal through the host, VMBus, VM boot, init, Plan9 filesystem server, and back. Highlights the 9P protocol for `/mnt/c` access and binfmt_misc registration for interop.

---

## 12. Source-Code Examples Where Appropriate

### Example 12.1: Secure WSL2 Configuration Script (Bash, run inside WSL2)
```bash
#!/usr/bin/env bash
# Script: harden-wsl2.sh
# Description: Applies security hardening to a WSL2 distro.
# Run as root inside the target distro: sudo ./harden-wsl2.sh

set -euo pipefail

echo "[+] Configuring /etc/wsl.conf for security..."
cat > /etc/wsl.conf <<'EOF'
[boot]
systemd=true
command=/sbin/init

[network]
generateResolvConf=false
generateHosts=false

[interop]
enabled=true
appendWindowsPath=false

[user]
default=researcher
EOF

echo "[+] Disabling passwordless sudo for default user..."
sed -i '/^%sudo\s\+ALL=(ALL:ALL)\s\+NOPASSWD:/s/^/#/' /etc/sudoers

echo "[+] Setting up secure resolv.conf (immutable)..."
chattr -i /etc/resolv.conf 2>/dev/null || true
cat > /etc/resolv.conf <<'EOF'
nameserver 1.1.1.1
nameserver 9.9.9.9
options edns0 trust-ad
EOF
chattr +i /etc/resolv.conf

echo "[+] Hardening SSH (if installed)..."
if [ -f /etc/ssh/sshd_config ]; then
    sed -i 's/^#\?PermitRootLogin.*/PermitRootLogin no/' /etc/ssh/sshd_config
    sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
    sed -i 's/^#\?PubkeyAuthentication.*/PubkeyAuthentication yes/' /etc/ssh/sshd_config
    systemctl reload ssh 2>/dev/null || service ssh reload 2>/dev/null || true
fi

echo "[+] Setting up auditd for Linux-side logging..."
apt-get update -qq && apt-get install -y -qq auditd audispd-plugins 2>/dev/null || true
systemctl enable --now auditd 2>/dev/null || true

echo "[+] WSL2 hardening complete. Restart WSL (wsl --shutdown) for all changes to take effect."
```

### Example 12.2: Global WSL2 Resource Configuration (`.wslconfig`, Windows)
```ini
# File: %UserProfile%\.wslconfig
# Global settings for all WSL2 distributions

[wsl2]
# Limit VM resources to prevent host starvation
memory=8GB
processors=4
swap=2GB
swapFile=%USERPROFILE%\wsl-swap.vhdx

# Networking
localhostForwarding=true
# Mirrored networking requires Windows 11 22H2+; enable per-distro in /etc/wsl.conf instead

# Kernel tuning
kernelCommandLine=vsyscall=emulate module.sig_enforce=1 lockdown=confidentiality

# GUI / WSLg
guiApplications=true

# Experimental: auto-memory reclaim (Windows 11 23H2+)
# memoryReclaim=gradual
```

---

## 13. Defensive Tool Installation and Configuration

### Installing WSL2 with Kali Linux (PowerShell, Admin)
```powershell
# Enable required features
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart

# Restart required here
# Restart-Computer -Force

# Set WSL2 as default
wsl --set-default-version 2

# Install Kali Linux (from Microsoft Store or manual)
# Option A: Microsoft Store (recommended for updates)
winget install -e --id KaliLinux.KaliLinux

# Option B: Manual rootfs import (for custom images)
# wsl --import kali-custom $env:USERPROFILE\WSL\kali-custom .\kali-rootfs.tar.xz --version 2

# Verify
wsl -l -v
```

### Configuring Mirrored Networking (Windows 11 22H2+, per-distro)
```bash
# Inside the WSL2 distro (e.g., Kali)
sudo tee /etc/wsl.conf > /dev/null <<'EOF'
[network]
generateResolvConf=false
generateHosts=false
# Mirrored networking is enabled by default on Windows 11 22H2+ when no [network] section overrides it
# To explicitly enable:
# generateResolvConf=false
EOF
```
Then on Windows: `wsl --shutdown` and restart the distro.

### Enabling systemd (Required for snap, systemctl, service management)
```bash
# /etc/wsl.conf
[boot]
systemd=true
command=/sbin/init
```
Run `wsl --shutdown` on Windows, then restart distro. Verify: `systemctl status systemd-journald`.

---

## 14. Safe Practical Exercises

### Exercise 12.1: WSL2 Installation and Verification
1. Run `wsl --install -d Ubuntu` (or Kali) from PowerShell Admin.
2. Verify version: `wsl -l -v` shows `VERSION 2`.
3. Check kernel: `wsl uname -r` (should show Microsoft WSL2 kernel, e.g., `5.15.167.4-microsoft-standard-WSL2`).
4. Test interop: `wsl powershell.exe -c "Get-Process"` and `powershell wsl ls /`.

### Exercise 12.2: Filesystem Performance Comparison
1. In WSL2: `dd if=/dev/zero of=~/test.img bs=1M count=1024` (Linux root, fast).
2. In WSL2: `dd if=/dev/zero of=/mnt/c/Users/$USER/test.img bs=1M count=1024` (Plan9, slower).
3. Compare throughput; observe metadata overhead on `/mnt/c`.
4. Cleanup: `rm ~/test.img /mnt/c/Users/$USER/test.img`.

### Exercise 12.3: Networking Mode Analysis
1. Default NAT: `wsl ip addr show eth0` → private IP (172.x.x.x). `curl ifconfig.me` from WSL2 shows host public IP.
2. Enable Mirrored (if on Windows 11 22H2+): Edit `/etc/wsl.conf` → `generateResolvConf=false`. `wsl --shutdown`. Restart.
3. Verify: `wsl ip addr show eth0` now shows host's physical IP. Test VPN: connect corporate VPN on Windows; `wsl curl internal.resource.corp` works.

### Exercise 12.4: GUI Application via WSLg
1. Install a GUI tool: `sudo apt update && sudo apt install -y firefox` (or `wireshark`).
2. Run: `wsl firefox` or `wsl wireshark` from Windows Terminal.
3. Observe Wayland/WSLg compositor rendering on Windows desktop.

---

## 15. Expected Results

- **Exercise 12.1**: `wsl -l -v` lists distro with VERSION 2; `uname -r` contains `microsoft-standard-WSL2`.
- **Exercise 12.2**: Linux root write > 1 GB/s; `/mnt/c` write significantly lower (100–400 MB/s typical).
- **Exercise 12.3**: NAT mode shows private IP; Mirrored mode shows host LAN IP and VPN connectivity.
- **Exercise 12.4**: Linux GUI app renders on Windows desktop without VNC/X11 server.

---

## 16. Common Mistakes

- **Storing code on `/mnt/c`**: Severe performance penalty for `git`, `npm`, `cargo`, databases. Always use `~/projects` (Linux root).
- **Forgetting `wsl --shutdown`**: Changes to `.wslconfig`, `/etc/wsl.conf`, kernel command line require full VM restart.
- **Assuming systemd works by default**: Must enable `[boot] systemd=true` in `/etc/wsl.conf`.
- **Leaving `appendWindowsPath=true`**: Pollutes Linux `$PATH` with all Windows executables, increasing attack surface and command resolution ambiguity.
- **Ignoring case sensitivity**: `/mnt/c` is case-insensitive; Linux tools expecting case-sensitive FS may misbehave.

---

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `wsl: command not found` / `WSL 2 requires an update` | WSL kernel package outdated | Run `wsl --update` in PowerShell Admin; restart. |
| `Error: 0x800701bc` / `The virtual machine could not be started` | Hyper-V / Virtual Machine Platform not enabled | `dism /online /enable-feature /featurename:VirtualMachinePlatform /all`; enable VT-x/AMD-V in BIOS. |
| `/mnt/c` permission denied / `Operation not permitted` | Windows Defender Controlled Folder Access or ACLs | Exclude WSL mount point in Defender; check NTFS permissions; run `icacls "C:\path" /grant "Everyone:(OI)(CI)F"` carefully. |
| `systemctl` fails: `System has not been booted with systemd` | `systemd=true` not set or VM not restarted | Add to `/etc/wsl.conf`, run `wsl --shutdown`, restart distro. |
| VPN not working in WSL2 (NAT mode) | `localhostForwarding` only forwards localhost | Enable Mirrored networking (`generateResolvConf=false` in `/etc/wsl.conf`) on Windows 11 22H2+. |
| GUI apps fail: `Cannot open display` | WSLg not enabled or distro too old | Ensure `.wslconfig` has `guiApplications=true`; `wsl --update`; distro supports WSLg (Ubuntu 20.04+, Kali 2023+). |

---

## 18. Defensive Implementation

- **Enforce Mirrored Networking** via Intune/MDM for corporate devices to ensure VPN and firewall parity.
- **Disable Interop** (`appendWindowsPath=false`, `enabled=false` in `/etc/wsl.conf`) for high-security workstations where Linux-to-Windows pivot must be blocked.
- **Deploy MDE for Linux** inside WSL2 distros for unified endpoint detection.
- **Audit `\\wsl$` SMB shares**: Restrict inbound SMB (TCP 445) on Windows Firewall to authorized management subnets only.
- **Use `wsl --export` / `--import`** for immutable, versioned research environments. Store base images in a controlled repository.

---

## 19. Remediation Techniques

If a WSL2 distro is compromised:
1. **Isolate**: `wsl --terminate <distro>` and disconnect network (`wsl --shutdown`).
2. **Forensic Capture**: `wsl --export <distro> compromised-<date>.tar` preserves the entire filesystem for analysis.
3. **Inspect Windows Side**: Check `\\wsl$\<distro>\` for planted binaries, modified configs (`/etc/wsl.conf`, `~/.bashrc`, `~/.ssh`).
4. **Check Interop Logs**: Windows Event Viewer → `Microsoft-Windows-WSL/Operational` for interop execution events.
5. **Rebuild**: `wsl --unregister <distro>` and re-import from a known-good `wsl --export` image.

---

## 20. Security Verification

```bash
# Inside WSL2: Verify hardening
cat /etc/wsl.conf
# Should show systemd=true, appendWindowsPath=false, generateResolvConf=false

# Verify kernel lockdown (if enabled in .wslconfig)
cat /sys/kernel/security/lockdown
# Should show 'confidentiality' or 'integrity'

# Verify auditd running
systemctl status auditd

# Verify no passwordless sudo
sudo -n true 2>&1 | grep -q "password" && echo "Sudo requires password: OK" || echo "WARNING: Passwordless sudo enabled"

# On Windows: Verify VM resource limits
Get-ItemProperty "HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss" | Select-Object DefaultMemory, DefaultProcessors
```

---

## 21. Chapter Summary

This chapter provided a comprehensive technical guide to WSL2, covering its Hyper-V utility VM architecture, the genuine Linux kernel, Plan9 filesystem interop, and the three networking modes (NAT, Mirrored, Bridged). We detailed the installation and hardening of Kali Linux and Ubuntu on WSL2, including `systemd` enablement, resource limits via `.wslconfig`, and security settings via `/etc/wsl.conf`. The dual-OS command coverage ensures researchers can provision, audit, and operate WSL2 environments securely on Windows, with full interoperability for bug bounty toolchains.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What is the fundamental architectural difference between WSL1 and WSL2?**  
   *Answer*: WSL1 translates Linux syscalls to NT kernel APIs via a kernel driver; WSL2 runs a real Linux kernel inside a Hyper-V utility VM, providing full syscall compatibility and native performance.

2. **Q: Why is storing source code in `/mnt/c` (Windows filesystem) discouraged for development in WSL2?**  
   *Answer*: `/mnt/c` uses the Plan9 (9P) protocol over VMBus, which incurs significant metadata overhead and is 3–10x slower than the native ext4 Linux root filesystem (`~/`). It is also case-insensitive.

3. **Q: How does Mirrored Networking mode differ from NAT mode in WSL2?**  
   *Answer*: NAT mode gives the VM a private IP and forwards localhost ports; Mirrored mode (Windows 11 22H2+) mirrors the host's network interfaces, IP addresses, DNS, and VPN state, so the VM shares the host's network identity exactly.

4. **Q: What is the role of `binfmt_misc` and the `WSL_INTEROP` handler in WSL2?**  
   *Answer*: `binfmt_misc` registers a handler for Windows PE/COFF executables (`.exe`). When a Linux process executes a Windows binary, the kernel invokes the `WSL_INTEROP` handler, which forwards the request over VMBus to the Windows host's Interop Server to launch the process.

5. **Q: Which file controls per-distro settings like systemd, networking, and interop, and which controls global VM resources (memory, CPU)?**  
   *Answer*: Per-distro: `/etc/wsl.conf` (inside Linux). Global VM resources: `%UserProfile%\.wslconfig` (Windows).

---

## 23. Practical Assignments

1. **Assignment 12.1**: Create a reproducible "Bug Bounty Lab" WSL2 image. Start with a clean Kali install, run the `harden-wsl2.sh` script, install your toolset (nmap, ffuf, nuclei, Burp, jq, yq), then export: `wsl --export kali-bounty ~/WSL-Images/kali-bounty-<date>.tar`. Document the import procedure for a new machine.
2. **Assignment 12.2**: Configure a WSL2 distro with **Mirrored Networking** and **systemd**. Write a verification script that proves: (a) the distro sees the host's physical IP, (b) a corporate VPN on Windows is accessible from inside WSL2, (c) `systemctl status` works for a service (e.g., `ssh`, `docker`).

---

## 24. References

- Microsoft Learn. (2024). *WSL2 Architecture, Configuration, and Networking*.
- Microsoft Learn. (2024). *WSLg Architecture: Wayland and X11 Support in WSL2*.
- Linux Kernel Documentation. (2024). *virtio-9p (Plan 9) Filesystem Driver*.
- Microsoft. (2024). *WSL2 Kernel Source and Release Notes (GitHub: microsoft/WSL2-Linux-Kernel)*.
- National Institute of Standards and Technology (NIST). (2020). *Security and Privacy Controls for Information Systems and Organizations*. NIST SP 800-53 Rev. 5 (SC-7, SC-32).
- Win-Kex Documentation. (2024). *Kali Linux Win-Kex: Seamless Desktop on WSL2*.
