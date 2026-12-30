# 03 - CPU Scheduling

## 1. Basics

### What is CPU Scheduling?
CPU scheduling is the process of deciding which process from the ready queue gets the CPU.

### Preemptive vs Non-Preemptive

| Feature | Preemptive | Non-Preemptive |
|---------|-----------|----------------|
| Can interrupt running process? | Yes | No |
| When scheduling occurs | At any time (time tick, I/O, interrupt, syscall exit) | When process terminates or blocks |
| Starvation possible? | Less likely | More likely |
| Used in | Time-sharing, real-time | Batch systems |

---

## 2. Scheduling Algorithms

### A. First Come First Serve (FCFS)
- Processes are scheduled in order of arrival
- **Non-preemptive**

**Example**: P1 arrives at 0, P2 at 1, P3 at 2
- P1: burst = 6, P2: burst = 4, P3: burst = 8

**Gantt Chart**:
```
|--------P1--------|-------P2-------|--------------P3--------------|
0                  6                10                            18
```

**Calculations**:
| Process | Arrival | Burst | Finish | Waiting | Turnaround |
|---------|---------|-------|--------|---------|------------|
| P1 | 0 | 6 | 6 | 0 | 6 |
| P2 | 1 | 4 | 10 | 5 | 9 |
| P3 | 2 | 8 | 18 | 14 | 16 |
| **Avg** | | | | **6.33** | **10.33** |

**Advantages**: Simple, easy to implement, no starvation
**Disadvantages**: **Convoy effect** (short processes wait behind long ones)

---

### B. Shortest Job First (SJF)
- Process with smallest burst time is scheduled first
- **Optimal** for minimum average waiting time
- Can be **Preemptive** (SRTF) or **Non-Preemptive**

**Example**: P1: 6, P2: 4, P3: 8 (all arrive at 0)

**Gantt Chart**:
```
-------P2-------|--------P1--------|--------------P3--------------|
0              10|6                18
```

Wait for P2: 0, P1: 4, P3: 10 → **Avg = 4.67** (better than FCFS!)

**Advantages**: Minimum average waiting time
**Disadvantages**: 
- Requires knowing burst time in advance (impossible in practice)
- Starvation of long processes
- Scheduling point only at termination (non-preemptive)

---

### C. Shortest Remaining Time First (SRTF)
- **Preemptive** version of SJF
- If a new process arrives with burst < remaining time of current process, preempt

**Example**: 
- P1: arrival=0, burst=8
- P2: arrival=1, burst=4  
- P3: arrival=2, burst=9
- P4: arrival=3, burst=5

**Gantt Chart**:
```
|--P1--|---P2---|-----P1-----|---P4----|-------P3-------|
0      1       5             6         11              20
```

**Calculations**:
| Process | Arrival | Burst | Finish | Waiting | Turnaround |
|---------|---------|-------|--------|---------|------------|
| P1 | 0 | 8 | 11 | 3 | 11 |
| P2 | 1 | 4 | 5 | 0 | 4 |
| P3 | 2 | 9 | 20 | 9 | 18 |
| P4 | 3 | 5 | 11 | 3 | 8 |
| **Avg** | | | | **3.75** | **10.25** |

---

### D. Round Robin (RR)
- Each process gets a **time quantum** (q)
- Processes scheduled in FCFS order
- **Preemptive**

**Example**: q = 4, P1: 24, P2: 3, P3: 3

**Gantt Chart**:
```
|--P1--|--P2--|--P3--|-P1-|
0     4     7    10   14
```

After P1's first quantum, P2 and P3 complete quickly. P1 then gets remaining time.

**Final**: P1: 22 more units → Gantt: `|--P1--|--P2--|--P3--|-P1-|-------------P1-------------|`

**Avg Waiting Time** = (10 + 0 + 3) / 3 = **4.33**

**Effect of Time Quantum**:
| Time Quantum | Effect |
|-------------|--------|
| Very large (∞) | Becomes FCFS |
| Very small (too small) | Too many context switches, poor throughput |
| Optimal | 80-90% of job execution time |

---

### E. Priority Scheduling
- Each process has a priority; highest priority runs first
- Can be preemptive or non-preemptive
- **Problem**: Starvation of low-priority processes

**Solution**: **Aging** — gradually increase priority of waiting processes

**Example**:
| Process | Priority | Burst |
|---------|----------|-------|
| P1 | 3 | 6 |
| P2 | 1 | 4 |
| P3 | 4 | 2 |
| P4 | 2 | 5 |

Higher number = higher priority: P3 → P2 → P4 → P1

**Gantt Chart**:
```
---P3---|------P2------|-----P4-----|---------P1---------|
0       2             6             11                 17
```

---

### F. Multilevel Queue Scheduling
- Ready queue partitioned into separate queues
- Each queue has its own scheduling algorithm
- Example: System processes (FCFS), Interactive (RR), Batch (SJF)

**Queue Scheduling Between Queues**:
| Scheme | Description |
|--------|-------------|
| **Fixed Priority Preemptive** | Higher priority queue runs first; preempt if higher arrives |
| **Time Slice** | Each queue gets a portion of CPU time |

---

### G. Multilevel Feedback Queue Scheduling
- Process can **move between queues**
- Typically:
  - **Queue 0**: RR with small quantum (most interactive)
  - **Queue 1**: RR with larger quantum
  - **Queue N**: FCFS (CPU-bound processes eventually end up here)
- Process moved to lower queue if it uses entire quantum
- Process stays in higher queue if it blocks before quantum expires

**Advantages**: Adapts to process behavior
**Disadvantages**: Complex to implement and tune

---

### H. Thread-Scheduling Algorithms

| Type | Description |
|------|-------------|
| **Many-to-One** | Many user threads map to single kernel thread; scheduler is user-level |
| **One-to-One** | Each user thread has its own kernel thread (Linux, Windows); supports concurrency |
| **Many-to-Many** | M user threads to N kernel threads; allows concurrency, limits thread creation |

---

## 3. Comparison Table

| Algorithm | Preemptive | Avg Waiting Time | Complexity | Starvation | Use Case |
|-----------|-----------|-----------------|------------|------------|----------|
| FCFS | No | Poor (convoy effect) | Very Low | No | Batch systems |
| SJF | No | **Optimal** | Low (requires burst) | Long processes | Batch, known burst |
| SRTF | Yes | Optimal | High | Long processes | Real-time |
| Round Robin | Yes | Good | Medium | No | Time-sharing |
| Priority | Yes/No | Variable | Medium | Low priority | Mixed workloads |
| MLFQ | Yes | Good | High | Possible | General purpose |

---

## 4. Important Formulas

```
Turnaround Time = Completion Time - Arrival Time
Waiting Time = Turnaround Time - Burst Time
Response Time = First Response Time - Arrival Time

Throughput = Number of processes completed / Unit time
CPU Utilization = (Busy Time / (Busy Time + Idle Time)) × 100%
```

---

## 5. Exam Tips
- ✅ **Practice drawing Gantt charts** for each algorithm
- ✅ **Calculate** waiting time, turnaround time, response time for each
- ✅ Know when each algorithm is best suited
- ✅ Understand the **convoy effect** in FCFS
- ✅ Know how time quantum affects RR
- ✅ Understand **aging** in priority scheduling
- ✅ Compare algorithms on given process set
