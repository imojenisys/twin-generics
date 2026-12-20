# Generics for twinBASIC

Generics 1.2 adds List(Of T) alongside Maybe, Result and TupleOf1 through
TupleOf7. Import out/Generics.twinpack as a local package. It keeps
the TWINSERV project identity of mansellan's Generics 1.0.0.0.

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

| Member | Behaviour |
| --- | --- |
| Count | Number of entries, including duplicates. |
| Add Item, [Before], [After] | Append by default. Use one named position to insert relative to an existing entry. The second argument is Before. There are no keys. |
| Item(Index), Remove Index | Read, replace or remove at positions 1 through Count. Removal closes the gap. |
| Find(Value), Contains(Value) | First matching position or 0, and Boolean membership. Both use the same equality rule. |
| Clear | Release all entries and storage. The list is reusable. |
| Items() | Independent zero-based typed array of live entries. Empty lists return an unallocated array. Object references are copied, not cloned. |
| Sort | Stable ascending merge sort. Equal entries keep their relative order. |

Invalid positions raise error 9. The optional insertion arguments reserve
&H80000000 for omission. Supplying both positions raises error 5.

### Comparison rules

Strings use vbBinaryCompare. Numbers and dates use their natural order.
False precedes True. Objects compare by identity, including Nothing. Sorting
two or more objects without a sort order raises error 5.

Pass an implementation of IEqual(Of T) as EqualityRule or ICompare(Of T)
as SortOrder to the constructor. Each is optional and independent. Both
methods take two ByVal arguments of type T. Equal returns Boolean. Compare
returns a negative Long, zero or a positive Long for less, equal or greater.
This example orders strings by length while keeping binary equality.

~~~vb
[COMCreatable(False)]
Public Class ByLength
    Implements ICompare(Of String)
    Public Function Compare(ByVal a As String, ByVal b As String) As Long Implements ICompare(Of String).Compare
        Return Len(a) - Len(b)
    End Function
End Class
~~~

~~~vb
Dim rule As New ByLength
Dim labels As List(Of String) = New List(Of String)(SortOrder:=rule)
labels.Add "pear"
labels.Add "fig"
labels.Add "plum"
labels.Sort
Debug.Print labels(1), labels(2), labels(3)  ' fig pear plum
~~~

A comparison callback must not change the list. Such writes raise error 5.
Sort compares positions before reordering entries, so a failed comparison
leaves the order unchanged.

### Iteration and cost

Appending takes amortised constant time. Lookup by position is constant time.
Search, insertion and removal are linear in the worst case. Sort uses
O(n log n) comparisons and O(n) workspace.

For Each takes a fresh Collection snapshot at loop entry, including for
nested loops. Later changes to the list do not affect that traversal.
This costs O(n) time and space before the first item, even on early exit.
Storage is typed. Only the COM enumeration path uses a Collection.
For a stable list, use a counted loop over Item to avoid the copy.

For a typed snapshot, assign Items() to a named array. On Betas 1046 and
1063, looping directly over a temporary object array can retain references
after the procedure returns. Erase the named array when finished and release
the loop variable if it still holds a reference.

~~~vb
Dim view() As String
view = names.Items()
For Each word In view
    Debug.Print word
Next
Erase view
~~~

The tested list types are Boolean, Byte, Integer, Long, Single, Double,
Currency, Date, String and class references. UDTs and arrays as T
are outside this preview's contract.

## Primitives

~~~vb
Dim port As Maybe(Of Long) = Some(Of Long)(0)
Dim fallback As Maybe(Of Long) = None(Of Long)()
Dim n As Long
If port.TryGet(n) Then Debug.Print n
If Not fallback.HasValue Then Debug.Print "No setting"

Dim parsed As Result(Of Long, String) = Success(Of Long, String)(443)
Dim invalid As Result(Of Long, String) = Failure(Of Long, String)("Bad port")
Dim message As String
If parsed.IsSuccess Then Debug.Print parsed.Value
If invalid.TryGetError(message) Then Debug.Print message

Dim pair As TupleOf2(Of String, Long) = New TupleOf2(Of String, Long)("port", 443&)
Debug.Print pair.Item1, pair.Item2
~~~

### Declare the receiving variable explicitly

On Beta 1046 and 1063, an imported generic factory can compile and silently
return default values when the receiving variable uses type inference.
For example, in an otherwise empty consumer, `Dim port = Some(42&)` can
produce zero and a false HasValue. Using `As Any` or writing the factory's
type arguments alone can still leave the result incorrect.

Use `Dim port As Maybe(Of Long) = Some(Of Long)(42&)` and declare both
type arguments on a Result variable, as in the example above. An unrelated
declaration of the same concrete type can mask the problem.

### Reading values

A Maybe is either Some or None.
Zero, False and the empty string can all be present. Nothing is an uninitialised
object reference. Use None to create a valid empty Maybe.

TryGet, TryGetValue and TryGetError return False on the wrong branch and leave
the destination untouched. Direct access raises these errors.

| Expression | Condition | Constant | Number |
| --- | --- | --- | --- |
| Maybe.Value | None | MissingValue | vbObjectError + 1001 |
| Result.Value | Failure | FailedResult | vbObjectError + 1002 |
| Result.ErrorValue | Success | SuccessfulResult | vbObjectError + 1003 |

Maybe and Result target Boolean, Byte, Integer, Long, Single, Double,
Currency, Date and String. Object payloads, nested primitives, arrays and
user-defined types are outside the tested contract. This restriction applies to Maybe and Result.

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
