# JetJSON 0.1.4 performance

JetJSON decoded UTF-8 bytes into ordinary Python objects with the highest overall throughput in our single-threaded comparison. We tested 12 alternatives on 59 public files and nine generated workloads. The main comparison uses the optimized wheels, normal cyclic garbage collection (GC) and a warm-up for each decoder. The host was a Linux x86-64 virtual machine with an AMD EPYC 9V74 processor.

The fastest alternative is selected separately on each workload from the decoders that returned the correct values. Each speed ratio in the following table is a geometric mean giving every workload equal weight. A ratio of 1.25× means 25% more input bytes per second.

| CPython | First | First in all 3 processes | Lead over 5% | vs fastest alternative | vs orjson | vs msgspec | vs json.loads |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3.12.14 | 67/68 | 62/68 | 63/68 | 1.285× | 1.40× | 1.50× | 3.79× |
| 3.15.2 | 65/68 | 61/68 | 64/68 | 1.269× | 1.40× | 1.47× | 3.80× |

JetJSON and 11 alternatives matched Python’s output on every workload. The yyjson binding matched on 46 of 68. It was eligible on those 46 and led on the Canada map file on both interpreters.

Batch time depends on the file mix. JetJSON had the lowest median time in the [59-file test with one decoder per process](#one-decoder-per-process). In the [49-file batch](#49-additional-public-files), jiter finished sooner on both interpreters. For a decision about your own data, [run the comparison on a representative input](../benchmarks/README.md#your-own-data).

The results depend on the processor, Python build and collection settings. See the [cases where another decoder led](#cases-where-another-decoder-led) and the [examples from other parsers](#examples-from-other-parsers) selected after freezing the source.

[Per-case results and versions](tables.md) · [Rates in CSV](throughput.csv) · [Summary JSON](summary.json) · [Correctness checks](validation/README.md)

## Main results by workload

| Workload group | 3.12 first | 3.12 ratio | 3.15 first | 3.15 ratio |
|---|---:|---:|---:|---:|
| Main corpus | 21/22 | 1.279× | 20/22 | 1.259× |
| Small corpus | 8/8 | 1.223× | 8/8 | 1.192× |
| Package data | 29/29 | 1.317× | 28/29 | 1.319× |
| Generated | 9/9 | 1.258× | 9/9 | 1.208× |
| All public files | 58/59 | 1.290× | 56/59 | 1.279× |

The public-file row combines the first three groups. The main and small groups use all 30 single JSON files from the selected directories in simdjson-data. The small group counts three related geographic examples separately. The package group contains 29 files from four Python wheels. We used results on these workloads during development, including when tuning allocation order for the collector.

The changing-requests case decodes 5,000 different messages one at a time. A batch repeats the same sequence of documents. Time per message divides median elapsed time by the number of calls and includes loop overhead and result cleanup.

| CPython | JetJSON | Best alternative | Alternative rate | JetJSON per message |
|---|---:|---|---:|---:|
| 3.12.14 | 179.3 MB/s | msgspec | 159.6 MB/s | 0.656 µs |
| 3.15.2 | 197.7 MB/s | msgspec | 175.2 MB/s | 0.595 µs |

### Cases where another decoder led

| CPython | Case | JetJSON MB/s | Best alternative | MB/s | Ratio |
|---|---|---:|---|---:|---:|
| 3.12.14 | canada | 165.3 | yyjson | 172.7 | 0.957× |
| 3.15.2 | canada | 199.9 | yyjson | 248.5 | 0.805× |
| 3.15.2 | marine_ik | 137.7 | yyjson | 146.8 | 0.938× |
| 3.15.2 | botocore/endpoints | 91.7 | jiter | 95.9 | 0.956× |

The overall rank uses each decoder’s median across all 105 measurements of that case. The process counts use three separate sets of 35 measurements. Pooling can produce a different ranking from counting wins across processes. The tables flag differences of 5% or less as close. This is a descriptive threshold and does not establish statistical significance.

## One pass through the 59 public files

Each decoder read all 59 public files once in each of 12 fresh processes per interpreter with normal cyclic GC. Every result was released before decoding the next file. There was no warm-up on these files. A separate parent process checked output before the timing runs. The timed processes imported the libraries and loaded all input bytes before timing. A full collection before each decoder was outside the timer.

The document order varied between processes and was identical across decoders within each process. Every decoder occupied every position in the running order once. Keys and other scalars could recur within or across files. All 12 decoders that matched every public input took part, including JetJSON. The yyjson binding had some string mismatches.

These rates divide 27,083,939 input bytes by the median time to finish a whole pass. Large or expensive files contribute more to total time here than in the equally weighted comparison. The first-place counts show how often a decoder finished the pass fastest within the same process.

| Decoder | 3.12 ms | 3.12 MB/s | 3.12 first | 3.15 ms | 3.15 MB/s | 3.15 first |
|---|---:|---:|---:|---:|---:|---:|
| JetJSON | 188.16 | 143.9 | 8/12 | 168.67 | 160.6 | 6/12 |
| orjson | 234.20 | 115.6 | 2/12 | 166.91 | 162.3 | 4/12 |
| msgspec | 237.95 | 113.8 | 1/12 | 193.90 | 139.7 | 2/12 |
| pysimdjson | 261.16 | 103.7 | 0/12 | 240.46 | 112.6 | 0/12 |
| yapic.json | 278.41 | 97.3 | 0/12 | 303.17 | 89.3 | 0/12 |
| jiter | 294.34 | 92.0 | 0/12 | 262.70 | 103.1 | 0/12 |
| pyyjson | 315.18 | 85.9 | 0/12 | 300.24 | 90.2 | 0/12 |
| cysimdjson | 323.60 | 83.7 | 0/12 | 336.73 | 80.4 | 0/12 |
| ujson | 329.81 | 82.1 | 0/12 | 301.46 | 89.8 | 0/12 |
| pydantic-core | 352.78 | 76.8 | 1/12 | 363.43 | 74.5 | 0/12 |
| python-rapidjson | 435.45 | 62.2 | 0/12 | 376.01 | 72.0 | 0/12 |
| json | 489.30 | 55.4 | 0/12 | 485.03 | 55.8 | 0/12 |

The median is the midpoint of the sixth and seventh elapsed times for each decoder. On CPython 3.15, orjson’s median was about 1% lower than JetJSON’s even though JetJSON finished first in more individual trials. That order changed in the separate-process comparison below.

The raw files for [CPython 3.12](first-pass/cp312.json) and [CPython 3.15](first-pass/cp315.json) record document order, decoder order, hash seeds and elapsed times.

### Keeping all 59 results

This second experiment measures parsing when the caller keeps the decoded data for later use. We ran another 12 fresh processes per interpreter. Each pass used the same document order, decoder order and hash seed as the corresponding pass above. We appended each result to a list and stopped the clock before releasing that list. The timings include the append operations and any cyclic collection triggered during the pass.

| CPython | JetJSON median | Best alternative | Alternative median | JetJSON first | Alternative first |
|---|---:|---|---:|---:|---:|
| 3.12.14 | 157.41 ms | msgspec | 178.89 ms | 8/12 | 3/12 |
| 3.15.2 | 151.71 ms | orjson | 173.50 ms | 7/12 | 2/12 |

The raw times and summaries cover all 12 decoders on [CPython 3.12](retained/cp312.json) and [CPython 3.15](retained/cp315.json).

### One decoder per process

The 12-pass results varied from trial to trial. In a separate check, each decoder ran in its own fresh process for each pass, so it could not inherit another decoder’s allocation history. We recorded elapsed time and the CPU time charged to the process during the same pass. We kept all 48 trials for each interpreter, decoder and result lifetime, covering 2,304 processes. Each trial used the same file order and Python hash seed for all its decoders.

These are median times. Each alternative is the one with the lowest median for that clock and condition. This experiment uses new trials and does not change the results above.

| CPython | Result lifetime | JetJSON wall | Best alternative wall | JetJSON CPU | Best alternative CPU |
|---|---|---:|---:|---:|---:|
| 3.12.14 | Release each | 136.65 ms | msgspec 176.46 ms | 136.59 ms | msgspec 176.41 ms |
| 3.12.14 | Keep all | 151.50 ms | msgspec 192.50 ms | 149.72 ms | msgspec 192.44 ms |
| 3.15.2 | Release each | 146.35 ms | msgspec 180.77 ms | 146.33 ms | msgspec 180.73 ms |
| 3.15.2 | Keep all | 164.47 ms | msgspec 182.48 ms | 164.44 ms | msgspec 182.46 ms |

[All medians, quartiles and first-place counts](isolated/README.md) · [All 2,304 times](isolated/samples.csv)

## Examples from other parsers

We fixed the 0.1.4 source archive before selecting these examples. We inspected the [source distributions](fixtures/sources.json) for all 14 third-party packages in the main and expanded comparisons. The selection yielded 22 files totaling 1,002,333 bytes. The contributing packages were jiter, msgspec, orjson, pyjson5, ujson.

The [selection script](fixtures.py) reads regular .json files, including gzip, bzip2 and xz compressed examples, from 1 KiB to 10 MiB after decompression. It keeps UTF-8 documents that Python can read and serialize as finite JSON. It removes duplicates and documents in the previous sets after sorting object keys and normalizing formatting and escapes. Related documents can still appear.

We processed packages alphabetically, sorted files by byte length and then path, and took up to eight evenly spaced positions in each package. We used the same 12 alternatives and matching rules as in the primary comparison. Each interpreter ran one process with 17 shuffled rounds, a 750,000-byte batch target and normal cyclic GC. These results are separate from the original 68 workloads.

| CPython | First | Lead over 5% | vs fastest alternative | vs orjson | vs msgspec | vs json.loads |
|---|---:|---:|---:|---:|---:|---:|
| 3.12.14 | 17/22 | 16/22 | 1.289× | 1.43× | 1.63× | 4.68× |
| 3.15.2 | 16/22 | 15/22 | 1.220× | 1.35× | 1.54× | 4.37× |

Each file counts equally. All eight selections from the orjson source archive are Cargo checksum manifests. The largest document, ujson’s sample file, accounts for 68.6% of the input bytes. Jiter’s examples include arrays of numbers and strings. These files are examples and build metadata, so the results may differ from application traffic.

Every JetJSON result matched Python. The per-file table records the exclusions for other decoders, including integer values returned as floats and a recursion limit on the ujson sample. Pairwise ratios include only the files on which both decoders matched.

| Source package | Files | 3.12 first | 3.12 ratio | 3.15 first | 3.15 ratio |
|---|---:|---:|---:|---:|---:|
| jiter | 8 | 4/8 | 1.090× | 3/8 | 1.006× |
| msgspec | 1 | 1/1 | 1.300× | 1/1 | 1.124× |
| orjson | 8 | 7/8 | 1.458× | 7/8 | 1.388× |
| pyjson5 | 1 | 1/1 | 1.606× | 1/1 | 1.713× |
| ujson | 4 | 4/4 | 1.327× | 4/4 | 1.301× |

[Selected files](fixtures/selected.json) · [Results and exclusions](fixtures/tables.md) · [CSV](fixtures/throughput.csv)

## 49 additional public files

This comparison includes 22 files also used to evaluate JetJSON 0.1.2. They cover country descriptions and geography from countryinfo 0.1.2, a theme and schema from Altair 5.5.0 and discovery documents from google-api-python-client 2.176.0.

The remaining 27 were selected for the 0.1.3 comparison. We knew the results on these files from that release before starting 0.1.4 development. They include notebook schemas from nbformat 5.10.4, chart templates and a validator registry from Plotly 6.3.0, and resource integrity metadata from Bokeh 3.8.2. Some files are closely related and one is an empty object. Each receives the same weight as a large file. The [manifest](holdout/inputs.json) gives wheel hashes and filenames.

Within each wheel we sorted JSON files by uncompressed byte length, using filenames to break ties. We took up to ten evenly spaced positions including both endpoints. Two notebook schema paths contained identical bytes and were counted once. The 49 distinct files total 11,648,793 bytes. Each interpreter ran one fresh process with 17 rounds and normal GC. These results are separate from the main 68 workloads.

| CPython | Files | First | Lead over 5% | vs fastest alternative | vs orjson | vs msgspec | vs json.loads |
|---|---|---:|---:|---:|---:|---:|---:|
| 3.12.14 | Earlier 22 | 19/22 | 17/22 | 1.159× | 1.27× | 1.31× | 3.36× |
| 3.12.14 | Later 27 | 25/27 | 25/27 | 1.335× | 1.55× | 1.51× | 5.16× |
| 3.12.14 | All 49 | 44/49 | 42/49 | 1.253× | 1.42× | 1.41× | 4.25× |
| 3.15.2 | Earlier 22 | 19/22 | 19/22 | 1.219× | 1.40× | 1.38× | 3.71× |
| 3.15.2 | Later 27 | 25/27 | 24/27 | 1.309× | 1.49× | 1.52× | 4.87× |
| 3.15.2 | All 49 | 44/49 | 43/49 | 1.268× | 1.45× | 1.46× | 4.31× |

The two largest files, Google’s compute.alpha discovery document and Plotly’s validator registry, contain 8,775,377 bytes together (75.3% of this set). To measure the impact on a batch, we repeated the one-pass test with these 49 files. It uses the same balanced order, fresh processes and normal GC as the 59-file test. Only decoders matching every input are included.

| CPython | JetJSON median | Best alternative | Alternative median | JetJSON first | Alternative first |
|---|---:|---|---:|---:|---:|
| 3.12.14 | 63.90 ms | jiter | 60.38 ms | 3/12 | 6/12 |
| 3.15.2 | 74.06 ms | jiter | 69.88 ms | 4/12 | 6/12 |

[Results on all 49 files](holdout/tables.md) · [CSV](holdout/throughput.csv) · [One-pass times on 3.12](holdout/first-pass/cp312.json) · [One-pass times on 3.15](holdout/first-pass/cp315.json)

## Integers and short strings

These ten generated workloads measure the kinds of values targeted by the 0.1.4 changes. They are reported separately to keep the original 68-workload comparison consistent. Each interpreter used one process with normal GC, 35 shuffled rounds and a 1,250,000-byte batch target.

The first five inputs contain 24,000 integers each. The ranges cover 0–255, signed 32-bit, signed 64-bit, unsigned 64-bit and positive integers from 2⁶⁴ through 2⁸⁰−1. A rounded float in place of a Python integer counts as a mismatch. The four string arrays each contain 24,000 hexadecimal labels. They draw from 32 labels or use all distinct labels, with lengths of 6 or 14 characters. The events case combines 8,000 records with unsigned 64-bit IDs, a code, a channel name and a retry count.

| Case | 3.12 MB/s | Best alternative | 3.12 ratio | 3.15 MB/s | Best alternative | 3.15 ratio |
|---|---:|---|---:|---:|---|---:|
| small-integers | 258.2 | orjson | 0.925× | 221.0 | jiter | 0.935× |
| signed-32 | 301.2 | msgspec | 1.227× | 254.3 | orjson | 1.081× |
| signed-64 | 698.5 | jiter | 1.200× | 578.6 | jiter | 1.145× |
| unsigned-64 | 637.0 | orjson | 1.001× | 474.2 | orjson | 0.935× |
| beyond-64 | 416.7 | jiter | 2.298× | 610.6 | jiter | 1.516× |
| repeated-6 | 1055.8 | jiter | 2.769× | 1023.1 | jiter | 2.024× |
| distinct-6 | 281.5 | msgspec | 0.981× | 342.2 | yyjson | 1.045× |
| repeated-14 | 1141.2 | jiter | 1.696× | 1105.2 | jiter | 1.217× |
| distinct-14 | 374.5 | msgspec | 0.745× | 453.9 | msgspec | 0.888× |
| events-64 | 126.9 | msgspec | 1.049× | 119.7 | msgspec | 1.077× |

[Results and exclusions](scalars/tables.md) · [CSV](scalars/throughput.csv)

## Additional decoders and settings

We repeated all 68 workloads in a separate comparison with 15 alternative decoders and 23 competing configurations. Each interpreter ran one process with normal GC, 17 shuffled rounds and a 750,000-byte batch target. The original 12 alternatives participated alongside simplejson, jsonyx and pyjson5. We used simplejson.loads, a reusable jsonyx decoder and pyjson5.decode_utf8. The last library also accepts JSON5 syntax. All inputs here are standard JSON.

The eight extra configurations use msgspec.json.decode, two more string-cache modes each for jiter and pydantic-core (keys only and off), rapidjson’s native number mode, pysimdjson’s loads function and the default date handling in yapic.json. We bound keyword arguments with functools.partial. A faster result qualifies only if every value matches, including exact float values and types.

| CPython | First | Lead over 5% | vs fastest configuration | vs simplejson | vs jsonyx | vs pyjson5 |
|---|---:|---:|---:|---:|---:|---:|
| 3.12.14 | 64/68 | 63/68 | 1.238× | 3.76× (68) | 3.09× (68) | 4.45× (68) |
| 3.15.2 | 60/68 | 58/68 | 1.212× | 3.90× (68) | 3.14× (68) | 4.63× (68) |

The numbers in parentheses count inputs with matching results. The shorter run has a fresh set of timings. Its rankings can differ from those in the main table, even for the same APIs.

[Results for all 24 configurations including JetJSON](configurations/tables.md) · [CSV](configurations/throughput.csv) · [Runner](configurations.py)

## Effect of collection settings

We repeated the main comparison with cyclic GC disabled during timing, keeping Python reference counting active and using identical seeds, iteration counts and round counts. Every decoder ran under the same settings. Each row below compares JetJSON to other decoders under that setting.

| CPython | Cyclic GC | First | vs fastest alternative | vs orjson | vs msgspec | vs json.loads |
|---|---|---:|---:|---:|---:|---:|
| 3.12.14 | On | 67/68 | 1.285× | 1.40× | 1.50× | 3.79× |
| 3.12.14 | Off | 68/68 | 1.306× | 1.41× | 1.51× | 3.82× |
| 3.15.2 | On | 65/68 | 1.269× | 1.40× | 1.47× | 3.80× |
| 3.15.2 | Off | 68/68 | 1.310× | 1.42× | 1.51× | 3.84× |

With cyclic GC enabled, JetJSON can reserve parent containers before children in large inputs. This changes the order in which CPython visits them. With cyclic GC disabled it waits for the closing token and uses the known container size. JetJSON never changes the interpreter’s GC settings.

JetJSON had the highest pooled median rate on all 68 inputs on both interpreters with cyclic GC disabled. Some differences were small. Individual processes did not always agree, as the per-case results show. The main comparison above uses normal collection.

[Per-case results without cyclic GC](no-gc/tables.md) · [CSV](no-gc/throughput.csv)

## Text input and the standard source build

These shorter CPython 3.12 checks used one process per setting, 17 rounds and normal cyclic GC. They use a smaller batch target than the main comparison. The first row is the baseline for this group. The standard build used the source archive with no profile-guided optimization.

| Build | Input | First | vs fastest alternative | vs orjson | vs json.loads |
|---|---|---:|---:|---:|---:|
| Optimized wheel | bytes | 59/68 | 1.217× | 1.34× | 3.66× |
| Optimized wheel | str | 63/68 | 1.263× | 1.36× | 3.43× |
| Standard source build | bytes | 55/68 | 1.174× | 1.28× | 3.50× |

Text throughput counts the equivalent UTF-8 byte length. The input is already a Python string when timing starts. CPython can retain the UTF-8 representation of a previously converted string, so the first call on new non-ASCII text may cost more. The jiter API rejected str and was excluded for text.

[Short-run results](scenarios/tables.md) · [CSV](scenarios/throughput.csv)

## Method

- Every measurement process ran on logical CPU 4 on the same shared Linux host with glibc 2.41. No exclusive ownership or fixed clock frequency was assumed. The CPU supports AVX2, AVX-512 VBMI2 and BMI2. Fallback implementations can have different costs.
- The optimized wheels used GCC 14.2.0 with profile-guided optimization. The training data came from a separate synthetic generator in tools/train.py. The [build manifest](builds.json) identifies the binaries, wheels and source archive.
- We checked each third-party version against the current release listed by the PyPI JSON API on December 26, 2026. The [decoder manifest](decoders.json) records the versions, sources and SHA-256 hashes of the 28 installed native extensions across the two interpreters. Each binary matched its installed distribution’s RECORD entry. Compiling from source on a different system may produce different hashes.
- Each call eagerly builds ordinary Python values. The runner includes Python call overhead. It releases the returned objects immediately except in the experiments that explicitly keep all 59 results. File access, input creation, decoder setup and output checks are outside the timer. The comparisons exclude lazy proxies, selective queries, typed schemas and validation-only APIs.
- The runner compares each result with Python’s json.loads, checking exact types, key order, integers, strings and float hexadecimal representations including signed zero. A JetJSON mismatch aborts the run. Other mismatches exclude only that decoder on that workload. The results tables and raw logs give the reasons.
- The benchmark uses reusable decoders where supported, requests full objects from both simdjson bindings and preserves timestamps as strings in yapic.json. See the [benchmark instructions](../benchmarks/README.md) for the APIs, packages and input sources.
- In the per-file comparisons every decoder gets a warm-up. JetJSON retains bounded sets of short immutable values and field prefixes. Every call builds fresh mutable containers.
- Each main case runs for 35 shuffled rounds in each of three fresh processes. The throughput is total bytes in a batch divided by the median of all 105 batch times. The batch processes the workload max(1, floor(1,250,000 / input_bytes)) times per decoder. The 17-round checks use a 750,000-byte target. All times are retained. MB/s means decimal megabytes per second.

## Reproduce and verify

Run these commands at the extracted project root with the matching JetJSON wheel or optimized source build installed. Repeat separately on CPython 3.12 and 3.15 using different output directories. Choose a permitted CPU number or omit the CPU option. The comparison packages were pinned on December 26, 2026. Some require C or C++ compilers.

    python -m pip install -r benchmarks/requirements.txt
    python results/reproduce.py my-run --fetch --cpu 4
    python results/reproduce.py my-run-without-gc --cpu 4 --no-gc
    python results/first_pass.py my-run/raw/cp312-1.json my-first-pass.json
    python results/first_pass.py my-run/raw/cp312-1.json my-retained.json --retain
    python results/isolated.py my-run/raw/cp312-1.json my-isolated
    python results/isolated_report.py my-run my-isolated --groups cp312
    PYTHONHASHSEED=1234 python results/holdout.py my-holdout.json --fetch --cpu 4
    python results/holdout_pass.py my-holdout.json my-holdout-pass.json
    python results/fixtures.py --fetch
    PYTHONHASHSEED=1234 python results/holdout.py my-fixtures.json --fixtures --cpu 4
    PYTHONHASHSEED=1234 python results/scalars.py my-scalars.json --cpu 4
    python -m pip install -r results/configurations.txt
    PYTHONHASHSEED=1234 python results/configurations.py my-configurations.json --cpu 4

Use cp315 in place of cp312 for Python 3.15. The [primary logs](raw) use Python hash seeds 1234, 42 and 8889 paired with shuffle seeds 137, 173 and 211. The reproduction script requests normal cyclic GC by default. When using benchmarks/run.py directly, pass --gc to retain normal collection.

For the shorter checks, run the following once with the wheel, once with the additional --text flag and once in a separate environment with the standard source install. Use a different output path each time.

    PYTHONHASHSEED=1234 python benchmarks/run.py --suite all --fetch --gc \
        --rounds 17 --target-bytes 750000 --seed 137 --cpu 4 --output wheel-bytes-1.json

The first command below audits the included tables without installing decoders or fetching data. The second also checks the wheels in the complete ZIP and the input bytes. If you skipped the timing runs, use `python results/fixtures.py --fetch` first to download and verify the pinned inputs.

    python results/verify.py
    python results/verify.py --data benchmarks/data --wheels wheels
