# Dictionary(Of K, V) and KeyValuePair(Of K, V)

Choose Dictionary when you look up items by a key. For Each yields a
read-only pair for each entry, in insertion order. This differs from
Scripting.Dictionary, which enumerates keys.

~~~vb
Dim scores As New Dictionary(Of String, Long)
scores.Add "Alice", 10&
scores("Bob") = 20&
Dim pair As KeyValuePair(Of String, Long)
For Each pair In scores
    Debug.Print pair.Key, pair.Value
Next
~~~

## Reading and writing

Add rejects an existing key with error 457. The default Item property
inserts or replaces on assignment. Use Set for object values. A missing
read raises 32811 without creating an entry. Use Exists to check membership
or TryGet to retrieve the item in one lookup.

~~~vb
Dim score As Long
If scores.TryGet("Alice", score) Then Debug.Print score
scores.Key("Alice") = "Ada"
scores.Remove "Bob"
Debug.Print scores.Count
scores.RemoveAll
~~~

TryGet returns False on a miss and leaves its destination unchanged.
A stored zero or Nothing is a successful lookup. Key renames an entry
without changing its position. Use Set for object keys. A conflicting
target raises 457. Removing or renaming an absent key raises 32811.
RemoveAll preserves comparison settings.

## Choosing what to enumerate

Keys(), Items() and Pairs() return independent zero-based typed snapshots
in matching order. An empty dictionary returns unallocated arrays.
For keys alone, loop over scores.Keys(). For object arrays, including
Pairs(), use a named array to avoid temporary reference retention on
Betas 1046 and 1063.

~~~vb
scores("Alice") = 10&
Dim saved() As KeyValuePair(Of String, Long)
saved = scores.Pairs()
For Each pair In saved
    Debug.Print pair.Key, pair.Value
Next
Set pair = Nothing
Erase saved
~~~

Each direct loop and Pairs() allocate one pair per entry at snapshot time.
Later changes to the dictionary do not change those pairs. Object members
retain the same references, so edits to an object's fields remain visible.
The dictionary stores keys and items separately. Ordinary lookup and the
Keys and Items snapshots create no pairs.

## Comparison and cost

String keys default to vbBinaryCompare. Set CompareMode to vbTextCompare
before inserting for case-insensitive comparison. Assigning a mode on a
non-empty dictionary, with non-string keys, with a custom rule or with
an unsupported mode raises error 5.

See [Writing a dictionary hash function](../Guides/Hashing.md) for a tested key rule that ignores trailing spaces in part numbers.

The optional KeyRule constructor argument accepts IKeyRule(Of K).
Implement Hash(ByVal Key As K) As Long and Equal(ByVal First As K,
ByVal Second As K) As Boolean. Equal keys must have equal hashes. Keep
both results stable while the key is stored. Modifying the dictionary
from a key rule raises error 5.

Object keys use COM identity. Two interfaces on the same instance find
the same entry, even after fields change. Separate instances with matching
fields remain distinct. Nothing is a valid key. For equality by a business
identifier, use that identifier as the key or supply a custom rule.

Binary strings, object references, Boolean, Byte, Integer and Long keys use hash buckets.
With well-distributed hashes, lookup takes constant time on average apart
from processing the key itself. In 1.7, vbTextCompare uses a balanced tree
with O(log n) comparisons per lookup. Keep the comparison locale stable
while keys are stored. Other numeric and date keys use a single chain
by default, so lookup is linear.
A custom rule can supply a faster compatible hash. Removal and renaming
rebuild the index in linear time. Snapshots use linear time and space.

See [KeyValuePair](../Primitives/KeyValuePair.md) and the [standalone demo](../../tests/DictionaryDemo.twin).
