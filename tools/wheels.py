"""Package an existing CPython build and verify an offline clean installation."""

import argparse
import base64
import csv
import hashlib
import io
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import sysconfig
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
NAME = "rattlex_difflib"
SOURCE = ROOT / "bindings" / "python" / NAME
REQUIRES = ">=3.13,!=3.14.0,!=3.14.1,<3.16"
PLATFORM = "manylinux_2_34_x86_64"
PROJECT = "https://github.com/chigwell/rattlex-difflib"


def target():
    v = sys.version_info
    if (
        sys.implementation.name != "cpython"
        or v.major != 3
        or v.minor not in {13, 14, 15}
        or v[:3] in {(3, 14, 0), (3, 14, 1)}
        or sys.platform != "linux"
        or platform.machine() != "x86_64"
        or sysconfig.get_config_var("Py_DEBUG")
    ):
        raise SystemExit(f"requires Linux x86-64 release CPython {REQUIRES}")
    cp = f"cp3{v.minor}"
    abi = cp + ("t" if sysconfig.get_config_var("Py_GIL_DISABLED") else "")
    return f"{cp}-{abi}-linux_x86_64"


def version():
    match = re.search(
        r'module\(\s*name\s*=\s*"rattlex_difflib",\s*version\s*=\s*"(\d+\.\d+\.\d+)"',
        (ROOT / "MODULE.bazel").read_text(),
    )
    if not match:
        raise ValueError("expected a numeric release version in MODULE.bazel")
    return match[1]


def digest(data):
    return (
        base64.urlsafe_b64encode(hashlib.sha256(data).digest())
        .rstrip(b"=")
        .decode("ascii")
    )


def runtime_notices():
    rx = Path(os.environ.get("RX_ROOT", ROOT.parent / "rattlex/rattlex")).resolve()
    if not (rx / "library").is_dir():
        raise RuntimeError("RX_ROOT must point at the matching Rattlex source tree")
    paths = [rx / "LICENSE", rx / "NOTICE"]
    paths += sorted(
        p
        for p in (rx / "library").rglob("*")
        if p.name.startswith(("LICENSE", "COPYING", "NOTICE", "UNLICENSE"))
        and p.is_file()
    )
    return b"".join(
        str(p.relative_to(rx)).encode() + b"\n\n" + p.read_bytes() + b"\n\n"
        for p in paths
    )


def description():
    """Render relative README links as absolute links for package indexes."""
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if not readme.strip():
        raise RuntimeError("missing project description")
    return re.sub(
        r"\]\((?![a-zA-Z]+:|#|/)([^\s)]+)\)",
        rf"]({PROJECT}/blob/main/\1)",
        readme,
    )


def payload(tag, release):
    binary = SOURCE / ("_native" + sysconfig.get_config_var("EXT_SUFFIX"))
    files = {
        f"{NAME}/{src.name}": src.read_bytes()
        for src in [
            *sorted(SOURCE.glob("*.py")),
            *sorted(SOURCE.glob("*.pyi")),
            SOURCE / "py.typed",
            binary,
        ]
    }
    if NAME + "/__init__.py" not in files:
        raise RuntimeError("missing package initializer")
    if NAME + "/__init__.pyi" not in files:
        raise RuntimeError("missing public type stub")
    metadata = f"{NAME}-{release}.dist-info"
    notices = {
        "LICENSE-PSF": (ROOT / "LICENSE-PSF").read_bytes(),
        "NOTICE": (ROOT / "NOTICE").read_bytes(),
        "RATTLEX-NOTICES": runtime_notices(),
    }
    if (ROOT / "LICENSE").is_file():
        notices["LICENSE"] = (ROOT / "LICENSE").read_bytes()
    for name, content in notices.items():
        files[f"{metadata}/licenses/{name}"] = content
    license_headers = "".join(f"License-File: {name}\n" for name in notices)
    files[f"{metadata}/METADATA"] = (
        "Metadata-Version: 2.4\n"
        "Name: rattlex-difflib\n"
        f"Version: {release}\n"
        "Summary: Rattlex sequence matching and text differencing for Linux x86-64-v3\n"
        f"Requires-Python: {REQUIRES}\n"
        f"Project-URL: Source, {PROJECT}\n"
        f"Project-URL: Issues, {PROJECT}/issues\n"
        "Project-URL: Benchmarks, https://github.com/chigwell/difflib-benchmarks\n"
        "Classifier: Operating System :: POSIX :: Linux\n"
        "Classifier: Programming Language :: Python :: 3 :: Only\n"
        "Classifier: Programming Language :: Python :: Implementation :: CPython\n"
        "Classifier: Typing :: Typed\n"
        f"{license_headers}"
        "Description-Content-Type: text/markdown\n\n"
        f"{description()}"
    ).encode()
    files[f"{metadata}/WHEEL"] = (
        "Wheel-Version: 1.0\n"
        "Generator: rattlex-difflib\n"
        "Root-Is-Purelib: false\n"
        f"Tag: {tag}\n"
    ).encode()
    index = f"{metadata}/RECORD"
    rows = io.StringIO(newline="")
    writer = csv.writer(rows, lineterminator="\n")
    for name, data in sorted(files.items()):
        writer.writerow([name, "sha256=" + digest(data), len(data)])
    writer.writerow([index, "", ""])
    files[index] = rows.getvalue().encode()
    return files


def pack(path, files):
    with ZipFile(path, "x") as archive:
        for name, data in sorted(files.items()):
            member = ZipInfo(name)
            member.compress_type = ZIP_DEFLATED
            member.external_attr = (
                0o100755 if name.endswith(".so") else 0o100644
            ) << 16
            archive.writestr(member, data)
    with ZipFile(path) as archive:
        if archive.namelist() != sorted(files) or any(
            archive.read(k) != v for k, v in files.items()
        ):
            raise RuntimeError("wheel verification failed")


def repair(source, wheel):
    """Check the ABI before any installs. Reject unexpected bundled libraries."""
    # Keep the final filename unambiguous, including when an older policy
    # would also match. auditwheel must accept the selected glibc baseline.
    subprocess.run(
        [
            "auditwheel",
            "repair",
            "--plat",
            PLATFORM,
            "--only-plat",
            "--wheel-dir",
            wheel.parent,
            source,
        ],
        check=True,
        timeout=120,
    )
    with ZipFile(source) as original, ZipFile(wheel) as final:
        names = {n for n in final.namelist() if not n.endswith("/")}
        if names != set(original.namelist()):
            raise RuntimeError("unexpected files after auditwheel repair")
        for name in names:
            if not name.endswith(("/WHEEL", "/RECORD")):
                if original.read(name) != final.read(name):
                    raise RuntimeError(f"unexpected change to {name} during repair")
    subprocess.run(["auditwheel", "show", wheel], check=True, timeout=120)
    subprocess.run(["twine", "check", "--strict", wheel], check=True, timeout=120)


SMOKE = """
import hashlib, importlib.metadata, pathlib, sys, sysconfig
before = sys._is_gil_enabled()
import rattlex_difflib as d
from rattlex_difflib import _native
if sys._is_gil_enabled() != before or bool(sysconfig.get_config_var("Py_GIL_DISABLED")) == before:
    raise RuntimeError("extension changed or unexpectedly enabled the GIL")
dist = importlib.metadata.distribution("rattlex-difflib")
if dist.version != sys.argv[1]:
    raise RuntimeError("wrong installed version")
root = pathlib.Path(sys.prefix).resolve()
for item in [d, _native]:
    if not pathlib.Path(item.__file__).resolve().is_relative_to(root):
        raise RuntimeError("module escaped the fresh virtual environment")
if hashlib.sha256(pathlib.Path(_native.__file__).read_bytes()).hexdigest() != sys.argv[2]:
    raise RuntimeError("installed extension differs from the wheel")
if d.SequenceMatcher(None, "abXYcd", "cdZZab").find_longest_match() != d.Match(0,4,2):
    raise RuntimeError("incorrect tie-break")
if d.SequenceMatcher(None, "Y"+"X"*200, "X"*200).ratio() != 0:
    raise RuntimeError("incorrect popularity threshold")
print("installed", dist.version, sys.version, "GIL", before)
"""


def verify(wheel, release, baseline, lib, report, tmp):
    """Use the wheel as a user would. Never import from the checkout."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTHON", "PIP_"))}
    env["PYTHONNOUSERSITE"] = "1"
    venv = tmp / "venv"
    subprocess.run(
        [sys.executable, "-I", "-m", "venv", venv],
        cwd=tmp,
        env=env,
        check=True,
        timeout=150,
    )
    python = venv / "bin" / "python"

    def run(*args, timeout=120):
        subprocess.run(
            [python, "-B", *args], env=env, check=True, cwd=tmp, timeout=timeout
        )

    run(
        "-I",
        "-m",
        "pip",
        "--isolated",
        "install",
        "--disable-pip-version-check",
        "--no-index",
        "--no-deps",
        "--no-cache-dir",
        wheel,
    )
    with ZipFile(wheel) as archive:
        extension = f"{NAME}/_native" + sysconfig.get_config_var("EXT_SUFFIX")
        binary_hash = hashlib.sha256(archive.read(extension)).hexdigest()
    run("-I", "-c", SMOKE, release, binary_hash)
    if sys.version_info[:2] == (3, 14) and baseline:
        for suite in ("exhaustive", "format_paths", "matcher_paths"):
            run(ROOT / "tests/fuzz" / f"{suite}.py", timeout=240)
    failures = []
    if baseline:
        compat = [ROOT / "tests/compat/run.py", "--baseline", baseline]
        if report:
            report.parent.mkdir(exist_ok=True, parents=True)
            compat += ["--report", report]
        try:
            run(*compat, timeout=1200)
        except subprocess.CalledProcessError:
            failures.append("compatibility")
    if lib:
        try:
            run(ROOT / "tests/upstream/run.py", "--lib", lib, timeout=180)
        except subprocess.CalledProcessError:
            failures.append("upstream")
    if failures:
        raise RuntimeError(f"failed checks: {', '.join(failures)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    parser.add_argument(
        "--baseline", type=Path, help="CPython 3.14.0 trace for tests/compat"
    )
    parser.add_argument(
        "--lib", type=Path, help="CPython v3.14.0 Lib tree for upstream tests"
    )
    parser.add_argument("--report", type=Path, help="path for compatibility JSON")
    parser.add_argument(
        "--manylinux",
        action="store_true",
        help=f"build or check the release wheel for {PLATFORM}",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="install the existing compatible wheel from --out",
    )
    args = parser.parse_args()
    if args.report and not args.baseline:
        parser.error("--report requires --baseline")
    tag, release = target(), version()
    output = args.out.resolve()
    output.mkdir(exist_ok=True, parents=True)
    source_name = f"{NAME}-{release}-{tag}.whl"
    destination = output / (
        source_name.replace("linux_x86_64", PLATFORM) if args.manylinux else source_name
    )
    if not args.check_only and destination.exists():
        parser.error(f"{destination} exists, choose a fresh --out directory")
    with tempfile.TemporaryDirectory(dir=output, prefix=".verify-") as folder:
        tmp = Path(folder)
        wheel = destination if args.check_only else tmp / destination.name
        if not args.check_only:
            source = tmp / source_name
            pack(source, payload(tag, release))
            if args.manylinux:
                repair(source, wheel)
        verify(
            wheel,
            release,
            args.baseline and args.baseline.resolve(),
            args.lib and args.lib.resolve(),
            args.report and args.report.resolve(),
            tmp,
        )
        if not args.check_only:
            os.link(wheel, destination)
    print(hashlib.sha256(destination.read_bytes()).hexdigest(), destination)


if __name__ == "__main__":
    main()
