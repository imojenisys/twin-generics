# Set(Of T)

Use a set when each value should appear only once. The name works without
brackets. In the assignment below the first Set is the BASIC statement.

~~~vb
Dim developers As New Set(Of String)
Dim testers As New Set(Of String)
developers.Add "Ada"
developers.Add "Jo"
testers.Add "Jo"
testers.Add "Sam"
Dim everyone As Set(Of String)
Set everyone = developers.Union(testers)
Dim person As String, output As String
For Each person In everyone
    Debug.Print person
    output = output & person & " "
Next
~~~

The loop visits Ada, Jo and Sam. Jo belongs to both groups and appears
once in the result. The original sets still have two members each.

## Membership and iteration

Add returns True when it inserts a new value. A duplicate returns False
and retains the original entry. Remove returns False for a missing value.
Contains tests membership. Count returns the number of members. Clear
releases them while keeping the comparison settings.

For Each visits a snapshot in insertion order. Items() returns a zero-based
typed snapshot, or an unallocated array when empty. Assign object snapshots
to a named array and Erase it when finished. Removing and re-adding a value
puts it last. A set has no positional Item member.

## Sorted snapshots

Use SortedItems() to get a stable sorted copy without changing insertion
order. An optional ICompare(Of T) controls only the presentation order.
See [SortedSet](SortedSet.md) for the distinction between ties and duplicates.

## Operations on two sets

Each of the first four operations creates an independent set and leaves both
inputs unchanged. References to objects are shared. The left input supplies
the order and spelling for its members. Additional right-hand members follow
in their original order.

| Expression | Result for the example |
| --- | --- |
| developers.Union(testers) | Ada, Jo, Sam |
| developers.Intersect(testers) | Jo |
| developers.Difference(testers) | Ada |
| developers.SymmetricDifference(testers) | Ada, Sam |
| developers.IsSubsetOf(everyone) | True |
| everyone.IsSupersetOf(testers) | True |
| developers.Overlaps(testers) | True |

A set is a subset and superset of itself. An empty set is a subset of every
set and overlaps none.

## Equality

Strings default to vbBinaryCompare. Set CompareMode to vbTextCompare
while empty for case-insensitive matching. Objects use COM identity by
default. Nothing is a valid member. For custom equality, pass an
IKeyRule(Of T) to the constructor. KeyRule returns that instance.

Both operands must use the same comparison mode and the same rule instance
or both use built-in comparison. Mismatches raise error 5. A missing set
reference raises error 91. Results retain the comparison settings.

Hash distribution affects lookup cost. In 1.7, vbTextCompare uses a balanced tree
with O(log n) comparisons per lookup. Keep the comparison locale stable
while values are stored. Non-integral numeric and date values still use
linear search by default. Removal rebuilds the index in O(n) time.

See the [example](../../tests/SetDemo.twin) and [hashing guide](../Guides/Hashing.md).
