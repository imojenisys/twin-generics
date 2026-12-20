# Stack(Of T) and Queue(Of T)

Use a stack to undo the most recent action first. Use a queue to process
work in arrival order. Both allow duplicate entries and Nothing.

~~~vb
Dim undo As New Stack(Of String)
Dim pending As New Queue(Of String)
undo.Push "first"
undo.Push "second"
pending.Enqueue "first"
pending.Enqueue "second"
Dim lastAction As String = undo.Pop()
Dim nextJob As String = pending.Dequeue()
Debug.Print lastAction, nextJob
~~~

The output is second, then first. Pop and Dequeue remove the returned
entry. Peek reads the same entry without removing it.

| Operation | Stack | Queue |
| --- | --- | --- |
| Add an entry | Push Item | Enqueue Item |
| Read and remove | Pop() | Dequeue() |
| Read only | Peek() | Peek() |
| Remove if available | TryPop(dest) | TryDequeue(dest) |
| Read if available | TryPeek(dest) | TryPeek(dest) |
| Snapshot order | Newest first | Oldest first |

On an empty collection, Peek, Pop and Dequeue raise error 9. The Try
methods return False and leave dest untouched. A successful call returns
True even for zero, an empty string or Nothing.

~~~vb
Dim jobs As New Queue(Of String)
jobs.Enqueue "invoice"
jobs.Enqueue "receipt"
Dim job As String
Do While jobs.TryDequeue(job)
    Debug.Print job
Loop
~~~

Count is the number of entries. Clear releases the entries and storage.
Items() returns a zero-based typed snapshot in removal order, or an
unallocated array if empty. For Each visits a snapshot in the same order
without consuming entries. Mutating the source during a loop does not
alter that traversal. Object snapshots retain references to the original
objects. Assign object arrays to a named variable and Erase it when done.

Both collections use typed arrays. Queue wraps around to reuse vacated
slots. Adding takes amortised constant time. Reading or removing one
entry takes constant time. Snapshots take linear time and extra space.

See the [runnable example](../../tests/OrderDemo.twin).
