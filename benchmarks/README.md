# Reproducing the benchmarks

These benchmarks time the complete construction and release of Python values. Lazy document views, schema-specific outputs, validation-only calls and extracting a subset of fields have different costs and are outside this comparison.

## Quick run

Use an environment with JetJSON installed. The generated suite needs no downloads. The standard library is always available as a baseline.

```sh
python benchmarks/run.py --suite generated --only json --rounds 7
```

## Your own data

Supply a single local UTF-8 file with a JSON value that Python's standard decoder and JetJSON both accept. The runner reads it into memory before timing. This example measures with normal cyclic collection enabled and needs no third-party decoder.

```sh
python benchmarks/run.py --input orders.json --only json --gc
```

To add installed alternatives, use `--only json orjson msgspec`. The runner saves timing data only if requested with `--output`. Keep this output separate from the input file.

## Full run

On Linux with CPython 3.12, use a clean virtual environment. The optional competitor packages include native code, so some systems will also need a C++ compiler. The following uses GCC profile-guided optimization for JetJSON. A matching prebuilt wheel works in place of the first command.

```sh
CC=gcc JETJSON_PGO=1 python -m pip install --no-cache-dir .
python -m pip install -r benchmarks/requirements.txt
PYTHONHASHSEED=1234 python benchmarks/run.py --suite all --fetch \
    --rounds 35 --target-bytes 1250000 --seed 137 --output run.json
```

Use `--cpu N` on Linux to pin to a logical CPU available to the process. Repeat in fresh processes with different shuffle and Python hash seeds. Avoid running other demanding jobs at the same time. `--gc` retains cyclic garbage collection, `--text` supplies predecoded Python strings, and `--case canada twitter` selects specific inputs. `--only json orjson msgspec` requires those comparators. Without `--only`, unavailable packages are reported and skipped.

## Workloads

- **corpus** includes all 22 top-level JSON documents in the [simdjson-data examples at the pinned revision](https://github.com/simdjson/simdjson-data/tree/4197c425e857f0ec38e89822fdd0bd9ea21f4daf/jsonexamples).
- **generated** includes nine deterministic cases. The changing-requests batch decodes 5,000 different messages one by one. The records case decodes the same data as a single array. Other cases cover a small object, a wide object, integers, floats, mixed-language text, the same text with escapes, and a long ASCII string.
- **small** includes all eight JSON files recursively under the pinned corpus's `small/` directory. The three related geographic examples are reported individually.
- **packages** adds 29 evaluation files from four pinned Python wheels. It takes every JSON file in vega-datasets 0.9.0 (12), pycountry 24.6.1 (7), jsonschema-specifications 2025.9.1 (6) and every JSON file directly inside botocore 1.40.0's `botocore/data/` directory (4). The runner reads the archives as ZIP files without importing or installing these packages.
- **all** runs all 68 workloads. Downloads require `--fetch` and are verified against `sha256.json`, `small.json` and `packages.json`. Use `--data DIR` for a local copy of the pinned `jsonexamples/` directory, with the four data wheels in the same directory.

## Method

The input is UTF-8 bytes unless `--text` is passed. Before each case the script checks every result against Python's `json.loads`, including concrete types, dictionary order, each value, negative zero and the exact binary64 result. A mismatch or exception on a valid document excludes that decoder for that case and is recorded under `excluded`. JetJSON mismatches abort the run. Correctness is checked separately on malformed inputs with the tests in the source tree.

The compared APIs include `msgspec.json.Decoder().decode`, `simdjson.Parser().parse(data, True)`, `cysimdjson.JSONParser().parse(data).export()`, `jiter.from_json`, `pydantic_core.from_json`, and the other libraries' `loads` functions. Reusable decoders are constructed before timing. The simdjson adapters fully materialize ordinary Python objects. The yapic.json adapter passes `parse_date=False` to preserve JSON strings. Other decoders use their default settings.

Each case gets a warm-up, then equal iteration counts per library and a shuffled order for every round. The default timing loop disables cyclic collection. CPython reference counting, destruction of returned objects and Python call overhead are included. File I/O, input generation, decoder setup and correctness checks are excluded. Results describe steady-state operation. JetJSON never caches a completed tree.

Input hashes cover the exact UTF-8 bytes, joining a multi-document batch with newlines. The JSON output records versions, CPU, run parameters, hashes for the extension, inputs and benchmark files, individual wall times in nanoseconds, and median decimal MB/s. Throughput is input bytes times repeats divided by the median elapsed time. A speed ratio above one favors JetJSON. Group summaries give every file equal weight, using the geometric mean of the ratios to the fastest qualifying competitor for each input. Small differences can change with scheduling, allocation patterns and the machine.
