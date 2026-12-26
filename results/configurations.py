"""Check additional Python decoders and alternative APIs on the same 68 inputs."""

import argparse
import functools
import hashlib
import importlib.metadata
import json
import os
import random
import sys
from pathlib import Path

from summarize import by_suite, pooled, require, summary

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent / "benchmarks"
EXTRAS = HERE / "configurations.txt"
VARIANTS = {
    "msgspec-direct": "msgspec",
    "jiter-keys": "jiter",
    "jiter-none": "jiter",
    "pydantic-keys": "pydantic-core",
    "pydantic-none": "pydantic-core",
    "rapidjson-native": "python-rapidjson",
    "pysimdjson-loads": "pysimdjson",
    "yapic-default": "yapic.json",
}


def extended_versions(versions):
    added = dict(line.split("==") for line in EXTRAS.read_text().splitlines())
    return {**versions, **added, **{k: versions[v] for k, v in VARIANTS.items()}}


def extended_decoders(options):
    import jiter
    import jsonyx
    import msgspec
    import pydantic_core
    import pyjson5
    import rapidjson
    import simdjson
    import simplejson
    import yapic.json
    from run import participants

    functions, versions = participants(options)
    versions = extended_versions(versions)
    functions.update(
        {
            "simplejson": simplejson.loads,
            "jsonyx": jsonyx.Decoder().loads,
            "pyjson5": pyjson5.decode_utf8,
            "msgspec-direct": msgspec.json.decode,
            "jiter-keys": functools.partial(jiter.from_json, cache_mode="keys"),
            "jiter-none": functools.partial(jiter.from_json, cache_mode="none"),
            "pydantic-keys": functools.partial(pydantic_core.from_json, cache_strings="keys"),
            "pydantic-none": functools.partial(pydantic_core.from_json, cache_strings="none"),
            "rapidjson-native": functools.partial(rapidjson.loads, number_mode=rapidjson.NM_NATIVE),
            "pysimdjson-loads": simdjson.loads,
            "yapic-default": yapic.json.loads,
        }
    )
    require(list(versions) == list(functions) and len(versions) == 24, "Missing decoder")
    for label, version in versions.items():
        if label != "json" and label not in VARIANTS:
            require(importlib.metadata.version(label) == version, f"Unexpected version of {label}")
    return functions, versions


def scripts():
    paths = [Path(__file__), EXTRAS]
    paths.extend(BENCH / name for name in ("run.py", "cases.py", "requirements.txt"))
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}


def settings(cpu):
    return {
        "suite": "all",
        "cpu": cpu,
        "seed": 137,
        "rounds": 17,
        "target_bytes": 750000,
        "gc": True,
        "text": False,
        "only": None,
        "case": None,
    }


def audit(directory):
    groups = {}
    for tag in ("cp312", "cp315"):
        ref = json.loads((HERE / "raw" / f"{tag}-1.json").read_bytes())
        path = directory / "raw" / f"{tag}-1.json"
        run = json.loads(path.read_bytes())
        require(run["system"] == ref["system"], "Different build, hash seed or host")
        require(run["versions"] == extended_versions(ref["versions"]), "Different participants")
        require(run["parameters"] == settings(ref["parameters"]["cpu"]), "Unexpected settings")
        require(run["corpus_revision"] == ref["corpus_revision"], "Different corpus revision")
        require(run["benchmark_sha256"] == scripts(), "Different comparison scripts")
        require(len(run["cases"]) == len(ref["cases"]) == 68, "Incomplete set of workloads")
        for case, expected in zip(run["cases"], ref["cases"]):
            for key in ("name", "suite", "bytes", "documents", "input_sha256"):
                require(case[key] == expected[key], f"Mismatch in {key}")
            require(case["repeats"] == max(1, 750000 // case["bytes"]), "Unexpected repeats")
            for name in ref["versions"]:
                require(
                    case["excluded"].get(name) == expected["excluded"].get(name),
                    f"Different output check for {name} on {case['name']}",
                )
        info = pooled([path], {ref["system"]["binary_sha256"]})
        info["summary"] = {k: summary(v) for k, v in by_suite(info["rows"]).items()}
        groups[tag] = info
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new timing file")
    parser.add_argument("--cpu", type=int)
    parser.add_argument("--data", type=Path, default=BENCH / "data")
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new file for the output")
    if args.cpu is not None:
        os.sched_setaffinity(0, {args.cpu})
    sys.path.insert(0, str(BENCH))
    from cases import REVISION, corpus, generated, packages
    from run import machine, run_case

    options = argparse.Namespace(**settings(args.cpu))
    functions, versions = extended_decoders(options)
    rng = random.Random(options.seed)
    result = {
        "system": machine(),
        "versions": versions,
        "parameters": vars(options),
        "benchmark_sha256": scripts(),
        "corpus_revision": REVISION,
        "cases": [],
    }
    suites = [
        ("corpus", corpus(args.data, args.fetch, "corpus")),
        ("generated", generated()),
        ("small", corpus(args.data, args.fetch, "small")),
        ("packages", packages(args.data, args.fetch)),
    ]
    for suite, workloads in suites:
        for name, docs in workloads:
            case = run_case(options, rng, functions, name, docs)
            result["cases"].append({"suite": suite, **case})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
