# Generics for twinBASIC

Generics 1.7 adds TypedCollection alongside SortedDictionary, Set, SortedSet, Stack, Queue, Dictionary, KeyValuePair,
List, Maybe, Result and TupleOf1 through TupleOf7. Import out/Generics.twinpack as a local package. It keeps
the TWINSERV project identity of mansellan's Generics 1.0.0.0.

[Roadmap](ROADMAP.md) and [changelog](Generics/CHANGELOG.md)

## User guides

1. **Getting started** — [Your first project](docs/Getting-Started.md), [moving from Collection to TypedCollection](docs/Collections/TypedCollection.md), [generics for VB6 developers](docs/Understanding-Generics.md), [List](docs/Collections/List.md) and [Dictionary](docs/Collections/Dictionary.md).
2. **More collections** — [Stack and Queue](docs/Collections/Stack-and-Queue.md), [Set](docs/Collections/Set.md), [SortedSet](docs/Collections/SortedSet.md) and [SortedDictionary](docs/Collections/SortedDictionary.md).
3. **Safer programming** — [Maybe](docs/Primitives/Maybe.md), [Result](docs/Primitives/Result.md), [Tuples](docs/Primitives/Tuples.md) and [KeyValuePair](docs/Primitives/KeyValuePair.md).
4. **Advanced usage** — [Equality and comparison](docs/Guides/Equality-and-Comparison.md), [hash functions](docs/Guides/Hashing.md), [objects](docs/Guides/Working-with-Objects.md), [enumeration](docs/Guides/Enumeration.md), [performance](docs/Guides/Performance.md) and [compiler limitations](docs/Compiler-Limitations.md).

Try the standalone demos for [set operations](tests/SetDemo.twin), [ordering employees](tests/SortedSetDemo.twin) and [dictionary key order](tests/SortedDictionaryDemo.twin).

For objects in Maybe and Result, see the [constructor demo](tests/ObjectDemo.twin).
It distinguishes a missing value from a stored Nothing.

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

## Build and verify

On Windows use Python 3, twinBASIC Beta 1046 or 1063 and a compiled tblaunch 46.1.
Give --ide the directory containing twinBASIC.exe and the projects folder.

~~~powershell
python build.py --ide "C:\path\to\twinBASIC" --launcher "C:\tools\tblaunch.exe"
python tests/run.py --ide "C:\path\to\twinBASIC"
~~~

build.py uses tblaunch to pack the source, unpack the built package into a
fresh consumer project and check compilation. It uses twinBASIC's unattended
build commands for binaries because tblaunch build caused an access violation
with this compiler. The consumer runs on Win32 and Win64 before the package,
editable project and consumer project are copied to out. Edit Generics/Sources
and rebuild to keep changes under version control.

## Origin

Recovered from [TWINSERV](https://www.everythingaccess.com/twinbasic/packages/download?auth=&id=%7B1D8B86A6-14F3-4BC1-A333-511A46219D1F%7D&versionMajor=1&versionMinor=0&versionRevision=0&versionBuild=0)
on 20 December 2026. The published 1.0.0.0 package SHA-256 is
996644C35ADF441C90B652C6748606E4E22B8737E2C4AAC98039E76809713AF3.
The original TupleOf4 declaration omitted T4. The four-item constructor
and properties are retained with that declaration repaired. The example
module and WinDevLibImpl dependency were removed.

MIT licensed. See [package notices](Generics/LICENCE.md).
