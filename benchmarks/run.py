"""Compare full Python object construction and destruction, single-threaded."""

import argparse
import functools
import gc
import hashlib
import importlib
import importlib.metadata
import json
import os
import platform
import random
import statistics
import sys
import time
from pathlib import Path

from cases import HERE, REVISION, corpus, generated, packages

import jetjson


def decoder(name, use_text):
    if name == "yapic.json":
        # JSON strings that look like timestamps must still come back as str.
        return functools.partial(importlib.import_module(name).loads, parse_date=False)
    if name == "msgspec":
        import msgspec

        return msgspec.json.Decoder().decode
    if name == "pysimdjson":
        import simdjson

        parse = simdjson.Parser().parse
        return lambda s: parse(s, True)  # recursive=True materializes the entire tree
    if name == "cysimdjson":
        import cysimdjson

        parser = cysimdjson.JSONParser()
        parse = parser.parse_string if use_text else parser.parse
        return lambda s: parse(s).export()
    if name in ("pydantic-core", "jiter"):
        return importlib.import_module(name.replace("-", "_")).from_json
    module = "rapidjson" if name == "python-rapidjson" else name
    return importlib.import_module(module).loads


def participants(args):
    versions = {"jetjson": importlib.metadata.version("jetjson"), "json": platform.python_version()}
    functions = {"jetjson": jetjson.loads, "json": json.loads}
    for line in (HERE / "requirements.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        name = line.split("==")[0]
        if args.only and name not in args.only:
            continue
        try:
            functions[name] = decoder(name, args.text)
            versions[name] = importlib.metadata.version(name)
        except ImportError:
            print(f"{name} unavailable", file=sys.stderr)
    if args.only:
        missing = set(args.only) - functions.keys()
        if missing:
            raise SystemExit(f"Missing requested decoders: {sorted(missing)}")
        if "json" not in args.only:
            del functions["json"], versions["json"]
    if len(functions) < 2:
        raise SystemExit("Choose at least one other decoder to compare with JetJSON")
    return functions, versions


def check(expected, actual):
    if type(actual) is not type(expected):
        raise ValueError(f"expected {type(expected).__name__}, got {type(actual).__name__}")
    if isinstance(expected, list):
        if len(actual) != len(expected):
            raise ValueError("different list length")
        for a, b in zip(expected, actual):
            check(a, b)
    elif isinstance(expected, dict):
        if list(actual) != list(expected) or not all(type(k) is str for k in actual):
            raise ValueError("different keys or insertion order")
        for key, val in expected.items():
            check(val, actual[key])
    elif isinstance(expected, float):
        if actual.hex() != expected.hex():
            raise ValueError("different floating-point result")
    elif actual != expected:
        raise ValueError(f"different {type(expected).__name__} value")


def measure(fn, docs, repeats):
    # Discard each result immediately, including the last one. Parsing, eager
    # materialization and CPython reference-count cleanup are all timed.
    if len(docs) == 1:
        doc = docs[0]
        start = time.perf_counter_ns()
        for _ in range(repeats):
            fn(doc)
    else:
        start = time.perf_counter_ns()
        for _ in range(repeats):
            for doc in docs:
                fn(doc)
    return time.perf_counter_ns() - start


def run_case(args, rng, functions, name, data):
    size = sum(map(len, data))
    if not size:
        raise ValueError(f"{name} is empty")
    docs = tuple(s.decode("utf-8") for s in data) if args.text else data
    repeats = max(1, args.target_bytes // size)
    reference = [json.loads(s) for s in docs]
    errors = {}
    qualified = []
    for label, fn in functions.items():
        try:
            for doc, expected in zip(docs, reference):
                check(expected, fn(doc))
        except Exception as exc:
            if label == "jetjson":
                raise
            errors[label] = f"{type(exc).__name__}: {str(exc)[:100]}"
        else:
            qualified.append(label)
    del reference
    if len(qualified) == 1:
        raise ValueError(f"No matching comparator on {name}. Excluded results {errors}")
    samples = {label: [] for label in qualified}
    gc.collect()
    if not args.gc:
        gc.disable()
    try:
        for label in qualified:
            measure(functions[label], docs, 1)
        for _ in range(args.rounds):
            rng.shuffle(qualified)
            for label in qualified:
                samples[label].append(measure(functions[label], docs, repeats))
    finally:
        gc.enable()
    rates = {label: size * repeats * 1000 / statistics.median(ts) for label, ts in samples.items()}
    best = max((k for k in rates if k != "jetjson"), key=rates.get)
    ratio = rates["jetjson"] / rates[best]
    print(
        f"{name:36} {rates['jetjson']:7.1f} MB/s   {best:15} {rates[best]:7.1f} MB/s   {ratio:.3f}x",
        flush=True,
    )
    return {
        "name": name,
        "bytes": size,
        "documents": len(data),
        "input_sha256": hashlib.sha256(b"\n".join(data)).hexdigest(),
        "repeats": repeats,
        "excluded": errors,
        "median_MB_s": rates,
        "samples_ns": samples,
    }


def machine():
    cpu = platform.processor()
    info = Path("/proc/cpuinfo")
    if info.is_file():
        for line in info.read_text().splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    return {
        "python": sys.version,
        "platform": platform.platform(),
        "cpu": cpu,
        "binary_sha256": hashlib.sha256(Path(jetjson._core.__file__).read_bytes()).hexdigest(),
        "hash_seed": os.getenv("PYTHONHASHSEED", "random"),
    }


def main():
    suites = ("corpus", "generated", "small", "packages")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=HERE / "data")
    parser.add_argument("--fetch", action="store_true", help="download missing pinned files")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--suite", choices=[*suites, "all"], default="generated")
    source.add_argument("--input", type=Path, help="benchmark one local UTF-8 JSON file")
    parser.add_argument("--cpu", type=int, help="pin this process to a logical CPU (Linux)")
    parser.add_argument("--text", action="store_true", help="pass str instead of UTF-8 bytes")
    parser.add_argument("--gc", action="store_true", help="leave cyclic GC on while timing")
    parser.add_argument("--rounds", type=int, default=15)
    parser.add_argument("--target-bytes", type=int, default=1_000_000)
    parser.add_argument("--seed", type=int, default=137)
    parser.add_argument(
        "--only", nargs="+", help="exact competitor names, e.g. orjson msgspec json"
    )
    parser.add_argument("--case", nargs="+", help="only these case names")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.input:
        if not args.input.is_file():
            parser.error("--input must name a JSON file")
        if args.output and args.output.exists() and args.input.samefile(args.output):
            parser.error("--input and --output must be different files")
        args.suite = "input"
        suites = ("input",)
    if args.rounds < 1 or args.target_bytes < 1:
        parser.error("rounds and target-bytes must be positive")
    if args.cpu is not None:
        os.sched_setaffinity(0, {args.cpu})
    rng = random.Random(args.seed)
    functions, versions = participants(args)
    result = {
        "system": machine(),
        "versions": versions,
        "corpus_revision": REVISION,
        "benchmark_sha256": {
            filename: hashlib.sha256((HERE / filename).read_bytes()).hexdigest()
            for filename in (
                "run.py",
                "cases.py",
                "sha256.json",
                "small.json",
                "packages.json",
                "requirements.txt",
            )
        },
        "parameters": {
            k: v for k, v in vars(args).items() if k not in {"data", "output", "fetch", "input"}
        },
        "cases": [],
    }
    print(versions)
    for suite in suites:
        if args.suite not in ("all", suite):
            continue
        if suite == "input":
            workloads = [(args.input.name, (args.input.read_bytes(),))]
        elif suite == "generated":
            workloads = generated()
        elif suite == "packages":
            workloads = packages(args.data, args.fetch)
        else:
            workloads = corpus(args.data, args.fetch, suite)
        for name, docs in workloads:
            if args.case and name not in args.case:
                continue
            test = run_case(args, rng, functions, name, docs)
            result["cases"].append({"suite": suite, **test})
            if args.output:
                # Retain completed rows if a long comparison is interrupted.
                args.output.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    if args.case:
        missing = set(args.case) - {x["name"] for x in result["cases"]}
        if missing:
            parser.error(f"unknown case(s) in selected suite: {sorted(missing)}")
    if not result["cases"]:
        parser.error("no workloads selected")
    for suite in suites:
        rates = [v["median_MB_s"] for v in result["cases"] if v["suite"] == suite]
        if rates:
            ratios = [r["jetjson"] / max(v for k, v in r.items() if k != "jetjson") for r in rates]
            print(
                suite,
                f"{sum(r > 1 for r in ratios)}/{len(ratios)} first",
                f"geomean vs fastest matching comparator per case: {statistics.geometric_mean(ratios):.3f}x",
            )


if __name__ == "__main__":
    main()
