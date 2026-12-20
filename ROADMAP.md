# Generics roadmap

The [changelog](Generics/CHANGELOG.md) records implemented features. Version numbers below are development milestones. Publication to TWINSERV is a separate decision.

## Agreed 1.x plan

| Milestone | Scope | Status |
| --- | --- | --- |
| 1.0 | Recover the original project identity and TupleOf1 through TupleOf7 | Recovered |
| 1.1 | Repair tuples, add Maybe and Result, remove bundled demo and WinDevLib | Merged |
| 1.2 | List, IEqual, ICompare and stable sorting | Merged |
| 1.3 | Dictionary, KeyValuePair and IKeyRule | Merged |
| 1.4 | Stack and Queue | Merged |
| 1.5 | Set, SortedSet, stable sorted snapshots and set algebra | Merged |
| 1.6 | SortedDictionary(Of K, V) with ordered keys and familiar Dictionary members. Probe reuse of the SortedSet AVL implementation. | Next |
| 1.7 | PriorityQueue(Of T, P) for scheduling and other priority-driven work | Planned |
| 1.8 | Deque(Of T) with efficient operations at both ends. Investigate reuse of Queue's circular buffer. | Planned |
| 1.9 | Consolidation, performance measurements, API consistency, documentation and compatibility | Planned |

### Work across 1.x

- Extend Maybe and Result to objects after testing reference lifetimes, Nothing and failed retrieval. Exercise additional concrete types and upgrades from the original 1.0 package.
- Measure representative costs. Investigate the current linear default text-mode key lookup. Verify any replacement hash against vbTextCompare equality.
- Put Big O time costs **in each public member's table row** in the package, repository and twinBASIC documentation. Define input sizes, distinguish average, amortised and worst cases, and include snapshot and callback costs. Check against the implementation and performance guide.
- Refresh compiler limitations, examples and the docs fork. Keep compiler experiments separate from package tests. Verify imported packages and demos on Win32 and Win64.
- Prepare version tags, downloadable examples and release notes. Publish to TWINSERV when agreed.

## Candidates without a milestone

- **Lookup(Of K, V)** would index multiple values per key. Probe a typed builder that accepts explicit key/value pairs and produces independent read-only groups. This avoids a dependency on generic delegates. Count would count distinct keys, Exists would test a key and default Item would return an empty iterable group for a missing key. Preserve duplicate values and input order within groups. Test that later builder changes cannot affect existing results and that object references are released. A future ToLookup query could use the same result type. See [ILookup](https://learn.microsoft.com/en-us/dotnet/api/system.linq.ilookup-2) and [ToLookup](https://learn.microsoft.com/en-us/dotnet/api/system.linq.enumerable.tolookup).
- **LinkedList(Of T)** needs a concrete use case for stable node handles and an ownership design that avoids COM reference cycles.

## Beyond 1.x

Explore generic collection interfaces, interoperable enumeration, predicates, Where, Select, Aggregate, lazy queries and read-only views for 2.x. Revisit generic UDTs when compiler probes support them.

Consider immutable collections separately. A read-only view can reflect edits to its source. An independent snapshot fixes membership at capture time. A persistent collection lets an update produce a new version while the old version remains usable. Object references can still point to mutable objects in all three cases. Assess ownership, copying and structural sharing before assigning a release.
