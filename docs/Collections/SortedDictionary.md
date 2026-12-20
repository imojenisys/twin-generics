# SortedDictionary(Of K, V)

Use Dictionary to visit entries in the order you added them. Use
SortedDictionary to visit them in key order, even after a rename.

~~~vb
Dim scores As New SortedDictionary(Of String, Long)
scores.Add "Jo", 10&
scores("Sam") = 20&
scores("Ada") = 30&
Dim pair As KeyValuePair(Of String, Long)
For Each pair In scores
    Debug.Print pair.Key, pair.Value
Next
~~~

The loop prints Ada, Jo and Sam with their respective scores of 30, 10 and 20.
Use `Exists` to check membership or `TryGet` to retrieve a value in one search.

## Ordering and key identity

Strings use binary comparison by default. Numbers and dates use natural order.
False precedes True. Pass an ICompare(Of K) to the constructor for a different
order. Object keys require one (error 5). The comparer replaces both hashing
and equality. There is no separate CompareMode.

A zero comparison means the same key. For example, with a case-insensitive
comparer, assigning a score to "ADA" updates the existing "Ada" entry and
keeps the original spelling. Use `scores.Key("Ada") = "ADA"` to change the
spelling explicitly. Use Set for object assignments. Keep the fields used
to order an object key stable while it is stored. Changing the dictionary
from its own comparison raises error 5.

## Members and costs

Here n counts live entries and c is allocated capacity. Costs assume constant
time for each comparison and copy. String comparisons also depend on the
length of the common prefix. The AVL tree doubles its storage when full.

| Member | Behaviour | Time |
| --- | --- | --- |
| New([SortOrder]) | Create an empty dictionary. | O(1) |
| SortOrder | Supplied comparer, or Nothing for built-in ordering. | O(1) |
| Count | Number of distinct keys. | O(1) |
| Add(Key, Item) | Insert once. A duplicate raises 457. | O(log n) amortised, O(n) on growth |
| Item(Key) Get | Default member. A missing key raises 32811. | O(log n) |
| Item(Key) Let / Set | Replace the value or insert a new entry. | O(log n) amortised, O(n) on growth |
| Exists(Key) | Test for a matching key. | O(log n) |
| TryGet(Key, dest) | On a miss return False and leave dest unchanged. | O(log n) |
| Key(OldKey) Let / Set | Rename and restore order. Missing raises 32811, conflict raises 457. | O(n) |
| Remove(Key) | Release one entry. Missing raises 32811. | O(log n) |
| RemoveAll | Release storage and retain the comparer. | O(c) worst case |
| Keys() | Typed keys in comparison order. | O(n) |
| Items() | Typed values in matching key order. | O(n) |
| Pairs() | Read-only key/value pairs in key order. | O(n) |
| For Each | Visit a snapshot of pairs in key order. | O(n) setup, O(1) per step |

Snapshots use O(n) extra space. Non-empty arrays start at zero. Check Count
before using array bounds on an empty result. Snapshots retain references
to objects. Later changes to those objects are visible through the references.

Key assignment plans the new order before rebuilding the tree. This takes
O(n) temporary space and keeps the original entry intact if comparison fails.

See the [standalone demo](../../tests/SortedDictionaryDemo.twin) and [comparison guide](../Guides/Equality-and-Comparison.md).
