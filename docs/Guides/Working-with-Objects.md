# Working with object references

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

Remove and Clear release the affected list references. A snapshot, a loop variable or another variable may still own the object. [Enumeration](Enumeration.md) explains when to release snapshots.

## Object references in primitives

Declare the receiving type explicitly. Use the constructors when a type argument
is a class or interface from your project. Imported generic factories can
produce TB5079 for these types on Betas 1046 and 1063.

~~~vb
Dim person As Customer, found As Customer
Set person = New Customer
Dim saved As Maybe(Of Customer) = New Maybe(Of Customer)(True, person)
Dim absent As Maybe(Of Customer) = New Maybe(Of Customer)(False, Nothing)
Dim cleared As Maybe(Of Customer) = New Maybe(Of Customer)(True, Nothing)
Dim reply As Result(Of Customer, String) = New Result(Of Customer, String)(True, person, "")
If saved.TryGet(found) Then Debug.Print found Is person
If Not absent.TryGet(found) Then Debug.Print found Is person
If cleared.TryGet(found) Then Debug.Print found Is Nothing
Set found = reply.Value
~~~

Here Customer is a class in your project. The three checks print True.
An absent Maybe leaves found untouched. A present Nothing clears it.
Result retains only the selected side. Use Set to read an object property
and pass the destination directly to TryGetValue or TryGetError.
Tuples retain references in the same way. No object is cloned.

See the [runnable example](../../tests/ObjectDemo.twin).
