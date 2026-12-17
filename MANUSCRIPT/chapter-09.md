# Chapter 9: Linux Terminal, Filesystem and Permissions

## 1. Chapter Introduction

The Linux terminal and filesystem form the foundational runtime environment for security research, vulnerability assessment, and administrative engineering. Whether operating natively on Kali Linux, managing a remote server via Secure Shell (SSH), or interacting with Linux binaries in a containerized pipeline, security researchers must possess absolute fluency in command-line navigation, file permission mechanics, process management, and input-output redirection. 

In cybersecurity engagements, graphical user interfaces (GUIs) offer convenience but lack the precision, automation capability, and speed required for comprehensive analysis. The Linux command line provides direct access to kernel interfaces, system logs, network sockets, and file permissions. Understanding how the kernel evaluates permission bits, how directory hierarchies are structured according to the Filesystem Hierarchy Standard (FHS), and how text-processing utilities manipulate data streams is essential for both offensive research and defensive system hardening.

This chapter examines the architecture of the Linux terminal, the mechanics of process execution and file descriptors, the POSIX permission model (read, write, execute, SUID, SGID, sticky bit), advanced access control lists (ACLs), and essential command-line tools. Through rigorous dual-OS coverage across Kali Linux (Bash) and Windows (PowerShell 7.x / WSL2), engineers will master secure terminal operations, file hardening, and privilege management.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:
1. Explain the architecture of the Linux shell, command execution lifecycle, and standard file descriptors (`stdin`, `stdout`, `stderr`).
2. Navigate and inspect directory structures conforming to the Filesystem Hierarchy Standard (FHS) across Kali Linux and WSL2 environments.
3. Interpret, modify, and audit POSIX file permission bits (numeric and symbolic modes) and special permissions (SUID, SGID, Sticky Bit).
4. Configure and verify Access Control Lists (ACLs) for granular file and directory access control.
5. Execute process management commands (`ps`, `top`, `htop`, `kill`, `jobs`, `bg`, `fg`) and manage background execution safely.
6. Apply text-processing and stream-manipulation utilities (`grep`, `awk`, `sed`, `cut`, `sort`, `uniq`) for log analysis and data extraction.
7. Implement defensive file integrity monitoring and secure permissions auditing in accordance with NIST SP 800-53 and OWASP ASVS standards.

---

## 3. Required Prerequisites

Before beginning the practical exercises in this chapter, ensure you have completed the following setup:
- A running Kali Linux environment (native installation, VM, or WSL2 as established in Chapter 8).
- Access to a terminal emulator with Bash (version 5.x+) on Kali Linux or Ubuntu on WSL2.
- A secondary non-root user account (e.g., `secuser`) configured for practicing least-privilege operations alongside the administrative `root` user.
- Familiarity with basic text editing using `nano` or `vim`.

---

## 4. Detailed Conceptual Explanation

### The Shell and Command Execution
The Linux shell (commonly Bash, Zsh, or Dash) is a command-language interpreter that executes commands read from standard input devices or files. When a user enters a command, the shell parses the input line into tokens, performs variable expansion, filename generation (globbing), and redirection, and then invokes a system call (such as `fork()` followed by `execve()`) to create a child process executing the requested binary or script.

Every running process in Linux is associated with three standard file descriptors established by the kernel:
1. **Standard Input (`stdin`, file descriptor 0)**: The default channel for input data (typically the keyboard or piped output from another command).
2. **Standard Output (`stdout`, file descriptor 1)**: The default channel for command results and operational data.
3. **Standard Error (`stderr`, file descriptor 2)**: The dedicated channel for diagnostic messages, warnings, and error output, allowing errors to be separated from clean data streams.

### The Filesystem Hierarchy Standard (FHS)
Linux organizes all storage devices, virtual filesystems, and network mounts into a single, unified hierarchical directory tree originating at the root directory (`/`). Governed by the Filesystem Hierarchy Standard (FHS), critical directories include:
- `/bin` and `/usr/bin`: Essential and user binary executables.
- `/sbin` and `/usr/sbin`: System administration binaries restricted primarily to the root user.
- `/etc`: System-wide configuration files (e.g., `/etc/passwd`, `/etc/fstab`, `/etc/ssh/sshd_config`).
- `/home`: User home directories.
- `/var`: Variable data including system logs (`/var/log`), spool files, and temporary databases.
- `/tmp`: Temporary space cleared on reboot.
- `/proc` and `/sys`: Virtual pseudofilesystems managed by the kernel, exposing real-time kernel and hardware statistics.

### POSIX Permissions and Access Control
Linux enforces a discretionary access control (DAC) model known as POSIX permissions. Every file and directory is owned by a specific user and a specific group, and permissions are divided into three distinct classes:
- **User (u)**: The owner of the file.
- **Group (g)**: Members of the file's assigned group.
- **Others (o)**: All other system users.

For each class, three permission types apply:
- **Read (r)**: Permission to read file contents or list directory contents (numerical value: 4).
- **Write (w)**: Permission to modify file contents or create/delete files within a directory (numerical value: 2).
- **Execute (x)**: Permission to execute a file as a program/script or traverse a directory (numerical value: 1).

#### Special Permissions
In addition to standard rwx bits, three special permission bits exist:
1. **SUID (Set User ID, numerical 4000)**: When applied to an executable file, it causes the process to run with the privileges of the file's *owner* rather than the invoking user. Misconfigured SUID binaries are major vectors for local privilege escalation.
2. **SGID (Set Group ID, numerical 2000)**: When applied to an executable, it runs with the file group's privileges. When applied to a directory, any files created within inherit the directory's group ownership rather than the creator's primary group.
3. **Sticky Bit (numerical 1000)**: Primarily applied to shared directories like `/tmp`. It ensures that only the file owner, directory owner, or root user can delete or rename files within the directory, preventing malicious users from deleting others' files.

---

## 5. Technical Architecture

The relationship between user interaction, shell parsing, kernel execution, POSIX permission enforcement, and filesystem storage is illustrated below.

```mermaid
flowchart TD
    A[User Terminal Input: command args] -->|stdin / Parsed Tokens| B[Shell Process: fork() & execve()]
    B -->|Kernel Syscall Validation| C{POSIX Permission Check}
    C -->|Owner / Group / Other Match| D[Process Execution & File Descriptors]
    C -->|Access Denied| E[Permission Denied Error -> stderr]
    D -->|Read / Write / Execute| F[Virtual Filesystem Switch / FHS Tree]
    F -->|Storage Access| G[/etc, /var, /home, /bin]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bfb,stroke:#333,stroke-width:2px
```

**Figure 9.1:** *Command Execution and POSIX Permission Enforcement Architecture.* This diagram depicts the lifecycle of a shell command from user input through shell parsing, kernel permission evaluation against FHS directories, and process initialization.

---

## 6. Internal Working Mechanism

When the kernel evaluates access to a file or directory, it checks the UID and GID of the calling process against the inode metadata of the target object. The inode stores file permissions, ownership, size, timestamps, and data block pointers, but *not* the filename itself (which is stored in the parent directory's data blocks).

When a process attempts to open a file:
1. The kernel checks if the process UID matches the file owner UID. If so, owner permissions apply.
2. If not, the kernel checks if the process GID or supplementary groups match the file group GID. If so, group permissions apply.
3. Otherwise, "others" permissions apply.
4. Permissions are evaluated strictly in order (Owner $\rightarrow$ Group $\rightarrow$ Others); the first matching category's permissions are enforced without accumulation.

---

## 7. Important Terminology

- **Inode** — A data structure in a Unix-like filesystem that stores metadata about a file or directory, excluding its name and actual data. Introduced: Chapter 9.
- **POSIX** — Portable Operating System Interface, a family of standards specified by IEEE for maintaining compatibility between operating systems. Introduced: Chapter 9.
- **SUID** — Set User ID, a special permission that allows a user to execute a binary with the permissions of the file owner. Introduced: Chapter 9.
- **Sticky Bit** — A special directory permission that restricts file deletion to the file owner, directory owner, or root. Introduced: Chapter 9.
- **FHS** — Filesystem Hierarchy Standard, defining directory structure and path conventions in Linux. Introduced: Chapter 9.
- **Standard Streams** — The default communication channels (`stdin`, `stdout`, `stderr`) established for command execution. Introduced: Chapter 9.

---

## 8. Relevant Protocols and Standards

- **POSIX.1-2017 (IEEE Std 1003.1-2017)**: Standard for Information Technology—Portable Operating System Interface, defining core system interfaces, shell commands, and file permission semantics.
- **FHS 3.0**: Filesystem Hierarchy Standard governing directory organization across Linux and UNIX distributions.
- **NIST SP 800-53 Rev. 5 (AC-3, AC-6)**: Access Control and Least Privilege security controls.
- **OWASP ASVS 5.0.0 (Chapter 10: Access Control Verification)**: Requirements for verifying file permissions and privilege separation.

---

## 9. Security Implications

Improper file permissions and insecure shell configurations are leading contributors to system compromise:
- **Over-Permissive Files**: Files containing sensitive configuration data (e.g., database credentials in `.env` files, SSH private keys in `~/.ssh/id_rsa`) with world-readable permissions (`644` or `777`) expose secrets to any local user or compromised service.
- **Dangerous SUID Binaries**: Custom or outdated binaries with SUID root bits enabled can allow local attackers to spawn root shells via buffer overflows or argument injection.
- **World-Writable Directories**: Directories lacking the sticky bit (`t`) allow unauthorized users to overwrite or delete critical system files.
- **PATH Hijacking**: Placing writable directories ahead of secure system paths in the `$PATH` environment variable allows attackers to substitute malicious executables for legitimate administrative commands.

---

## 10. Real-World Industry Context

In enterprise Linux hardening benchmarks (such as CIS Benchmarks for Red Hat Enterprise Linux and Ubuntu), filesystem permission audits are mandatory. Automated compliance scanners inspect every system binary, configuration file, and home directory for correct ownership (`root:root`) and permission masks (e.g., `/etc/shadow` must be `000` or `600`, SSH private keys must be `600`). In bug bounty engagements, local privilege escalation (LPE) assessments routinely begin with automated enumeration scripts (such as `LinPEAS`) searching for misconfigured SUID binaries, world-writable cron jobs, and insecure file permissions.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
sequenceDiagram
    participant User as User / Shell
    participant Kernel as Linux Kernel
    participant Inode as File Inode & Metadata
    participant Disk as Storage Block

    User->>Kernel: open("/etc/shadow", O_RDONLY)
    Kernel->>Kernel: Inspect Process UID/GID vs Inode Owner/Group
    alt Process UID == Owner OR Root
        Kernel->>Inode: Read permission granted
        Inode->>Disk: Fetch data blocks
        Disk-->>Kernel: Return data
        Kernel-->>User: File descriptor returned (Success)
    else Permission Mismatch / Denied
        Kernel-->>User: Permission denied (EACCES)
    end
```

**Figure 9.2:** *Kernel Permission Evaluation Sequence during File Access.* Illustrates the step-by-step kernel validation of process credentials against file inode security bits.

---

## 12. Source-Code Examples Where Appropriate

The following Bash script (`audit_permissions.sh`) performs a secure, read-only audit of critical system files, checking permissions against hardening standards and reporting any world-writable or insecure SUID files.

```bash
#!/usr/bin/env bash
# Script Name: audit_permissions.sh
# Description: Defensive script to audit critical files and SUID binaries.
# Compliance: NIST SP 800-53 (AC-6), CIS Benchmark.

set -euo pipefail

echo "=================================================="
echo "Starting Defensive Filesystem & Permission Audit"
echo "Date: $(date -u)"
echo "=================================================="

# Check critical configuration files for secure permissions
CRITICAL_FILES=("/etc/passwd" "/etc/shadow" "/etc/group" "/etc/ssh/sshd_config")

for file in "${CRITICAL_FILES[@]}"; do
    if [[ -e "$file" ]]; then
        perms=$(stat -c "%A %U:%G %n" "$file")
        echo "[INFO] Checked file: $perms"
    else
        echo "[WARNING] Critical file not found: $file"
    fi
done

echo ""
echo "--------------------------------------------------"
echo "Scanning for World-Writable Files in /etc..."
echo "--------------------------------------------------"
find /etc -maxdepth 2 -type f -perm -o+w 2>/dev/null || echo "No world-writable files found in /etc."

echo ""
echo "--------------------------------------------------"
echo "Scanning for SUID Binaries (Root-Owned)..."
echo "--------------------------------------------------"
find /usr/bin /usr/sbin -type f -perm -4000 -user root 2>/dev/null | head -n 20

echo ""
echo "=================================================="
echo "Audit Complete."
echo "=================================================="
```

---

## 13. Defensive Tool Installation and Configuration

### Kali Linux (Bash)
Kali Linux includes standard coreutils and auditing tools pre-installed. To verify and update package tools and install security auditing utilities:

```bash
# Update package repositories and verify coreutils
sudo apt update && sudo apt install -y coreutils acl stat
```

### Windows (PowerShell 7.x / WSL2)
To inspect and manage file permissions and ACLs within PowerShell on Windows:

```powershell
# Inspect file ownership and ACLs on Windows
Get-Acl C:\Windows\System32\cmd.exe | Format-List
```

---

## 14. Safe Practical Exercises

### Exercise 9.1: Inspecting Filesystem Hierarchy and Inodes
1. Open your terminal in Kali Linux.
2. Execute the following command to inspect inode numbers and permissions in the current directory:
   ```bash
   ls -li /etc/passwd /etc/shadow
   ```
3. Observe the inode number, permission string, owner, group, and file size.

### Exercise 9.2: Practicing Safe Permission Modification
1. Create a test directory and file in your home directory:
   ```bash
   mkdir -p ~/secure_lab && echo "Confidential Research Data" > ~/secure_lab/notes.txt
   ```
2. Set strict owner-only permissions (`600` for files, `700` for directories):
   ```bash
   chmod 700 ~/secure_lab
   chmod 600 ~/secure_lab/notes.txt
   ```
3. Verify the permissions:
   ```bash
   ls -ld ~/secure_lab ~/secure_lab/notes.txt
   ```

### Exercise 9.3: Stream Filtering with Grep and Awk
1. Search system log files or sample logs for configuration errors without modifying state:
   ```bash
   journalctl -n 50 --no-pager | grep -i "fail" || echo "No fail strings in recent journal."
   ```

---

## 15. Expected Results

- **Exercise 9.1**: Output displays unique inode numbers, `/etc/passwd` with permissions `-rw-r--r--` (root:root), and `/etc/shadow` with restricted permissions (e.g., `-rw-r-----` or `-rw-------` root:shadow).
- **Exercise 9.2**: `ls -ld` displays `drwx------` for `secure_lab` and `-rw-------` for `notes.txt`.
- **Exercise 9.3**: Clean extraction of log lines matching search terms without altering log integrity.

---

## 16. Common Mistakes

- **Using Permissive Masks (`777`)**: Assigning universal read/write/execute permissions to shared directories or scripts out of convenience.
- **Ignoring SUID Risks**: Adding SUID bits to custom shell scripts (note: Linux kernel ignores SUID on shell scripts; only compiled ELF binaries honor SUID).
- **Confusing Symbolic and Numeric Modes**: Mixing up `chmod +x` with numeric additions like `chmod 777`.
- **Running Routine Tasks as Root**: Operating day-to-day administrative tasks or analysis as the `root` user rather than utilizing `sudo` with least privilege.

---

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `Permission denied` when running a script | Missing execute permission on file or parent directory | Verify execute bit with `ls -l` and grant with `chmod +x filename`. |
| `Operation not permitted` when changing owner | Non-root user attempting `chown` | Use `sudo chown` or recognize that only root can change file ownership. |
| Command not found in `$PATH` | Executable directory not in shell search path | Provide absolute path (e.g., `/usr/sbin/iptables`) or update `$PATH`. |

---

## 18. Defensive Implementation

Defensive hardening of filesystem permissions requires strict enforcement of the principle of least privilege:
- Implement automated configuration management (Ansible, Puppet) to enforce file permissions across all server nodes.
- Deploy File Integrity Monitoring (FIM) agents (such as OSSEC or Wazuh) to detect unauthorized changes to SUID binaries or critical system configuration files.
- Restrict compiler access (e.g., removing world-execute permissions on `gcc` where compilation is unnecessary) to mitigate local exploit compilation.

---

## 19. Remediation Techniques

When an insecure permission or misconfiguration is identified during an audit:
1. Immediately revoke world-write permissions: `chmod o-w filename`.
2. Correct file ownership: `chown root:root filename`.
3. Remove unwarranted SUID/SGID bits: `chmod u-s filename`.
4. Review audit logs to determine if unauthorized access occurred while the misconfiguration was present.

---

## 20. Security Verification

To verify that remediation actions were effective:
- Re-run automated audit scripts (`audit_permissions.sh`) and verify zero world-writable files in critical paths.
- Perform a manual verification using `stat`:
  ```bash
  stat -c "%A %U:%G" /etc/shadow
  ```
- Confirm that non-privileged user accounts cannot read restricted configuration files or execute administrative binaries.

---

## 21. Chapter Summary

This chapter explored the architecture of the Linux shell, standard input/output streams, the Filesystem Hierarchy Standard (FHS), and the POSIX permission model. We analyzed how the kernel evaluates inodes, UIDs, and GIDs, examined special permission bits (SUID, SGID, Sticky Bit), and detailed secure file hardening practices. Through dual-OS exercises and defensive scripting, researchers learned how to navigate systems safely and maintain rigorous compliance with NIST and OWASP standards.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What is the numerical permission representation for `rwxr-x---`?**  
   *Answer*: `750`. (`rwx` = 4+2+1 = 7; `r-x` = 4+0+1 = 5; `---` = 0+0+0 = 0).

2. **Q: What security risk is associated with misconfigured SUID root binaries?**  
   *Answer*: If a SUID root binary contains a vulnerability (such as a buffer overflow or arbitrary file write), a local unprivileged attacker can exploit it to execute code with root privileges.

3. **Q: Why does the `/tmp` directory require the sticky bit?**  
   *Answer*: The sticky bit ensures that only the owner of a file, the owner of the directory, or the root user can delete or rename files within `/tmp`, preventing malicious users from deleting files belonging to other users.

4. **Q: What is the difference between `stdout` and `stderr`?**  
   *Answer*: `stdout` (file descriptor 1) carries standard command output, while `stderr` (file descriptor 2) carries diagnostic error messages, allowing clean output to be redirected separately from error logs.

5. **Q: Which standards govern Linux filesystem organization and access control?**  
   *Answer*: The Filesystem Hierarchy Standard (FHS) and POSIX.1 (IEEE Std 1003.1).

---

## 23. Practical Assignments

1. **Assignment 9.1**: Write an expanded Bash audit script that checks all files in `/var/www/html` (or a local web root) for any world-writable permissions and outputs a compliance report.
2. **Assignment 9.2**: Simulate a secure directory structure for a collaborative project by creating a directory, setting group ownership, enabling the SGID bit, and verifying that newly created files inherit the correct group.

---

## 24. References

- IEEE. (2017). *IEEE Standard for Information Technology—Portable Operating System Interface (POSIX) Base Specifications, Issue 7*. IEEE Std 1003.1-2017.
- The Linux Foundation. (2015). *Filesystem Hierarchy Standard (FHS) Version 3.0*.
- National Institute of Standards and Technology (NIST). (2020). *Security and Privacy Controls for Information Systems and Organizations*. NIST Special Publication 800-53 Rev. 5.
- OWASP Foundation. (2024). *OWASP Application Security Verification Standard (ASVS) 5.0.0*. Chapter 10: Access Control Verification.
- OffSec. (2026). *Kali Linux Documentation: File System and Permissions*. Official Kali Linux Guides.
