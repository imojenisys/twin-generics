# Imported package tests

Run python build.py --ide "C:\path\to\twinBASIC" from the repository root.
The consumer, list, dictionary, order, set, sorted set, sorted dictionary, typed collection and hardening test modules run together against the exported twinPack.
ListDemo, DictionaryDemo, HashDemo, OrderDemo, SetDemo, SortedSetDemo, SortedDictionaryDemo, TypedCollectionDemo and ObjectDemo each check an example in isolation.
The identity tests cover two interfaces on the same object and use the Windows Scripting.Dictionary COM component for late-bound keys.
Use --output to keep builds from different compilers in separate directories.

## Cross-collection checks for 1.7

The hardening module uses Entry's throwing default property and Account's two
COM interfaces to check object identity and release. It exercises all tuple
arities, inactive constructor arguments, stored Nothing and errors from
wrong-side access. ObjectDemo runs separately so unrelated concrete type
declarations cannot mask resolution problems.

| Family | Contract checked |
| --- | --- |
| Maybe and Result | A missed Try call preserves its destination. Direct access raises the documented error for the inactive side. |
| List and TypedCollection | One-based positions, zero-based populated Items. TypedCollection keeps native key behaviour. |
| Dictionary and SortedDictionary | Exists and TryGet by key, duplicate error 457, missing error 32811, RemoveAll and pair snapshots. |
| Set and SortedSet | Boolean Add and Remove, Contains, Clear and independent algebra results. |
| Stack and Queue | Removal-order snapshots, unchanged destinations on misses and error 9 for empty direct access. |

A missing object sort order raises 5 for a multi-item list or sorted set
snapshot. The recovery tests immediately clear storage to detect a stale
ByRef array lock. Additional cases cover failed comparison callbacks,
Date keys, Currency values, a Boolean stack and a Byte queue.

## TypedCollection migration checks

The imported consumer compares TypedCollection with native Collection for mixed
keys, insertion, key snapshots, removal and errors. It also exercises free slot
reuse, a failed insertion after removal, object lifetimes, snapshot enumeration
and the difference between a missing entry and a stored Nothing.

For a negative compile check, replace MainModule in a copy of
TypedCollectionDemo.twinproj with the following code. On Betas 1046 and 1063
the Add call must fail with TB5001 on Win32 and Win64. This example is kept
out of the runnable demo so a successful build always produces a usable project.

~~~vb
[COMCreatable(False)]
Public Class Customer
    Public Id As Long
End Class

Module MainModule
    Public Sub Main()
        Dim customers As New TypedCollection(Of Customer)
        customers.Add "not an object"
    End Sub
End Module
~~~

# Generic compiler probes

Each .twin file in probes stands alone so a failing case can be shared without installing
the library. Run from the repository root with Python 3.12 on Windows.

    python tests/run.py --ide "C:\path\to\twinBASIC"

The directory must contain twinBASIC.exe and its console project template.
You can also set TWINBASIC_HOME. Use --bits 32 or --bits 64 to limit the run.
The runner embeds each source in a temporary copy of the Beta 1046 template,
builds an executable and checks its result. A template change may require an
update to the runner.

Both probes passed on Beta 1046 for Win32 and Win64.

- specializations.twin interleaves 1,000 additions to each of two differently
  typed lists and checks every value through the default member.
- nested.twin reuses a single generic pair variable for 1,000 additions by
  reference. Reading back every pair checks that earlier copies survived
  mutation and array growth, including the managed String field.

These tests compile the types and their consumers together. They do not
establish package import behaviour, object ownership or type inference.

## Primitive representations

The classes probe uses provisional constructors to isolate compiler behaviour.
It passed on Win32 and Win64 with Beta 1046. The actual v1.1 public API is
exercised by consumer.twin through build.py, including the Maybe name and
the four factory functions.

The files in experiments are deliberately excluded from run.py. Use
any one as the entire MainModule.twin in a fresh standard console project.
On Beta 1046 Win64, values.twin (ByRef) and byval.twin (ByVal) both gave
TB5001 at the generic helper calls, even with explicit type arguments.
The compiler reported that it could not coerce OptionalValue to OptionalValue,
or Result to Result. Storing a generic UDT in an array works inside a generic
class in nested.twin. TB5001.twin reproduces the error on line 10.

## Maintaining shared key routines

Set uses typed storage directly. A packaged Dictionary(Of T, Boolean) field
in a generic wrapper compiled but lost entries in an isolated consumer on
Beta 1063 Win64. Edit the marked key routines in Dictionary.twin and run
`python sync_keys.py` to update the corresponding section in Set.twin.
The build rejects stale or missing sections. Both files ship in the pack.

The same script copies the marked default comparisons from List to both
set classes and the marked algebra methods from Set to SortedSet. Edit the
source blocks and run `python sync_keys.py` before building. The sorted
tests exercise callback errors, monotone insertions, mixed deletion order,
slot reuse, comparison count bounds and object release.
