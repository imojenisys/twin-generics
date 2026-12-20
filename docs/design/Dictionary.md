# Dictionary(Of K, V) design for 1.3

Working proposal. Generics 1.2 ships List. This design is for the next collection.

Use separate typed arrays for keys and values. The first compiler probes
passed locally and through a package with String to object and object to Long
mappings. They used constant hashes to force collisions. The production table
will need a growth strategy and tests of bucket redistribution.

## Proposed contract

* Add Key, Item rejects duplicate keys with error 457. Exists tests keys.
* TryGet(Key, dest) returns False on a miss and leaves dest unchanged.
  A stored zero or Nothing is a successful lookup.
* Pair equality and hashing in one rule. Equal keys must produce the same
  hash. A collision still requires an equality check.
* String keys default to vbTextCompare. Do not assume that lowercasing
  strings is equivalent to locale-aware comparison. Validate the hash
  against the comparison rule before adopting it.
* Preserve insertion order separately from the bucket chains. Enumerating
  Keys and Items should yield matching zero-based snapshots.

## Before the first feature PR

Decide missing-key behaviour for Item reads and writes, whether direct
For Each visits keys or values, and the lifetime of KeyCompareMode.
Test growth, deletion at each chain position, reinsertion, stable ordering,
object release, comparison errors and an imported-package consumer on
Win32 and Win64. Keep exploratory compiler cases outside the release tests.
