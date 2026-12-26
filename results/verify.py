"""Check the published measurements against the input, source and wheel digests."""

import argparse
import hashlib
import json
import sys
import tempfile
import zipfile
from pathlib import Path

from configurations import audit as audit_configurations
from first_pass import evaluate
from holdout import audit
from holdout_pass import evaluate as evaluate_holdout_pass
from isolated_report import audit as audit_isolated
from scalars import audit as audit_scalars
from summarize import by_suite, pooled, require, save, summary

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent / "benchmarks"
GROUPS = ("cp312", "cp315")
SEEDS = [["1234", 137], ["42", 173], ["8889", 211]]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check_inputs(directory):
    sys.path.insert(0, str(BENCH))
    from cases import corpus, generated, packages

    result = {}
    for group in [corpus(directory, False, s) for s in ("corpus", "small")] + [
        generated(),
        packages(directory, False),
    ]:
        for name, docs in group:
            require(name not in result, f"Duplicate case {name}")
            result[name] = sha(b"\n".join(docs))
    require(len(result) == 68, "Expected 68 input hashes")
    return result


def verify_wheels(builds, dest):
    for info in builds["wheels"]:
        wheel = dest / info["wheel"]
        require(sha(wheel.read_bytes()) == info["wheel_sha256"], f"Unexpected wheel {wheel}")
        with zipfile.ZipFile(wheel) as z:
            [path] = [name for name in z.namelist() if name.endswith(".so")]
            require(sha(z.read(path)) == info["binary_sha256"], f"Unexpected extension {wheel}")
    print("All wheel and extension digests matched")


def check_versions(groups):
    packages = json.loads((HERE / "decoders.json").read_bytes())["packages"]
    pins = {}
    for path in (BENCH / "requirements.txt", HERE / "configurations.txt"):
        for line in path.read_text().splitlines():
            if line and not line.startswith("#"):
                name, version = line.split("==")
                pins[name] = version
    require({k: v["version"] for k, v in packages.items()} == pins, "Decoder manifest differs")
    for tag, run in groups.items():
        for name, version in pins.items():
            require(run["versions"][name] == version, f"Unexpected {name} version on {tag}")
            ext = packages[name]["extensions"][tag]
            require(len(bytes.fromhex(ext["sha256"])) == 32 and ext["bytes"] > 0, "Bad metadata")
    print("All third-party versions match both the local manifest and the recorded timings")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheels", type=Path, help="folder containing the nine release wheels")
    parser.add_argument("--data", type=Path, help="also check local benchmark data, no downloads")
    parser.add_argument("--source", type=Path, help="also check the source distribution")
    args = parser.parse_args()
    builds = json.loads((HERE / "builds.json").read_text())
    if args.wheels:
        verify_wheels(builds, args.wheels)
    if args.source:
        require(
            sha(args.source.read_bytes()) == builds["source_sha256"], "Unexpected source archive"
        )
        print("Source archive digest matched")
    hashes = check_inputs(args.data) if args.data else None
    for folder, runs in (
        (HERE, GROUPS),
        (HERE / "no-gc", GROUPS),
        (HERE / "scenarios", ("wheel-bytes", "wheel-text", "source-bytes")),
    ):
        hashes = check_runs(folder, runs, builds, hashes)
    for group in GROUPS:
        ref = json.loads((HERE / "raw" / f"{group}-1.json").read_text(encoding="utf-8"))
        path = HERE / "first-pass" / f"{group}.json"
        first = json.loads(path.read_text(encoding="utf-8"))
        require(first["summary"] == evaluate(ref, first), "First-pass summary mismatch")
        print(f"{group} first-pass order, inputs, build, times and summary verified")
        path = HERE / "retained" / f"{group}.json"
        kept = json.loads(path.read_text(encoding="utf-8"))
        require(kept["summary"] == evaluate(ref, kept, retain=True), "Retained results mismatch")
        print(f"{group} retained output timing, inputs, order, build and summary verified")
    audit_isolated(HERE, HERE / "isolated", GROUPS)
    samples = HERE / "holdout"
    check_summary(samples, audit(samples, args.data))
    print("Both holdout comparisons verified against the primary builds")
    fixtures = HERE / "fixtures"
    check_summary(fixtures, audit(fixtures, args.data, fixtures=True))
    print("Independent parser fixtures, manifests and results verified")
    for group in GROUPS:
        ref = json.loads((samples / "raw" / f"{group}-1.json").read_bytes())
        run = json.loads((samples / "first-pass" / f"{group}.json").read_bytes())
        require(evaluate_holdout_pass(ref, run) == run["summary"], "Additional pass mismatch")
        print(f"{group} timing, order and inputs verified for all 49 additional files")
    scalars = HERE / "scalars"
    check_summary(scalars, audit_scalars(scalars))
    print("Supplemental integer and string inputs and comparisons verified")
    configurations = HERE / "configurations"
    extended = audit_configurations(configurations)
    check_summary(configurations, extended)
    check_versions(extended)
    print("Additional decoders and alternative settings verified")


def check_runs(folder, runs, builds, hashes):
    data = {}
    supplemental = folder == HERE / "scenarios"
    for group in runs:
        seeds = SEEDS[:1] if supplemental else SEEDS
        paths = [folder / "raw" / f"{group}-{i + 1}.json" for i in range(len(seeds))]
        abi = "cp312" if supplemental else group
        if group == "source-bytes":
            digest = builds["standard_install"]["binary_sha256"]
        else:
            [digest] = [d["binary_sha256"] for d in builds["wheels"] if d["abi"] == abi]
        info = pooled(paths, {digest})
        expected = {
            name: sha((BENCH / name).read_bytes())
            for name in (
                "run.py",
                "cases.py",
                "sha256.json",
                "small.json",
                "packages.json",
                "requirements.txt",
            )
        }
        require(info["benchmark_sha256"] == expected, "Benchmark code or fixture manifest changed")
        require(info["seeds"] == seeds, "Unexpected hash or shuffle seeds")
        require(
            info["settings"]
            == {
                "suite": "all",
                "cpu": 4,
                "text": group == "wheel-text",
                "gc": folder != HERE / "no-gc",
                "rounds": 17 if supplemental else 35,
                "target_bytes": 750000 if supplemental else 1250000,
                "only": None,
                "case": None,
            },
            "Unexpected run settings",
        )
        pinned = dict(
            line.split("==")
            for line in (BENCH / "requirements.txt").read_text().splitlines()
            if line and not line.startswith("#")
        )
        pinned["jetjson"] = "0.1.4"
        pinned["json"] = info["system"]["python"].split()[0]
        require(info["versions"] == pinned, "Unexpected participant versions")
        cases = json.loads(paths[0].read_text())["cases"]
        observed = {r["name"]: r["input_sha256"] for r in cases}
        require(len(observed) == 68, "Incomplete corpus")
        if hashes is None:
            hashes = observed
        require(hashes == observed, "Different input data")
        info["summary"] = {k: summary(v) for k, v in by_suite(info["rows"]).items()}
        data[group] = info
        print(f"{folder.name}/{group} passed all checks on {len(info['rows'])} workloads")
    check_summary(folder, data)
    return hashes


def check_summary(folder, data):
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td)
        save(data, dest)
        for f in dest.iterdir():
            require(
                (folder / f.name).read_text(encoding="utf-8") == f.read_text(encoding="utf-8"),
                f"Summary mismatch for {f.name}",
            )
    print("Recomputed tables, CSV and summary match")


if __name__ == "__main__":
    main()
