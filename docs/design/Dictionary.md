# Dictionary(Of K, V) design for 1.3

Working proposal for the next collection. Generics 1.2 ships List.
Use [Scripting.Dictionary](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/dictionary-object)
as the vocabulary for keyed access. Preserve the typed distinction between
a missing key and a present default value.

## Familiar operations

~~~vb
Dim scores As New Dictionary(Of String, Long)
scores.CompareMode = vbTextCompare
scores.Add "Alice", 10&
scores("Bob") = 0&
scores("ALICE") = 12&
Dim key As String
For Each key In scores
    Debug.Print key, scores(key)
Next
scores.Key("Bob") = "Robert"
scores.Remove "Robert"
scores.RemoveAll
~~~

This is proposed syntax. Validate the default Item and write-only Key
properties with the compiler before committing to them.

* Add Key, Item rejects duplicates with error 457. Exists tests keys.
* Item(Key) is the default property. Assignment adds or replaces. Use Set
  for object references. Replacing a value retains key spelling and position.
* Count includes entries holding zero, False, empty strings or Nothing.
* Remove deletes by key. RemoveAll empties the dictionary and retains its
  comparison settings. Prefer RemoveAll here and Clear on List.
* Key(oldKey) = newKey renames an existing key without moving the entry.
  Reject a duplicate target with 457 and an absent source with 32811.
  Check both conditions before modifying the entry or its bucket.
* For Each yields keys. Keys() and Items() return zero-based typed snapshots
  in matching insertion order when taken without intervening changes.
  Use a snapshot for direct enumeration as on List.
* CompareMode controls String keys. Support vbBinaryCompare and vbTextCompare
  initially. Only allow changes while empty (error 5 otherwise). A supplied
  key rule owns both hashing and equality, so reject conflicting settings.

## Deliberate difference and open default

Scripting.Dictionary [creates an entry when a missing Item is read](https://learn.microsoft.com/en-us/office/vba/language/reference/user-interface-help/item-property-dictionary-object).
The new entry holds Empty. A typed value cannot generally represent Empty.
Propose error 32811 for missing reads and removals, leaving Count unchanged.
TryGet(Key, dest) returns False on a miss and leaves dest untouched.
Do not translate a missing key to zero, an empty string or Nothing.
Porting consequence: explicitly initialise counters before incrementing them.

The earlier proposal used vbTextCompare for string keys, following Collection.
Scripting.Dictionary defaults to vbBinaryCompare. Recommend binary for this
specific type pending confirmation. Collection keeps its text comparison
convention. The example sets the mode explicitly so either default works.

## Evidence and validation

The Windows 32-bit and 64-bit scripting hosts both reported default mode 0,
duplicate error 457, missing Remove and Key errors 32811, and error 5 on
changing mode with entries present. Both inserted Empty on a missing read.
These are observations from the local COM component. Recheck errors through
a twinBASIC caller, especially where COM error translation could differ.

Use separate typed key and value arrays. Initial local and package probes
passed with String to object and object to Long mappings. Constant hashes
forced collisions. Equal keys must produce equal hashes. Check text hashes
against vbTextCompare rather than assuming lowercasing is equivalent.

Before the feature PR, test growth, bucket redistribution, deletion at each
chain position, renaming, reinsertion, stable order, object release, comparison
errors and an imported-package consumer on Win32 and Win64. Keep exploratory
compiler cases outside the release tests.
