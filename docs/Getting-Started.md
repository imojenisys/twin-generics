# Getting started

For the 1.7 preview, use the local Generics.twinpack produced by [the build](../README.md#build-and-verify). The older TWINSERV 1.0 package contains only tuples. The preview uses the same project ID, so use one version in a project at a time.

Already using Collection? Open **out/TypedCollectionDemo.twinproj** and follow the [migration guide](Collections/TypedCollection.md). The [demo](../tests/TypedCollectionDemo.twin) mixes keyed and unkeyed entries. It prints `Jo Ada Sam | Ada Jo | Jo`. The last Jo shows that a missed TryGet leaves the destination unchanged.

Open **out/ListDemo.twinproj** in twinBASIC to run a complete example with the package already embedded. The [demo source](../tests/ListDemo.twin) shows both ordinary sorting and ordering by string length. It writes `Ada,Alice,fig,pear,plum` to demo.txt in the working directory.

Open **out/DictionaryDemo.twinproj** for [pair enumeration](../tests/DictionaryDemo.twin). The demo writes `Alice=10 Bob=20` to demo.txt.

Open **out/SortedDictionaryDemo.twinproj** for [a dictionary in key order](Collections/SortedDictionary.md). Names arrive as Jo, Sam and Ada. The demo writes `Ada=30 Jo=10 Sam=20`.

Open **out/OrderDemo.twinproj** to compare [Stack and Queue](Collections/Stack-and-Queue.md). The example writes `second first` to demo.txt.

Open **out/SetDemo.twinproj** for [Set](Collections/Set.md). Its union example writes `Ada Jo Sam` to demo.txt.

Open **out/SortedSetDemo.twinproj** to compare three ways of [ordering employees](Collections/SortedSet.md). The result is `17 63 42 | 17 63 | 17 42 63`.

Open **out/ObjectDemo.twinproj** for [objects in Maybe and Result](Guides/Working-with-Objects.md). The [source](../tests/ObjectDemo.twin) shows how a missing entry keeps an existing reference and a stored Nothing clears it.

In your own project, add the local twinPack as a package reference. Put this inside a procedure and run it.

~~~vb
Dim names As New List(Of String)
names.Add "Ada"
names.Add "Alice"
Debug.Print names.Count, names(1)
~~~

Expect 2 and Ada. If List is unknown, check the referenced package version. If you are coming from VB6, start with [how type arguments work](Understanding-Generics.md), then try [List](Collections/List.md).
