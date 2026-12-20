# List(Of T)

A mutable, unkeyed list with one-based positions. The default Item member
supports both reading and assignment. Use Set for an object reference.

~~~vb
Dim names As New List(Of String)
names.Add "Bob"
names.Add "Ada", Before:=1
names.Add "Carol", After:=2
names(2) = "Alice"
Dim position As Long = names.Find("Carol")
If position <> 0 Then names.Remove position
names.Sort
Dim word As String
For Each word In names
    Debug.Print word
Next
~~~

| Member | Behaviour |
| --- | --- |
| Count | Number of entries, including duplicates. |
| Add Item, [Before], [After] | Append by default. Use one named position to insert relative to an existing entry. The second argument is Before. There are no keys. |
| Item(Index), Remove Index | Read, replace or remove at positions 1 through Count. Removal closes the gap. |
| Find(Value), Contains(Value) | First matching position or 0, and Boolean membership. Both use the same equality rule. |
| Clear | Release all entries and storage. The list is reusable. |
| Items() | Independent zero-based typed array of live entries. Empty lists return an unallocated array. Object references are copied, not cloned. |
| Sort | Stable ascending merge sort. Equal entries keep their relative order. |

Invalid positions raise error 9. The optional insertion arguments reserve
&H80000000 for omission. Supplying both positions raises error 5.

## Comparison rules

Strings use vbBinaryCompare. Numbers and dates use their natural order.
False precedes True. Objects compare by identity, including Nothing. Sorting
two or more objects without a sort order raises error 5.

Pass an implementation of IEqual(Of T) as EqualityRule or ICompare(Of T)
as SortOrder to the constructor. Each is optional and independent. Both
methods take two ByVal arguments of type T. Equal returns Boolean. Compare
returns a negative Long, zero or a positive Long for less, equal or greater.
This example orders strings by length while keeping binary equality.

~~~vb
[COMCreatable(False)]
Public Class ByLength
    Implements ICompare(Of String)
    Public Function Compare(ByVal a As String, ByVal b As String) As Long Implements ICompare(Of String).Compare
        Return Len(a) - Len(b)
    End Function
End Class
~~~

~~~vb
Dim rule As New ByLength
Dim labels As List(Of String) = New List(Of String)(SortOrder:=rule)
labels.Add "pear"
labels.Add "fig"
labels.Add "plum"
labels.Sort
Debug.Print labels(1), labels(2), labels(3)  ' fig pear plum
~~~

A comparison callback must not change the list. Such writes raise error 5.
Sort compares positions before reordering entries, so a failed comparison
leaves the order unchanged.

## Iteration and cost

Appending takes amortised constant time. Lookup by position is constant time.
Search, insertion and removal are linear in the worst case. Sort uses
O(n log n) comparisons and O(n) workspace.

For Each takes a fresh Collection snapshot at loop entry, including for
nested loops. Later changes to the list do not affect that traversal.
This costs O(n) time and space before the first item, even on early exit.
Storage is typed. Only the COM enumeration path uses a Collection.
For a stable list, use a counted loop over Item to avoid the copy.

For a typed snapshot, assign Items() to a named array. On Betas 1046 and
1063, looping directly over a temporary object array can retain references
after the procedure returns. Erase the named array when finished and release
the loop variable if it still holds a reference.

~~~vb
Dim view() As String
view = names.Items()
For Each word In view
    Debug.Print word
Next
Erase view
~~~

The tested list types are Boolean, Byte, Integer, Long, Single, Double,
Currency, Date, String and class references. UDTs and arrays as T
are outside this preview's contract.

See [comparison rules](../Guides/Equality-and-Comparison.md), [objects](../Guides/Working-with-Objects.md) and the [runnable example source](../../tests/ListDemo.twin).
