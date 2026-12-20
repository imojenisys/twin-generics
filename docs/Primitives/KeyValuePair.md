# KeyValuePair(Of K, V)

A pair associates one key with one value. It can stand alone, for example
as the return type of a function that finds the highest score.

~~~vb
Dim winner As KeyValuePair(Of String, Long) = New KeyValuePair(Of String, Long)("Ada", 42&)
Debug.Print winner.Key, winner.Value
~~~

Key and Value are read-only. To change a dictionary entry, assign to the
dictionary using the key. An existing pair continues to expose the earlier
value. For object members this is a shallow snapshot. The object stays
alive while a pair references it, and its fields can still change.

Use [Dictionary](../Collections/Dictionary.md) directly in For Each to
receive pairs. Use Keys() for keys alone or Items() for values alone.
When keeping a Pairs() snapshot of your own, assign it to a named typed
array and Erase it when finished. Release any pair still held separately.
