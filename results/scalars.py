"""Additional numeric and string cases using the same eager decoding harness."""

import argparse
import hashlib
import json
import os
import random
import sys
from pathlib import Path

from summarize import pooled, require, summary

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent / "benchmarks"
sys.path.insert(0, str(BENCH))


def cases():
    from cases import encode

    rng = random.Random(97581)
    count = 24_000
    for name, start, stop in [
        ("small-integers", 0, 256),
        ("signed-32", -(2**31), 2**31),
        ("signed-64", -(2**63), 2**63),
        ("unsigned-64", 0, 2**64),
        ("beyond-64", 2**64, 2**80),
    ]:
        yield name, encode([rng.randrange(start, stop) for _ in range(count)])

    identifiers = list(range(count))
    rng.shuffle(identifiers)
    for length in (6, 14):
        labels = [f"{value:0{length}x}" for value in range(32)]
        yield f"repeated-{length}", encode([rng.choice(labels) for _ in identifiers])
        yield f"distinct-{length}", encode([f"{value:0{length}x}" for value in identifiers])

    yield (
        "events-64",
        encode(
            [
                {
                    "id": rng.getrandbits(64),
                    "code": f"{i:06x}",
                    "channel": rng.choice(["store", "mobile", "web", "email"]),
                    "retry": i % 5,
                }
                for i in identifiers[:8000]
            ]
        ),
    )


def digest(data):
    return hashlib.sha256(data).hexdigest()


def scripts():
    return {
        p.name: digest(p.read_bytes())
        for p in (
            Path(__file__),
            BENCH / "run.py",
            BENCH / "cases.py",
            BENCH / "requirements.txt",
        )
    }


def parameters(cpu):
    return {
        "suite": "generated",
        "cpu": cpu,
        "seed": 137,
        "rounds": 35,
        "target_bytes": 1_250_000,
        "gc": True,
        "text": False,
        "only": None,
        "case": None,
    }


def audit(directory):
    expected = [(name, len(document), digest(document)) for name, document in cases()]
    groups = {}
    for group in ("cp312", "cp315"):
        reference = json.loads((HERE / "raw" / f"{group}-1.json").read_bytes())
        path = directory / "raw" / f"{group}-1.json"
        raw = json.loads(path.read_bytes())
        require(raw["versions"] == reference["versions"], "Different decoders")
        require(raw["system"] == reference["system"], "Different machine, build or seed")
        require(
            raw["parameters"] == parameters(reference["parameters"]["cpu"]),
            "Different scalar comparison settings",
        )
        require(raw["benchmark_sha256"] == scripts(), "Scalar runner changed")
        require(raw["corpus_revision"] == scripts()[Path(__file__).name], "Generator changed")
        observed = [(r["name"], r["bytes"], r["input_sha256"]) for r in raw["cases"]]
        require(observed == expected, "Different scalar inputs")
        for row in raw["cases"]:
            require(
                row["documents"] == 1
                and row["repeats"] == max(1, raw["parameters"]["target_bytes"] // row["bytes"])
                and row["suite"] == "generated",
                "Different repetitions or document count",
            )
        info = pooled([path], {reference["system"]["binary_sha256"]})
        info["summary"] = {"generated": summary(info["rows"])}
        groups[group] = info
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cpu", type=int)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output file")
    if args.cpu is not None:
        os.sched_setaffinity(0, {args.cpu})
    from run import machine, participants, run_case

    settings = parameters(args.cpu)
    options = argparse.Namespace(**settings)
    functions, versions = participants(options)
    rng = random.Random(options.seed)
    result = {
        "system": machine(),
        "versions": versions,
        "parameters": settings,
        "benchmark_sha256": scripts(),
        "corpus_revision": scripts()[Path(__file__).name],
        "cases": [],
    }
    for name, document in cases():
        row = run_case(options, rng, functions, name, (document,))
        result["cases"].append({"suite": "generated", **row})
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=1)
        output.write("\n")


if __name__ == "__main__":
    main()
