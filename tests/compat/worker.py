"""A single process loads exactly one implementation."""

import contextlib
import importlib
import io
import json
import sys
import traceback
from pathlib import Path

import matching
from observations import Trace
from run import catalogue


def load_group(group):
    if hasattr(matching, group):
        return getattr(matching, group)
    if group == "fuzz":
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "fuzz"))
        from stability import fuzz

        return fuzz
    import formats

    return getattr(formats, group)


def main():
    module, identifiers, seed = sys.argv[1:]
    rows = catalogue()
    output = {}
    stdout = io.StringIO()
    stderr = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        d = importlib.import_module(module)
    if module != "difflib":
        for name in getattr(d, "__all__", ()):
            if getattr(getattr(d, name), "__module__", None) == "difflib":
                raise RuntimeError(f"{name} delegates directly to the standard library")
    for key in identifiers.split(","):
        group, num = key.lower().split("-")
        trace = Trace()
        try:
            if key == "API-034":
                trace.add("import output", (stdout.getvalue(), stderr.getvalue()))
            run = load_group(group)
            with (
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                if group == "fuzz":
                    run(d, int(num), trace, rows[key], int(seed))
                else:
                    run(d, int(num), trace, rows[key])
            if not trace.events:
                raise RuntimeError("empty probe")
            output[key] = vars(trace)
        except NotImplementedError as exc:
            output[key] = {"blocked": str(exc)}
        except Exception:
            output[key] = {"error": traceback.format_exc(limit=6)}
    json.dump(output, sys.stdout, ensure_ascii=True, allow_nan=False)


if __name__ == "__main__":
    main()
