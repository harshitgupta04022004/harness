# 09 - Important Algorithms Summary

## Quick Reference Table

| Algorithm | Category | Complexity | Best For |
|-----------|----------|-----------|----------|
| FCFS | CPU Scheduling | O(n) | Batch systems |
| SJF | CPU Scheduling | O(n log n) | Minimum avg waiting |
| SRTF | CPU Scheduling | O(n log n) | Preemptive SJF |
| Round Robin | CPU Scheduling | O(n) | Time-sharing |
| Priority | CPU Scheduling | O(n) | Mixed workloads |
| Banker's | Deadlock Avoidance | O(m × n²) | Safety checking |
| FIFO | Page Replacement | O(n) | Simple |
| LRU | Page Replacement | O(n) | Good performance |
| Optimal | Page Replacement | O(n) | Theoretical bound |
| SSTF | Disk Scheduling | O(n²) | Low avg seek |
| SCAN/C-SCAN | Disk Scheduling | O(n log n) | No starvation |
| Bloom Filter | Hashing | O(k) | Set membership |

---

## 1. CPU Scheduling - Key Formulas

```
Turnaround Time = Completion Time - Arrival Time
Waiting Time = Turnaround Time - Burst Time
Response Time = First Response Time - Arrival Time

Avg Waiting Time = Σ (Waiting Time of each process) / Number of processes
Avg Turnaround Time = Σ (Turnaround Time of each process) / Number of processes

Throughput = Number of processes completed / Unit time

EAT (Round Robin) with q quantum:
- If burst ≤ q: 1 context switch
- If burst = k×q + r: k+1 context switches
```

---

## 2. Memory Management - Key Formulas

```
Page Number p = Logical Address / Page Size
Offset d = Logical Address % Page Size

Physical Address = (Frame Number × Page Size) + Offset

EAT with TLB:
EAT = h × (t_TLB + t_mem) + (1-h) × (t_TLB + 2 × t_mem)
where h = hit ratio, t_TLB = TLB access time, t_mem = memory access time

Page Table Size = Number of Pages × Entry Size
Number of Pages = Logical Address Space / Page Size
Number of Frames = Physical Memory / Page Size
```

**Address Breakdown** (4KB page, 32-bit address):
- Offset: 12 bits (since 2^12 = 4096)
- Page Number: 20 bits (32 - 12)

**Page Table Entry Size**:
```
PTE = Frame Number bits + Valid + Protection + Dirty + Used bits
```

---

## 3. Disk Scheduling - Key Formulas

```
Total Head Movement = Σ |Cylinder[i+1] - Cylinder[i]| for all consecutive pairs

Average Seek Time = Total Head Movement / Number of Requests

Rotational Latency = (60 / RPM) / 2 = 60/(2×RPM) seconds
(assuming average = half rotation)

Access Time = Seek Time + Rotational Latency + Transfer Time + Controller Overhead
Transfer Time = Block Size / Rotation Rate

Block Transfer Time = n / R  (n blocks, R blocks per rotation)
```

---

## 4. Synchronization - Key Patterns

```c
// Mutual Exclusion with Semaphore
semaphore mutex = 1;
wait(mutex);
    // Critical Section
signal(mutex);

// Producer-Consumer
semaphore empty = n, full = 0, mutex = 1;

// Producer:
wait(empty);
wait(mutex);
    // add item
signal(mutex);
signal(full);

// Consumer:
wait(full);
wait(mutex);
    // remove item
signal(mutex);
signal(empty);

// Readers-Writers (First readers priority):
semaphore mutex = 1, readLock = 1;
int readCount = 0;

// Writer:
wait(readLock);
    // write
signal(readLock);

// Reader:
wait(mutex);
    readCount++;
    if (readCount == 1) wait(readLock);
signal(mutex);
    // read
wait(mutex);
    readCount--;
    if (readCount == 0) signal(readLock);
signal(mutex);
```

---

## 5. Banker's Algorithm - Key Steps

```
Data Structures:
  Available[m]: Currently available resources
  Max[n][m]: Maximum demand
  Allocation[n][m]: Currently allocated
  Need[n][m] = Max[n][m] - Allocation[n][m]

Safety Algorithm:
  Work = Available
  Finish[n] = {false, false, ..., false}
  
  Loop:
    Find i such that Finish[i] == false AND Need[i] ≤ Work
    If no such i: break
    Work = Work + Allocation[i]
    Finish[i] = true
  
  If all Finish[i] == true: Safe
  Else: Unsafe

Request Algorithm (process i requests Request[i]):
  If Request[i] ≤ Need[i]:
    If Request[i] ≤ Available:
      // Pretend to allocate
      Available = Available - Request[i]
      Allocation[i] = Allocation[i] + Request[i]
      Need[i] = Need[i] - Request[i]
      
      Run Safety Algorithm
      If safe: Grant request
      Else: Restore state, process waits
    Else: Wait (resources not available)
  Else: Error (exceeds maximum claim)
```

---

## 6. RAID Calculations

```
RAID 0: Capacity = n × min(size)  (no redundancy)
RAID 1: Capacity = (n/2) × min(size)  (mirrored)
RAID 5: Capacity = (n-1) × min(size)  (distributed parity)
RAID 6: Capacity = (n-2) × min(size)  (double parity)
RAID 10: Capacity = (n/2) × min(size)  (mirrored + striped)

Rebuild Time: Total data / Rebuild bandwidth
MTTR (Mean Time To Recovery) depends on rebuild time
```

---

## 7. File System Calculations

```
Number of Blocks = File Size / Block Size (ceiling)
Max File Size (with indirect):
  Single Indirect: B × P blocks (B blocks, P pointer size)
  Double Indirect: B × P × P blocks
  Triple Indirect: B × P × P × P blocks
  (where B = blocks per index block = block_size / pointer_size)

Inode Block Pointer Layout (direct + indirect):
  12 direct pointers
  1 single indirect
  1 double indirect
  1 triple indirect

Free Space (Counting):
  If consecutive blocks: (start_block, count)
```

---

## 8. Address Translation Examples

### 10-bit Address, 8-Byte Pages
```
Page Size = 8 = 2³ → Offset = 3 bits
Page Number = 10 - 3 = 7 bits

Address: 1101001011
         └───┘└───┘
         Page  Offset
         110100  011
         (52)    (3)

If Page 52 → Frame 14:
Physical = (14 × 8) + 3 = 112 + 3 = 115
Binary: 01110011
```

### Page Table Size Calculation
```
Page Size = 4KB = 2^12 bytes
Address Space = 2^32 bytes (32-bit)
Number of Pages = 2^32 / 2^12 = 2^20 = 1,048,576 pages
PTE Size = 4 bytes
Page Table Size = 2^20 × 4 = 4 MB

For 4GB address space with 4KB pages:
  Need 4MB for page table alone!
  TLB helps reduce this cost.
```

---

## 9. TLB Performance Example

```
Scenario: 32-bit address, 4KB pages, 64-entry TLB
Memory access time = 100ns
TLB access time = 20ns
Hit ratio = 95%

EAT = 0.95 × (20 + 100) + 0.05 × (20 + 2×100)
    = 0.95 × 120 + 0.05 × 220
    = 114 + 11
    = 125ns

Without TLB (always miss): 20 + 200 = 220ns
Improvement: 220 / 125 = 1.76x faster
```

---

## 10. Common Exam Problem Types

### Problem Type 1: Gantt Chart + Metrics
```
Given: Processes with arrival time and burst time
Find: Gantt chart, waiting time, turnaround time for each algorithm
```

### Problem Type 2: Page Table Translation
```
Given: Logical address, page size, page table
Find: Physical address
```

### Problem Type 3: Page Replacement
```
Given: Page reference string, number of frames
Find: Number of page faults for each algorithm
```

### Problem Type 4: Disk Scheduling
```
Given: Cylinder requests, head position, direction
Find: Total head movement for each algorithm
```

### Problem Type 5: Banker's Algorithm
```
Given: Available, Max, Allocation, and a request
Find: Is request safe to grant?
```

### Problem Type 6: Semaphore Design
```
Given: A synchronization problem (producer-consumer, readers-writers, etc.)
Find: Correct semaphore code
```

---

## Exam Day Checklist

- [ ] Process states and transitions diagram
- [ ] PCB contents
- [ ] Process vs Thread comparison
- [ ] Scheduling algorithms with calculations
- [ ] Semaphore solutions for classic problems
- [ ] Deadlock conditions and prevention methods
- [ ] Banker's Algorithm step-by-step
- [ ] Paging address translation
- [ ] TLB hit/miss EAT calculation
- [ ] Page replacement algorithms (count faults)
- [ ] File allocation methods comparison
- [ ] Disk scheduling calculations
- [ ] RAID capacity and fault tolerance
- [ ] UNIX permissions (rwx)
- [ ] ACL vs Capability comparison
- [ ] DMA operation

---

> ⚡ **Last Minute Tips**:
> 1. Draw diagrams before writing — they're often worth more marks
> 2. Show your work for calculations (even if wrong, partial marks!)
> 3. For semaphore questions, state the semaphore and initial value clearly
> 4. For scheduling, always draw the Gantt chart
> 5. For deadlocks, list all 4 conditions first, then address each
> 6. Read the question carefully — note which algorithm to use
> 7. Manage time — don't spend too long on one question

---

## Quick Mnemonics

- **Deadlock Conditions**: **MNCH** — Mutual Exclusion, Non-preemption, **C**ircular wait, **H**old and Wait
- **Page Replacement**: **F**IFO is **B**elady's (for Belady's anomaly)
- **RAID 5**: **R**edundancy = **5**th disk (in a group of 5) is parity
- **Scheduling Optimal**: **SJF** gives **minimum** average waiting time
- **Memory Fragmentation**: **Internal** = wasted **inside** partition; **External** = wasted **outside** (scattered free blocks)
