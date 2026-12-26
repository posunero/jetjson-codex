"""Evaluate additional public JSON documents with normal cyclic GC."""

import argparse
import hashlib
import io
import json
import os
import random
import sys
import zipfile
from pathlib import Path

from summarize import by_suite, pooled, require, summary

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent / "benchmarks"
MANIFEST = HERE / "holdout" / "inputs.json"
sys.path.insert(0, str(BENCH))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def scripts(fixtures=False):
    manifests = [MANIFEST]
    if fixtures:
        from fixtures import SELECTED, SOURCES

        manifests.extend([HERE / "fixtures.py", SELECTED, SOURCES, HERE / "scalars.py"])
    return {
        path.name: digest(path.read_bytes())
        for path in [
            Path(__file__),
            *manifests,
            BENCH / "run.py",
            BENCH / "cases.py",
            BENCH / "requirements.txt",
        ]
    }


def inputs(directory, fetch):
    from cases import read_file

    seen = set()
    for package, info in json.loads(MANIFEST.read_bytes()).items():
        url = info["url"]
        data = read_file(directory / url.rsplit("/", 1)[1], url, info["sha256"], fetch)
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            files = sorted(
                (f.file_size, f.filename)
                for f in archive.infolist()
                if f.filename.endswith(".json")
            )
            require(len(files) == info["json_files"], "Unexpected package contents")
            n = min(10, len(files))
            positions = [round(i * (len(files) - 1) / (n - 1)) for i in range(n)]
            chosen = [files[i][1] for i in positions]
            require(chosen == info["selected"], "Unexpected sampling order")
            for file in chosen:
                document = archive.read(file)
                token = digest(document)
                if token in seen:
                    continue
                seen.add(token)
                yield package + "/" + Path(file).stem, (document,)


def source(fixtures):
    if fixtures:
        from fixtures import SELECTED
        from fixtures import inputs as selected

        return SELECTED, selected
    return MANIFEST, inputs


def audit(directory, data=None, *, fixtures=False):
    groups = {}
    manifest, read = source(fixtures)
    expected = {k: digest(doc) for k, (doc,) in read(data, False)} if data else None
    count = 49
    if fixtures:
        files = json.loads(manifest.read_bytes())["files"]
        count = len(files)
        recorded = {f["name"]: f["sha256"] for f in files}
        require(expected is None or expected == recorded, "Selected files changed")
        require(len({f["normalized_sha256"] for f in files}) == count, "Repeated fixture")
        expected = recorded
    for name in ("cp312", "cp315"):
        original = json.loads((HERE / "raw" / f"{name}-1.json").read_bytes())
        file = directory / "raw" / f"{name}-1.json"
        rows = json.loads(file.read_bytes())
        require(rows["system"] == original["system"], "Different build or machine")
        require(rows["versions"] == original["versions"], "Different decoder versions")
        require(
            rows["benchmark_sha256"] == scripts(fixtures), "Unexpected holdout scripts or inputs"
        )
        require(
            rows["parameters"] == settings(original["parameters"]["cpu"]),
            "Unexpected holdout parameters",
        )
        observed = {row["name"]: row["input_sha256"] for row in rows["cases"]}
        if expected is None:
            expected = observed
        require(observed == expected and len(observed) == count, "Holdout inputs differ")
        require(len(rows["cases"]) == len(set(observed.values())) == count, "Duplicate documents")
        require(rows["corpus_revision"] == digest(manifest.read_bytes()), "Manifest changed")
        if fixtures:
            require(
                [(r["name"], r["bytes"]) for r in rows["cases"]]
                == [(r["name"], r["bytes"]) for r in files],
                "Incorrect fixture order or length",
            )
        for row in rows["cases"]:
            require(
                row["documents"] == 1
                and row["repeats"] == max(1, rows["parameters"]["target_bytes"] // row["bytes"])
                and row["suite"] == "packages",
                "Unexpected repetition count or workload",
            )
        info = pooled([file], {original["system"]["binary_sha256"]})
        info["summary"] = {k: summary(v) for k, v in by_suite(info["rows"]).items()}
        groups[name] = info
    return groups


def settings(cpu):
    return {
        "suite": "packages",
        "cpu": cpu,
        "seed": 137,
        "rounds": 17,
        "target_bytes": 750000,
        "gc": True,
        "text": False,
        "only": None,
        "case": None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new timing file")
    parser.add_argument("--cpu", type=int)
    parser.add_argument("--data", type=Path, default=BENCH / "data")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--fixtures", action="store_true", help="use source distribution fixtures")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new file for the output")
    if args.cpu is not None:
        os.sched_setaffinity(0, {args.cpu})
    from run import machine, participants, run_case

    config = settings(args.cpu)
    options = argparse.Namespace(**config)
    functions, versions = participants(options)
    rng = random.Random(options.seed)
    manifest, read = source(args.fixtures)
    result = {
        "system": machine(),
        "versions": versions,
        "parameters": config,
        "benchmark_sha256": scripts(args.fixtures),
        "corpus_revision": digest(manifest.read_bytes()),
        "cases": [],
    }
    for name, docs in read(args.data, args.fetch):
        case = run_case(options, rng, functions, name, docs)
        result["cases"].append({"suite": "packages", **case})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
