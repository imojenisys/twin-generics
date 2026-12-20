# Generics for twinBASIC

Generics 1.1 adds read-only Maybe and Result classes to the original TupleOf1
through TupleOf7. Import out/Generics.twinpack as a local package. It keeps
the TWINSERV project identity of mansellan's Generics 1.0.0.0.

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

The first release targets Boolean, Byte, Integer, Long, Single, Double,
Currency, Date and String. Object payloads, nested primitives, arrays and
user-defined types are outside the tested contract. Object support needs
reference lifetime tests before it can be promised.

## Build and verify

On Windows use Python 3, twinBASIC Beta 1046 and a compiled tblaunch 46.1.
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
