# 06 - Storage & File Systems

## Part A: Storage Hierarchy

### Memory Hierarchy
```
┌─────────────────────────────────────────────────┐
│ CPU Registers (fastest, smallest)                │
├─────────────────────────────────────────────────┤
│ Cache (L1, L2, L3)                              │
├─────────────────────────────────────────────────┤
│ Main Memory (RAM)                               │
├─────────────────────────────────────────────────┤
│ SSD (Solid State Disk)                          │
├─────────────────────────────────────────────────┤
│ HDD (Hard Disk Drive)                           │
├─────────────────────────────────────────────────┤
│ Magnetic Tape (slowest, largest, cheapest)      │
└─────────────────────────────────────────────────┘
  Speed ↑         Cost/bit ↓     Capacity ↑
```

**Key Trade-off**: Speed vs. Cost vs. Capacity

---

## Part B: Disk Structure

### Physical Structure
```
Platter (circular disk)
├── Track (concentric circle on one surface)
├── Sector (smallest unit on a track, typically 512B or 4KB)
└── Cylinder (all tracks at same position on all surfaces)
```

### Disk Access Components

| Component | Description |
|-----------|-------------|
| **Seek Time (Ts)** | Time to move read/write arm to correct track |
| **Rotational Latency (Tr)** | Time for desired sector to rotate under head |
| **Transfer Time (Tt)** | Time to read/write the sector |
| **Controller Overhead** | Additional time for disk controller |

**Average Seek Time**: ~half of maximum seek time
**Rotational Latency**: ~half of rotation time (at full speed)

**Total Access Time** = Seek Time + Rotational Latency + Transfer Time + Controller Overhead

### Disk Scheduling Algorithms

Given a queue of cylinder requests, decide the order to service them.

| Algorithm | Strategy | Pros | Cons |
|-----------|----------|------|------|
| **FCFS** | Service in arrival order | Simple, fair | Often longest seek |
| **SSTF** (Shortest Seek Time First) | Service closest cylinder first | Low average wait | Starvation, unfair |
| **SCAN** (Elevator) | Move in one direction, service, then reverse | No starvation | Edge cylinders may wait |
| **C-SCAN** | Circular SCAN; only serve in one direction, jump back | More uniform wait | Extra travel time |
| **LOOK** | Like SCAN but only go to last request in each direction | Less unnecessary travel | Slightly more complex |
| **C-LOOK** | Like C-SCAN but only to last request | Balanced performance | Complex |

### Example: Disk Scheduling
**Request queue**: 98, 183, 37, 122, 14, 124, 65, 67
**Head starts at**: 53, moving toward higher numbers
**Total heads**: 200 (0-199)

#### FCFS:
Total head movement = |98-53| + |183-98| + |37-183| + |122-37| + |14-122| + |124-14| + |65-124| + |67-65| = 45+85+146+85+108+110+59+2 = **640**

#### SSTF (always closest):
53 → 65(12) → 67(2) → 37(30) → 14(23) → 98(84) → 122(24) → 124(2) → 183(59)
Total = 12+2+30+23+84+24+2+59 = **236**

#### SCAN (toward higher):
53 → 65 → 67 → 98 → 122 → 124 → 183 → (end at 199) → (jump back) → 37 → 14
= 12+2+31+24+2+59+16+146+23 = **285**

#### C-SCAN:
53 → 65 → 67 → 98 → 122 → 124 → 183 → (jump to 0) → 14 → 37
= 12+2+31+24+2+59+183+14+23 = **350**

---

## Part C: File Systems

### What is a File?
A named collection of related information stored on secondary storage.

### File Operations
- Create, delete, open, close, read, write, reposition (seek), truncate, append
- **File attributes**: name, identifier, type, location, size, protection, timestamps

### File Types

| Type | Description |
|------|-------------|
| **Regular** | Program files, data files |
| **Directory** | Contains pointers to other files |
| **Special** | Device files (char/block), sockets, pipes |
| **Symbolic Link** | Points to another file by name |

### File Access Methods

| Method | Description | Best For |
|--------|-------------|----------|
| **Sequential** | Access records one after another | Batch processing, tape |
| **Direct/Random** | Access any record directly | Databases, online systems |
| **Indexed** | Index structure for fast lookup | Files needing fast random access |
| **Hashed** | Hash function gives direct address | Very fast lookup of specific records |

---

### Directory Structures

| Structure | Description | Pros | Cons |
|-----------|-------------|------|------|
| **Single Level** | One directory for all files | Simple | Naming conflicts, hard to manage |
| **Two-Level** | One directory per user | Separation of users | Still hard for large systems |
| **Tree-Structured** | Hierarchical directories | Easy to organize, supports sharing | Harder to search |
| **Acyclic Graph** | Shared files via links | Space saving, sharing | Deletion issues |
| **General Graph** | Cycles allowed | Maximum flexibility | Complex, potential infinite loops |

---

### File Allocation Methods

#### 1. Contiguous Allocation
- File occupies contiguous blocks on disk
- **Read time**: 1 (sequential), O(k) (random, k = number of blocks)

| Pros | Cons |
|------|------|
| Simple, fast sequential access | External fragmentation, difficult file growth |

#### 2. Linked Allocation
- Each block contains pointer to next block; linked list
- **No external fragmentation**; easy file growth

| Pros | Cons |
|------|------|
| No external fragmentation, flexible | No efficient random access, pointer overhead, unreliable (broken link) |

#### 3. Indexed Allocation
- Index block contains pointers to all data blocks
- Supports both sequential and random access

| Pros | Cons |
|------|------|
| No external fragmentation, supports random access | Index block overhead, complex |

**Indexed Allocation Types**:
- **Single Indirection**: One index block
- **Double Indirection**: Index → Index → Data (larger files)
- **Triple Indirection**: Index → Index → Index → Data (very large files)

**Example - 3-level indexing** (block size = 4B, pointer = 4B):
- Level 0 (direct): 100 blocks × 4KB = 400KB
- Level 1 (single): 100 × 4KB = 400KB
- Level 2 (double): 100 × 100 × 4KB = 40MB
- Level 3 (triple): 100 × 100 × 100 × 4KB = 4TB

---

### Free Space Management

| Method | Description |
|--------|-------------|
| **Bit Vector** | 1 bit per block (1=free, 0=allocated) |
| **Linked List** | List of free blocks, each points to next |
| **Grouping** | First free block contains addresses of n other free blocks |
| **Counting** | Record start block and count of consecutive free blocks: (start, count) |

---

### File System Structure (Typical)

```
Disk
├── Boot Block (contains boot code)
├── Superblock (filesystem metadata: size, block size, free blocks)
├── inode Table (file metadata: pointers to data blocks)
│   ├── inode 0
│   ├── inode 1
│   └── ...
├── Data Blocks
└── Directory Blocks
```

### Inode (Index Node)
- Fixed-size structure containing file metadata
- **Contents**: Owner, permissions, size, timestamps, block pointers (direct, singly, doubly, triply indirect)
- **Does NOT contain**: Filename (that's in directory entry), file content

---

## Part D: Disk Formatting & Reliability

### Disk Formatting (Low-Level Formatting)
- Divide disk into sectors and tracks
- Write sector IDs and error correction codes
- Create **bad sector list**

### RAID (Redundant Array of Independent Disks)

| Level | Description | Min Disks | Pros | Cons |
|-------|-------------|-----------|------|------|
| **RAID 0** | Striping (no redundancy) | 2 | Fast, full capacity | No fault tolerance |
| **RAID 1** | Mirroring (exact copy) | 2 | High reliability | 50% capacity wasted |
| **RAID 2** | Bit-level striping with Hamming code | Many | Error correction | Complex, rarely used |
| **RAID 3** | Byte-level striping with parity | 3+ | Good for large sequential I/O | Parity disk bottleneck |
| **RAID 4** | Block-level striping with parity | 3+ | Good for random reads | Parity disk bottleneck |
| **RAID 5** | Block-level striping with distributed parity | 3+ | Good read/write, no single parity disk | Write penalty |
| **RAID 6** | Like RAID 5 with double parity | 4+ | Can handle 2 disk failures | Higher overhead |
| **RAID 10** (1+0) | Mirroring + Striping | 4 | Fast, reliable | 50% capacity |

### RAID 5 Parity Distribution:
```
D1  D2  D3  P1
D4  D5  P2  D6
D7  P3  D8  D9
P4  D10 D11 D12
```
Parity is distributed across all disks (no single point of failure).

---

## Exam Tips
- ✅ **Practice disk scheduling** — calculate total head movement for each algorithm
- ✅ **Know seek time, rotational latency, transfer time** calculations
- ✅ **Compare file allocation methods** — when to use each
- ✅ **Understand inode structure**
- ✅ **RAID levels** — know pros/cons and when to use
- ✅ **Calculate indexed allocation** maximum file size
- ✅ **Draw directory structures**
