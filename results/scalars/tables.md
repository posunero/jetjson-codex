# JetJSON throughput and ranking

## CPython 3.12.14 · Cyclic GC enabled

Each rate uses the median of 35 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Generated | 7/10 | 7 | 5 | 3 | 2 | 1.274× | 1.274 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Generated |
|---|---|---:|
| json | 3.12.14 | 2.965× (10) |
| msgspec | 0.23.0 | 1.423× (10) |
| orjson | 3.13.0 | 1.315× (9) |
| ujson | 6.1.0 | 2.216× (10) |
| pydantic-core | 2.50.5 | 2.822× (10) |
| jiter | 0.21.0 | 1.875× (10) |
| python-rapidjson | 1.26 | 3.090× (10) |
| yyjson | 4.0.6 | 1.480× (9) |
| pyyjson | 0.2.0 | 1.600× (9) |
| pysimdjson | 8.0.0 | 1.813× (9) |
| cysimdjson | 26.27 | 1.877× (9) |
| yapic.json | 1.9.5 | 1.610× (7) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-integers | 258.2 | orjson | 279.0 | **0.925×** | 0/1 |
| signed-32 | 301.2 | msgspec | 245.4 | 1.227× | 1/1 |
| signed-64 | 698.5 | jiter | 581.9 | 1.200× | 1/1 |
| unsigned-64 | 637.0 | orjson | 636.4 | 1.001×∗ | 1/1 |
| beyond-64 | 416.7 | jiter | 181.3 | 2.298× | 1/1 |
| repeated-6 | 1,055.8 | jiter | 381.3 | 2.769× | 1/1 |
| distinct-6 | 281.5 | msgspec | 287.1 | **0.981×∗** | 0/1 |
| repeated-14 | 1,141.2 | jiter | 672.7 | 1.696× | 1/1 |
| distinct-14 | 374.5 | msgspec | 502.8 | **0.745×** | 0/1 |
| events-64 | 126.9 | msgspec | 121.0 | 1.049×∗ | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| cysimdjson | RuntimeError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | beyond-64 |
| orjson | ValueError: expected int, got float | beyond-64 |
| pysimdjson | ValueError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | beyond-64 |
| pyyjson | ValueError: expected int, got float | beyond-64 |
| yapic.json | ValueError: expected int, got float | unsigned-64, beyond-64, events-64 |
| yyjson | ValueError: expected int, got float | beyond-64 |

## CPython 3.15.2 · Cyclic GC enabled

Each rate uses the median of 35 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Generated | 7/10 | 7 | 6 | 1 | 3 | 1.150× | 1.150 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Generated |
|---|---|---:|
| json | 3.15.2 | 2.726× (10) |
| msgspec | 0.23.0 | 1.409× (10) |
| orjson | 3.13.0 | 1.284× (9) |
| ujson | 6.1.0 | 2.072× (10) |
| pydantic-core | 2.50.5 | 2.667× (10) |
| jiter | 0.21.0 | 1.566× (10) |
| python-rapidjson | 1.26 | 3.028× (10) |
| yyjson | 4.0.6 | 1.315× (9) |
| pyyjson | 0.2.0 | 1.512× (9) |
| pysimdjson | 8.0.0 | 1.780× (9) |
| cysimdjson | 26.27 | 1.799× (9) |
| yapic.json | 1.9.5 | 1.569× (7) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-integers | 221.0 | jiter | 236.4 | **0.935×** | 0/1 |
| signed-32 | 254.3 | orjson | 235.2 | 1.081× | 1/1 |
| signed-64 | 578.6 | jiter | 505.3 | 1.145× | 1/1 |
| unsigned-64 | 474.2 | orjson | 507.2 | **0.935×** | 0/1 |
| beyond-64 | 610.6 | jiter | 402.6 | 1.516× | 1/1 |
| repeated-6 | 1,023.1 | jiter | 505.5 | 2.024× | 1/1 |
| distinct-6 | 342.2 | yyjson | 327.6 | 1.045×∗ | 1/1 |
| repeated-14 | 1,105.2 | jiter | 908.0 | 1.217× | 1/1 |
| distinct-14 | 453.9 | msgspec | 510.9 | **0.888×** | 0/1 |
| events-64 | 119.7 | msgspec | 111.2 | 1.077× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| cysimdjson | RuntimeError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | beyond-64 |
| orjson | ValueError: expected int, got float | beyond-64 |
| pysimdjson | ValueError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | beyond-64 |
| pyyjson | ValueError: expected int, got float | beyond-64 |
| yapic.json | ValueError: expected int, got float | unsigned-64, beyond-64, events-64 |
| yyjson | ValueError: expected int, got float | beyond-64 |
