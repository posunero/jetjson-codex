"""Measure one pass over all 59 public documents per decoder and fresh process."""

import argparse
import gc
import hashlib
import json
import os
import random
import statistics
import subprocess
import sys
import time
from pathlib import Path

from summarize import require

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent / "benchmarks"
SEED = 104729


def public_cases(reference):
    rows = [row for row in reference["cases"] if row["suite"] in {"corpus", "small", "packages"}]
    require(len(rows) == len({r["name"] for r in rows}) == 59, "Need all 59 public cases")
    return {row["name"]: row for row in rows}


def comparators(reference):
    cases = public_cases(reference).values()
    return [key for key in reference["versions"] if all(key in r["samples_ns"] for r in cases)]


def design(reference):
    # Use a shuffled cyclic design. Every decoder goes first exactly once
    # and appears once at each other position. Each pass permutes the files
    # independently, with the same order for all decoders in that process.
    rng = random.Random(SEED)
    decoders = comparators(reference)
    require("jetjson" in decoders and len(decoders) > 1, "Need matching peers")
    rng.shuffle(decoders)
    rotations = list(range(len(decoders)))
    rng.shuffle(rotations)
    for offset in rotations:
        names = list(public_cases(reference))
        rng.shuffle(names)
        yield {
            "hash_seed": str(rng.getrandbits(32)),
            "decoders": decoders[offset:] + decoders[:offset],
            "documents": names,
        }


def evaluate(reference, result, *, retain=False):
    expected = list(design(reference))
    require(result["retain"] is retain, "Result lifetime changed")
    require(len(result["trials"]) == len(expected), "Unexpected trial count")
    require(result["seed"] == SEED, "Unexpected design seed")
    require(result["versions"] == reference["versions"], "Unexpected versions")
    require(result["cpu"] == reference["parameters"]["cpu"], "Different CPU affinity")
    require(result["system"] == system_info(reference["system"]), "Unexpected system")
    cases = public_cases(reference)
    require(
        result["inputs"] == {name: row["input_sha256"] for name, row in cases.items()},
        "Input digests changed",
    )
    require(
        result["script_sha256"] == hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "First-pass script changed",
    )
    for plan, sample in zip(expected, result["trials"]):
        require(all(sample[key] == value for key, value in plan.items()), "Trial plan changed")
        require(list(sample["samples_ns"]) == plan["decoders"], "Unexpected decoder order")
        require(
            all(type(x) is int and x > 0 for x in sample["samples_ns"].values()),
            "Invalid time",
        )
    total_bytes = sum(r["bytes"] for r in cases.values())
    rates = {}
    for name in comparators(reference):
        ns = statistics.median(x["samples_ns"][name] for x in result["trials"])
        rates[name] = {"median_ms": ns / 1e6, "MB_s": total_bytes * 1000 / ns}
    return {"files": len(cases), "bytes": total_bytes, "rates": rates}


def system_info(info):
    return {key: value for key, value in info.items() if key != "hash_seed"}


def load_inputs(directory, reference):
    from cases import corpus, packages

    cases = public_cases(reference)
    groups = [corpus(directory, False, s) for s in ("corpus", "small")] + [
        packages(directory, False)
    ]
    docs = {name: doc for group in groups for name, (doc,) in group}
    require(docs.keys() == cases.keys(), "Unexpected files")
    for name, doc in docs.items():
        row = cases[name]
        require(
            len(doc) == row["bytes"] and hashlib.sha256(doc).hexdigest() == row["input_sha256"],
            f"Different file {name}",
        )
    return docs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="full byte-input run from benchmarks/run.py")
    parser.add_argument("output", type=Path, help="new JSON output file")
    parser.add_argument("--data", type=Path, default=BENCH / "data")
    parser.add_argument(
        "--retain", action="store_true", help="Keep all 59 results until the timer stops"
    )
    parser.add_argument("--trial", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output file")
    reference = json.loads(args.reference.read_text(encoding="utf-8"))
    require(not reference["parameters"]["text"], "Need byte inputs")
    cpu = reference["parameters"]["cpu"]
    if cpu is not None:
        os.sched_setaffinity(0, {cpu})

    sys.path.insert(0, str(BENCH))
    from run import check, machine, participants

    args.only = None
    args.text = False
    functions, versions = participants(args)
    require(versions == reference["versions"], "Install the same decoders as in the reference")
    system = machine()
    require(
        system_info(system) == system_info(reference["system"]),
        "Use the same interpreter and build",
    )
    docs = load_inputs(args.data, reference)
    plans = list(design(reference))
    if args.trial is not None:
        plan = plans[args.trial]
        require(system["hash_seed"] == plan["hash_seed"], "Unexpected Python hash seed")
        ordered = [docs[name] for name in plan["documents"]]
        gc.enable()
        elapsed = {}
        for name in plan["decoders"]:
            fn = functions[name]
            gc.collect()
            if args.retain:
                kept = []
                start = time.perf_counter_ns()
                for doc in ordered:
                    kept.append(fn(doc))
                elapsed[name] = time.perf_counter_ns() - start
                require(len(kept) == len(docs), "Lost output")
                del kept
            else:
                start = time.perf_counter_ns()
                for doc in ordered:
                    fn(doc)
                elapsed[name] = time.perf_counter_ns() - start
        print(json.dumps({**plan, "samples_ns": elapsed}))
        return

    # All validation occurs here, outside the fresh timing processes.
    labels = comparators(reference)
    for doc in docs.values():
        expected = json.loads(doc)
        for name in labels:
            check(expected, functions[name](doc))
    print(f"Verified all {len(docs)} documents with {len(labels)} decoders", flush=True)
    result = {
        "seed": SEED,
        "retain": args.retain,
        "cpu": cpu,
        "versions": versions,
        "system": system_info(system),
        "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "inputs": {name: hashlib.sha256(doc).hexdigest() for name, doc in docs.items()},
        "trials": [],
    }
    for i, plan in enumerate(plans):
        data = subprocess.check_output(
            [sys.executable, *sys.argv, "--trial", str(i)],
            env={**os.environ, "PYTHONHASHSEED": plan["hash_seed"]},
            text=True,
        )
        result["trials"].append(json.loads(data))
        print(f"Pass {i + 1}/{len(plans)} complete", flush=True)
    result["summary"] = evaluate(reference, result, retain=args.retain)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(result["summary"])


if __name__ == "__main__":
    main()
