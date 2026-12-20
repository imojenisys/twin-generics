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
