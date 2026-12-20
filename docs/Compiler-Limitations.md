# Compiler and package boundaries

The 1.7 preview targets Betas 1046 and 1063 on Win32 and Win64.

* Use [TypedCollection](Collections/TypedCollection.md). The compiler can silently ignore type arguments on a non-generic class such as Collection ([issue #2579](https://github.com/twinbasic/twinbasic/issues/2579)).
* Declare the receiving variable for an imported generic factory, for example `Dim count As Maybe(Of Long) = Some(Of Long)(42&)`. An inferred local can silently receive zero and HasValue False. Explicit factory arguments alone may still fail. A separate declaration of the same concrete type can mask the problem.
* Use a named object array for [typed iteration](Guides/Enumeration.md). In the probes, objects in a temporary array returned directly to For Each survived beyond the procedure, including on normal completion.
* Dictionary and KeyValuePair have been tested with String, Long, class and interface references. Dictionary and Set use a balanced index for vbTextCompare strings in 1.7.
* List supports Boolean, Byte, Integer, Long, Single, Double, Currency, Date, String and class references. Maybe and Result support those scalars and strings plus explicitly constructed class and interface payloads. Use the [object constructors](Guides/Working-with-Objects.md) for types defined in your project. Imported factories such as `Some(Of Entry)(a)` and `Success(Of Entry, String)(a)` can report TB5079 even with a typed receiving variable. Declaring the type explicitly on both sides of `New` avoids the failing factory path. UDTs and arrays as type arguments are outside the tested contract.
* Use the typed comparison interfaces for generic lists. The generic delegate syntax tried on these builds failed to compile.

The [package tests](../tests/README.md) run separately from exploratory compiler probes. Check the package version first when an example uses a missing member.
