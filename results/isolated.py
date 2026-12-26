"""One decoder, one pass through 59 public files and one lifetime per fresh process."""

import argparse
import gc
import hashlib
import json
import os
import random
import subprocess
import sys
import time
from pathlib import Path

from first_pass import BENCH, comparators, load_inputs, public_cases, system_info
from summarize import require

SEEDS = (65537, 130363, 196613, 262147)
LIFETIMES = ("release", "retain")


def plan(ref, block):
    """Use every slot and every ordered adjacent pair once per block and lifetime."""
    labels = comparators(ref)
    n = len(labels)
    require(n == 12 and "jetjson" in labels, "Expected the same 12 eligible decoders")
    rng = random.Random(SEEDS[block - 1])
    rng.shuffle(labels)
    shifts = list(range(n))
    rng.shuffle(shifts)
    # 0, 1, -1, 2, -2, ... visits every position. The successive differences
    # modulo n are exactly 1 through n - 1 for even n.
    row = [(i + 1) // 2 if i % 2 else -(i // 2) for i in range(n)]
    for i, shift in enumerate(shifts):
        names = list(public_cases(ref))
        rng.shuffle(names)
        yield {
            "documents": names,
            "hash_seed": str(rng.randrange(1, 2**32)),
            "decoders": [labels[(shift + j) % n] for j in row],
            "modes": list(reversed(LIFETIMES) if (block + i) % 2 else LIFETIMES),
        }


def header(ref, block):
    require(ref["parameters"]["gc"] and not ref["parameters"]["text"], "Use the GC-on byte run")
    files = public_cases(ref)
    return {
        "block": block,
        "seed": SEEDS[block - 1],
        "versions": ref["versions"],
        "system": system_info(ref["system"]),
        "cpu": ref["parameters"]["cpu"],
        "inputs": {key: row["input_sha256"] for key, row in files.items()},
        "bytes": sum(row["bytes"] for row in files.values()),
        "scripts": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (
                Path(__file__),
                Path(__file__).with_name("first_pass.py"),
                BENCH / "run.py",
                BENCH / "cases.py",
            )
        },
    }


def validate(ref, record, block):
    expected = header(ref, block)
    require(record.keys() == expected.keys() | {"trials"}, "Unexpected metadata")
    require(all(record[k] == v for k, v in expected.items()), "Build, inputs or scripts changed")
    for trial, order in zip(record["trials"], plan(ref, block), strict=True):
        require(all(trial[k] == v for k, v in order.items()), "Unexpected schedule")
        require(list(trial["samples_ns"]) == order["modes"], "Unexpected result lifetimes")
        for readings in trial["samples_ns"].values():
            require(list(readings) == order["decoders"], "Unexpected decoder order")
            for values in readings.values():
                require(set(values) == {"wall", "cpu"}, "Missing clock")
                require(all(type(t) is int and t > 0 for t in values.values()), "Bad time")


def measure(fn, ordered, mode):
    gc.enable()
    kept = []
    gc.collect()
    wall0 = time.perf_counter_ns()
    cpu0 = time.process_time_ns()
    if mode == "retain":
        for doc in ordered:
            kept.append(fn(doc))
    else:
        for doc in ordered:
            fn(doc)
    cpu = time.process_time_ns() - cpu0
    wall = time.perf_counter_ns() - wall0
    if mode == "retain":
        require(len(kept) == len(ordered), "Incomplete pass")
    return {"wall": wall, "cpu": cpu}


def run(args, ref, block):
    record = header(ref, block)
    if record["cpu"] is not None:
        os.sched_setaffinity(0, {record["cpu"]})
    sys.path.insert(0, str(BENCH))
    from run import check, machine, participants

    fns, versions = participants(argparse.Namespace(only=None, text=False))
    system = machine()
    require(versions == record["versions"], "Unexpected decoder versions")
    require(system_info(system) == record["system"], "Machine or extension changed")
    docs = load_inputs(args.data, ref)
    orders = list(plan(ref, block))
    if args.worker:
        index, mode, label = args.worker
        trial = orders[int(index)]
        require(system["hash_seed"] == trial["hash_seed"], "Unexpected hash seed")
        require(mode in trial["modes"] and label in trial["decoders"], "Unexpected decoder or mode")
        values = measure(fns[label], [docs[k] for k in trial["documents"]], mode)
        print(json.dumps(values))
        return

    tag = f"cp{sys.version_info.major}{sys.version_info.minor}"
    output = args.dest / "raw" / f"{tag}-{block}.json"
    if output.exists():
        raise SystemExit(f"Output already exists in {output}")
    output.parent.mkdir(exist_ok=True, parents=True)
    for doc in docs.values():
        expected = json.loads(doc)
        for label in comparators(ref):
            check(expected, fns[label](doc))
    del expected, docs
    record["trials"] = []
    cmd = [
        sys.executable,
        __file__,
        str(args.reference),
        str(args.dest),
        "--data",
        str(args.data),
        "--block",
        str(block),
        "--worker",
    ]
    for i, trial in enumerate(orders):
        samples = {}
        for mode in trial["modes"]:
            samples[mode] = {}
            for label in trial["decoders"]:
                raw = subprocess.check_output(
                    [*cmd, str(i), mode, label],
                    env={**os.environ, "PYTHONHASHSEED": trial["hash_seed"]},
                )
                samples[mode][label] = json.loads(raw)
        record["trials"].append({**trial, "samples_ns": samples})
        print(f"{tag} block {block} completed trial {i + 1}/{len(orders)}", flush=True)
    validate(ref, record, block)
    with output.open("x", encoding="utf-8") as out:
        json.dump(record, out, indent=1)
        out.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path, help="first main run with GC enabled")
    parser.add_argument("dest", type=Path, help="new results folder")
    parser.add_argument("--data", type=Path, default=BENCH / "data")
    parser.add_argument("--block", type=int, choices=range(1, len(SEEDS) + 1))
    parser.add_argument("--worker", nargs=3, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker and not args.block:
        parser.error("Specify a block")
    ref = json.loads(args.reference.read_bytes())
    for block in [args.block] if args.block else range(1, len(SEEDS) + 1):
        run(args, ref, block)


if __name__ == "__main__":
    main()
