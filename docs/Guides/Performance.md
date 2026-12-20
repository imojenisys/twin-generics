# Choosing a traversal and search

When the list stays unchanged, use a counted loop to avoid allocating a snapshot.

~~~vb
Dim i As Long
For i = 1 To names.Count
    Debug.Print names(i)
Next
~~~

Item and Count are constant time. Append is amortised constant time. Inserting or removing near the front shifts the following entries. Remove from the end first when deleting several known positions.

Find scans until the first match. Save the position when you need to use it. Calling Contains and then Find repeats the search.

~~~vb
Dim pos As Long = names.Find("Alice")
If pos <> 0 Then names.Remove pos
~~~

Sort uses a stable merge sort with O(n log n) comparisons and O(n) extra space. Items copies the live entries into a typed array. Direct For Each creates a native Collection snapshot in O(n) time and space, even when you exit on the first match. See [enumeration](Enumeration.md).
