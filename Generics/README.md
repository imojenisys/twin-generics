# Generics for twinBASIC

Generics 1.7 adds TypedCollection alongside SortedDictionary, Set, SortedSet, Stack, Queue, Dictionary, KeyValuePair,
List, Maybe, Result and TupleOf1 through TupleOf7. It keeps the TWINSERV project identity of mansellan's Generics 1.0.0.0.

## TypedCollection(Of T)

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

### Positions and keys

A numeric position starts at 1. A string such as "1" always denotes a key.
KeyCompareMode defaults to vbTextCompare. Change it to vbBinaryCompare
while there are no keyed entries. Unkeyed entries can stay in place.
Omit Key for an unkeyed entry. A null string pointer (including vbNullString)
also means omitted. A literal "" supplies an empty key.

Supply either Before or After, by position or key. A duplicate key raises
457. Supplying both selectors raises 5. The native index also handles
Before equal to Count + 1 and After equal to 0 on a non-empty collection.

### Members and costs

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

## SortedDictionary(Of K, V)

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

### Ordering and key identity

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

### Members and costs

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

## Choosing a set

List permits duplicates. Set decides membership by equality and preserves
insertion order. SortedSet decides membership and ordering with one comparer.

Set.SortedItems() returns a separate, stably sorted typed array. Pass an
ICompare(Of T) for a custom order. Equal sort positions retain insertion
order, even if different members compare as zero. Membership is unchanged.

## SortedSet(Of T)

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

Min and Max are 10 and 30. The loop visits 10, 20, 30. Adding 20 again
returns False. Items() returns a zero-based typed snapshot in that order.
Empty Min or Max raises error 9. A loop snapshots the current membership.

Supply an ICompare(Of T) using New SortedSet(Of T)(SortOrder). Objects
require a comparer. Default strings use vbBinaryCompare, numbers and dates
ascend, and False comes before True. Compare returning zero means the
members are equivalent for Add, Contains and Remove. A surname-only rule
keeps just the first Smith. Compare by ID on a surname tie to keep both.
Keep sort fields and the comparison rule stable while entries are present.

SortedSet supports the same set operations and tests described below.
Use matching defaults or share one comparer instance across both sets.
A mismatch raises error 5. Results use comparison order. SortedSet uses
an AVL tree and exposes SortOrder instead of KeyRule and CompareMode.

## Set(Of T)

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

### Membership and iteration

Add returns True when it inserts a new value. A duplicate returns False
and retains the original entry. Remove returns False for a missing value.
Contains tests membership. Count returns the number of members. Clear
releases them while keeping the comparison settings.

For Each visits a snapshot in insertion order. Items() returns a zero-based
typed snapshot, or an unallocated array when empty. Assign object snapshots
to a named array and Erase it when finished. Removing and re-adding a value
puts it last. A set has no positional Item member.

### Operations on two sets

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

### Equality

Strings default to vbBinaryCompare. Set CompareMode to vbTextCompare
while empty for case-insensitive matching. Objects use COM identity by
default. Nothing is a valid member. For custom equality, pass an
IKeyRule(Of T) to the constructor. KeyRule returns that instance.

Both operands must use the same comparison mode and the same rule instance
or both use built-in comparison. Mismatches raise error 5. A missing set
reference raises error 91. Results retain the comparison settings.

Hash distribution affects lookup cost. Text mode uses a balanced tree for logarithmic lookup.
Non-integral numeric
or date keys use linear search by default. Removal rebuilds the index.

## Stack(Of T) and Queue(Of T)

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

## Dictionary(Of K, V) and KeyValuePair(Of K, V)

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

### Reading and writing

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

### Choosing what to enumerate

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

### Comparison and cost

String keys default to vbBinaryCompare. Set CompareMode to vbTextCompare
before inserting for case-insensitive comparison. Assigning a mode on a
non-empty dictionary, with non-string keys, with a custom rule or with
an unsupported mode raises error 5.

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
from processing the key itself. Text mode uses a balanced tree with StrComp for
logarithmic lookup. Keep the comparison locale stable while keys are stored.
Other numeric or date keys use a single chain by default, so lookup is linear.
A custom rule can supply a faster compatible hash. Removal and renaming
rebuild the index in linear time. Snapshots use linear time and space.

### When to write a key rule

Start with the built-in rules. Write a custom rule when the application
has its own definition of the same key. For fixed-width part numbers,
you might want "AB-12   " to match "AB-12" while preserving case.

Hash returns a Long that narrows the search. Equal decides the match.
If Equal(a, b) is True, both keys must return the same hash. Otherwise
a lookup can miss an existing entry. Different keys may share a hash.
For example, the binary string hash gives "Aa" and "BB" the same number,
2112. The dictionary can store both because Equal distinguishes them.

For padded part numbers, apply RTrim$ before both binary comparison and
hashing. A shared helper keeps the two operations consistent. Avoid
changing any field used by a key rule while the key is stored. Remove
the entry before changing that field and add it again afterwards.
A constant hash is correct but forces a linear search.

## List(Of T)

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

### Comparison rules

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

### Iteration and cost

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

## Primitives

~~~vb
Dim port As Maybe(Of Long) = Some(Of Long)(0)
Dim fallback As Maybe(Of Long) = None(Of Long)()
Dim n As Long
If port.TryGet(n) Then Debug.Print n
If Not fallback.HasValue Then Debug.Print "No setting"

Dim parsed As Result(Of Long, String) = Success(Of Long, String)(443)
Dim invalid As Result(Of Long, String) = Failure(Of Long, String)("Bad port")
Dim message As String
If parsed.IsSuccess Then Debug.Print parsed.Value
If invalid.TryGetError(message) Then Debug.Print message

Dim pair As TupleOf2(Of String, Long) = New TupleOf2(Of String, Long)("port", 443&)
Debug.Print pair.Item1, pair.Item2
~~~

## Declare the receiving variable explicitly

On Beta 1046 and 1063, an imported generic factory can compile and silently
return default values when the receiving variable uses type inference.
For example, in an otherwise empty consumer, `Dim port = Some(42&)` can
produce zero and a false HasValue. Using `As Any` or writing the factory's
type arguments alone can still leave the result incorrect.

Use `Dim port As Maybe(Of Long) = Some(Of Long)(42&)` and declare both
type arguments on a Result variable, as in the example above. An unrelated
declaration of the same concrete type can mask the problem.

## Reading values

A Maybe is either Some or None.
Zero, False and the empty string can all be present. Nothing is an uninitialised
object reference. Use None to create a valid empty Maybe.

TryGet, TryGetValue and TryGetError return False on the wrong branch and leave
the destination untouched. Direct access raises these errors.

| Expression | Condition | Constant | Number |
| --- | --- | --- | --- |
| Maybe.Value | None | MissingValue | vbObjectError + 1001 |
| Result.Value | Failure | FailedResult | vbObjectError + 1002 |
| Result.ErrorValue | Success | SuccessfulResult | vbObjectError + 1003 |

Maybe and Result support Boolean, Byte, Integer, Long, Single, Double,
Currency, Date, String, class references and interface references.
Nested primitives, arrays and user-defined types remain outside the tested contract.

## Object references in primitives

Declare the receiving type explicitly. Use the constructors when a type argument
is a class or interface from your project. Imported generic factories can
produce TB5079 for these types on Betas 1046 and 1063.

~~~vb
Dim person As Customer, found As Customer
Set person = New Customer
Dim saved As Maybe(Of Customer) = New Maybe(Of Customer)(True, person)
Dim absent As Maybe(Of Customer) = New Maybe(Of Customer)(False, Nothing)
Dim cleared As Maybe(Of Customer) = New Maybe(Of Customer)(True, Nothing)
Dim reply As Result(Of Customer, String) = New Result(Of Customer, String)(True, person, "")
If saved.TryGet(found) Then Debug.Print found Is person
If Not absent.TryGet(found) Then Debug.Print found Is person
If cleared.TryGet(found) Then Debug.Print found Is Nothing
Set found = reply.Value
~~~

Here Customer is a class in your project. The three checks print True.
An absent Maybe leaves found untouched. A present Nothing clears it.
Result retains only the selected side. Use Set to read an object property
and pass the destination directly to TryGetValue or TryGetError.
Tuples retain references in the same way. No object is cloned.
