# 08 - Security & Protection

## 1. Security vs Protection

| Concept | Description |
|---------|-------------|
| **Security** | Protecting system from **external** threats (malware, hackers) |
| **Protection** | Protecting system from **internal** threats (unauthorized access by users/programs) |

---

## 2. System Protection Goals

1. **Identify** users (authentication)
2. **Authorize** users (access control)
3. **Audit** actions (logging)
4. **Prevent** unauthorized access
5. **Recover** from attacks

---

## 3. Access Control Models

### A. Access Control Matrix

```
                  Resources
          ┌────────┬────────┬────────┐
          │ File1  │ File2  │ Printer│
          ├────────┼────────┼────────┤
Users     │        │        │        │
  ┌───────┼────────┼────────┼────────┤
  │ UserA │ R,W    │ R      │ -      │
  ├───────┼────────┼────────┼────────┤
  │ UserB │ R      │ R,W    │ R,W    │
  └───────┴────────┴────────┴────────┘
```

**Each cell**: List of (user, operation) pairs

**Implementation**:
- **Matrix**: Direct — good for small systems
- **Access Control List (ACL)**: Per resource — "Who can access this?"
- **Capability List**: Per user — "What can this user access?"

### B. ACL (Access Control List)
- Associated with each resource (object)
- Lists users/roles and their permissions

**Example ACL for File1**:
```
UserA: Read, Write
UserB: Read
GroupAdmins: Read, Write, Execute
```

### C. Capability List
- Associated with each user (subject)
- Lists resources and permissions

**Example Capability for UserA**:
```
File1: Read, Write
File2: Read
Printer: Print
```

### Comparison

| Feature | ACL | Capability List |
|---------|-----|-----------------|
| **Location** | Stored with resource | Stored with user (in kernel) |
| **Query** | Easy: "Can UserA access File1?" | Hard: Need to check all capabilities |
| **Revocation** | Easy: Remove from ACL | Hard: Must find and remove all copies |
| **Sharing** | Easy to share (add to ACL) | Hard (need to copy capability) |

---

## 4. Authentication

### Methods
| Method | Strength | Example |
|--------|---------|---------|
| **Passwords** | Weak to moderate | Common, but vulnerable to brute force |
| **Multi-Factor (MFA)** | Strong | Password + Token + Biometric |
| **Biometrics** | Strong | Fingerprint, facial recognition, iris |
| **Smart Cards** | Strong | Physical token + PIN |
| **Public Key Cryptography** | Very strong | Digital certificates, SSH keys |

### Password Security
**Hashing**: Store `hash(password)` not the password
```
MD5: 128-bit hash (broken, not recommended)
SHA-256: 256-bit hash (recommended)
bcrypt/scrypt/Argon2: Password-specific (salted, slow)
```

**Salting**: Add random value before hashing to prevent rainbow table attacks
```
Stored hash = hash(salt + password)
```

---

## 5. Access Control Mechanisms

### Discretionary Access Control (DAC)
- Resource owner decides who can access
- **Example**: UNIX file permissions, Windows ACLs
- **Flexibility**: High
- **Security**: Lower (user can share with anyone)

### Mandatory Access Control (MAC)
- System-enforced; user cannot change permissions
- **Security labels**: Top Secret, Secret, Confidential, Unclassified
- **Example**: SELinux, military systems
- **Flexibility**: Low
- **Security**: High

### Role-Based Access Control (RBAC)
- Permissions assigned to roles, users assigned to roles
- **Example**: Admin, Editor, Viewer roles in a web app
- **Flexibility**: Moderate
- **Security**: Good

---

## 6. UNIX File Permissions

### Permission Bits
```
-rwxr-xr--
 ↑↑↑ ↑↑↑ ↑↑↑
 |   |   └─ Others (execute, read, write)
 |   └─ Group (execute, read, write)
 └─ Owner (execute, read, write)
```

| Bit | Owner | Group | Others |
|-----|-------|-------|--------|
| Read (r) | 4 | 4 | 4 |
| Write (w) | 2 | 2 | 2 |
| Execute (x) | 1 | 1 | 1 |

**Example**: `chmod 755 file` → Owner: rwx, Group: r-x, Others: r-x

### Special Permissions
| Permission | Symbol | Value | Description |
|------------|--------|-------|-------------|
| **SetUID** | s | 4000 | Execute with owner's privileges |
| **SetGID** | s | 2000 | Execute with group's privileges |
| **Sticky Bit** | t | 1000 | Only owner can delete file (on directories) |

**Example**: `/usr/bin/passwd` has SetUID — runs as root

---

## 7. Authorization and Capabilities (OS-Level)

### Capability-Based Security
- Each process holds a **capability** — a token authorizing access
- Capabilities are unforgeable (hardware-enforced)
- **Example**: Amoeba OS, CapROS

### Comparison: Capabilities vs ACLs

| Aspect | Capabilities | ACLs |
|--------|-------------|------|
| **Granting** | Give capability token | Modify ACL entry |
| **Revoking** | Collect all capabilities | Remove from ACL |
| **Transferring** | Copy capability (creates alias) | Add to ACL |
| **Security** | Need hardware support | Purely software |

---

## 8. System Security Threats

### Types of Attacks
| Attack | Description |
|--------|-------------|
| **Trojan Horse** | Malicious program disguised as legitimate |
| **Logic Bomb** | Code that triggers on specific condition |
| **Virus** | Malware that replicates and infects other programs |
| **Worm** | Self-replicating malware (doesn't need host program) |
| **Rootkit** | Malware that hides its presence (modifies kernel) |
| **Denial of Service (DoS)** | Overwhelm system with requests |
| **Man-in-the-Middle** | Intercept and possibly alter communication |
| **SQL Injection** | Inject malicious SQL through input fields |
| **Buffer Overflow** | Write past buffer boundary, overwrite code |

### Defense Mechanisms
- **Firewalls**: Filter network traffic
- **Intrusion Detection System (IDS)**: Monitor for suspicious activity
- **Encryption**: Protect data at rest and in transit
- **Access Control**: Limit user permissions
- **Audit Logs**: Track system activity
- **Security Patches**: Fix vulnerabilities

---

## 9. Operating System Security

### Secure Boot
- Chain of trust: BIOS/UEFI → Bootloader → Kernel
- Each component verifies the next
- **Secure Boot**: Only signed/boot-verified code executes

### Kernel Hardening
- **ASLR** (Address Space Layout Randomization): Randomize memory layout
- **DEP/NX** (Data Execution Prevention): Mark data pages as non-executable
- **SELinux/AppArmor**: Mandatory Access Control for kernel
- **Kernel Signing**: Prevent unsigned kernel modules

### User Privilege Management
- **Least Privilege**: Users get minimum necessary permissions
- **Principle of Least Privilege (PoLP)**
- **Sudo**: Temporary elevation to root

---

## 10. Summary: Protection Mechanisms

```
┌─────────────────────────────────────────────────┐
│              Protection Mechanisms               │
├─────────────────────────────────────────────────┤
│ 1. User Identification (Authentication)         │
│ 2. Access Control (ACL / Capabilities / RBAC)   │
│ 3. Memory Protection (Base/Limit, Paging)       │
│ 4. CPU Protection (User/Kernel mode)            │
│ 5. I/O Protection (Mode bit, privileged cmds)   │
│ 6. File Protection (Permissions, ACLs)          │
│ 7. Encryption                                   │
│ 8. Auditing & Monitoring                        │
└─────────────────────────────────────────────────┘
```

---

## Exam Tips
- ✅ Know difference between DAC, MAC, RBAC
- ✅ Understand ACL vs Capability lists
- ✅ Practice reading UNIX permission strings
- ✅ Know SetUID/SetGID/Sticky bit
- ✅ Understand common attacks and defenses
- ✅ Know hash + salt for password storage
- ✅ Understand secure boot chain
