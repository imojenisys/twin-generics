# Distinguishing zero from absence

A saved volume of zero means muted. A missing volume means use the default. Reserving zero as a sentinel loses that distinction.

~~~vb
Dim volume As Maybe(Of Long) = Some(Of Long)(0&)
Dim level As Long = 50
If volume.TryGet(level) Then Debug.Print "Saved setting"
Debug.Print level
~~~

This prints 0. Replace the initializer with `None(Of Long)()` and level stays 50. TryGet returns False and leaves its destination unchanged when empty.

HasValue tells you whether Value is available. Reading Value from None raises MissingValue (vbObjectError + 1001). Nothing denotes an uninitialised object reference, so use None to create a usable empty Maybe. See [supported types](../Compiler-Limitations.md).

## Stored Nothing and an absent entry

For a class named Customer, `New Maybe(Of Customer)(False, Nothing)` means
absent. TryGet returns False and keeps the old destination. With
`New Maybe(Of Customer)(True, Nothing)`, TryGet returns True and clears
the destination. A Maybe variable that is itself Nothing has no instance
to call. See the [object example](../Guides/Working-with-Objects.md).
