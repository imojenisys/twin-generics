# Returning several values

Use a tuple to pass a small fixed group of values together. The number in TupleOf2 tells you how many type arguments and constructor arguments to supply.

~~~vb
Dim setting As TupleOf2(Of String, Long) = New TupleOf2(Of String, Long)("port", 443&)
Debug.Print setting.Item1, setting.Item2
~~~

Item1 is a String and Item2 is a Long. Both properties are read-only. TupleOf1 through TupleOf7 follow the same convention. Version 1.1 restored the fourth type parameter of TupleOf4.

If your callers need to remember what several positions mean, a named class can make that clearer. If only one of the two values should be present, see [Result](Result.md).

Each item can also hold an object reference, including Nothing. A tuple
retains its references without calling default members. Read an object
with Set. Read-only properties prevent replacing the reference, while
the object itself can still change.
