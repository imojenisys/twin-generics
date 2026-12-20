# Lists of objects

A list stores references. This example uses a class named Entry with a public Long field called Id.

~~~vb
Dim entries As New List(Of Entry)
Dim a As New Entry
Dim b As New Entry
a.Id = 7
b.Id = 7
entries.Add a
Debug.Print entries.Contains(b)  ' False
Set entries(1) = b
Debug.Print entries.Contains(b)  ' True
~~~

The default test is identity, even if the objects expose equal fields. Nothing is also a valid entry. Use Set for replacement. Supply an [ordering rule](Equality-and-Comparison.md) before sorting two or more objects.

Remove and Clear release the affected list references. A snapshot, a loop variable or another variable may still own the object. [Enumeration](Enumeration.md) explains when to release snapshots. These object semantics apply to List. Maybe and Result currently target scalar values and strings.
