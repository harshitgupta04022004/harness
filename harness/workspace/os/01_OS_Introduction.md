# 01 - OS Introduction & Types

## 1. What is an Operating System?
An OS is **system software** that acts as an intermediary between the user and computer hardware. It manages hardware resources and provides services for application programs.

### Primary Goals
1. **Convenience** - Makes computer easier to use
2. **Efficiency** - Allows hardware resources to be used in an efficient manner
3. **Ability to Evolve** - System must be built in a way that allows development, testing, and introduction of new system functions reliably
4. **Correctness & Reliability & Efficiency & Security**

---

## 2. OS Services

| Service | Description |
|---------|-------------|
| **User Interface** | CLI, GUI, command-line |
| **Program Execution** | Load, execute, terminate programs |
| **I/O Operations** | Abstract hardware details for uniform access |
| **File System Manipulation** | Create, read, write, delete files |
| **Communication** | Process-to-process data exchange (shared memory, message passing) |
| **Error Handling** | Detect and handle hardware/software errors |
| **Resource Allocation** | Manage CPU, memory, I/O devices |
| **Accounting** | Track resource usage |
| **Protection & Security** | Control access to resources |

---

## 3. System Calls

A **system call** is the programming interface to the services provided by the OS.

### Common System Calls
```
fork()     - Create a new process
exec()     - Execute a program
wait()     - Wait for child process to terminate
open()     - Open a file
read()     - Read from a file/descriptor
write()    - Write to a file/descriptor
close()    - Close a file descriptor
mmap()     - Memory mapping
kill()     - Send a signal to a process
```

### System Call Mechanism
1. Application calls library function (e.g., `printf`)
2. Library function copies parameters into registers
3. Executes a **trap instruction** (software interrupt)
4. Control transfers to kernel
5. Kernel processes the call
6. Returns result to user program

---

## 4. Process States

```
         ┌─────────┐
         │  New    │ ───→ Process admitted
         └────┬────┘
              │
              ▼
┌─────────┐  ┌──────────┐  ┌──────────┐
│   Ready  │◄─│ Running  │─►│  Blocked │
│ (Waiting │  │ (Executing│  │ (Waiting │
│  for CPU)│  └──────────┘  │  for I/O)│
└────┬─────┘                └────┬─────┘
     │                          │
     │ (scheduler)              │ (I/O complete)
     ▼                          ▼
  ┌──────────┐              ┌──────────┐
  │ Suspended│              │ Suspended│
  │   Ready  │              │   Blocked│
  └──────────┘              └──────────┘
```

### State Transitions
- **New → Ready**: Process admitted to system
- **Ready → Running**: Process scheduled (CPU allocated)
- **Running → Ready**: Time slice expired / Preempted
- **Running → Blocked**: Waiting for I/O/event
- **Blocked → Ready**: I/O/event completed
- **Ready → Blocked**: Invalid input / Resource unavailable
- **Running → Terminated**: Process finishes or killed

---

## 5. Process Control Block (PCB)

Each process has a PCB containing:
- **Process State** (new, ready, running, etc.)
- **Program Counter** (address of next instruction)
- **CPU Registers** (accumulators, index registers, stack pointers)
- **CPU Scheduling Information** (priority, pointers to scheduler queues)
- **Memory Management Information** (page tables, segment tables)
- **Accounting Information** (CPU time used, time limits)
- **I/O Status Information** (allocated I/O devices, open files)

---

## 6. Thread

A **thread** is a basic unit of CPU utilization; a thread within a process.

### Types
| Type | Description |
|------|-------------|
| **User Threads** | Supported by thread library; kernel unaware |
| **Kernel Threads** | Supported and managed by OS |
| **1:1 Model** | One user thread per kernel thread (Linux, Windows) |
| **M:N Model** | M user threads mapped to N kernel threads |
| **Many:1 Model** | Multiple user threads map to single kernel thread |

### Advantages of Threads
- Responsiveness (UI stays responsive)
- Resource sharing (memory, files)
- Economy (faster creation/termination than processes)
- Utilization of multiprocessor architectures

---

## 7. Process vs Thread Comparison

| Aspect | Process | Thread |
|--------|---------|--------|
| **Memory** | Independent memory space | Shares memory with other threads |
| **Creation** | Expensive | Cheap |
| **Communication** | IPC (pipes, sockets, shared memory) | Shared memory (direct access) |
| **Context Switch** | Slow | Fast |
| **Control** | Own program counter, stack | Own stack, shared heap |
| **Overhead** | High | Low |
| **Isolation** | Isolated | Shares with sibling threads |

---

## 8. Types of Operating Systems

### 1. Batch OS
- Jobs with similar needs are batched together
- No direct user interaction
- **Disadvantage**: Low CPU utilization, no interaction

### 2. Multiprogramming OS
- Multiple jobs in memory; when one waits for I/O, CPU switches to another
- **Key**: Maximizes CPU utilization

### 3. Time-Sharing (Multitasking) OS
- CPU switches between tasks so quickly that users can interact with each
- Each task gets a **time slice** (~10-100ms)
- **Examples**: Linux, Windows, macOS

### 4. Distributed OS
- Multiple independent CPUs communicate via network
- Each has its own local memory
- **Advantages**: Resource sharing, reliability, speed

### 5. Real-Time OS (RTOS)
- Must respond to events within guaranteed time
- **Hard RTOS**: Missing deadline = failure (e.g., medical devices, airbags)
- **Soft RTOS**: Missing deadline reduces quality but no catastrophe (e.g., video streaming)

### 6. Network OS
- Provides services across networked computers
- **Examples**: Windows Server, Linux servers

### 7. Embedded OS
- Runs on embedded devices with limited resources
- **Examples**: VxWorks, FreeRTOS, Android, iOS

### 8. Clustering OS
- Multiple machines work together as a single system
- Types: Symmetric clustering, Asymmetric clustering, Grid computing

---

## 9. OS Structure

### Monolithic Kernel
- All OS services run in kernel space
- **Advantage**: Fast execution
- **Disadvantage**: Large, harder to maintain

### Microkernel
- Only essential services in kernel; others in user space
- **Advantage**: Small, modular, secure
- **Disadvantage**: Slower (more context switches)
- **Example**: Mach, QNX

### Layered Approach
- OS divided into layers; each layer uses services of lower layers
- Layer 0 = Hardware, Layer N = User interface
- **Advantage**: Debugging, testing easier

### Modular Kernel (Loadable Kernel Modules)
- Core kernel + loadable modules
- **Example**: Linux

---

## 10. Boot Process

1. **Power On** → BIOS/UEFI runs **POST** (Power-On Self-Test)
2. **Bootloader** loads OS kernel into memory
3. **Kernel Initialization** → Hardware detection, memory management setup
4. **Init Process** (PID 1) starts → Runs system initialization scripts
5. **System Ready** → Login prompt / Desktop environment

---

## Exam Tips
- ✅ Memorize all process state transitions
- ✅ Understand when each OS type is appropriate
- ✅ Know the difference between kernel and user mode
- ✅ Draw process/thread lifecycle diagrams
- ✅ Understand the boot process step by step
