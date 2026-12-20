# Equality and ordering

For dictionary keys, see [Writing a dictionary hash function](Hashing.md).

Find and Contains use IEqual(Of T). Sort uses ICompare(Of T). You can pass either rule to the List constructor, both, or neither. A rule object stays with its list across Clear.

To match names without regard to case, add this class to the project.

~~~vb
[COMCreatable(False)]
Public Class SameText
    Implements IEqual(Of String)
    Public Function Equal(ByVal a As String, ByVal b As String) As Boolean Implements IEqual(Of String).Equal
        Return StrComp(a, b, vbTextCompare) = 0
    End Function
End Class
~~~

Then use it in a procedure.

~~~vb
Dim rule As New SameText
Dim names As List(Of String) = New List(Of String)(EqualityRule:=rule)
names.Add "Ada"
Debug.Print names.Find("ada")  ' 1
~~~

An ordinary list returns 0 for that search. The custom rule leaves sorting binary. Conversely the [length ordering example](../Collections/List.md#comparison-rules) puts pear and plum in the same ordering group while keeping them distinct in a search.

Use consistent rules. Compare must return zero for equivalent items, a negative Long when the first comes earlier and a positive Long when it comes later. Avoid subtracting arbitrary Long values because the difference can overflow. Avoid modifying the list from a rule. That raises error 5.
