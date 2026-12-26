"""Measure one full pass over the 49 additional files in each fresh process."""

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

from first_pass import system_info
from holdout import BENCH, digest, inputs, scripts
from summarize import require


def plan(ref):
    rows = ref["cases"]
    require(len(rows) == len({r["name"] for r in rows}) == 49, "Need 49 distinct files")
    decoders = [name for name in ref["versions"] if all(name in r["samples_ns"] for r in rows)]
    require("jetjson" in decoders and len(decoders) > 1, "Need matching decoders")
    rng = random.Random(104729)
    rng.shuffle(decoders)
    offsets = list(range(len(decoders)))
    rng.shuffle(offsets)
    for offset in offsets:
        names = [r["name"] for r in rows]
        rng.shuffle(names)
        yield {
            "decoders": decoders[offset:] + decoders[:offset],
            "documents": names,
            "hash_seed": str(rng.getrandbits(32)),
        }


def header(ref):
    return {
        "versions": ref["versions"],
        "inputs": {r["name"]: r["input_sha256"] for r in ref["cases"]},
        "system": system_info(ref["system"]),
        "cpu": ref["parameters"]["cpu"],
        "script_sha256": digest(Path(__file__).read_bytes()),
    }


def evaluate(ref, data):
    require(ref["benchmark_sha256"] == scripts(), "Holdout input reader changed")
    require(all(data[k] == v for k, v in header(ref).items()), "Wrong settings, files or builds")
    trials = data["trials"]
    for expected, trial in zip(plan(ref), trials, strict=True):
        require(all(trial[k] == v for k, v in expected.items()), "Unexpected pass order or seed")
        times = trial["samples_ns"]
        require(list(times) == expected["decoders"], "Unexpected decoder order")
        require(all(type(t) is int and t > 0 for t in times.values()), "Invalid elapsed time")
    size = sum(r["bytes"] for r in ref["cases"])
    rates = {}
    for key in trials[0]["decoders"]:
        ns = statistics.median(t["samples_ns"][key] for t in trials)
        rates[key] = {"median_ms": ns / 1e6, "MB_s": size * 1000 / ns}
    return {"files": len(ref["cases"]), "bytes": size, "rates": rates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="output of holdout.py")
    parser.add_argument("output", type=Path, help="new timing file")
    parser.add_argument("--data", type=Path, default=BENCH / "data")
    parser.add_argument("--trial", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new file for the output")
    ref = json.loads(args.reference.read_bytes())
    result = header(ref)
    if result["cpu"] is not None:
        os.sched_setaffinity(0, {result["cpu"]})
    sys.path.insert(0, str(BENCH))
    from run import check, machine, participants

    functions, versions = participants(argparse.Namespace(text=False, only=None))
    system = machine()
    require(versions == ref["versions"], "Different versions")
    require(system_info(system) == result["system"], "Different Python, binary or machine")
    docs = {name: doc for name, (doc,) in inputs(args.data, False)}
    hashes = {name: hashlib.sha256(doc).hexdigest() for name, doc in docs.items()}
    require(hashes == result["inputs"], "Different input data")
    passes = list(plan(ref))
    if args.trial is not None:
        trial = passes[args.trial]
        require(system["hash_seed"] == trial["hash_seed"], "Wrong seed")
        ordered = [docs[k] for k in trial["documents"]]
        gc.enable()
        times = {}
        for name in trial["decoders"]:
            fn = functions[name]
            gc.collect()
            start = time.perf_counter_ns()
            for doc in ordered:
                fn(doc)
            times[name] = time.perf_counter_ns() - start
        print(json.dumps({**trial, "samples_ns": times}))
        return

    for doc in docs.values():
        expected = json.loads(doc)
        for name in passes[0]["decoders"]:
            check(expected, functions[name](doc))
    result["trials"] = []
    for i, trial in enumerate(passes):
        raw = subprocess.check_output(
            [sys.executable, *sys.argv, "--trial", str(i)],
            env={**os.environ, "PYTHONHASHSEED": trial["hash_seed"]},
        )
        result["trials"].append(json.loads(raw))
        print(f"Pass {i + 1}/{len(passes)} complete", flush=True)
    result["summary"] = evaluate(ref, result)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")


if __name__ == "__main__":
    main()
