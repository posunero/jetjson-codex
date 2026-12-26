# JetJSON throughput and ranking

## CPython 3.12.14 · Cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Package data | 44/49 | 44 | 42 | 4 | 3 | 1.253× | 1.253 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Package data |
|---|---|---:|
| json | 3.12.14 | 4.255× (49) |
| msgspec | 0.23.0 | 1.414× (49) |
| orjson | 3.13.0 | 1.418× (49) |
| ujson | 6.1.0 | 2.570× (49) |
| pydantic-core | 2.50.5 | 2.227× (49) |
| jiter | 0.21.0 | 1.383× (49) |
| python-rapidjson | 1.26 | 3.286× (49) |
| yyjson | 4.0.6 | 1.925× (34) |
| pyyjson | 0.2.0 | 2.013× (49) |
| pysimdjson | 8.0.0 | 2.230× (49) |
| cysimdjson | 26.27 | 2.079× (49) |
| yapic.json | 1.9.5 | 1.974× (49) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| countryinfo/jan_mayen | 351.6 | msgspec | 269.1 | 1.306× | 1/1 |
| countryinfo/aruba | 332.9 | msgspec | 254.0 | 1.311× | 1/1 |
| countryinfo/dominica | 338.8 | orjson | 269.7 | 1.256× | 1/1 |
| countryinfo/saint_kitts_and_nevis | 463.6 | jiter | 363.0 | 1.277× | 1/1 |
| countryinfo/belgium | 409.6 | orjson | 307.7 | 1.331× | 1/1 |
| countryinfo/slovakia | 298.5 | orjson | 293.1 | 1.019×∗ | 1/1 |
| countryinfo/senegal | 358.9 | orjson | 326.3 | 1.100× | 1/1 |
| countryinfo/nigeria | 336.8 | orjson | 298.8 | 1.127× | 1/1 |
| countryinfo/italy | 344.1 | orjson | 266.4 | 1.292× | 1/1 |
| countryinfo/canada | 124.4 | orjson | 145.6 | **0.854×** | 0/1 |
| altair/vega-themes | 485.7 | orjson | 405.5 | 1.198× | 1/1 |
| altair/vega-lite-schema | 276.4 | jiter | 293.0 | **0.943×** | 0/1 |
| google-api-python-client/youtubeAnalytics.v1 | 869.3 | msgspec | 604.0 | 1.439× | 1/1 |
| google-api-python-client/gmailpostmastertools.v1 | 758.5 | msgspec | 556.5 | 1.363× | 1/1 |
| google-api-python-client/fcm.v1 | 995.9 | jiter | 817.4 | 1.218× | 1/1 |
| google-api-python-client/secretmanager.v1beta1 | 769.9 | jiter | 639.2 | 1.204× | 1/1 |
| google-api-python-client/apigateway.v1 | 659.8 | jiter | 529.5 | 1.246× | 1/1 |
| google-api-python-client/recaptchaenterprise.v1 | 516.4 | jiter | 483.2 | 1.069× | 1/1 |
| google-api-python-client/jobs.v3 | 544.1 | jiter | 511.3 | 1.064× | 1/1 |
| google-api-python-client/drive.v3 | 310.9 | orjson | 315.6 | **0.985×∗** | 0/1 |
| google-api-python-client/run.v2 | 357.5 | msgspec | 322.0 | 1.110× | 1/1 |
| google-api-python-client/compute.alpha | 163.5 | jiter | 162.7 | 1.005×∗ | 1/1 |
| nbformat/nbformat.v3.schema | 429.0 | orjson | 464.1 | **0.924×** | 0/1 |
| nbformat/nbformat.v4.0.schema | 570.5 | msgspec | 484.1 | 1.179× | 1/1 |
| nbformat/nbformat.v4.1.schema | 657.0 | jiter | 472.5 | 1.391× | 1/1 |
| nbformat/nbformat.v4.2.schema | 613.2 | jiter | 465.2 | 1.318× | 1/1 |
| nbformat/nbformat.v4.3.schema | 479.3 | jiter | 403.8 | 1.187× | 1/1 |
| nbformat/nbformat.v4.4.schema | 701.3 | jiter | 493.3 | 1.422× | 1/1 |
| nbformat/nbformat.v4.5.schema | 617.6 | jiter | 477.1 | 1.295× | 1/1 |
| plotly/ygridoff | 280.5 | msgspec | 157.3 | 1.783× | 1/1 |
| plotly/xgridoff | 272.4 | msgspec | 187.0 | 1.457× | 1/1 |
| plotly/install | 796.6 | msgspec | 451.6 | 1.764× | 1/1 |
| plotly/presentation | 260.5 | msgspec | 193.7 | 1.345× | 1/1 |
| plotly/package | 846.7 | jiter | 553.3 | 1.530× | 1/1 |
| plotly/ggplot2 | 296.3 | msgspec | 262.9 | 1.127× | 1/1 |
| plotly/plotly_white | 332.1 | orjson | 218.3 | 1.521× | 1/1 |
| plotly/plotly_dark | 287.0 | msgspec | 247.9 | 1.158× | 1/1 |
| plotly/seaborn | 385.6 | msgspec | 276.9 | 1.393× | 1/1 |
| plotly/_validators | 134.7 | jiter | 124.9 | 1.078× | 1/1 |
| bokeh/0.1.0 | 45.4 | orjson | 47.3 | **0.959×∗** | 0/1 |
| bokeh/0.5.2 | 1,343.5 | jiter | 1,211.2 | 1.109× | 1/1 |
| bokeh/0.9.1 | 1,382.0 | jiter | 904.5 | 1.528× | 1/1 |
| bokeh/0.12.5 | 1,814.4 | jiter | 1,300.9 | 1.395× | 1/1 |
| bokeh/1.2.0 | 1,714.2 | jiter | 1,205.5 | 1.422× | 1/1 |
| bokeh/3.0.0 | 1,868.7 | jiter | 1,317.1 | 1.419× | 1/1 |
| bokeh/3.4.0 | 1,618.5 | jiter | 1,307.8 | 1.238× | 1/1 |
| bokeh/0.12.14 | 1,865.8 | jiter | 1,215.6 | 1.535× | 1/1 |
| bokeh/2.2.0 | 1,973.3 | jiter | 1,254.2 | 1.573× | 1/1 |
| bokeh/2.4.3 | 2,043.1 | jiter | 1,390.1 | 1.470× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | countryinfo/aruba, countryinfo/dominica, countryinfo/saint_kitts_and_nevis, countryinfo/belgium, countryinfo/slovakia, countryinfo/senegal, countryinfo/nigeria, countryinfo/italy, countryinfo/canada, altair/vega-lite-schema, google-api-python-client/gmailpostmastertools.v1, google-api-python-client/fcm.v1, google-api-python-client/jobs.v3, google-api-python-client/run.v2, google-api-python-client/compute.alpha |

## CPython 3.15.2 · Cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Package data | 44/49 | 44 | 43 | 4 | 2 | 1.268× | 1.268 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Package data |
|---|---|---:|
| json | 3.15.2 | 4.308× (49) |
| msgspec | 0.23.0 | 1.458× (49) |
| orjson | 3.13.0 | 1.451× (49) |
| ujson | 6.1.0 | 2.463× (49) |
| pydantic-core | 2.50.5 | 2.192× (49) |
| jiter | 0.21.0 | 1.363× (49) |
| python-rapidjson | 1.26 | 3.312× (49) |
| yyjson | 4.0.6 | 1.909× (34) |
| pyyjson | 0.2.0 | 2.095× (49) |
| pysimdjson | 8.0.0 | 2.366× (49) |
| cysimdjson | 26.27 | 2.129× (49) |
| yapic.json | 1.9.5 | 2.111× (49) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| countryinfo/jan_mayen | 336.7 | jiter | 277.5 | 1.213× | 1/1 |
| countryinfo/aruba | 482.2 | msgspec | 284.7 | 1.694× | 1/1 |
| countryinfo/dominica | 340.4 | jiter | 228.0 | 1.494× | 1/1 |
| countryinfo/saint_kitts_and_nevis | 418.4 | jiter | 275.6 | 1.518× | 1/1 |
| countryinfo/belgium | 337.8 | orjson | 231.1 | 1.462× | 1/1 |
| countryinfo/slovakia | 383.0 | orjson | 287.1 | 1.334× | 1/1 |
| countryinfo/senegal | 353.0 | msgspec | 279.1 | 1.265× | 1/1 |
| countryinfo/nigeria | 356.8 | orjson | 272.0 | 1.312× | 1/1 |
| countryinfo/italy | 317.4 | orjson | 237.4 | 1.337× | 1/1 |
| countryinfo/canada | 193.7 | orjson | 172.0 | 1.126× | 1/1 |
| altair/vega-themes | 580.0 | orjson | 480.2 | 1.208× | 1/1 |
| altair/vega-lite-schema | 360.3 | msgspec | 315.0 | 1.144× | 1/1 |
| google-api-python-client/youtubeAnalytics.v1 | 855.8 | msgspec | 628.6 | 1.361× | 1/1 |
| google-api-python-client/gmailpostmastertools.v1 | 963.7 | jiter | 696.9 | 1.383× | 1/1 |
| google-api-python-client/fcm.v1 | 984.2 | jiter | 885.9 | 1.111× | 1/1 |
| google-api-python-client/secretmanager.v1beta1 | 825.8 | jiter | 689.2 | 1.198× | 1/1 |
| google-api-python-client/apigateway.v1 | 535.8 | jiter | 563.9 | **0.950×∗** | 0/1 |
| google-api-python-client/recaptchaenterprise.v1 | 308.4 | jiter | 257.0 | 1.200× | 1/1 |
| google-api-python-client/jobs.v3 | 428.0 | orjson | 393.6 | 1.087× | 1/1 |
| google-api-python-client/drive.v3 | 189.0 | orjson | 205.4 | **0.920×** | 0/1 |
| google-api-python-client/run.v2 | 505.1 | jiter | 480.8 | 1.051× | 1/1 |
| google-api-python-client/compute.alpha | 146.9 | jiter | 177.7 | **0.827×** | 0/1 |
| nbformat/nbformat.v3.schema | 668.6 | orjson | 513.8 | 1.301× | 1/1 |
| nbformat/nbformat.v4.0.schema | 602.6 | orjson | 472.3 | 1.276× | 1/1 |
| nbformat/nbformat.v4.1.schema | 457.9 | jiter | 387.9 | 1.181× | 1/1 |
| nbformat/nbformat.v4.2.schema | 497.1 | jiter | 504.0 | **0.986×∗** | 0/1 |
| nbformat/nbformat.v4.3.schema | 468.4 | orjson | 451.1 | 1.039×∗ | 1/1 |
| nbformat/nbformat.v4.4.schema | 609.6 | jiter | 522.9 | 1.166× | 1/1 |
| nbformat/nbformat.v4.5.schema | 637.4 | orjson | 520.5 | 1.225× | 1/1 |
| plotly/ygridoff | 228.8 | msgspec | 196.3 | 1.165× | 1/1 |
| plotly/xgridoff | 293.4 | msgspec | 238.8 | 1.229× | 1/1 |
| plotly/install | 847.5 | msgspec | 548.8 | 1.544× | 1/1 |
| plotly/presentation | 277.6 | msgspec | 214.9 | 1.291× | 1/1 |
| plotly/package | 901.5 | jiter | 609.9 | 1.478× | 1/1 |
| plotly/ggplot2 | 363.9 | jiter | 282.6 | 1.288× | 1/1 |
| plotly/plotly_white | 335.0 | orjson | 224.9 | 1.490× | 1/1 |
| plotly/plotly_dark | 323.3 | jiter | 244.4 | 1.323× | 1/1 |
| plotly/seaborn | 346.7 | jiter | 274.5 | 1.263× | 1/1 |
| plotly/_validators | 112.6 | jiter | 117.8 | **0.956×∗** | 0/1 |
| bokeh/0.1.0 | 50.1 | orjson | 41.8 | 1.199× | 1/1 |
| bokeh/0.5.2 | 1,352.6 | jiter | 1,215.5 | 1.113× | 1/1 |
| bokeh/0.9.1 | 1,598.7 | jiter | 1,182.5 | 1.352× | 1/1 |
| bokeh/0.12.5 | 1,653.4 | jiter | 1,264.5 | 1.308× | 1/1 |
| bokeh/1.2.0 | 1,612.9 | jiter | 1,087.4 | 1.483× | 1/1 |
| bokeh/3.0.0 | 1,997.6 | jiter | 1,095.7 | 1.823× | 1/1 |
| bokeh/3.4.0 | 1,867.4 | jiter | 1,144.9 | 1.631× | 1/1 |
| bokeh/0.12.14 | 1,772.8 | jiter | 1,077.4 | 1.645× | 1/1 |
| bokeh/2.2.0 | 1,900.5 | jiter | 1,330.1 | 1.429× | 1/1 |
| bokeh/2.4.3 | 2,137.4 | jiter | 1,341.7 | 1.593× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | countryinfo/aruba, countryinfo/dominica, countryinfo/saint_kitts_and_nevis, countryinfo/belgium, countryinfo/slovakia, countryinfo/senegal, countryinfo/nigeria, countryinfo/italy, countryinfo/canada, altair/vega-lite-schema, google-api-python-client/gmailpostmastertools.v1, google-api-python-client/fcm.v1, google-api-python-client/jobs.v3, google-api-python-client/run.v2, google-api-python-client/compute.alpha |
