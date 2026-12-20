# Writing a dictionary hash function

Most callers never need to write one. Start with the [built-in key rules](../Collections/Dictionary.md#comparison-and-cost). If you just want case-insensitive string keys, set `CompareMode = vbTextCompare` before the first insertion.

Suppose a VB6 application imports fixed-width part numbers. A file supplies `"AB-12   "`, but the user types `"AB-12"`. You want those to find the same stock record. Case and leading spaces still matter. This is a reason to supply your own `IKeyRule(Of String)`.

## What happens during a lookup?

A **hash function** takes a key and returns a number. Generics uses a signed Long. The dictionary uses part of that number to select a small group of possible matches, called a **bucket**.

Imagine eight buckets numbered 0 to 7. With the default Long rule, the key 42 has hash 42 and goes into bucket 2 because `42 And 7 = 2`. The key 10 also lands in bucket 2. The dictionary can skip 10 when looking for 42 because their full hashes differ.

Even the full hash can be the same for different keys. That is a **collision**. The rule below gives both `"Aa"` and `"BB"` the hash 2112. The dictionary calls `Equal` to tell them apart.

**Whenever Equal(a, b) returns True, Hash(a) and Hash(b) must be identical.** If you trim spaces only inside Equal, the dictionary can skip the correct entry before Equal ever runs. The symptom might be a missing item or a duplicate that Add should have rejected.

## A rule for padded part numbers

Put the rule in its own source file. The private helper produces the form used for both operations. The dictionary still stores the original spelling.

~~~vb
[COMCreatable(False)]
Public Class PartNumberRule
    Implements IKeyRule(Of String)

    Private Function Canonical(ByVal raw As String) As String
        Return RTrim$(raw)
    End Function

    Public Function Equal(ByVal a As String, ByVal b As String) As Boolean Implements IKeyRule(Of String).Equal
        Return StrComp(Canonical(a), Canonical(b), vbBinaryCompare) = 0
    End Function

    Public Function Hash(ByVal Key As String) As Long Implements IKeyRule(Of String).Hash
        Dim code As String = Canonical(Key)
        Dim h As Long, i As Long, unit As Long
        For i = 1 To Len(code)
            unit = AscW(Mid$(code, i, 1)) And &HFFFF&
            h = (31& * h + unit) Mod 67108859&
        Next
        Return h
    End Function
End Class
~~~

Use the rule when constructing the dictionary.

~~~vb
Dim rule As New PartNumberRule
Dim stock As Dictionary(Of String, Long) = New Dictionary(Of String, Long)(rule)
stock.Add "AB-12   ", 7&
Debug.Print stock("AB-12")
Debug.Print stock.Exists("ab-12")
~~~

The first line of output is 7. The second is False because lowercase letters remain distinct. A custom rule owns both operations, so leave CompareMode alone.

If you control every import and lookup, another option is to trim the input yourself before using an ordinary dictionary. The custom rule puts that responsibility in one place and retains the original key for display.

## Why these arithmetic operations?

* **Read the whole key.** Len alone gives every fixed-width code the same hash. Each step here includes one UTF-16 code unit. The mask converts signed AscW results to the range 0 through 65,535.
* **Make order matter.** Adding the character codes gives `"AB"` and `"BA"` the same sum. Multiplying the running total by 31 before adding the next code gives earlier characters a different weight.
* **Stay within Long.** Mod keeps h between 0 and 67,108,858. Even the largest next intermediate, `31 * 67108858 + 65535`, is 2,080,440,133. It fits below 2,147,483,647. Applying Mod after an overflowing multiplication would be too late.
* **Return the hash, not a bucket number.** The dictionary grows and changes its bucket count. Let it choose the bucket. Negative Long hashes are valid too.

This is one practical example for ordinary lookup. The constants do not guarantee a good distribution for every data set. A hash is unsuitable as a unique record ID or a password storage scheme.

## When the key is an object

The default dictionary already handles object identity. If a customer object also implements a supplier interface, either view of that instance should find the same entry in a dictionary accepting both. Updating its Name or CustomerId does not change its identity.

Avoid using ObjPtr directly as a hash. Different interfaces can expose different addresses for the same instance. Generics explicitly queries [COM's IUnknown identity](https://learn.microsoft.com/en-us/windows/win32/com/rules-for-implementing-queryinterface), mixes the address bits for bucket selection and still uses Is for the final comparison. The dictionary holds a reference to the key. The hash is meaningful only during that object's lifetime.

If two separate objects with the same CustomerId should match, consider a Dictionary(Of Long, Customer) keyed by the ID. The stability warning below applies when a custom rule reads fields of the object.

## How to tell whether a rule is good

**Check correctness first.** Write down pairs of keys that should match and pairs that should differ. Test empty input, padding, case, Unicode and long keys. For every matching pair, check both hashes and retrieve the entry using the other spelling. Equality should be reflexive, symmetric and transitive. A comparison such as "within one unit" fails that last test because 1 matches 2 and 2 matches 3, but 1 does not match 3.

**Check distribution with your data.** For a quick diagnostic, tally `rule.Hash(key) And 255&` for a few thousand distinct keys. This simulates 256 buckets in the current implementation. Include real prefixes, repeated suffixes and sequential IDs. If almost every key uses a handful of buckets, look for information your rule ignores. Multiples of 256, for example, all have the same low eight bits. Time both successful and unsuccessful lookups against the built-in rule when they have the same semantics.

**Keep the rule stable.** An object key based on CustomerId must keep that ID while stored. Remove the entry using the old ID before changing it, then add it again. Avoid relying on the current time, a changing locale or other mutable settings. A rule that always returns 0 fulfils the equality requirement, but every lookup may scan the entire dictionary.

**Be careful with text comparison.** Hashing LCase$(key) alone does not establish compatibility with every locale-sensitive comparison. For example, composed and decomposed accents can compare equal even when the lowercased strings have different code units. From 1.7, Dictionary and Set use StrComp directly in a balanced tree for vbTextCompare. They still enumerate in insertion order. The padded-code rule above deliberately uses binary comparison after removing trailing spaces.

## Try it

Build the project as described in the [README](../../README.md#build-and-verify) and open **out/HashDemo.twinproj**. The [complete example](../../tests/HashDemo.twin) checks padded keys, empty input, both colliding strings, growth and removal. A successful run writes `PASS padded keys and collisions` to demo.txt in the working directory.
