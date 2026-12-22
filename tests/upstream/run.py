"""Run digest-pinned CPython 3.14.0 tests and example text against a candidate."""

import argparse
import builtins
import doctest
import hashlib
import importlib
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
import unittest


# Pin the test method bodies, the fixture and the *source* of the examples.
DIGESTS = {
    "difflib.py": "000f99f04cf8fd967753ed9929be6d5025e006437e0ef19b65e3303072538b74",
    "test/test_difflib.py": "78dbdf704f6d4a37f0eb225632f6b01f4eb04ff31a574b3990789c539e5b10bd",
    "test/test_difflib_expect.html": "9e41163bde568f792cbc7af846d8f07dc3f334e53a219cf33112ee39f17edf47",
}


def load_source(name, path, source, overrides=None):
    """Initialize a pinned module without changing interpreter-wide imports."""
    module = ModuleType(name)
    module.__file__ = str(path)

    def local_import(key, *args, **kwargs):
        if overrides and key in overrides:
            return overrides[key]
        return builtins.__import__(key, *args, **kwargs)

    module.__builtins__ = dict(vars(builtins), __import__=local_import)
    sys.modules[name] = module
    exec(compile(source, str(path), "exec"), vars(module))
    return module


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--lib",
        type=Path,
        default=Path(__import__("sysconfig").get_path("stdlib")),
        help="Lib directory of an unmodified CPython 3.14.0 checkout",
    )
    parser.add_argument("--module", default="rattlex_difflib")
    parser.add_argument("--control", action="store_true")
    args = parser.parse_args()
    if args.module == "difflib" and not args.control:
        parser.error("only --control can use the standard library as a candidate")
    files = {}
    for filename, expected in DIGESTS.items():
        try:
            data = (args.lib / filename).read_bytes()
        except OSError as exc:
            parser.error(f"{exc} (provide a complete pinned --lib directory)")
        if hashlib.sha256(data).hexdigest() != expected:
            parser.error(f"hash mismatch in {filename}, use CPython v3.14.0 sources")
        files[filename] = data

    reference = load_source(
        "_difflib_oracle", args.lib / "difflib.py", files["difflib.py"]
    )
    candidate = importlib.import_module(args.module)
    public = {name: getattr(candidate, name) for name in reference.__all__}
    if not args.control and any(
        getattr(fn, "__module__", None) == "difflib" for fn in public.values()
    ):
        parser.error("detected unmodified stdlib exports in the candidate")

    def findfile(name):
        if name != "test_difflib_expect.html":
            raise ValueError(f"unexpected fixture name: {name}")
        return str(args.lib / "test" / name)

    test_path = "test/test_difflib.py"
    tests = load_source(
        "_difflib_cases",
        args.lib / test_path,
        files[test_path],
        {"difflib": candidate, "test.support": SimpleNamespace(findfile=findfile)},
    )
    if tests.difflib is not candidate:
        raise RuntimeError("upstream module did not import the candidate")
    # load_tests attaches docstrings from its module under test. Use the tag's
    # original ones explicitly, even when the candidate has no docstrings.
    del tests.load_tests
    suite = unittest.defaultTestLoader.loadTestsFromModule(tests)
    count = suite.countTestCases()
    if count != 38:
        raise RuntimeError(f"found {count} methods, expected 38")
    runner = doctest.DocTestRunner()
    examples = doctest.DocTestFinder().find(reference)
    expected = sum(len(test.examples) for test in examples)
    if expected != 75:
        raise RuntimeError(f"found {expected} examples, expected 75")
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    for case in examples:
        case.globs = {"__name__": args.module, **public}
        runner.run(case)
    failed, attempted = runner.summarize()
    print(
        "CONTROL" if args.control else "UPSTREAM",
        args.module,
        f"{result.testsRun}/{count} methods executed, {attempted}/{expected} doctest examples executed",
    )
    return int(
        not result.wasSuccessful()
        or result.skipped != []
        or result.testsRun != count
        or failed != 0
        or attempted != expected
    )


if __name__ == "__main__":
    raise SystemExit(main())
