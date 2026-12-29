# Data Structures: short notes

An array stores elements next to each other in memory. Reading any element by index takes O(1) time. Inserting at the front takes O(n) time because every later element must shift.

A linked list stores each element in a node that points to the next node. Inserting at the head takes O(1) time, but finding the k-th element takes O(n) time because you must walk through the nodes.

A stack is last in, first out (LIFO). Its operations are push and pop. Function calls use a stack, and so does the undo feature in an editor. A queue is first in, first out (FIFO). Its operations are enqueue and dequeue. Printers and breadth-first search use queues.

A binary search tree keeps smaller keys in the left subtree and larger keys in the right subtree. Search takes O(log n) time when the tree is balanced, but O(n) time when it becomes a straight line. AVL trees stay balanced by using rotations.

A hash table stores key-value pairs. A hash function turns the key into an array index, so lookup takes O(1) time on average. A collision happens when two keys get the same index. Chaining and open addressing are two ways to handle collisions.
