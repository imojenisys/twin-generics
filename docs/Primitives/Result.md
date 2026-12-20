# Returning a reason for failure

Use Result when the caller can act on a failed operation. For example a port validator can return the accepted number or a message for the user.

~~~vb
Public Function CheckPort(ByVal port As Long) As Result(Of Long, String)
    If port < 1 Or port > 65535 Then
        Return Failure(Of Long, String)("Choose a port from 1 to 65535")
    End If
    Return Success(Of Long, String)(port)
End Function
~~~

Inside the calling procedure, declare both type arguments on the receiving variable.

~~~vb
Dim checked As Result(Of Long, String) = CheckPort(443&)
Dim message As String
If checked.TryGetError(message) Then
    Debug.Print message
Else
    Debug.Print checked.Value
End If
~~~

TryGetValue and TryGetError leave the destination untouched when returning False. IsSuccess selects the valid property. Value on a failure raises FailedResult (vbObjectError + 1002). ErrorValue on success raises SuccessfulResult (vbObjectError + 1003). See [supported types](../Compiler-Limitations.md).

## Object payloads

For project-defined types use the constructor. For example,
`New Result(Of Customer, String)(True, person, "")` retains person.
`New Result(Of Customer, String)(False, Nothing, "offline")` retains
only the reason. Either side can hold a reference, including Nothing.
IsSuccess selects the side even when its reference is Nothing.
See the [object example](../Guides/Working-with-Objects.md).
