# Dictionary implementation notes

See the [1.3 API guide](../Collections/Dictionary.md) for the contract.
The dictionary follows Scripting.Dictionary member names. Direct enumeration
yields pairs, missing reads raise 32811 and string keys default to binary.

Dense parallel arrays preserve insertion order. Buckets hold one-based
positions and zero terminates a chain. Growth doubles capacity and rebuilds
the chains from cached hashes without calling user code. Removal compacts
entries, releases both trailing references and rebuilds the chains.
The snapshot paths allocate pairs independently of the hash table.

The initial collision probes forced negative constant hashes. The package
tests cover growth, collisions, removal, errors from a custom rule, lookup
of zero and Nothing, rename and snapshot lifetimes.

## Text comparison in 1.7

Dictionary and Set use the same private AVL index for vbTextCompare.
StrComp decides both direction and equality. Case conversion can leave
equivalent strings with different code units. A hash of those units could
send a matching query to the wrong bucket.

The tree stores slot numbers. The original arrays still determine the
order of Keys, Items, Pairs and enumeration. A miss records the path for
insertion. Growth preserves all slot numbers. Lookup and insertion take
O(log n) comparisons, with O(n) copying on capacity growth. Removal and
renaming to a distinct key rebuild the tree from an in-order traversal
in O(n) time and temporary space. Equivalent renames keep the same node.
The comparison locale must remain stable while keys are stored.

Binary comparison and custom IKeyRule implementations retain hash buckets.

## Object key identity

Equal object keys must hash alike across COM interfaces. Assigning to
stdole.IUnknown does not by itself guarantee a canonical pointer in the
tested builds. Explicitly query IID_IUnknown through vbaCastObj. A local
reference owns the result until the hash has been computed. The table
retains only the key reference and a Long hash. Nothing hashes to zero.
The comparison still uses Is, including in the event of a hash collision.

The implementation relies on the [COM identity rule](https://learn.microsoft.com/en-us/windows/win32/com/rules-for-implementing-queryinterface).
It folds high address bits and mixes low bits because aligned allocations
otherwise leave many buckets unused. Distribution depends on the allocator.

To check distribution, instrument a temporary copy of Locate to count each
entry visited by its default lookup loop. Reset the counter just before the
second 256-entry loop in TestIdentity and read it immediately afterwards.
These successful lookups cross from ICustomer to ISupplier. With a constant
hash the expected count is 256 * 257 / 2 = 32,896. One Beta 1063 run with
the identity hash visited 279 entries on Win32 and 303 on Win64. This
measures chain lengths only. Treat those observations as examples, not
fixed thresholds or execution time measurements.
