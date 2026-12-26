"""Check one installed release wheel on every benchmark document, without timing."""

import argparse
import hashlib
import json
import sys
import sysconfig
from pathlib import Path

import jetjson

RESULTS = Path(__file__).resolve().parents[1]
BENCH = RESULTS.parent / "benchmarks"
sys.path[:0] = [str(RESULTS), str(BENCH)]


def all_cases(directory):
    from cases import corpus, generated, packages
    from fixtures import inputs as examples
    from holdout import inputs as additional
    from scalars import cases as scalars

    for suite in ("corpus", "small"):
        yield from corpus(directory, False, suite)
    yield from packages(directory, False)
    yield from generated()
    yield from additional(directory, False)
    yield from examples(directory, False)
    for name, doc in scalars():
        yield name, (doc,)


def main():
    from run import check

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=BENCH / "data")
    args = parser.parse_args()
    abi = f"cp{sys.version_info.major}{sys.version_info.minor}"
    if sysconfig.get_config_var("Py_GIL_DISABLED"):
        abi += "t"
        assert not sys._is_gil_enabled()
    builds = json.loads((RESULTS / "builds.json").read_bytes())
    [wheel] = [w for w in builds["wheels"] if w["abi"] == abi]
    binary = Path(jetjson._core.__file__).read_bytes()
    assert hashlib.sha256(binary).hexdigest() == wheel["binary_sha256"]

    visited = set()
    documents = 0
    for name, docs in all_cases(args.data):
        assert name not in visited, name
        visited.add(name)
        for doc in docs:
            expected = json.loads(doc)
            check(expected, jetjson.loads(doc))
            check(expected, jetjson.loads(doc.decode("utf-8")))
            documents += 1
    assert len(visited) == 149
    jetjson.clear_cache()
    print(f"{abi} matched all {len(visited)} cases and {documents:,} documents as bytes and str")


if __name__ == "__main__":
    main()
