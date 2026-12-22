# Differential tests and wheel verification

Run from the library repository root. The controller uses only Python's standard library. Install the candidate in the Python environment running the controller, or expose its package directory with PYTHONPATH. The oracle runs in a separate process with user import paths and site initialization disabled.

## Running the catalogue

~~~sh
python tests/compat/run.py --list
python tests/compat/run.py --oracle /path/to/cpython-3.14.0/bin/python3 \
  --only MATCH-004,JUNK-038,SEQ-030,SEQ-031,UNI-017,UNI-018 \
  --report smoke.json
python tests/compat/run.py --oracle /path/to/cpython-3.14.0/bin/python3 --report compatibility.json
~~~

The [catalogue](catalogue.md) is checked for the exact 633 unique IDs in 17 suites. The 595 behavioral probes run here. The other 38 IDs are workload references in [difflib-benchmarks](https://github.com/chigwell/difflib-benchmarks). No performance measurement counts towards the behavioral pass rate. The GOLD and FRAG inputs are read directly from the supplied examples. Their expected output is always obtained from CPython 3.14.0, including where the old 3.12 samples disagree.

Use an oracle snapshot to test multiple wheels or transfer observations between hosts. Capture checks the interpreter version and the SHA-256 of the tagged difflib.py. A snapshot is bound to the seed, catalogue and test code. Recreate it after changes. Do not accept snapshots from untrusted sources.

**Filtering Unicode cases.** Always request the entire UNI group when reusing a complete snapshot. Its cases share a worker, and generated HtmlDiff prefixes depend on preceding cases. For a single UNI ID, use the live oracle or capture a new snapshot with exactly the same --only selection on both sides. The separate HTML suite isolates each case in a fresh process.

~~~sh
mkdir -p .build
docker run --rm --network none --read-only --memory 1g \
  -v "$PWD/tests:/checks:ro" -v "$PWD/.build:/results" \
  python:3.14.0 python -B /checks/compat/run.py --capture /results/oracle.json
python tests/compat/run.py --baseline .build/oracle.json --report .build/compat.json
~~~

The **control** below compares the local standard library to that snapshot. Omitting the baseline with --control also allows a quick local self-check. A successful control says nothing about the candidate.

~~~sh
python tests/compat/run.py --control --module difflib --baseline .build/oracle.json
python tests/upstream/run.py --module difflib --control --lib /path/to/cpython-3.14.0/Lib
~~~

## Reading results

- **match** indicates equality of the recorded call and iteration events. Integers, booleans, exact float bytes, tuples, Match records, bytes, surrogates, ordering and partial output are kept distinct. Message changes are separate diagnostics because they can vary by runtime. Probe exceptions include their original arguments.
- **fail** means a behavioral mismatch. **difference** identifies a characterization mismatch, including undocumented bounds and cache details. Review these explicitly. **error** means a probe or worker did not complete. **blocked** means a prerequisite is missing. Errors, blocked probes and behavioral failures produce a nonzero exit.
- Workers have a configurable time limit per group. HTML examples use fresh processes. The invalid wrap width has a five-second ceiling. A crash invalidates the entire affected batch. Repeat with --only for an individual case. Run candidates in a memory-limited container, including when consuming a saved snapshot.
- Reports store version information, hashes, seed and failing traces. For random cases repeat with --seed and --only. Preserve the original failure, manually shrink the relevant values or action list, verify the difference against the tag, then add the reduced regression alongside the catalogue. The harness does not automatically minimize failures.
- MATCH-016 checks all 1,046,529 pairs of bounded windows of binary strings up to length five by independent longest-first enumeration. FUZZ-024 runs with the debug Python allocator. FUZZ-025 injects MemoryError at Python object and callback boundaries. FUZZ-026 runs on the current ABI. These probes do not establish native sanitizer coverage, native allocator fault injection or multi-ABI coverage on their own. Keep separate evidence for the instrumented native build and all Python targets.

## Upstream verification

~~~sh
python tests/upstream/run.py --lib /path/to/cpython-3.14.0/Lib
~~~

Only three files are needed. Their SHA-256 values are pinned in [the upstream runner](../upstream/run.py).

- [Lib/difflib.py](https://github.com/python/cpython/blob/v3.14.0/Lib/difflib.py)
- [Lib/test/test_difflib.py](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib.py)
- [Lib/test/test_difflib_expect.html](https://github.com/python/cpython/blob/v3.14.0/Lib/test/test_difflib_expect.html)

The runner changes module imports only for the pinned test file. Its standard-library import resolves to the candidate, and the fixture helper points to the verified HTML file. The 38 original methods run unmodified. All 75 examples come from the tagged source with globals bound to the candidate exports. A missing test or example fails the run. CPython materials remain under their [upstream license](https://github.com/python/cpython/blob/v3.14.0/LICENSE).

## Building the wheel matrix

The Linux x86-64-v3 workflow checks the AnTT target and records the oracle once. Then it builds one wheel per interpreter ABI, both conventional and free-threaded for CPython 3.13, 3.14 starting at 3.14.2 and 3.15. The 3.14 wheels are checked again with the current maintenance release. The package metadata excludes 3.14.0 and 3.14.1. The initial wheel tag is linux_x86_64. It makes no manylinux or minimum glibc guarantee. The CPU baseline cannot be inferred from the wheel tag.

~~~sh
export RX_ROOT="$PWD/../rattlex/rattlex"
export PYTHON=/absolute/path/to/supported/python
MODE=release bash tools/build.sh
"$PYTHON" -B tools/wheels.py --out dist \
  --baseline .build/oracle.json --lib /path/to/cpython-3.14.0/Lib \
  --report .build/candidate.json
~~~

The [packager](../../tools/wheels.py) selects only the matching extension suffix, includes the Python sources and writes a hash manifest inside the wheel. It checks an offline install in a fresh environment, confirms the installed binary hash, GIL mode, tie-break and popularity threshold. Passing --baseline and --lib enables both full checks before the wheel reaches the output directory. Use --check-only to verify the existing wheel instead of replacing it. On free-threaded builds the installed extension must leave the GIL disabled. Pin the build compiler and supported CPython releases before distribution.

The [workflow](../../.github/workflows/ci.yml) uploads the wheels and native library as difflib-linux-x86_64 with SHA256SUMS only after all checks succeed. Benchmark runs use this artifact by successful main build ID. The package workflow does not publish releases.
