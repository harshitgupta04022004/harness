# 07 - I/O Management

## 1. I/O Structure

### I/O Devices and Ports
- **Ports**: Connectors on computer for attaching devices
- **Devices**: Can be **block** (disk, read/write fixed-size blocks) or **character** (keyboard, mouse, stream of bytes)

### I/O Ports
- **Peripheral Port**: Connects device to computer bus
- **Device Controller**: Part of device that connects to port; manages device-specific operations

### DMA (Direct Memory Access)
- **Problem**: CPU bottleneck with byte-by-byte I/O
- **Solution**: DMA controller handles bulk data transfer between device and memory
- **DMA Controller** handles data transfer; CPU only invoked at start and end

| Transfer Mode | CPU Involvement | Efficiency |
|--------------|-----------------|------------|
| **Programmed I/O** | CPU polls device continuously | Very poor |
| **Interrupt-Driven I/O** | CPU handles each byte via interrupt | Poor |
| **DMA** | CPU only at start and end of transfer | Excellent |

**DMA Transfer Process**:
1. CPU sends DMA command with: device ID, direction, memory address, block size
2. CPU continues with other tasks
3. DMA transfers entire block to/from memory
4. DMA interrupts CPU when complete

---

## 2. I/O Ports and Memory-Mapped I/O

### Port-Mapped I/O (Isolated I/O)
- I/O devices have separate address space
- Special I/O instructions: `IN`, `OUT`

### Memory-Mapped I/O
- I/O device registers mapped into memory address space
- Use standard memory instructions for I/O
- **Example**: Memory address 0xFFFF0000 → control register of printer

---

## 3. Buffered I/O

### Why Buffer?
- Speed mismatch between producer and consumer
- Allows overlap of I/O with processing
- Handles differing data sizes

### Buffer Types
| Type | Description |
|------|-------------|
| **Single Buffer** | One buffer; producer fills, consumer reads |
| **Double Buffer** | Two buffers; ping-pong to reduce blocking |
| **Circular Buffer** | Buffer treated as circular list |
| **Bounded-Buffer** | Producer-consumer with fixed-size buffer |

---

## 4. I/O Scheduling

### Disk Scheduling (Recall)
Already covered in File Systems chapter:
- FCFS, SSTF, SCAN, C-SCAN, LOOK, C-LOOK

---

## 5. Stream I/O

### Stream-Oriented Devices
- Keyboard, mouse, network — byte stream, no blocks
- **Line buffering**: Output buffered until newline (e.g., terminal)
- **Full buffering**: Buffered until full (e.g., disk files)
- **Unbuffered**: Immediate output (e.g., error output)

### Terminal Line Discipline
- Handles special characters (Ctrl+C, Ctrl+Z)
- Echo, canonical mode, erase/kill characters
- Line editing before sending to process

---

## 6. Device Drivers

### Role of Device Driver
- Software module that communicates with specific hardware
- Provides uniform interface to OS
- Converts generic I/O requests into device-specific commands

### Device Driver Structure
```
Application
    ↓
OS I/O Subsystem
    ↓
Device Scheduler (queue management)
    ↓
Device Driver (device-specific code)
    ↓
Device Controller → Hardware
```

### Functions:
- Initialize the device
- Translate logical I/O requests to device commands
- Handle interrupts from the device
- Provide error recovery

---

## 7. Kernel I/O Subsystem

### Components:
1. **Device-Independent OS Interface**: Uniform interface for all devices
2. **Device Drivers**: Hardware-specific code
3. **Interrupt Handler**: Responds to device interrupts
4. **Buffer Cache**: In-memory cache for disk blocks
5. **Spooling**: Queue for output devices (print spooler)
6. **Error Reporting and Handling**

### Buffer Cache
- Holds copies of disk blocks for fast access
- **Hit**: Block found in cache (fast)
- **Miss**: Block not in cache; must read from disk
- **Write Policy**: Write-through (immediate) vs Write-back (deferred)

---

## 8. Protection and Security

### I/O Protection
- **Memory Protection**: Prevent user programs from accessing I/O instructions
- **Mode Bit**: Hardware support (user/kernel mode)
- **I/O Instructions** can only execute in kernel mode

### Device Access Control
- Some devices accessible to all; some restricted
- **Example**: Only kernel can access disk directly

---

## 9. Performance Considerations

### I/O Performance Metrics
| Metric | Description |
|--------|-------------|
| **Throughput** | Total work done per unit time |
| **Response Time** | Time from request to response |
| **Utilization** | Percentage of time device is busy |
| **Latency** | Time to start an I/O operation |

### Optimization Techniques
- **Caching**: Keep frequently accessed data in faster memory
- **Buffering**: Smooth out speed mismatches
- **Spooling**: Queue long-running I/O operations
- **Overlapped I/O**: Overlap CPU work with I/O
- **DMA**: Offload bulk data transfer from CPU

---

## 10. Block vs Character Devices

| Feature | Block Device | Character Device |
|---------|-------------|-----------------|
| **Access** | Random (any block) | Sequential (stream) |
| **Transfer Unit** | Fixed-size blocks (512B-4KB) | Bytes |
| **Examples** | Disk, SSD, USB drive | Keyboard, mouse, serial port |
| **Seeking** | Possible | Not applicable |
| **Buffering** | Extensive (block cache) | Minimal |

---

## Exam Tips
- ✅ Know DMA vs programmed I/O vs interrupt-driven
- ✅ Understand buffer cache (write-through vs write-back)
- ✅ Compare block vs character devices
- ✅ Understand the role of device drivers
- ✅ Know I/O protection mechanisms
- ✅ Understand line discipline for terminals
