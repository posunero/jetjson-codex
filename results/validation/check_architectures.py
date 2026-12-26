"""Run CPython 3.12 correctness checks on one emulated Linux target using QEMU."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import sysconfig
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TARGETS = ("aarch64", "s390x", "qemu64", "Nehalem", "Haswell-noTSX")


def build(target, prefix, out):
    src = ROOT / "src" / "jetjson"
    package = out / "jetjson"
    package.mkdir()
    (package / "__init__.py").write_bytes((src / "__init__.py").read_bytes())
    cc = ["zig", "cc", "-target", f"{target}-linux-gnu", "-mcpu=baseline"]
    obj = out / "decode.o"
    subprocess.run(
        [
            *cc,
            "-std=c11",
            "-O3",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-DNDEBUG",
            "-fPIC",
            "-fno-strict-aliasing",
            "-I",
            prefix / "include/python3.12",
            "-c",
            src / "decode.c",
            "-o",
            obj,
        ],
        check=True,
    )
    binary = package / "_core.so"
    subprocess.run(
        [*cc, "-nostdlib", "-fPIC", "-shared", obj, "-o", binary],
        check=True,
    )
    return hashlib.sha256(binary.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=TARGETS)
    parser.add_argument("--suite", type=Path, required=True, help="JSONTestSuite test_parsing")
    parser.add_argument("--prefix", type=Path, help="guest CPython 3.12 installation")
    parser.add_argument("--sysroot", type=Path, help="directory containing the guest lib directory")
    parser.add_argument("--test-path", type=Path, help="test packages built for the guest CPU")
    args = parser.parse_args()
    if sys.version_info[:2] != (3, 12):
        parser.error("Use a CPython 3.12 host environment with the test dependencies")
    cross = args.target in ("aarch64", "s390x")
    if cross and (not args.prefix or not args.sysroot):
        parser.error("Cross builds require --prefix and --sysroot")
    with tempfile.TemporaryDirectory() as td:
        if cross:
            prefix = args.prefix.resolve()
            digest = build(args.target, prefix, Path(td))
            machine = args.target
            command = [
                f"qemu-{machine}",
                "-L",
                args.sysroot.resolve(),
                prefix / "bin/python3.12",
            ]
        else:
            manifest = json.loads((ROOT / "results/builds.json").read_bytes())
            [digest] = [d["binary_sha256"] for d in manifest["wheels"] if d["abi"] == "cp312"]
            machine = "x86_64"
            command = ["qemu-x86_64", "-cpu", args.target, sys.executable]
        paths = [td]
        if args.test_path:
            paths.append(str(args.test_path.resolve()))
        paths.append(sysconfig.get_path("purelib"))
        env = dict(
            os.environ,
            PYTHONPATH=os.pathsep.join(paths),
            PYTHONHASHSEED="1234",
            PYTHONUNBUFFERED="1",
            HYPOTHESIS_STORAGE_DIRECTORY=str(Path(td) / "hypothesis"),
        )
        print(f"Target {args.target}", flush=True)
        guest = [*command, "-B"]
        check = """
import hashlib, json, os, sys
import jetjson
with open(jetjson._core.__file__, "rb") as f:
    digest = hashlib.sha256(f.read()).hexdigest()
print(json.dumps([sys.version.split()[0], os.uname().machine, sys.byteorder, digest]))
"""
        raw = subprocess.check_output([*guest, "-c", check], env=env, cwd=ROOT)
        version, arch, endian, actual = json.loads(raw)
        if not version.startswith("3.12.") or actual != digest or arch != machine:
            raise RuntimeError("Unexpected guest, interpreter or extension")
        if endian != ("big" if machine == "s390x" else "little"):
            raise RuntimeError("Unexpected byte order")
        print(f"CPython {version} {arch} {endian} endian\nSHA256 {digest}", flush=True)
        checks = [
            "tools/check.py",
            "--suite",
            args.suite.resolve(),
            "--fuzz",
            "10000",
            "--numbers",
            "25000",
            "--seed",
            "538",
        ]
        subprocess.run([*guest, *checks], env=env, cwd=ROOT, check=True)
        subprocess.run(
            [*guest, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
            env=env,
            cwd=ROOT,
            check=True,
        )


if __name__ == "__main__":
    main()
