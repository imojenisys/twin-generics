# Generics performance experiments

Run on Windows with the same twinBASIC installation and tblaunch as the package tests. Build the package first. The timing project references the installed Microsoft Scripting Runtime. No external benchmark framework is required.

~~~powershell
python build.py --ide C:\tools\twinBASIC
python benchmarks/run.py --ide C:\tools\twinBASIC
~~~

Use --package to point to a directory of verified build outputs, --mode size or --mode runtime for a subset, and --bits 32 or --bits 64 for a single target. Run one compiler at a time. The default builds both architectures. Only independent size builds run concurrently. Use --jobs 1 to build those serially too.

The runner creates an isolated folder under out and prints its path. It exports the embedded package from ListDemo, checks its sources against this checkout and records tool and package hashes in environment.json. The generated Bench.twinproj files can be inspected in the IDE.

## Runtime

Runtime.twin uses QueryPerformanceCounter around entire batches. Input generation, array copies for lookup keys, output, checksum checks and destruction of the completed containers occur outside the timed sections. Construction is included in fill and insertion. Input keys are ASCII account codes with six decimal digits, in a deterministic permutation. The sum checks detect lost values and the ordered report checks every key's position.

One warm-up pass is discarded. Seven measured passes run in the same process, rotating the starting implementation among the five sequence or key cases. The text Set and sorted dictionary run last. These are warm microbenchmarks on a shared machine. Small differences can be noise. Each raw.csv holds microseconds for a complete batch. summary.csv reports the median and range per case. Run python benchmarks/summarise.py PATH_TO_RUN to validate and regenerate it.

| Task | Work in one sample |
| --- | --- |
| fill, scan | Store shuffled Longs, then sum in index order. Compare preallocated and doubling dynamic arrays, List, native Collection and TypedCollection. |
| binary-add, binary-read | Insert binary String keys with Long values, then read all hits in reverse insertion order. Compare both collections, Generics.Dictionary, early-bound Scripting.Dictionary and late-bound CreateObject. |
| text-add, text-read | Insert lowercase keys and read uppercase equivalents. Same implementations plus Set.Contains (all hits) and SortedDictionary with an ICompare using StrComp and vbTextCompare. |
| unique, membership | Insert distinct Longs then test a 50/50 mix of hits and misses. Compare Set with early-bound Scripting.Dictionary holding True. |
| map-fill, report, end-to-end | Build a Long-to-Long map and produce one ordered report. Compare SortedDictionary.Pairs with Dictionary.Keys copied to a List, sorted and looked up. End-to-end measures both phases together. |

Text batches use 256, 1,024 and 4,096 keys. Other batches use 4,096 and 16,384. The text tree demonstrates an alternative for this workload. Key ordering and iteration contracts differ across these types.

## Executable size

sizes.csv records whole executable bytes. size-steps.csv shows adjacent deltas. Each size project runs and verifies its count. The first two projects have identical code with and without the package reference. Subsequent projects construct, add to and read Count from List(Of Long), then cumulatively add Double, String and Collection. The repeat controls emit the same number of call sites with only Long.

Deltas include caller code, type-specific operations, linked dependencies and PE alignment. In particular the last step constructs a Collection object. The results describe these exact programs and compiler settings. They cannot establish how the compiler implements generics or predict an exact cost for an arbitrary application.
