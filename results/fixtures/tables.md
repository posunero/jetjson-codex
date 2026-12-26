# JetJSON throughput and ranking

## CPython 3.12.14 · Cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Package data | 17/22 | 17 | 16 | 2 | 4 | 1.289× | 1.289 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Package data |
|---|---|---:|
| json | 3.12.14 | 4.679× (22) |
| msgspec | 0.23.0 | 1.625× (22) |
| orjson | 3.13.0 | 1.428× (21) |
| ujson | 6.1.0 | 2.971× (22) |
| pydantic-core | 2.50.5 | 2.343× (21) |
| jiter | 0.21.0 | 1.472× (21) |
| python-rapidjson | 1.26 | 3.764× (22) |
| yyjson | 4.0.6 | 1.783× (18) |
| pyyjson | 0.2.0 | 1.957× (21) |
| pysimdjson | 8.0.0 | 2.030× (21) |
| cysimdjson | 26.27 | 1.971× (21) |
| yapic.json | 1.9.5 | 2.170× (21) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| jiter/01-true_object | 463.9 | msgspec | 288.2 | 1.609× | 1/1 |
| jiter/02-pass1 | 544.7 | orjson | 417.9 | 1.304× | 1/1 |
| jiter/03-short_numbers | 336.4 | orjson | 202.5 | 1.661× | 1/1 |
| jiter/04-short_floats | 300.4 | orjson | 362.7 | **0.828×** | 0/1 |
| jiter/05-doubles_array | 491.0 | orjson | 691.6 | **0.710×** | 0/1 |
| jiter/06-floats_array | 658.8 | orjson | 672.1 | **0.980×∗** | 0/1 |
| jiter/07-massive_ints_array | 361.0 | jiter | 344.5 | 1.048×∗ | 1/1 |
| jiter/08-string_array_unique | 340.8 | yyjson | 359.8 | **0.947×** | 0/1 |
| msgspec/01-scm_file_list | 1,528.9 | orjson | 1,176.4 | 1.300× | 1/1 |
| orjson/01-.cargo-checksum | 1,722.3 | jiter | 1,082.3 | 1.591× | 1/1 |
| orjson/02-.cargo-checksum | 1,688.8 | jiter | 1,139.6 | 1.482× | 1/1 |
| orjson/03-.cargo-checksum | 1,830.3 | jiter | 1,100.2 | 1.664× | 1/1 |
| orjson/04-.cargo-checksum | 1,763.6 | jiter | 1,027.6 | 1.716× | 1/1 |
| orjson/05-.cargo-checksum | 1,833.6 | jiter | 1,276.5 | 1.436× | 1/1 |
| orjson/06-.cargo-checksum | 1,881.9 | jiter | 1,254.6 | 1.500× | 1/1 |
| orjson/07-.cargo-checksum | 1,856.3 | jiter | 1,165.2 | 1.593× | 1/1 |
| orjson/08-.cargo-checksum | 954.1 | jiter | 1,077.5 | **0.885×** | 0/1 |
| pyjson5/01-npm-package | 725.3 | jiter | 451.7 | 1.606× | 1/1 |
| ujson/01-comprehensive | 532.4 | orjson | 376.1 | 1.416× | 1/1 |
| ujson/02-scm_file_list | 2,240.9 | jiter | 1,639.6 | 1.367× | 1/1 |
| ujson/03-334-reproducer | 785.6 | orjson | 619.1 | 1.269× | 1/1 |
| ujson/04-sample | 751.4 | yapic.json | 594.3 | 1.264× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| cysimdjson | RuntimeError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | jiter/07-massive_ints_array |
| jiter | ValueError: recursion limit exceeded at line 460 column 145 | ujson/04-sample |
| orjson | ValueError: expected int, got float | jiter/07-massive_ints_array |
| pydantic-core | ValueError: recursion limit exceeded at line 460 column 145 | ujson/04-sample |
| pysimdjson | ValueError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | jiter/07-massive_ints_array |
| pyyjson | ValueError: expected int, got float | jiter/07-massive_ints_array |
| yapic.json | ValueError: expected int, got float | jiter/07-massive_ints_array |
| yyjson | ValueError: different keys or insertion order | jiter/02-pass1, ujson/04-sample |
| yyjson | ValueError: different str value | ujson/01-comprehensive |
| yyjson | ValueError: expected int, got float | jiter/07-massive_ints_array |

## CPython 3.15.2 · Cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Package data | 16/22 | 16 | 15 | 4 | 3 | 1.220× | 1.220 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Package data |
|---|---|---:|
| json | 3.15.2 | 4.371× (22) |
| msgspec | 0.23.0 | 1.542× (22) |
| orjson | 3.13.0 | 1.348× (21) |
| ujson | 6.1.0 | 2.685× (22) |
| pydantic-core | 2.50.5 | 2.212× (21) |
| jiter | 0.21.0 | 1.416× (21) |
| python-rapidjson | 1.26 | 3.800× (22) |
| yyjson | 4.0.6 | 1.754× (18) |
| pyyjson | 0.2.0 | 1.895× (21) |
| pysimdjson | 8.0.0 | 1.970× (21) |
| cysimdjson | 26.27 | 1.862× (21) |
| yapic.json | 1.9.5 | 2.085× (21) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| jiter/01-true_object | 501.7 | orjson | 315.3 | 1.591× | 1/1 |
| jiter/02-pass1 | 435.3 | orjson | 436.3 | **0.998×∗** | 0/1 |
| jiter/03-short_numbers | 401.7 | orjson | 418.2 | **0.961×∗** | 0/1 |
| jiter/04-short_floats | 306.2 | orjson | 343.9 | **0.890×** | 0/1 |
| jiter/05-doubles_array | 572.2 | orjson | 610.4 | **0.937×** | 0/1 |
| jiter/06-floats_array | 647.2 | orjson | 626.4 | 1.033×∗ | 1/1 |
| jiter/07-massive_ints_array | 337.7 | jiter | 449.7 | **0.751×** | 0/1 |
| jiter/08-string_array_unique | 304.2 | msgspec | 286.7 | 1.061× | 1/1 |
| msgspec/01-scm_file_list | 1,169.8 | jiter | 1,041.0 | 1.124× | 1/1 |
| orjson/01-.cargo-checksum | 1,155.7 | jiter | 1,058.7 | 1.092× | 1/1 |
| orjson/02-.cargo-checksum | 1,602.3 | jiter | 1,138.8 | 1.407× | 1/1 |
| orjson/03-.cargo-checksum | 1,932.7 | jiter | 1,139.1 | 1.697× | 1/1 |
| orjson/04-.cargo-checksum | 1,332.1 | msgspec | 913.6 | 1.458× | 1/1 |
| orjson/05-.cargo-checksum | 1,719.0 | jiter | 1,125.9 | 1.527× | 1/1 |
| orjson/06-.cargo-checksum | 1,835.8 | msgspec | 1,028.3 | 1.785× | 1/1 |
| orjson/07-.cargo-checksum | 1,575.8 | jiter | 1,162.9 | 1.355× | 1/1 |
| orjson/08-.cargo-checksum | 1,089.9 | jiter | 1,108.8 | **0.983×∗** | 0/1 |
| pyjson5/01-npm-package | 736.1 | orjson | 429.8 | 1.713× | 1/1 |
| ujson/01-comprehensive | 253.5 | jiter | 223.9 | 1.132× | 1/1 |
| ujson/02-scm_file_list | 1,835.2 | yyjson | 1,235.1 | 1.486× | 1/1 |
| ujson/03-334-reproducer | 640.9 | jiter | 439.8 | 1.457× | 1/1 |
| ujson/04-sample | 676.1 | pysimdjson | 578.0 | 1.170× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| cysimdjson | RuntimeError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | jiter/07-massive_ints_array |
| jiter | ValueError: recursion limit exceeded at line 460 column 145 | ujson/04-sample |
| orjson | ValueError: expected int, got float | jiter/07-massive_ints_array |
| pydantic-core | ValueError: recursion limit exceeded at line 460 column 145 | ujson/04-sample |
| pysimdjson | ValueError: BIGINT_ERROR: Big integer value that cannot be represented using 64 bits | jiter/07-massive_ints_array |
| pyyjson | ValueError: expected int, got float | jiter/07-massive_ints_array |
| yapic.json | ValueError: expected int, got float | jiter/07-massive_ints_array |
| yyjson | ValueError: different keys or insertion order | jiter/02-pass1, ujson/04-sample |
| yyjson | ValueError: different str value | ujson/01-comprehensive |
| yyjson | ValueError: expected int, got float | jiter/07-massive_ints_array |
