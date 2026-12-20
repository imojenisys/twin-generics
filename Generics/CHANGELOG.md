# Generics 1.7.0.0

- Speed up vbTextCompare lookup in Dictionary and Set with a balanced index while preserving insertion order.
- Support class and interface references in explicitly constructed Maybe and Result, including present Nothing.
- Preserve object references in all tuple positions without invoking default members.
- Keep List and Set usable after sorting objects without a comparer raises error 5.

- Add TypedCollection(Of T) with optional string keys, one-based positions, typed TryGet overloads, Items and snapshot enumeration.

# Generics 1.6.0.0

- Add SortedDictionary(Of K, V) with comparer-defined keys, ordered pair enumeration and typed snapshots.
- Share AVL insertion, balancing, comparison and deletion routines with SortedSet through the build check.

# Generics 1.5.0.0

- Add stable Set.SortedItems snapshots and AVL-backed SortedSet(Of T) with comparer-defined membership.
- Add Set(Of T), insertion-ordered snapshots, non-mutating set algebra and relationship tests.

# Generics 1.4.0.0

- Add Stack(Of T) and Queue(Of T) with typed storage, Try methods and snapshots in removal order.

# Generics 1.3.0.0

- Add Dictionary(Of K, V), insertion-ordered pair enumeration and typed Keys, Items and Pairs snapshots.
- Hash object keys by COM identity across interface references while retaining Is equality.
- Add standalone read-only KeyValuePair(Of K, V) and an optional IKeyRule(Of K).

# Generics 1.2.0.0

- Add List(Of T) with one-based Item, Add, Remove, Clear, Count, Find and Contains.
- Add typed Items snapshots, direct For Each and stable Sort.
- Allow independent IEqual(Of T) and ICompare(Of T) constructor arguments.

# Generics 1.1.0.0

- Add read-only Maybe and Result classes for scalar values and strings.
- Add Some, None, Success and Failure factories and checked accessors.
- Restore the missing fourth type parameter in TupleOf4.
- Remove the bundled demo, WinDevLibImpl and its WinDevLib dependency.
