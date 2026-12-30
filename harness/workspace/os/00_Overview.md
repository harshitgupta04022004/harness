# Operating System - Exam Notes (Overview)

## Table of Contents
| # | Topic | File |
|---|-------|------|
| 1 | OS Introduction & Types | [01_OS_Introduction.md](./01_OS_Introduction.md) |
| 2 | Process & Thread Management | [02_Process_Management.md](./02_Process_Management.md) |
| 3 | CPU Scheduling | [03_CPU_Scheduling.md](./03_CPU_Scheduling.md) |
| 4 | Synchronization & Deadlocks | [04_Synchronization_Deadlocks.md](./04_Synchronization_Deadlocks.md) |
| 5 | Memory Management | [05_Memory_Management.md](./05_Memory_Management.md) |
| 6 | Storage & File Systems | [06_Storage_File_Systems.md](./06_Storage_File_Systems.md) |
| 7 | I/O Management | [07_IO_Management.md](./07_IO_Management.md) |
| 8 | Security & Protection | [08_Security_Protection.md](./08_Security_Protection.md) |
| 9 | Important Algorithms Summary | [09_Algorithms_Summary.md](./09_Algorithms_Summary.md) |

---

## Key Exam Concepts Quick Reference

### Process vs Thread
- **Process**: Independent program with its own memory space (PCB)
- **Thread**: Lightweight process sharing memory within a process (TCB)

### Key OS Services
- Process management, memory management, file system, I/O management, security, networking

### System Calls
- Interface between user program and OS kernel
- Examples: `fork()`, `exec()`, `read()`, `write()`, `open()`, `close()`

### Kernel Modes
- **User Mode**: Restricted access
- **Kernel/Supervisor Mode**: Full hardware access

### Interrupts vs Traps
- **Interrupt**: Hardware-generated
- **Trap**: Software-generated (system call)

---

> ⚡ **Tip**: Focus on understanding algorithms with examples (Scheduling, Paging, Disk Scheduling). Draw diagrams for Process States, Memory Hierarchy, and File System structures.
