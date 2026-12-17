# Chapter 11: Windows PowerShell Fundamentals

## 1. Chapter Introduction

PowerShell is not merely a command-line shell; it is a comprehensive automation framework and scripting language built on the .NET runtime (for PowerShell 7.x, the .NET Core/.NET 8 runtime). For a security researcher, PowerShell is the primary interface for managing, auditing, and hardening Windows systems. It provides direct access to the Windows Management Instrumentation (WMI), the Component Object Model (COM), the .NET Framework class library, and the Windows Registry—capabilities far exceeding the text-processing limitations of traditional shells like `cmd.exe`.

Understanding PowerShell's object-oriented pipeline, its type system, module architecture, and execution policies is essential for both defensive auditing and safe offensive research. Unlike Bash, which manipulates text streams, PowerShell passes live .NET objects between commands (cmdlets). This structural difference enables precise, type-safe manipulation of system state, but it also introduces unique attack surfaces (such as .NET reflection and dynamic assembly loading) that defenders must understand.

This chapter establishes a rigorous foundation in PowerShell syntax, object manipulation, module management, and secure scripting practices, maintaining strict parity with the Linux Bash skills developed in earlier chapters.

---

## 2. Learning Objectives

By the end of this chapter, readers will be able to:
1. Explain the architecture of the PowerShell engine, the pipeline, and the .NET type system.
2. Navigate the built-in help system (`Get-Help`, `Update-Help`) and discover cmdlets, aliases, and functions.
3. Manipulate objects in the pipeline using `Select-Object`, `Where-Object`, `Sort-Object`, `Group-Object`, and `Measure-Object`.
4. Work with providers and drives to access the Registry (`HKLM:`, `HKCU:`), Certificate Store (`Cert:`), and Environment variables (`Env:`) as navigable filesystems.
5. Configure and audit PowerShell Execution Policies, Module Logging, Script Block Logging, and Transcription for security monitoring.
6. Write defensive PowerShell scripts using `try/catch/finally`, strict mode (`Set-StrictMode`), and parameter validation.
7. Interact with .NET classes directly for low-level system interaction (e.g., `System.Net.WebClient`, `System.Security.Cryptography`).

---

## 3. Required Prerequisites

- Windows 10/11 with **PowerShell 7.x (Core)** installed (via `winget install Microsoft.PowerShell` or MSI).
- **Windows Terminal** configured to launch PowerShell 7.x as the default profile.
- Administrative privileges for modifying Execution Policies and enabling Module/Script Block Logging.
- Familiarity with basic object-oriented programming concepts (properties, methods, types).

---

## 4. Detailed Conceptual Explanation

### The Object-Oriented Pipeline
In traditional shells (Bash, CMD), commands exchange unstructured text. The receiving command must parse that text (using `awk`, `sed`, `cut`, or string manipulation) to extract data. In PowerShell, cmdlets emit **.NET Objects** with defined properties and methods.

For example, `Get-Process` does not return a table of text; it returns a collection of `System.Diagnostics.Process` objects. You can access their `.Id`, `.ProcessName`, `.CPU`, and `.WorkingSet` properties directly without parsing columns.

### The Type System and Extended Type System (ETS)
PowerShell sits on top of the .NET type system. Every object has a .NET type (e.g., `System.String`, `System.IO.FileInfo`). PowerShell extends this via the **Extended Type System (ETS)**, allowing dynamic addition of properties (`Add-Member`), type conversion, and formatting definitions (`Format-Table`, `Format-List`).

### Providers and Drives
PowerShell abstracts data stores as **Drives** exposed by **Providers**. This allows you to navigate the Windows Registry or Certificate Store using the same commands as the filesystem (`cd`, `dir`, `Get-Item`, `Set-Item`).
- `FileSystem` Provider: `C:`, `D:`
- `Registry` Provider: `HKLM:`, `HKCU:`
- `Certificate` Provider: `Cert:`
- `Environment` Provider: `Env:`
- `Variable` Provider: `Variable:`
- `Function` Provider: `Function:`

### Security: Execution Policies and Logging
PowerShell's security model relies on **Execution Policies** (not a security boundary, but a safety rail) and **Event Logging**.
- **Execution Policies**: `Restricted`, `AllSigned`, `RemoteSigned`, `Unrestricted`, `Bypass`.
- **Module Logging** (`Microsoft-Windows-PowerShell/Operational` Event ID 4103): Logs pipeline execution details.
- **Script Block Logging** (Event ID 4104): Logs the *full content* of every script block executed, including de-obfuscated code.
- **Transcription** (`Start-Transcript`): Records the entire interactive session to a text file.

---

## 5. Technical Architecture

```mermaid
flowchart TD
    A[Host: Windows Terminal / Console] --> B[PowerShell Engine: Parser & Compiler]
    B --> C[Pipeline Processor]
    C --> D[Cmdlet: Get-Process]
    D --> E[.NET Object: System.Diagnostics.Process]
    E --> F[Pipeline: Where-Object {CPU -gt 10}]
    F --> G[Format-Table / Out-GridView]
    
    subgraph "Data Stores via Providers"
    H[FileSystem C:]
    I[Registry HKLM:]
    J[Certificate Cert:]
    K[Environment Env:]
    end
    
    C -.-> H
    C -.-> I
    C -.-> J
    C -.-> K
    
    style B fill:#69f,stroke:#333
    style E fill:#9f9,stroke:#333
```

**Figure 11.1:** *PowerShell Engine Architecture and Object Pipeline.* Illustrates the flow from host through parser, pipeline processor, cmdlet execution emitting .NET objects, and provider abstraction layer.

---

## 6. Internal Working Mechanism

### Command Discovery and Resolution
When a command name is entered, PowerShell resolves it in this precedence order:
1. **Aliases** (e.g., `ls` $\rightarrow$ `Get-ChildItem`).
2. **Functions** (defined in session or profile).
3. **Cmdlets** (compiled .NET classes implementing `Cmdlet` base class).
4. **External Scripts** (`.ps1` files in `$env:PATH`).
5. **Applications** (native binaries `.exe`, `.com`, `.bat`).

The `Get-Command` cmdlet reveals the resolved command type, source module, and definition.

### The Pipeline Processor
The pipeline processor binds parameter values to cmdlet parameters. It supports:
- **ByValue**: Accepts the entire input object if its type matches the parameter type.
- **ByPropertyName**: Binds object properties to parameters by matching names.
This binding occurs automatically, enabling fluid composition like `Get-Service | Stop-Service`.

---

## 7. Important Terminology

- **Cmdlet** — A lightweight command implemented as a .NET class (Verb-Noun naming), the fundamental unit of PowerShell functionality. Introduced: Chapter 11.
- **Pipeline** — The mechanism by which objects are passed from one cmdlet to the next (| operator). Introduced: Chapter 11.
- **Provider** — A .NET component that makes a specialized data store accessible as a navigable drive (e.g., Registry, Certificates). Introduced: Chapter 11.
- **Execution Policy** — A safety rule determining which scripts can run; not a security boundary. Introduced: Chapter 11.
- **Script Block Logging** — A security feature that logs the de-obfuscated content of every PowerShell script block executed. Introduced: Chapter 11.
- **Module** — A package containing cmdlets, functions, variables, and drives that can be imported to extend the session. Introduced: Chapter 11.
- **PSCustomObject** — A synthetic object type created dynamically for structured data output. Introduced: Chapter 11.

---

## 8. Relevant Protocols and Standards

- **PowerShell Language Specification (v7.x)**: Defines syntax, semantics, and type system.
- **NIST SP 800-53 Rev. 5 (SI-4, AU-2, AU-3)**: System Monitoring and Audit Events (Script Block Logging fulfills these).
- **MITRE ATT&CK (T1059.001, T1086)**: PowerShell and Command-Line Interface techniques.
- **OWASP ASVS 5.0.0 (Section 14)**: Secure configuration of scripting environments.

---

## 9. Security Implications

PowerShell is a dual-use tool: the primary administration engine and a favorite post-exploitation framework for attackers.
- **Living Off The Land (LOLBins)**: PowerShell is signed by Microsoft and present by default, making it ideal for fileless attacks.
- **Obfuscation**: Attackers heavily obfuscate scripts (string concatenation, encoding, compression) to bypass static signatures. **Script Block Logging (Event ID 4104)** is the primary defense, as it logs the *de-obfuscated* code *after* the engine parses it.
- **AMSI Bypass**: Attackers attempt to patch `amsi.dll` in memory. Keeping Windows updated and monitoring for `AmsiScanBuffer` failures is critical.
- **Execution Policy Bypass**: `powershell.exe -ExecutionPolicy Bypass` is a standard attacker technique. Execution Policy is not a security boundary; rely on Constrained Language Mode and WDAC/AppLocker for enforcement.

---

## 10. Real-World Industry Context

In Security Operations Centers (SOCs), **PowerShell Script Block Logging** is a mandatory data source for EDR/XDR solutions. It provides full visibility into what code actually ran, regardless of how it was encoded on disk or in command-line arguments. The **PowerShell Gallery** (PSGallery) is the central repository for modules; however, supply chain risk exists—researchers must verify module authors, signatures, and download counts before importing third-party modules in production environments.

---

## 11. Technical Diagrams (Mermaid)

```mermaid
sequenceDiagram
    participant User as Analyst / Script
    participant Engine as PowerShell Engine
    participant AMSI as AMSI (amsi.dll)
    participant Log as ETW / Event Log

    User->>Engine: Submit Code (Invoke-Expression / Script)
    Engine->>Engine: Parse & Compile to AST
    alt Script Block Logging Enabled
        Engine->>Log: Log Event 4104 (Full De-obfuscated Script Block)
    end
    Engine->>AMSI: AmsiScanBuffer(Content)
    alt Malicious Content Detected
        AMSI-->>Engine: BLOCK (Result: Malware)
        Engine-->>User: Error: Script blocked by AMSI
    else Clean
        AMSI-->>Engine: ALLOW
        Engine->>Engine: Execute (JIT Compile / Interpret)
    end
```

**Figure 11.2:** *PowerShell Script Execution, AMSI Scanning, and Logging Flow.* Shows the critical defensive interception points: AST parsing for Script Block Logging, and AMSI scanning before execution.

---

## 12. Source-Code Examples Where Appropriate

The following script demonstrates secure, defensive PowerShell practices: Strict Mode, Parameter Validation, Try/Catch, and Structured Output.

```powershell
# Script Name: Get-SecureServiceAudit.ps1
# Description: Audits Windows services for insecure configurations.
# Compliance: NIST SP 800-53 (CM-6, CM-7).

[CmdletBinding()]
param (
    [Parameter(Mandatory=$true)]
    [ValidateNotNullOrEmpty()]
    [string[]]$ComputerName = $env:COMPUTERNAME
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-ServiceDetail {
    param (
        [Parameter(ValueFromPipeline=$true)]
        [System.ServiceProcess.ServiceController]$Service
    )
    process {
        try {
            $svcObj = Get-WmiObject -Class Win32_Service -Filter "Name='$($Service.Name)'" -ComputerName $ComputerName -ErrorAction Stop
            
            [PSCustomObject]@{
                ComputerName   = $ComputerName
                ServiceName    = $svcObj.Name
                DisplayName    = $svcObj.DisplayName
                StartMode      = $svcObj.StartMode
                State          = $svcObj.State
                StartName      = $svcObj.StartName
                PathName       = $svcObj.PathName
                IsAutoStart    = ($svcObj.StartMode -eq 'Auto')
                RunsAsSystem   = ($svcObj.StartName -like '*System*' -or $svcObj.StartName -like '*LocalService*' -or $svcObj.StartName -like '*NetworkService*')
            }
        }
        catch {
            Write-Error "Failed to query service $($Service.Name) on $ComputerName : $($_.Exception.Message)"
        }
    }
}

Write-Host "Starting Service Audit on $ComputerName..." -ForegroundColor Cyan

Get-Service -ComputerName $ComputerName -ErrorAction SilentlyContinue | 
    Get-ServiceDetail | 
    Where-Object { $_.IsAutoStart -and -not $_.RunsAsSystem -and $_.PathName -notmatch '^C:\\Windows' } |
    Select-Object ComputerName, ServiceName, DisplayName, StartName, PathName |
    Format-Table -AutoSize

Write-Host "Audit Complete." -ForegroundColor Green
```

---

## 13. Defensive Tool Installation and Configuration

### Enabling PowerShell Security Logging (Requires Admin)
Configure via Group Policy (`gpedit.msc`) or Registry:
**Path**: `Computer Configuration -> Administrative Templates -> Windows Components -> Windows PowerShell`
1. **Turn on Module Logging**: Enable $\rightarrow$ Select `*` (All modules).
2. **Turn on Script Block Logging**: Enable.
3. **Turn on PowerShell Transcription**: Enable $\rightarrow$ Set Output Directory (e.g., `C:\Logs\PowerShell`).

**Verify via PowerShell:**
```powershell
# Check if logging is active
Get-WinEvent -LogName "Microsoft-Windows-PowerShell/Operational" -MaxEvents 1 -FilterXPath "*[System[EventID=4103 or EventID=4104]]"
```

---

## 14. Safe Practical Exercises

### Exercise 11.1: Object Exploration and Pipeline Mastery
1. List processes consuming > 100MB RAM: `Get-Process | Where-Object WorkingSet -gt 100MB | Sort-Object WorkingSet -Descending | Select-Object -First 10 Name, Id, WorkingSet`
2. Export to CSV: `... | Export-Csv -Path ~/process_audit.csv -NoTypeInformation`
3. Import and filter: `Import-Csv ~/process_audit.csv | Where-Object { $_.Name -notlike 'svchost*' }`

### Exercise 11.2: Registry Navigation via Provider
1. Navigate to Run keys: `cd HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run`
2. List persistence entries: `Get-ItemProperty .`
3. Search for suspicious paths: `Get-ItemProperty . | Select-Object * | Where-Object { $_.Values -match '(?i)(temp|appdata|downloads)' }`

### Exercise 11.3: Enabling and Testing Script Block Logging
1. Enable via Registry (Admin):
   ```powershell
   $path = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging"
   New-Item -Path $path -Force | Out-Null
   New-ItemProperty -Path $path -Name EnableScriptBlockLogging -Value 1 -PropertyType DWord -Force
   New-ItemProperty -Path $path -Name EnableScriptBlockInvocationLogging -Value 1 -PropertyType DWord -Force
   ```
2. Run a test script block: `& { Write-Host 'Test Logging'; 1+1 }`
3. Check Event Viewer: `Microsoft-Windows-PowerShell/Operational` $\rightarrow$ Event ID **4104**.

---

## 15. Expected Results

- **Exercise 11.1**: Sorted list of top memory consumers as objects; CSV file with typed columns.
- **Exercise 11.2**: Output shows registry values under `Run` key; suspicious entries (if any) highlighted.
- **Exercise 11.3**: Event ID 4104 appears in the log containing the exact string `Write-Host 'Test Logging'; 1+1`.

---

## 16. Common Mistakes

- **Treating Objects as Text**: Using `Select-String` or regex on formatted output (`Format-Table`) instead of filtering on object properties (`Where-Object`).
- **Ignoring Error Streams**: Not using `try/catch` or `-ErrorAction Stop`, causing scripts to continue silently on failure.
- **Hardcoding Paths**: Using `C:\Windows\System32` instead of `$env:SystemRoot\System32` or `${env:ProgramFiles}`.
- **Running Untrusted Modules**: `Install-Module` from PSGallery without verifying `-Repository`, signature, or source code.

---

## 17. Troubleshooting

| Issue / Error Symptom | Root Cause | Remediation / Solution |
|---|---|---|
| `Running scripts is disabled` | Execution Policy is `Restricted` or `AllSigned` | Run `Set-ExecutionPolicy RemoteSigned -Scope CurrentUser`. |
| `Get-WmiObject` fails with RPC error | WMI service stopped or firewall blocking DCOM/RPC | Start `Winmgmt` service; ensure RPC (TCP 135) and WMI dynamic ports allowed. |
| `Import-Module` fails: "Digital signature cannot be verified" | Module not signed; policy requires signatures | Use `Unblock-File` on the module folder or temporarily set policy to `RemoteSigned`. |

---

## 18. Defensive Implementation

- **Enforce Constrained Language Mode (CLM)** for non-administrative users via System Lockdown policies or WDAC.
- **Deploy Script Block Logging** enterprise-wide via Group Policy; forward logs to a SIEM.
- **Implement PowerShell Constrained Endpoints (JEA - Just Enough Administration)** for delegated administration, restricting available cmdlets to a minimal, audited set.
- **Block `Invoke-Expression` (`iex`)** and `DownloadString` patterns in application whitelisting rules (AppLocker/WDAC) where possible.

---

## 19. Remediation Techniques

If malicious PowerShell activity is detected (via Event ID 4104 or AMSI alerts):
1. **Isolate** the endpoint.
2. **Extract the Script Block** from Event ID 4104 (it contains the full de-obfuscated code).
3. **Analyze Indicators**: Network connections (`System.Net.WebClient`), encoded commands (`-EncodedCommand`), `Invoke-Expression`, `Reflection.Assembly.Load`.
4. **Reset Credentials** for any accounts used in the session (visible in Event ID 4103/4104 context).

---

## 20. Security Verification

Verify the defensive posture:
```powershell
# Verify Script Block Logging is receiving events
Get-WinEvent -LogName "Microsoft-Windows-PowerShell/Operational" -FilterXPath "*[System[EventID=4104]]" -MaxEvents 5 | Select-Object TimeCreated, Message

# Verify Constrained Language Mode (if configured)
$ExecutionContext.SessionState.LanguageMode
# Should return 'ConstrainedLanguage' for locked-down accounts
```

---

## 21. Chapter Summary

This chapter provided a deep technical foundation in PowerShell, emphasizing its object-oriented nature, provider model, and security architecture. We covered the engine internals (parser, pipeline, type system), secure scripting patterns (Strict Mode, Parameter Validation, Error Handling), and the critical defensive logging infrastructure (Module Logging, Script Block Logging, AMSI). Mastery of these concepts allows researchers to automate complex audits safely and defenders to detect sophisticated script-based attacks.

---

## 22. Review Questions (with Answers/Explanations)

1. **Q: What is the fundamental difference between the Bash pipeline and the PowerShell pipeline?**  
   *Answer*: Bash passes unstructured text (byte streams); PowerShell passes live .NET objects with properties and methods, enabling type-safe manipulation without parsing.

2. **Q: Why is `Set-StrictMode -Version Latest` recommended in scripts?**  
   *Answer*: It enforces best practices: throws errors for uninitialized variables, non-existent properties on objects, and function calls using method syntax (e.g., `func($arg)` vs `func $arg`).

3. **Q: What Event ID indicates PowerShell Script Block Logging, and why is it superior to Command Line Logging (Event ID 4688)?**  
   *Answer*: Event ID **4104**. It logs the *fully parsed, de-obfuscated* script block content, whereas 4688 only shows the (potentially obfuscated) command-line arguments.

4. **Q: How does Parameter Binding work in the pipeline (ByValue vs ByPropertyName)?**  
   *Answer*: **ByValue** binds the entire input object if its .NET type matches the parameter type. **ByPropertyName** binds specific properties of the input object to parameters with matching names.

5. **Q: What is a PowerShell Provider, and name three built-in providers?**  
   *Answer*: A Provider makes a data store accessible as a drive. Built-in: `FileSystem`, `Registry`, `Certificate`, `Environment`, `Variable`, `Function`.

---

## 23. Practical Assignments

1. **Assignment 11.1**: Write a script `Audit-LocalAccounts.ps1` that uses `Get-LocalUser` (or WMI `Win32_UserAccount`), checks for accounts with `PasswordExpires = false` and `Disabled = false`, and outputs a `PSCustomObject` report.
2. **Assignment 11.2**: Create a **Constrained Endpoint (JEA)** session configuration file (`.pssc`) that exposes only `Get-Service`, `Restart-Service` (for a specific allowlist), and `Get-EventLog` for a helpdesk role.

---

## 24. References

- Microsoft Learn. (2024). *PowerShell Documentation: Core Concepts, Scripting, and Security*.
- Lee, J., & Holmes, T. (2022). *PowerShell 7 for IT Professionals*. Packt Publishing.
- National Institute of Standards and Technology (NIST). (2020). *Security and Privacy Controls for Information Systems and Organizations*. NIST SP 800-53 Rev. 5.
- MITRE ATT&CK. (2024). *Technique T1059.001: PowerShell*.
- Microsoft. (2024). *PowerShell Script Block Logging and AMSI Integration Guide*.
