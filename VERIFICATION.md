# What the checks cover

The reference is the unmodified [CPython v3.14.0 module](https://github.com/python/cpython/blob/v3.14.0/Lib/difflib.py). The shipped package imports no standard-library diff implementation. The behavior target stays fixed even on 3.13 and 3.15.

## Test matrix

The native Linux x86-64 builder checks the wheels in fresh virtual environments. The two columns represent the number of matching behavior probes.

| CPython | Regular | Free-threaded | Installation |
|---|---:|---:|---|
| 3.13.11 | 595/595 | 595/595 | cp313 and cp313t |
| 3.14.2 | 595/595 | 595/595 | cp314 and cp314t |
| 3.14.11 | 595/595 | 595/595 | Unchanged 3.14.2 wheels |
| 3.15.3 | 595/595 | 595/595 | cp315 and cp315t |

Each configuration also passed 38 upstream tests and 75 doctest examples, including the upstream HTML comparison. The installer rejected 3.14.0 and 3.14.1 in offline dry runs. The extension preserved the initial GIL mode. The [catalogue](tests/compat/catalogue.md) contains 633 unique IDs. The 38 PERF scenarios are measured separately in [difflib-benchmarks](https://github.com/chigwell/difflib-benchmarks).

The harness records typed results, generator events and exception class and phase. System message text is compared separately. MATCH-024 and SCORE-022 differ in comparison wording, BYTE-016 includes a process-specific memory address, and HTML-055 differs in recursion diagnostics. On 3.13 the unhashable-object messages in SEQ-019, SEQ-020 and SCORE-039 also vary. These differences remain visible as `message_drift` in the JSON reports. Each CI run archives its own evidence.

On 3.14 there is an additional check over every pair of binary strings of length zero to six, both with and without a junk predicate. It performs 32,258 comparisons and 2,048 randomized ranking checks in four threads. Further tests exercise dense integer positions, mixed numeric equality, mutated caches, lazy loading, binary patch snapshots and HTML. The installed wheel is checked outside its source directory. The native consumer exercises the public crate separately.

## Reproduction

Use the source build prerequisites from the [README](README.md) and set `ORACLE` to the absolute path of CPython 3.14.0. Set `PYTHON` to the supported target interpreter. Use a different directory under `dist` when retesting an existing ABI.

```sh
mkdir -p .build/lib/test
for file in difflib.py test/test_difflib.py test/test_difflib_expect.html; do
  curl -fsSL "https://raw.githubusercontent.com/python/cpython/v3.14.0/Lib/$file" -o ".build/lib/$file"
done
"$ORACLE" -B tests/upstream/test_harness.py
"$ORACLE" -B tests/upstream/run.py --control --module difflib --lib .build/lib
"$ORACLE" -B tests/compat/run.py --capture .build/observations.json
export MODE=release
bash tools/build.sh
"$PYTHON" -B tools/wheels.py --out dist/test --lib .build/lib \
  --baseline .build/observations.json --report .build/compat.json
bash tools/native.sh
```

The [test instructions](tests/compat/README.md) explain how to filter cases and how the oracle snapshot is pinned. Input examples and scripts are part of the snapshot identity. The upstream harness checks source digests and includes negative controls.

## Contracts and the runtime boundary

Run `bazel build --lockfile_mode=error //verify:all //:rattlex_difflib` from the package root. Both targets passed on the native builder using Bazel 9.3.1 and Rattlex v0.0.2. The smaller target shares [kernel.rt](src/kernel.rt) with the production source through a symlink. The AnTT proof modules use the standard automatic tactic. Three total functions have explicit postconditions.

| Function | Property for all arguments |
|---|---|
| `popular` | The enabled flag, minimum B length of 200 and strict occurrence threshold agree with the rule in the specification. |
| `better` | Greater size wins, then the smaller A index, then the smaller B index. |
| `adjoining` | The subtraction-based guard is equivalent to both end coordinates meeting the next block's starts, including overflow safety. |

These are local properties. They do not establish completeness of the position chains, optimality of the search, correctness of ranking, formatting, callback order, allocator behavior or equivalence of the optimized machine code. The shared images and smoke executable use the compiler's runtime-only linking path. Tests check those exact binaries. The public crate, the independent proof target and the optimized images have separate build steps. The new position buffers and format shortcuts in 0.1.1 use differential tests. They have no new end-to-end theorem.

## Operational limits

* The word interface uses unsigned 32-bit lengths and handles strings by code point. It is for trusted callers supplying valid buffers. Python objects remain on the interpreter side. Rich comparisons for tied arbitrary objects still use Python ordering.
* A native `Index` can be reused with many A sequences. The Python wrapper caches tokens, blocks and opcodes but rebuilds native search state for a new search. Inspection and mutation of undocumented cache fields may diverge from CPython. Avoid changing input sequences in place during a comparison or sharing a mutable matcher among threads.
* The adapter materializes tokens for arbitrary sequences and buffers some line and HTML results. Objects with side effects during hashing, equality, slicing or mutation may observe different call sequences. Fully lazy streaming and interrupt delivery inside long native loops remain open.
* In local x86-64 Docker emulation of the initial build, eight parallel calls under a 1 GiB address-space limit triggered SIGTRAP in the isolated PERF-036 process. The same test passed twice with 2 GiB and on the native builder at 1 GiB. This concerns virtual address space, distinct from peak RSS. Native allocation failure may terminate a worker. Use bounded subprocesses for adversarial inputs.
* The supplied tests and finite enumeration cannot prove parity for all user objects or absence of races and leaks. No full native memory-safety or sanitizer certification is claimed.
