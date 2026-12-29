# Operating Systems: short notes

A process is a program in execution. It has its own memory space, which holds its code, data, heap and stack. The operating system tracks every process using a process control block (PCB), which stores the process ID, state, program counter and registers.

A thread is the smallest unit of execution inside a process. Threads of the same process share code, data and heap memory, but each thread has its own stack and registers. Creating a thread is cheaper than creating a process because the memory space is shared.

CPU scheduling decides which ready process runs next. First Come First Served runs processes in arrival order. Shortest Job First picks the process with the smallest burst time and gives the lowest average waiting time, but long jobs can starve. Round Robin gives each process a fixed time slice called a quantum, so every process gets a turn.

A deadlock happens when processes wait for each other forever. Four conditions must hold at the same time: mutual exclusion, hold and wait, no preemption, and circular wait. Breaking any one of the four conditions prevents deadlock. The Banker's algorithm avoids deadlock by granting a request only if the system stays in a safe state.

Paging divides logical memory into fixed-size pages and physical memory into frames of the same size. A page table maps each page to a frame. A page fault occurs when the needed page is not in physical memory, so the operating system must load it from disk. Paging removes external fragmentation but can cause internal fragmentation.
