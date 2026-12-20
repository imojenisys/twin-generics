# Moving from Collection to TypedCollection

If you already use a Collection of strings, change the declaration from
`Dim names As New Collection` to `Dim names As New TypedCollection(Of String)`.
Keep your existing position and key lookups. Each value now has a declared type.

~~~vb
Dim names As New TypedCollection(Of String)
names.Add "Ada", Key:="A"
names.Add "Jo", Before:="A"
names.Add "Sam", Key:="S", After:=2
Dim found As String
If names.TryGet("a", found) Then Debug.Print found   ' Ada
If names.TryGet(1, found) Then Debug.Print found     ' Jo
If Not names.TryGet("missing", found) Then Debug.Print found   ' still Jo
~~~

Use TryGet when a missing entry is ordinary. It returns False and leaves
the destination unchanged. A stored zero, empty string or Nothing is a
successful lookup. Use Set to assign an object returned by Item. Pass the
destination directly to TryGet, including for objects.

**Naming note** — `TypedCollection` is a temporary name and may change in a
future release. Use `TypedCollection(Of T)` for now. On Betas 1046 and 1063,
`Collection(Of Long)` can silently create the built-in untyped Collection.

## Positions and keys

A numeric position starts at 1. A string such as "1" always denotes a key.
KeyCompareMode defaults to vbTextCompare. Change it to vbBinaryCompare
while there are no keyed entries. Unkeyed entries can stay in place.
Omit Key for an unkeyed entry. A null string pointer (including vbNullString)
also means omitted. A literal "" supplies an empty key.

Supply either Before or After, by position or key. A duplicate key raises
457. Supplying both selectors raises 5. The native index also handles
Before equal to Count + 1 and After equal to 0 on a non-empty collection.

## Members and costs

The native Collection holds Long slot numbers. The values live in a separate
typed array. Only the Item selector and optional Before and After use Variant.
Use a Long or String for Remove and TryGet to select the intended overload.

Here n counts entries and c is allocated slot capacity. The time column gives
the wrapper cost **in addition to** the listed native operation. The native
implementation determines the cost of key lookup and positional access.
Costs assume constant-time value copies.

| Member | Behaviour | Native work | Additional time |
| --- | --- | --- | --- |
| Count | Include unkeyed entries. | Count | O(1) |
| Add(Item, [Key], [Before], [After]) | Insert or append. | Add and Count | O(1) amortised, O(n) on growth |
| Item(Index) | Read by position or key. Missing position raises 9, missing key raises 5. | Item | O(1) |
| Exists(Key) | Test a string key. | Exists | O(1) |
| TryGet(position, dest) | Copy a value if the position exists. | Count and at most one Item | O(1) |
| TryGet(key, dest) | Copy a value if the key exists. | Exists and at most one Item | O(1) |
| Remove(Index) | Remove by position or key. Remaining positions close up. | Item and Remove | O(1) |
| Clear | Release all entries and backing arrays. | Clear | O(c) worst case |
| KeyCompareMode | Read or set the native string comparison mode. | KeyCompareMode | O(1) |
| KeyCountHint | Read or set an estimate for the number of keys. | KeyCountHint | O(1) |
| Keys() | String snapshot of keys only. | Keys | O(n) worst case for copying |
| Items() | Typed snapshot of all values in collection order. | One traversal | O(n) |
| For Each | Visit a snapshot of values. | One traversal and n snapshot appends | O(n) setup, O(1) per step |

Non-empty Items arrays start at zero. Check Count before taking array bounds.
Keys omits unkeyed entries, so its indexes need not line up with Items.
For Each captures the values when the loop starts. Changes to the original
collection do not change that loop. Object snapshots retain references
until released. Use a named array when iterating an object snapshot.

See the [migration demo](../../tests/TypedCollectionDemo.twin) and [enumeration guide](../Guides/Enumeration.md).
