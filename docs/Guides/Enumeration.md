# Choosing a loop

For Each over the list captures the current entries once. A second loop has its own snapshot. This lets you change the original during a traversal without changing which entries the loop visits.

~~~vb
Dim ids As New List(Of Long)
ids.Add 1&
ids.Add 2&
Dim id As Long
For Each id In ids
    Debug.Print id
    ids.Clear
Next
~~~

The loop visits 1 and 2. A new loop sees an empty list. Snapshotting copies object references, so changing a field remains visible through every reference to that object.

For a typed snapshot of an object list, use a named array. Here entries is a List(Of Entry).

~~~vb
Dim view() As Entry
Dim obj As Entry
view = entries.Items()
For Each obj In view
    If Not obj Is Nothing Then Debug.Print obj.Id
Next
Set obj = Nothing
Erase view
~~~

Avoid looping directly over a temporary object array on the [affected compilers](../Compiler-Limitations.md). For a stable list, a [counted loop](Performance.md) avoids allocating a snapshot.
