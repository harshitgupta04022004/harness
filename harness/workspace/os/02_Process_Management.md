# 02 - Process Management

## 1. Process Creation

### Steps in Process Creation
1. OS gives an **unique ID** (Process ID / PID)
2. Allocates a **PCB** for the new process
3. Assigns **unique addresses** to the process space
4. Initializes the process control block
5. Creates process entry in the process table

### Parent-Child Relationship
- Parent process creates child processes, which in turn create their own processes
- Forms a **process tree**
- Unix: `fork()` → `exec()` → child executes new program

### Resource Sharing
| Strategy | Description |
|----------|-------------|
| Share all resources | Child has access to all parent resources |
| Share some resources | Only specified resources shared |
| Share no resources | Child is completely independent |
| Parent/Child share address space | Used for shared libraries, memory mapping |

### Address Space
- Parent copies address space to child (`fork()`)
- Child executes different program (`exec()`)

---

## 2. Process Termination

### Steps in Process Termination
1. If child still running: assign appropriate ID to any remaining children (**reparenting**)
2. Close open files referenced by the process
3. Free all memory occupied by the process
4. Remove process from ready queue
5. Terminate any remaining threads

### Exit Status
- Parent can use `wait()` to retrieve child's exit status
- Exit status: 0 = success, non-zero = error

### Zombie Process
- A process that has terminated but still has an entry in the process table
- Parent hasn't called `wait()` yet
- **Fix**: Parent must call `wait()` to clean up

---

## 3. Context Switch

A **context switch** is the process of storing the state of a current process and loading the saved state of another process.

### When It Occurs
- Process transitions from **running → ready** (time slice expired)
- Process transitions from **running → blocked** (I/O request)
- Interrupt occurs (timer, I/O, error)
- System call

### Overhead
- No user operation performed; pure waste
- Depends on hardware support
- Typical: ~1ms for traditional, ~10μs for modern systems

### What Is Saved/Restored
- CPU registers
- Program counter
- Stack pointer
- Process state
- Memory management information

---

## 4. IPC - Inter-Process Communication

Two models for IPC:

### A. Shared Memory
- One process creates a **shared memory segment**
- Other processes attach to it
- **Advantages**: Fast (no kernel involvement after setup)
- **Disadvantages**: Requires synchronization

```c
// Shared Memory Example (Unix)
key_t key = ftok("myfile", 65);
int shmid = shmget(key, SIZE, IPC_CREAT | 0666);
void *ptr = shmat(shmid, NULL, 0);
// Read/Write to ptr
shmdt(ptr);
shmctl(shmid, IPC_RMID, NULL);
```

### B. Message Passing
- Processes communicate by sending/receiving messages
- **Advantages**: Simpler, works across networks
- **Disadvantages**: Slower (kernel involved in each message)

**Operations**:
- `send(message)` → Send message of specified size
- `receive(message)` → Receive message of any size

### Comparison

| Aspect | Shared Memory | Message Passing |
|--------|--------------|-----------------|
| Speed | Fast | Slower |
| Complexity | Complex (needs sync) | Simple |
| Buffering | No built-in buffering | Built-in buffering |
| Communication | Bounded/unbounded | Bounded/unbounded |
| Use Case | High-performance, local | Networked, distributed |

---

## 5. Process Synchronization Issues

### Critical Section Problem
A region of code where shared resources are accessed.

**Requirements**:
1. **Mutual Exclusion**: Only one process in critical section at a time
2. **Progress**: If no process in CS, selection of next must not be postponed
3. **Bounded Waiting**: There is a limit on how many times other processes can enter CS before a requesting process

### Solutions

#### Software Solutions
- **Peterson's Algorithm** (for 2 processes)
  ```c
  // For process i (other = 1-i)
  flag[i] = true;
  turn = j;
  while (flag[j] && turn == j) {}  // Busy waiting
  // Critical Section
  flag[i] = false;
  ```

#### Hardware Solutions
- **Test-and-Set** instruction
- **Compare-and-Swap** instruction
- **Lock variables** (atomic operations)

### Synchronization Primitives

#### Semaphore
An integer variable accessed only through `wait()` and `signal()`.

```c
wait(S):      // Also called P() or down()
    while S <= 0: {}  // busy wait
    S--

signal(S):    // Also called V() or up()
    S++
```

| Type | Range | Description |
|------|-------|-------------|
| **Counting Semaphore** | 0 to ∞ | Controls access to resources with multiple instances |
| **Binary Semaphore** | 0 or 1 | Acts like a mutex lock |

#### Mutex Lock
- Only one thread can acquire at a time
- Prevents race conditions
- Unlike semaphore, ownership is tied to the thread

```c
// Using Mutex
pthread_mutex_lock(&mutex);
    // Critical Section
pthread_mutex_unlock(&mutex);
```

---

## 6. Classic Synchronization Problems

### 1. Producer-Consumer Problem
- **Producer**: Adds items to a bounded buffer
- **Consumer**: Removes items from the buffer

**Solution with Semaphores**:
```c
semaphore mutex = 1;    // Mutual exclusion for buffer
semaphore empty = n;    // Number of empty slots
semaphore full = 0;     // Number of full slots

// Producer:
wait(empty);
wait(mutex);
    // Add item to buffer
signal(mutex);
signal(full);

// Consumer:
wait(full);
wait(mutex);
    // Remove item from buffer
signal(mutex);
signal(empty);
```

### 2. Readers-Writers Problem
- Multiple readers can read simultaneously
- Writers need exclusive access
- **Variants**: 
  - First readers-writers: Readers have priority (writers may starve)
  - First writers-writers: Writers have priority (readers may starve)

### 3. Dining Philosophers Problem (Dijkstra, 1965)
- 5 philosophers, 5 forks, 5 bowls of spaghetti
- Each philosopher needs **two forks** to eat
- Deadlock can occur if all pick up left fork simultaneously

**Solutions**:
- Limit to 4 philosophers at a time
- Asymmetric solution (odd picks left-first, even picks right-first)
- Resource hierarchy (number forks, always pick lower-number first)
- Monitor solution

```c
// Monitor-based solution
monitor DiningPhilosophers {
    enum { THINKING, HUNGRY, EATING } state[5];
    
    void pickup(int i) {
        state[i] = HUNGRY;
        test(i);
        if (state[i] != EATING) self.sleep();
    }
    
    void putdown(int i) {
        state[i] = THINKING;
        test((i+4)%5);  // left neighbor
        test((i+1)%5);  // right neighbor
    }
    
    void test(int i) {
        if ((state[(i+4)%5] != EATING) &&
            (state[(i+1)%5] != EATING) &&
            (state[i] == HUNGRY)) {
            state[i] = EATING;
            self.wakeup();
        }
    }
}
```

---

## 7. Monitors

A **monitor** is a high-level synchronization construct.

### Structure
```
monitor MonitorName {
    // Shared variables
    // Procedures (entrant, non-entrant)
    // Condition variables
}
```

### Features
- Only one process active in the monitor at a time
- **Condition variables**: `wait()` and `signal()` for process waiting
- **Entrant procedures**: Executed if monitor is free
- **Non-entrant procedures**: Don't block if monitor busy

### Example: Bounded Buffer with Monitor
```c
monitor BoundedBuffer {
    item buffer[N];
    int count = 0, in = 0, out = 0;
    condition notFull, notEmpty;
    
    void put(item x) {
        if (count == N) notFull.wait();
        buffer[in] = x;
        in = (in + 1) % N;
        count++;
        notEmpty.signal();
    }
    
    item get() {
        if (count == 0) notEmpty.wait();
        item x = buffer[out];
        out = (out + 1) % N;
        count--;
        notFull.signal();
        return x;
    }
}
```

---

## 8. Scheduling Basics

### Scheduling Criteria
| Criterion | Description |
|-----------|-------------|
| **CPU Utilization** | Keep CPU as busy as possible (0-100%) |
| **Throughput** | Number of processes completed per time unit |
| **Turnaround Time** | Completion time - Arrival time |
| **Waiting Time** | Total time spent waiting in ready queue |
| **Response Time** | Time from request submission to first response |
| **Fairness** | Each process gets fair share of CPU |

### Scheduling Categories

| Category | Description | Use Case |
|----------|-------------|----------|
| **Preemptive** | OS can take CPU away from running process | Time-sharing, real-time |
| **Non-Preemptive** | Process keeps CPU until it terminates or blocks | Batch systems |

---

## Exam Tips
- ✅ Draw process lifecycle diagram
- ✅ Practice semaphore solutions for Producer-Consumer
- ✅ Understand when to use shared memory vs message passing
- ✅ Know the difference between mutex and semaphore
- ✅ Understand context switch overhead and when it occurs
- ✅ Practice Dining Philosophers solutions
