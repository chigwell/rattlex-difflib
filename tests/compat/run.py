"""Differential checks against a separate CPython 3.14.0 process."""

import argparse
import collections
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATALOGUE = ROOT / "catalogue.md"
REFERENCE_SHA256 = "000f99f04cf8fd967753ed9929be6d5025e006437e0ef19b65e3303072538b74"
COUNTS = dict(
    API=34,
    MATCH=26,
    JUNK=43,
    SEQ=31,
    OPS=37,
    STATE=33,
    SCORE=43,
    DELTA=40,
    REST=44,
    WIRE=46,
    BYTE=26,
    HTML=56,
    UNI=23,
    FUZZ=27,
    PERF=38,
    GOLD=40,
    FRAG=46,
)
CHARACTERIZE = {
    "API-031",
    "API-032",
    "OPS-019",
    "OPS-020",
    "OPS-036",
    "OPS-037",
    "STATE-027",
    "STATE-028",
    "STATE-032",
    "STATE-033",
    "HTML-055",
    "WIRE-017",
    "WIRE-037",
    *(f"MATCH-{n:03}" for n in range(17, 27)),
}


def catalogue():
    rows = re.findall(
        r"^- \[ \] \*\*([A-Z]+-\d{3})\*\* (.*)$", CATALOGUE.read_text("utf8"), re.M
    )
    expected = {
        f"{key}-{i:03}" for key, count in COUNTS.items() for i in range(1, count + 1)
    }
    if len(rows) != 633 or {k for k, _ in rows} != expected:
        raise ValueError("missing, duplicate, or unrecognized scenario ID")
    return dict(rows)


def select(rows, only):
    if not only:
        return [k for k in rows if not k.startswith("PERF-")]
    selected = set()
    for entry in only.split(","):
        entry = entry.strip().upper()
        found = {k for k in rows if entry in (k.split("-")[0], k)}
        if not found or entry.startswith("PERF"):
            raise ValueError(f"unknown behavioral test {entry!r}")
        selected.update(found)
    return [k for k in rows if k in selected]


def worker(exe, module, ids, seed, timeout, reference=False):
    cmd = [exe, "-B"]
    if reference:
        cmd += ["-S"]
    cmd += [str(ROOT / "worker.py"), module, ",".join(ids), str(seed)]
    env = dict(os.environ, PYTHONHASHSEED=str(seed))
    if "FUZZ-024" in ids:
        env["PYTHONMALLOC"] = "debug"
    if reference:
        for name in ("PYTHONPATH", "PYTHONHOME"):
            env.pop(name, None)
    try:
        proc = subprocess.run(cmd, env=env, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return dict.fromkeys(ids, {"error": "timeout"})
    if proc.returncode:
        return dict.fromkeys(
            ids,
            {
                "error": f"worker exited {proc.returncode}",
                "stderr": proc.stderr[-1200:].decode(errors="replace"),
            },
        )
    try:
        data = json.loads(proc.stdout)
        if set(data) != set(ids):
            raise ValueError("missing scenario or extra result")
        return data
    except ValueError as exc:
        return dict.fromkeys(ids, {"error": f"invalid worker report ({exc})"})


def compare(key, expected, actual):
    item = {
        "id": key,
        "kind": "characterization" if key in CHARACTERIZE else "behavior",
    }
    if expected.get("error") or actual.get("error"):
        item.update(
            status="error", expected=expected.get("error"), actual=actual.get("error")
        )
        for name, data in (("oracle", expected), ("candidate", actual)):
            if data.get("stderr"):
                item[name + "_stderr"] = data["stderr"]
    elif "blocked" in expected or "blocked" in actual:
        item.update(
            status="blocked", reason=actual.get("blocked", expected.get("blocked"))
        )
    elif expected["events"] == actual["events"]:
        item.update(status="match")
    else:
        item.update(
            status="difference" if key in CHARACTERIZE else "fail",
            expected=expected["events"],
            actual=actual["events"],
            inputs=expected["inputs"],
        )
    if expected.get("messages") != actual.get("messages"):
        item["message_drift"] = {
            "oracle": expected.get("messages"),
            "candidate": actual.get("messages"),
        }
    return item


def interpreter(exe):
    return json.loads(
        subprocess.check_output(
            [
                exe,
                "-I",
                "-S",
                "-c",
                "import sys,json,difflib,hashlib;print(json.dumps(dict(name=sys.implementation.name,version=sys.version,tag=list(sys.version_info[:3]),release=sys.version_info.releaselevel,abi=sys.abiflags,difflib_sha256=hashlib.sha256(open(difflib.__file__,'rb').read()).hexdigest())))",
            ]
        )
    )


def probe_digest():
    digest = hashlib.sha256()
    for path in [*sorted(ROOT.glob("*.py")), ROOT.parent / "fuzz" / "stability.py"]:
        digest.update(path.name.encode("utf8"))
        digest.update(path.read_bytes())
    return digest.hexdigest()


def batches(selected):
    groups = collections.defaultdict(list)
    for key in selected:
        group = key.split("-")[0]
        if group == "HTML" or key in {
            "API-034",
            "MATCH-016",
            "FUZZ-023",
            "FUZZ-024",
            "FUZZ-025",
        }:
            group = key
        groups[group].append(key)
    return groups.values()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--oracle", help="interpreter for CPython v3.14.0", default=sys.executable
    )
    source.add_argument(
        "--baseline", type=Path, help="previously captured CPython 3.14.0 trace"
    )
    parser.add_argument(
        "--capture", type=Path, help="record an oracle-only snapshot, '-' for stdout"
    )
    parser.add_argument("--module", default="rattlex_difflib")
    parser.add_argument(
        "--control",
        action="store_true",
        help="allow unpinned control runs, never release evidence",
    )
    parser.add_argument("--only", help="comma-separated suite names or IDs")
    parser.add_argument("--seed", type=int, default=3140)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--timeout", type=float, default=60, help="seconds per worker")
    parser.add_argument(
        "--list", action="store_true", help="list all IDs and separate PERF references"
    )
    args = parser.parse_args()
    rows = catalogue()
    if args.list:
        for key, description in rows.items():
            print(
                key,
                "difflib-benchmarks" if key.startswith("PERF-") else "compat",
                description,
            )
        return 0
    if not 0 <= args.seed < 2**32 or args.timeout <= 0:
        parser.error("provide a uint32 seed and positive timeout")
    if not re.fullmatch(r"[A-Za-z_]\w*(\.[A-Za-z_]\w*)*", args.module):
        parser.error("invalid module name")
    if args.capture and (args.baseline or args.report or args.control):
        parser.error(
            "--capture requires the live pinned oracle and no --report or --control"
        )
    hashes = dict(
        catalogue_sha256=hashlib.sha256(CATALOGUE.read_bytes()).hexdigest(),
        probe_sha256=probe_digest(),
    )
    baseline = {}
    try:
        selected = select(rows, args.only)
        if args.baseline:
            snap = json.loads(args.baseline.read_bytes())
            if snap["seed"] != args.seed or any(
                snap[k] != v for k, v in hashes.items()
            ):
                parser.error("snapshot seed, catalogue, or test version mismatch")
            oracle = snap["oracle"]
            baseline = snap["observations"]
            if not set(selected).issubset(baseline):
                parser.error("not all requested IDs present in snapshot")
        else:
            oracle = interpreter(args.oracle)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    if not args.control or args.baseline:
        if (
            oracle["name"] != "cpython"
            or oracle["tag"] != [3, 14, 0]
            or oracle["release"] != "final"
            or oracle["difflib_sha256"] != REFERENCE_SHA256
        ):
            parser.error(
                "use CPython 3.14.0 for --oracle, or --control for development"
            )
        if not args.control and args.module == "difflib":
            parser.error("use --control when testing the reference against itself")
    if args.capture:
        for ids in batches(selected):
            results = worker(
                args.oracle,
                "difflib",
                ids,
                args.seed,
                min(5, args.timeout) if ids == ["HTML-055"] else args.timeout,
                True,
            )
            for key, value in results.items():
                if "error" in value or "blocked" in value:
                    parser.error(f"{key} oracle failure: {value}")
            baseline.update(results)
        snap = dict(**hashes, oracle=oracle, seed=args.seed, observations=baseline)
        if str(args.capture) == "-":
            json.dump(snap, sys.stdout, separators=(",", ":"))
        else:
            args.capture.write_text(
                json.dumps(snap, separators=(",", ":")), encoding="utf8"
            )
        return 0
    report = {
        "oracle": oracle,
        "candidate": interpreter(sys.executable),
        "module": args.module,
        "control": args.control,
        "seed": args.seed,
        **hashes,
        "performance_references": [key for key in rows if key.startswith("PERF-")],
        "results": [],
    }
    for ids in batches(selected):
        deadline = min(5, args.timeout) if ids == ["HTML-055"] else args.timeout
        expected = (
            baseline
            if args.baseline
            else worker(args.oracle, "difflib", ids, args.seed, deadline, True)
        )
        actual = worker(sys.executable, args.module, ids, args.seed, deadline)
        for key in ids:
            item = compare(key, expected[key], actual[key])
            if key == "FUZZ-017" and item["status"] == "match":
                for seed in (1, 17):
                    other = worker(sys.executable, args.module, [key], seed, deadline)[
                        key
                    ]
                    item = compare(key, expected[key], other)
                    if item["status"] != "match":
                        item["hashseed"] = seed
                        break
            if item["status"] != "match":
                print(
                    key,
                    item["status"],
                    item.get("reason") or str(item.get("actual"))[:140],
                    flush=True,
                )
            report["results"].append(item)
    counts = collections.Counter(item["status"] for item in report["results"])
    report["summary"] = counts
    if args.report:
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print("CONTROL" if args.control else "COMPAT", len(selected), dict(counts))
    return int(bool(counts["error"] + counts["fail"] + counts["blocked"]))


if __name__ == "__main__":
    raise SystemExit(main())
