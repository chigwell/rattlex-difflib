# rattlex-difflib

Sequence matching and text differences in [Rattlex](https://github.com/chigwell/rattlex), with a CPython extension. The compatibility target is [CPython 3.14.0](https://github.com/python/cpython/blob/v3.14.0/Lib/difflib.py) across all supported interpreters. This repository contains the 0.1.0 release candidate. Installation uses a built wheel or a source checkout.

```python
import rattlex_difflib as difflib

matcher = difflib.SequenceMatcher(None, "abXYcd", "cdZZab")
assert matcher.find_longest_match() == difflib.Match(0, 4, 2)
assert matcher.ratio() == 1 / 3

before = ["name = 'a'\n", "count = 1\n"]
after = ["name = 'a'\n", "count = 2\n"]
print("".join(difflib.unified_diff(before, after, "before", "after")), end="")
```

## Install a Python wheel

Use Linux on an x86-64-v3 CPU with CPython 3.13, 3.14.2 or later in the 3.14 line, or 3.15. The build produces separate regular and free-threaded wheels. The current platform tag is `linux_x86_64`. The wheel tag cannot enforce the v3 CPU requirement. The native builder uses glibc 2.39. A minimum glibc version and manylinux compatibility have yet to be established.

Download **difflib-linux-x86_64** from a successful [main build](https://github.com/chigwell/rattlex-difflib/actions/workflows/ci.yml), extract the archive and run the following from the extracted directory.

```sh
sha256sum --check --strict SHA256SUMS
python3.14 -m venv .venv
.venv/bin/python -m pip install --no-index --no-deps --find-links=. rattlex-difflib==0.1.0
.venv/bin/python -c 'import rattlex_difflib as d; print(d.get_close_matches("appel", ["apple", "pear"]))'
```

The distribution leaves the standard library in place. To switch back, restore `import difflib`. To return to a previously tested binary, use a fresh virtual environment and that build's verified archive.

### Python interface

| Purpose | Public names |
|---|---|
| Compare sequences, rank candidates | `SequenceMatcher`, `Match`, `get_close_matches` |
| Line and character changes | `Differ`, `ndiff`, `restore`, `IS_LINE_JUNK`, `IS_CHARACTER_JUNK` |
| Patches and tables | `unified_diff`, `context_diff`, `diff_bytes`, `HtmlDiff` |

Ordering matters. In the example both `ab` and `cd` have length two. The earliest start in A wins, then the earliest start in B. With autojunk enabled, a token whose count in B exceeds `len(B) // 100 + 1` cannot anchor a match once B has at least 200 elements. It can still extend an existing match. As in CPython, HTML descriptions are inserted as trusted markup. Escape any untrusted descriptions first.

## Build from source

Use the [v0.0.2 installer](https://github.com/chigwell/rattlex/tree/v0.0.2) to install into a sibling directory named `rattlex`. Keep the matching compiler, standard library, AnTT and x86 model together. The Bazel override points to the inner `../rattlex/rattlex` module. Build on Linux with Bash, GCC, Python headers, venv and Bazel 9.3.1. The [workflow](.github/workflows/ci.yml) pins the installer and checksums.

```sh
export RX_ROOT=../rattlex/rattlex
export PYTHON="$(command -v python3.14)"
export MODE=release
bash tools/build.sh
bash tools/native.sh
"$PYTHON" tools/wheels.py --out dist
bazel build --lockfile_mode=error //verify:all
```

Choose a fresh output directory for another wheel of the same version and ABI. Packaging installs the wheel offline in a clean virtual environment and checks the imported image and GIL state. Add `--baseline` and `--lib` as described in [verification](VERIFICATION.md) for the full test suite. The static native smoke test can also run with just the Rattlex compiler image and no Python.

### Native Rattlex

The rpack manifests and Bazel target `//:rattlex_difflib` expose a library independent of CPython. The [separate consumer](integration/main.rt) exercises the public crate. For example, an index can serve multiple A sequences.

```rust
use rattlex_difflib::matcher::Index;

let b = [3u32, 4, 7, 7, 1, 2];
let index = Index::new(&b, &[], true);
let a = [1u32, 2, 8, 9, 3, 4];
assert_eq!(index.longest(&a, 0, a.len(), 0, b.len()), (0, 4, 2));
assert_eq!(index.blocks(&b), vec![(0, 0, 6), (6, 6, 0)]);
```

Use one shared token mapping for both sequences. A token may be a byte, Unicode code point or an interned element ID. The format functions consume length-prefixed records of code points. See the [consumer instructions](integration/README.md) for the encoding and build. The low-level shared image `libdifflib.so` is intended for the matched benchmark driver. Its word protocol is internal.

## Evidence

The [verification notes](VERIFICATION.md) separate the 595 behavior scenarios, upstream checks, formal contracts and remaining limitations. [difflib-benchmarks](https://github.com/chigwell/difflib-benchmarks) owns the 38 performance scenarios, independent reference checks, competitor adapters and charts. Public comparisons require the exact artifacts of a successful CI build. Local emulation times are excluded.

See [NOTICE](NOTICE) and [LICENSE-PSF](LICENSE-PSF) for the CPython attribution. Binary builds also include runtime notices from Rattlex v0.0.2.
