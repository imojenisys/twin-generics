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
of zero and Nothing, rename and snapshot lifetimes. A text-mode hash remains
an optimisation opportunity. Test it against StrComp with vbTextCompare
before replacing the single-chain implementation.
