## What is the convoy effect?

The convoy effect is a problem where a number of relatively-short potential consumers of a resource get queued behind a longer-running job [cpu-sched.pdf p.3].

Sources retrieved: cpu-sched.pdf p.3, cpu-sched.pdf p.5, cpu-sched.pdf p.12

---

## What is the difference between a mechanism and a policy?

A mechanism provides the answer to a "how" question about a system (for example, how does an operating system perform a context switch?), whereas a policy provides the answer to a "which" question (for example, which process should the operating system run right now?) [cpu-intro.pdf p.3].

Sources retrieved: cpu-intro.pdf p.2, cpu-intro.pdf p.3, cpu-sched.pdf p.1

---

## What is a zombie process?

A zombie process refers to a process that has not yet been cleaned up [cpu-intro.pdf p.9].

Sources retrieved: cpu-intro.pdf p.9, cpu-intro.pdf p.9, cpu-intro.pdf p.3

---

## How does MLFQ stop a program from gaming the scheduler?

I could not find this in the notes.

Sources retrieved: cpu-sched-mlfq.pdf p.2, cpu-sched-mlfq.pdf p.10, cpu-sched-mlfq.pdf p.10

---

## What is the valid bit in a page table entry?

Based on the notes, a valid bit is common to indicate whether a particular translation is valid [vm-paging.pdf p.6]. It is crucial for supporting a sparse address space; by marking all unused pages in the address space as invalid, any attempt by a process to access such memory will generate a trap to the OS, which will likely terminate the process [vm-paging.pdf p.6].

Sources retrieved: vm-paging.pdf p.7, vm-paging.pdf p.7, vm-paging.pdf p.6

---

## Why does paging make memory access slower?

I could not find this in the notes.

Sources retrieved: vm-paging.pdf p.3, vm-paging.pdf p.12, vm-paging.pdf p.2

---

## What is the difference between user mode and kernel mode?

In user mode, the hardware restricts what applications can do, meaning an application typically cannot initiate an I/O request to the disk, access any physical memory page, or send a packet on the network [intro.pdf p.13]. In kernel mode, the operating system has full access to the system's hardware, allowing it to perform actions such as initiating an I/O request or making more memory available to a program [intro.pdf p.13].

Sources retrieved: intro.pdf p.13, intro.pdf p.13, intro.pdf p.2

---

## Why is Round Robin bad for turnaround time?

Round Robin is bad for turnaround time because it stretches out each job as long as it can by only running each job for a short bit before moving to the next, and turnaround time only cares about when jobs finish [cpu-sched.pdf p.8].

Sources retrieved: cpu-sched.pdf p.8, cpu-sched.pdf p.7, cpu-sched.pdf p.3

---

## Who won the cricket world cup?

I could not find this in the notes.

Sources retrieved: cpu-sched.pdf p.12, vm-paging.pdf p.13, cpu-sched.pdf p.12

---

## How do I train a neural network?

I could not find this in the notes.

Sources retrieved: vm-paging.pdf p.8, cpu-sched-mlfq.pdf p.2, intro.pdf p.1

---

## How is turnaround time calculated?

The turnaround time of a job is defined as the time at which the job completes minus the time at which the job arrived in the system [cpu-sched.pdf p.2]. 

More formally, it is calculated as:
$T_{\text{turnaround}} = T_{\text{completion}} - T_{\text{arrival}}$ [cpu-sched.pdf p.2]

Sources retrieved: cpu-sched.pdf p.8, cpu-sched.pdf p.2, cpu-sched.pdf p.3

---

## What is the priority boost in MLFQ?

I could not find this in the notes.

Sources retrieved: cpu-sched-mlfq.pdf p.2, cpu-sched-mlfq.pdf p.10, cpu-sched-mlfq.pdf p.9

---

## What is amortization in scheduling?

Amortization is a general technique commonly used in systems when there is a fixed cost to some operation, allowing the total cost to the system to be reduced by incurring that cost less often (i.e., by performing the operation fewer times) [cpu-sched.pdf p.8]. For example, in scheduling, if the time slice is increased (such as from 10 ms to 100 ms), the percentage of time spent context switching is reduced from roughly 10% to less than 1%, thereby amortizing the cost of time-slicing [cpu-sched.pdf p.8].

Sources retrieved: cpu-sched.pdf p.8, cpu-sched.pdf p.1, cpu-sched.pdf p.12

---

## Why do two copies of the mem program print the same address?

Two copies of the mem program print the same address because each running program allocates memory at the same address (0x200000), and each process accesses its own private virtual address space while the operating system virtualizes memory, making it seem as though each program has its own private memory rather than sharing the same physical memory [intro.pdf p.6].

Sources retrieved: intro.pdf p.6, intro.pdf p.6, intro.pdf p.5

---

## What is the Banker's algorithm for deadlock avoidance?

I could not find this in the notes.

Sources retrieved: cpu-sched-mlfq.pdf p.10, cpu-sched.pdf p.2, cpu-sched-mlfq.pdf p.10

---

