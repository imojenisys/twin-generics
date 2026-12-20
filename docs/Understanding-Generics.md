# From VB6 Collection to List(Of T)

In a VB6 Collection the caller often knows what each item ought to be. With a generic list you write that choice once. In `List(Of String)`, every occurrence of the type parameter T in the list's API means String. Item returns a String, Find takes a String, and Items returns a String array. Ordinary BASIC conversions can still occur at the call site.

~~~vb
Dim ids As New List(Of Long)
ids.Add 42&
Dim first As Long = ids(1)
~~~

Use [Dictionary](Collections/Dictionary.md) when you need typed keys and values. Choose [List](Collections/List.md) for ordered values, replacement by position, value search or stable sorting. The second argument of Add is Before. Name it to make its purpose obvious.

Other type parameters describe different roles. In [Result(Of Long, String)](Primitives/Result.md) Long is the success value and String explains a failure. In [TupleOf2(Of Long, String)](Primitives/Tuples.md) both values are present together.

Declare each receiving variable explicitly. See [compiler limitations](Compiler-Limitations.md) for an imported-factory pitfall.
