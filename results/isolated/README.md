# One decoder per Python process

Each decoder made 48 passes over 59 files (27,083,939 bytes) in each condition on each interpreter. Every pass started in a new process. Each process ran one decoder once through the files. This keeps one decoder’s allocations, garbage collections and caches from affecting the next decoder in the same process.

Wall time measures elapsed time in the application. Process CPU time measures user and system CPU time charged to the process. Both clocks can vary with system load, CPU frequency and virtualization. The times exclude imports, file access, hash checks, decoder setup and a full collection before the pass. Cyclic GC stayed on.

We used the 12 decoders that matched all 59 public inputs, including JetJSON. Each worker imported the same libraries. The parent checked the decoded values separately. Each worker checked the inputs and JetJSON binary against the reference run. There was no warm-up pass.

In the release test, the caller dropped each result immediately. In the retention test, the caller appended every result to a list and stopped both clocks before releasing it. Wall time includes the two CPU clock reads.

There were four blocks of 12 trials. Within a block each decoder ran once at every position and followed every other decoder exactly once for each condition. The two conditions took turns going first. Each trial used a different file order and Python hash seed, shared by all decoders in both conditions.

Times are medians in milliseconds. The middle 50% shows the 25th and 75th percentiles using linear interpolation. First counts the trials with the shortest time. Small differences in medians can change across runs. All timings are included.

[Individual times](samples.csv) · [Block medians and quartiles](summary.json) · [Raw records](raw) · [Runner](../isolated.py)

## CPython 3.12.14 · Release each result

| Decoder | Wall ms | Middle 50% | Wall first | CPU ms | Middle 50% | CPU first |
|---|---:|---:|---:|---:|---:|---:|
| JetJSON | 136.65 | 121.24–170.43 | 34/48 | 136.59 | 121.13–168.94 | 34/48 |
| msgspec | 176.46 | 157.15–216.79 | 9/48 | 176.41 | 157.11–216.75 | 9/48 |
| orjson | 200.35 | 177.51–236.36 | 2/48 | 200.18 | 177.48–236.30 | 2/48 |
| yapic.json | 217.86 | 191.44–243.73 | 1/48 | 217.82 | 191.40–239.01 | 1/48 |
| pysimdjson | 223.39 | 198.70–284.58 | 1/48 | 223.34 | 198.66–276.55 | 1/48 |
| ujson | 237.56 | 210.23–273.38 | 0/48 | 237.52 | 210.19–273.32 | 0/48 |
| pyyjson | 245.10 | 203.12–282.77 | 1/48 | 244.72 | 203.04–282.27 | 1/48 |
| cysimdjson | 246.26 | 221.39–299.13 | 0/48 | 246.21 | 221.35–299.07 | 0/48 |
| jiter | 247.14 | 212.41–294.28 | 0/48 | 247.08 | 212.36–283.52 | 0/48 |
| pydantic-core | 275.18 | 253.60–326.08 | 0/48 | 274.97 | 253.52–326.05 | 0/48 |
| json | 368.56 | 341.51–410.97 | 0/48 | 368.51 | 341.45–410.90 | 0/48 |
| python-rapidjson | 397.93 | 345.17–436.80 | 0/48 | 394.76 | 345.12–435.65 | 0/48 |

## CPython 3.12.14 · Keep all results

| Decoder | Wall ms | Middle 50% | Wall first | CPU ms | Middle 50% | CPU first |
|---|---:|---:|---:|---:|---:|---:|
| JetJSON | 151.50 | 137.12–180.05 | 36/48 | 149.72 | 137.06–180.00 | 37/48 |
| msgspec | 192.50 | 168.31–210.28 | 10/48 | 192.44 | 167.65–210.24 | 9/48 |
| orjson | 224.27 | 195.21–257.83 | 2/48 | 224.23 | 195.14–257.76 | 2/48 |
| yapic.json | 257.64 | 235.37–317.56 | 0/48 | 257.60 | 235.34–309.98 | 0/48 |
| jiter | 261.80 | 221.14–348.75 | 0/48 | 260.72 | 217.62–332.41 | 0/48 |
| pyyjson | 266.93 | 223.83–339.87 | 0/48 | 266.84 | 223.77–339.40 | 0/48 |
| ujson | 270.75 | 235.71–365.93 | 0/48 | 270.72 | 235.66–353.99 | 0/48 |
| pysimdjson | 272.68 | 241.61–320.89 | 0/48 | 272.63 | 241.19–314.76 | 0/48 |
| pydantic-core | 288.45 | 249.87–350.80 | 0/48 | 288.40 | 249.84–345.12 | 0/48 |
| cysimdjson | 342.41 | 276.13–409.41 | 0/48 | 342.36 | 276.07–404.79 | 0/48 |
| json | 405.90 | 367.44–480.72 | 0/48 | 405.83 | 367.39–479.26 | 0/48 |
| python-rapidjson | 412.15 | 368.54–483.93 | 0/48 | 408.76 | 367.71–458.83 | 0/48 |

## CPython 3.15.2 · Release each result

| Decoder | Wall ms | Middle 50% | Wall first | CPU ms | Middle 50% | CPU first |
|---|---:|---:|---:|---:|---:|---:|
| JetJSON | 146.35 | 123.74–163.47 | 31/48 | 146.33 | 123.72–163.45 | 31/48 |
| msgspec | 180.77 | 150.78–223.67 | 9/48 | 180.73 | 150.67–223.61 | 9/48 |
| orjson | 187.17 | 170.21–234.86 | 6/48 | 187.08 | 170.19–234.82 | 6/48 |
| yapic.json | 214.47 | 186.94–272.47 | 1/48 | 213.82 | 186.92–272.44 | 1/48 |
| pyyjson | 217.01 | 201.33–265.93 | 0/48 | 216.89 | 201.31–265.91 | 0/48 |
| pysimdjson | 225.82 | 200.48–291.26 | 1/48 | 225.80 | 200.46–291.22 | 1/48 |
| ujson | 229.14 | 201.77–279.03 | 0/48 | 228.83 | 201.72–278.99 | 0/48 |
| jiter | 247.56 | 221.57–294.74 | 0/48 | 247.54 | 221.52–294.72 | 0/48 |
| cysimdjson | 254.29 | 221.80–310.57 | 0/48 | 254.27 | 221.78–310.29 | 0/48 |
| pydantic-core | 292.84 | 258.96–370.66 | 0/48 | 292.81 | 258.94–361.69 | 0/48 |
| python-rapidjson | 384.45 | 341.67–464.74 | 0/48 | 381.38 | 341.64–461.65 | 0/48 |
| json | 404.53 | 332.84–513.67 | 0/48 | 400.59 | 332.78–504.21 | 0/48 |

## CPython 3.15.2 · Keep all results

| Decoder | Wall ms | Middle 50% | Wall first | CPU ms | Middle 50% | CPU first |
|---|---:|---:|---:|---:|---:|---:|
| JetJSON | 164.47 | 137.58–198.24 | 27/48 | 164.44 | 137.56–198.22 | 27/48 |
| msgspec | 182.48 | 156.53–237.82 | 9/48 | 182.46 | 156.51–230.36 | 9/48 |
| orjson | 214.38 | 192.44–240.62 | 8/48 | 213.15 | 192.39–240.50 | 8/48 |
| pyyjson | 258.33 | 220.56–300.88 | 1/48 | 258.19 | 220.49–300.84 | 1/48 |
| ujson | 267.17 | 220.20–312.08 | 0/48 | 267.11 | 220.18–312.05 | 0/48 |
| yapic.json | 267.54 | 221.13–310.50 | 2/48 | 267.49 | 221.11–308.13 | 2/48 |
| jiter | 271.78 | 240.21–325.78 | 1/48 | 271.75 | 240.10–324.71 | 1/48 |
| pysimdjson | 281.57 | 228.23–339.49 | 0/48 | 281.54 | 228.20–327.78 | 0/48 |
| cysimdjson | 324.22 | 273.61–383.92 | 0/48 | 323.88 | 273.26–383.90 | 0/48 |
| pydantic-core | 348.72 | 292.61–425.55 | 0/48 | 348.68 | 289.39–414.71 | 0/48 |
| python-rapidjson | 387.82 | 336.81–467.18 | 0/48 | 387.77 | 336.79–467.06 | 0/48 |
| json | 442.95 | 401.68–533.28 | 0/48 | 442.40 | 401.63–521.03 | 0/48 |
