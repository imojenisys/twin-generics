# Choosing between Set.SortedItems and SortedSet

Suppose three employees arrive in this order. Smith has ID 63, Jones has
ID 17 and a second Smith has ID 42. You need to print the staff by surname.

| Collection and comparison | IDs in display order | Why |
| --- | --- | --- |
| List sorted by surname | 17, 63, 42 | A list accepts duplicates and sorts stably. |
| Set.SortedItems by surname | 17, 63, 42 | The objects are distinct. A tie preserves insertion order. |
| SortedSet by surname | 17, 63 | The second Smith compares equal to the first. |
| SortedSet by surname, then ID | 17, 42, 63 | The ID breaks the tie. |

The [employee demo](../../tests/SortedSetDemo.twin) runs the three set cases.
A surname and ID order allows the same ID under two different surnames.
Use a [Dictionary](Dictionary.md) keyed by ID if that field must be unique.

## An occasional sorted snapshot

~~~vb
Dim tags As New Set(Of String)
tags.Add "zebra"
tags.Add "ant"
Dim view() As String
view = tags.SortedItems()
Debug.Print view(0)  ' ant
view = tags.Items()
Debug.Print view(0)  ' zebra
~~~

Pass an ICompare(Of T) to SortedItems for a custom order. It never decides
membership. A stable merge sort creates a separate array in O(n log n)
time and O(n) space. Objects are shared references. When at least two
objects need sorting, supply a comparer or the call raises error 5.

## Maintaining order

~~~vb
Dim scores As New SortedSet(Of Long)
scores.Add 30&
scores.Add 10&
scores.Add 20&
Debug.Print scores.Min, scores.Max
Dim score As Long
For Each score In scores
    Debug.Print score
Next
~~~

The loop visits 10, 20, 30. Add returns False for a duplicate and leaves
the first representative in place. Contains and Remove also match by
comparison. Remove returns False for a missing member. Count reports the
number of distinct members. Clear empties the set and retains its order.

Min and Max return the first and last members in comparison order. Each
raises error 9 when empty. Items() returns a zero-based typed snapshot or
an unallocated array if empty. For Each visits a snapshot in the same order.
Assign object arrays to named variables before iteration.

The AVL tree keeps Contains, Min and Max logarithmic. Insertion and removal
follow logarithmic paths. Occasional array growth copies the storage and
removed slots are reused. A snapshot takes linear time and space.

## Choosing the order

Built-in string order is binary, numbers and dates ascend, and False comes
before True. Use New SortedSet(Of T)(SortOrder:=rule) to supply ICompare(Of T).
Object sets require a rule at construction. SortOrder returns that instance
or Nothing for built-in ordering. The same defaults apply to SortedItems.

Compare must return a negative Long, zero or a positive Long according to
the order of the arguments. Use a consistent, transitive comparison. Handle
Nothing explicitly if it can be a member. Avoid subtracting arbitrary IDs
because the result may overflow. Do not change a sort field or the comparer
while an entry is stored. Remove the entry first, edit it, then add it again.

SortedSet supports [the same algebra and relationship tests](Set.md#operations-on-two-sets)
as Set. Both operands must be SortedSets with built-in order or share the
same comparer instance. A mismatch raises error 5. A missing operand raises
error 91. Results preserve the comparer and enumerate in comparison order.
When both operands contribute equivalent members to Union or Intersect, the
left member wins.
