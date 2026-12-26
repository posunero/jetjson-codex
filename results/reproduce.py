"""Rerun the published byte-input comparison in three fresh processes."""

import argparse
import importlib.metadata
import os
import platform
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCHMARKS = HERE.parent / "benchmarks"
SEEDS = [(1234, 137), (42, 173), (8889, 211)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path, help="new results directory")
    parser.add_argument("--data", type=Path, default=BENCHMARKS / "data")
    parser.add_argument("--fetch", action="store_true", help="download missing pinned inputs")
    parser.add_argument("--cpu", type=int, help="logical CPU for Linux process affinity")
    parser.add_argument("--no-gc", action="store_true", help="disable cyclic GC during timing")
    args = parser.parse_args()
    if platform.python_implementation() != "CPython":
        parser.error("The published comparison uses CPython")
    if args.cpu is not None and (
        not hasattr(os, "sched_getaffinity") or args.cpu not in os.sched_getaffinity(0)
    ):
        parser.error("Select a logical CPU available on this Linux system")
    lines = (BENCHMARKS / "requirements.txt").read_text().splitlines()
    pins = [line for line in lines if line and not line.startswith("#")]
    problems = []
    for item in ["jetjson==0.1.4", *pins]:
        package, wanted = item.split("==")
        try:
            version = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            version = "missing"
        if version != wanted:
            problems.append(f"expected {item}, found {version}")
    if problems:
        parser.error("\n".join(problems))
    if args.dest.exists():
        parser.error("Choose a new directory so results from previous runs stay intact")
    tag = f"cp{sys.version_info.major}{sys.version_info.minor}"
    raw = args.dest / "raw"
    raw.mkdir(parents=True)
    cmd = [
        sys.executable,
        str(BENCHMARKS / "run.py"),
        "--suite",
        "all",
        "--data",
        str(args.data),
        "--rounds",
        "35",
        "--target-bytes",
        "1250000",
        "--only",
        "json",
        *(pin.split("==")[0] for pin in pins),
    ]
    if args.fetch:
        cmd.append("--fetch")
    if not args.no_gc:
        cmd.append("--gc")
    if args.cpu is not None:
        cmd.extend(["--cpu", str(args.cpu)])
    for n, (hash_seed, shuffle_seed) in enumerate(SEEDS, 1):
        path = raw / f"{tag}-{n}.json"
        env = {**os.environ, "PYTHONHASHSEED": str(hash_seed)}
        subprocess.run(
            [*cmd, "--seed", str(shuffle_seed), "--output", str(path)], check=True, env=env
        )
    subprocess.run(
        [
            sys.executable,
            str(HERE / "summarize.py"),
            "--raw",
            str(raw),
            "--out",
            str(args.dest),
            "--groups",
            tag,
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
