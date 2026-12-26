# JetJSON throughput and ranking

## CPython 3.12.14 · Optimized wheel, bytes, cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 19/22 | 19 | 17 | 3 | 2 | 1.190× | 1.190 |
| Small corpus | 7/8 | 7 | 6 | 2 | 0 | 1.205× | 1.205 |
| Package data | 26/29 | 26 | 26 | 0 | 3 | 1.263× | 1.263 |
| Generated | 7/9 | 7 | 7 | 1 | 1 | 1.156× | 1.156 |
| All simdjson-data | 26/30 | 26 | 23 | 5 | 2 | 1.194× | 1.194 |
| All public files | 52/59 | 52 | 49 | 5 | 5 | 1.227× | 1.227 |
| All cases | 59/68 | 59 | 56 | 6 | 6 | 1.217× | 1.217 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.12.14 | 3.203× (22) | 4.580× (8) | 3.399× (29) | 5.238× (9) | 3.657× (68) |
| msgspec | 0.23.0 | 1.419× (22) | 1.420× (8) | 1.374× (29) | 1.842× (9) | 1.449× (68) |
| orjson | 3.13.0 | 1.305× (22) | 1.256× (8) | 1.328× (29) | 1.583× (9) | 1.343× (68) |
| ujson | 6.1.0 | 2.169× (22) | 1.871× (8) | 2.326× (29) | 2.425× (9) | 2.229× (68) |
| pydantic-core | 2.50.5 | 2.022× (22) | 2.168× (8) | 2.303× (29) | 2.351× (9) | 2.198× (68) |
| jiter | 0.21.0 | 1.419× (22) | 1.414× (8) | 1.478× (29) | 1.842× (9) | 1.494× (68) |
| python-rapidjson | 1.26 | 3.045× (22) | 2.969× (8) | 3.040× (29) | 4.536× (9) | 3.198× (68) |
| yyjson | 4.0.6 | 1.474× (10) | 1.669× (8) | 1.952× (23) | 1.955× (5) | 1.787× (46) |
| pyyjson | 0.2.0 | 1.991× (22) | 1.511× (8) | 2.001× (29) | 2.152× (9) | 1.951× (68) |
| pysimdjson | 8.0.0 | 1.882× (22) | 2.156× (8) | 2.080× (29) | 2.396× (9) | 2.060× (68) |
| cysimdjson | 26.27 | 2.004× (22) | 1.929× (8) | 2.026× (29) | 2.327× (9) | 2.044× (68) |
| yapic.json | 1.9.5 | 1.798× (22) | 2.034× (8) | 1.811× (29) | 2.143× (9) | 1.873× (68) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 451.8 | msgspec | 425.7 | 1.061× | 1/1 |
| canada | 149.5 | yyjson | 167.8 | **0.891×** | 0/1 |
| citm_catalog | 348.4 | jiter | 326.9 | 1.066× | 1/1 |
| github_events | 780.9 | msgspec | 584.2 | 1.337× | 1/1 |
| google_maps_api_compact_response | 277.3 | msgspec | 215.6 | 1.286× | 1/1 |
| google_maps_api_response | 592.4 | orjson | 507.0 | 1.168× | 1/1 |
| gsoc-2018 | 538.0 | jiter | 527.4 | 1.020×∗ | 1/1 |
| instruments | 636.3 | msgspec | 479.1 | 1.328× | 1/1 |
| marine_ik | 189.4 | yyjson | 153.3 | 1.235× | 1/1 |
| mesh | 329.7 | yyjson | 231.2 | 1.426× | 1/1 |
| mesh.pretty | 493.5 | pysimdjson | 436.9 | 1.129× | 1/1 |
| numbers | 703.3 | pyyjson | 497.6 | 1.413× | 1/1 |
| random | 214.4 | msgspec | 140.9 | 1.522× | 1/1 |
| repeat | 1,004.7 | orjson | 604.7 | 1.661× | 1/1 |
| semanticscholar-corpus | 110.6 | msgspec | 97.9 | 1.130× | 1/1 |
| tree-pretty | 504.1 | orjson | 505.4 | **0.997×∗** | 0/1 |
| twitter | 249.4 | orjson | 292.1 | **0.854×** | 0/1 |
| twitter_api_compact_response | 605.5 | orjson | 594.2 | 1.019×∗ | 1/1 |
| twitter_api_response | 757.8 | orjson | 616.9 | 1.228× | 1/1 |
| twitter_timeline | 435.1 | jiter | 360.8 | 1.206× | 1/1 |
| twitterescaped | 351.8 | orjson | 280.4 | 1.255× | 1/1 |
| update-center | 189.7 | msgspec | 147.9 | 1.283× | 1/1 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 381.3 | jiter | 252.4 | 1.511× | 1/1 |
| demo | 710.8 | orjson | 493.7 | 1.440× | 1/1 |
| flatadversarial | 225.3 | orjson | 189.7 | 1.188× | 1/1 |
| smalldemo | 241.0 | orjson | 207.7 | 1.160× | 1/1 |
| truenull | 1,081.1 | pyyjson | 797.7 | 1.355× | 1/1 |
| che-1.geo | 201.8 | orjson | 206.7 | **0.976×∗** | 0/1 |
| che-2.geo | 184.1 | yyjson | 167.9 | 1.097× | 1/1 |
| che-3.geo | 192.7 | orjson | 189.0 | 1.020×∗ | 1/1 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 567.8 | orjson | 392.4 | 1.447× | 1/1 |
| botocore/endpoints | 85.1 | jiter | 76.9 | 1.108× | 1/1 |
| botocore/partitions | 636.9 | orjson | 554.3 | 1.149× | 1/1 |
| botocore/sdk-default-configuration | 2,272.3 | jiter | 1,430.9 | 1.588× | 1/1 |
| schema/draft201909 | 859.5 | orjson | 713.2 | 1.205× | 1/1 |
| schema/draft202012 | 720.3 | jiter | 578.5 | 1.245× | 1/1 |
| schema/draft3 | 423.5 | msgspec | 296.0 | 1.431× | 1/1 |
| schema/draft4 | 514.0 | msgspec | 375.7 | 1.368× | 1/1 |
| schema/draft6 | 542.5 | orjson | 477.2 | 1.137× | 1/1 |
| schema/draft7 | 641.1 | orjson | 447.3 | 1.433× | 1/1 |
| pycountry/iso15924 | 422.2 | orjson | 324.0 | 1.303× | 1/1 |
| pycountry/iso3166-1 | 285.2 | orjson | 308.0 | **0.926×** | 0/1 |
| pycountry/iso3166-2 | 158.5 | msgspec | 149.0 | 1.063× | 1/1 |
| pycountry/iso3166-3 | 768.8 | orjson | 499.6 | 1.539× | 1/1 |
| pycountry/iso4217 | 512.0 | msgspec | 421.6 | 1.214× | 1/1 |
| pycountry/iso639-3 | 159.5 | msgspec | 169.7 | **0.940×** | 0/1 |
| pycountry/iso639-5 | 275.6 | orjson | 326.1 | **0.845×** | 0/1 |
| vega/anscombe | 248.6 | orjson | 187.1 | 1.329× | 1/1 |
| vega/barley | 281.5 | orjson | 233.2 | 1.207× | 1/1 |
| vega/burtin | 489.7 | orjson | 435.9 | 1.124× | 1/1 |
| vega/cars | 487.5 | orjson | 363.8 | 1.340× | 1/1 |
| vega/crimea | 446.1 | msgspec | 326.6 | 1.366× | 1/1 |
| vega/driving | 396.2 | msgspec | 289.9 | 1.367× | 1/1 |
| vega/iris | 366.8 | msgspec | 258.6 | 1.418× | 1/1 |
| vega/ohlc | 331.6 | orjson | 253.4 | 1.309× | 1/1 |
| vega/wheat | 367.6 | msgspec | 275.5 | 1.334× | 1/1 |
| vega/dataset_info | 2,474.2 | jiter | 1,748.8 | 1.415× | 1/1 |
| vega/datasets | 596.5 | orjson | 415.7 | 1.435× | 1/1 |
| vega/local_datasets | 678.8 | orjson | 473.9 | 1.432× | 1/1 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 287.7 | msgspec | 211.6 | 1.360× | 1/1 |
| changing-requests | 211.1 | msgspec | 181.8 | 1.161× | 1/1 |
| records | 73.2 | msgspec | 77.8 | **0.940×** | 0/1 |
| wide-object | 129.8 | yapic.json | 135.9 | **0.954×∗** | 0/1 |
| integers | 349.2 | orjson | 328.1 | 1.064× | 1/1 |
| floats | 557.2 | pyyjson | 503.3 | 1.107× | 1/1 |
| utf8 | 1,054.4 | orjson | 866.8 | 1.216× | 1/1 |
| escaped | 1,366.5 | orjson | 923.1 | 1.480× | 1/1 |
| long-ascii | 16,187.3 | jiter | 13,223.0 | 1.224× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |

## CPython 3.12.14 · Optimized wheel, str, cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 21/22 | 21 | 20 | 2 | 0 | 1.283× | 1.283 |
| Small corpus | 8/8 | 8 | 8 | 0 | 0 | 1.231× | 1.231 |
| Package data | 27/29 | 27 | 26 | 3 | 0 | 1.306× | 1.306 |
| Generated | 7/9 | 7 | 7 | 0 | 2 | 1.117× | 1.117 |
| All simdjson-data | 29/30 | 29 | 28 | 2 | 0 | 1.269× | 1.269 |
| All public files | 56/59 | 56 | 54 | 5 | 0 | 1.287× | 1.287 |
| All cases | 63/68 | 63 | 61 | 5 | 2 | 1.263× | 1.263 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.12.14 | 3.122× (22) | 4.043× (8) | 3.198× (29) | 4.710× (9) | 3.433× (68) |
| msgspec | 0.23.0 | 1.496× (22) | 1.390× (8) | 1.372× (29) | 1.941× (9) | 1.480× (68) |
| orjson | 3.13.0 | 1.356× (22) | 1.258× (8) | 1.374× (29) | 1.447× (9) | 1.364× (68) |
| ujson | 6.1.0 | 2.271× (22) | 2.369× (8) | 2.375× (29) | 2.788× (9) | 2.391× (68) |
| pydantic-core | 2.50.5 | 2.121× (22) | 2.227× (8) | 2.427× (29) | 2.406× (9) | 2.297× (68) |
| jiter | 0.21.0 | — | — | — | — | — |
| python-rapidjson | 1.26 | 2.822× (22) | 2.743× (8) | 2.828× (29) | 4.091× (9) | 2.957× (68) |
| yyjson | 4.0.6 | 1.523× (10) | 1.780× (8) | 1.857× (23) | 2.054× (5) | 1.785× (46) |
| pyyjson | 0.2.0 | 1.966× (22) | 1.566× (8) | 1.990× (29) | 2.175× (9) | 1.950× (68) |
| pysimdjson | 8.0.0 | 1.949× (22) | 2.216× (8) | 2.134× (29) | 2.514× (9) | 2.127× (68) |
| cysimdjson | 26.27 | 2.085× (22) | 2.031× (8) | 2.147× (29) | 2.482× (9) | 2.154× (68) |
| yapic.json | 1.9.5 | 1.800× (21) | 2.121× (8) | 1.830× (29) | 2.003× (9) | 1.876× (67) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 675.2 | orjson | 468.2 | 1.442× | 1/1 |
| canada | 164.6 | yyjson | 171.4 | **0.960×∗** | 0/1 |
| citm_catalog | 323.0 | msgspec | 259.3 | 1.246× | 1/1 |
| github_events | 615.0 | orjson | 529.2 | 1.162× | 1/1 |
| google_maps_api_compact_response | 274.7 | orjson | 229.0 | 1.200× | 1/1 |
| google_maps_api_response | 672.8 | orjson | 471.1 | 1.428× | 1/1 |
| gsoc-2018 | 566.7 | msgspec | 473.7 | 1.196× | 1/1 |
| instruments | 620.0 | orjson | 501.8 | 1.236× | 1/1 |
| marine_ik | 202.4 | yyjson | 169.5 | 1.194× | 1/1 |
| mesh | 380.7 | orjson | 312.4 | 1.219× | 1/1 |
| mesh.pretty | 598.7 | pysimdjson | 424.3 | 1.411× | 1/1 |
| numbers | 499.0 | orjson | 497.7 | 1.003×∗ | 1/1 |
| random | 257.0 | orjson | 173.7 | 1.479× | 1/1 |
| repeat | 916.8 | orjson | 453.8 | 2.020× | 1/1 |
| semanticscholar-corpus | 108.7 | msgspec | 97.4 | 1.116× | 1/1 |
| tree-pretty | 724.0 | orjson | 588.9 | 1.229× | 1/1 |
| twitter | 449.1 | orjson | 406.7 | 1.104× | 1/1 |
| twitter_api_compact_response | 669.3 | msgspec | 462.8 | 1.446× | 1/1 |
| twitter_api_response | 741.1 | orjson | 469.4 | 1.579× | 1/1 |
| twitter_timeline | 450.6 | orjson | 420.9 | 1.071× | 1/1 |
| twitterescaped | 256.4 | orjson | 196.4 | 1.305× | 1/1 |
| update-center | 224.0 | msgspec | 139.9 | 1.602× | 1/1 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 269.3 | msgspec | 227.2 | 1.185× | 1/1 |
| demo | 684.7 | orjson | 417.8 | 1.639× | 1/1 |
| flatadversarial | 214.1 | orjson | 187.6 | 1.142× | 1/1 |
| smalldemo | 330.5 | msgspec | 263.3 | 1.255× | 1/1 |
| truenull | 1,188.5 | orjson | 876.8 | 1.356× | 1/1 |
| che-1.geo | 244.2 | orjson | 215.3 | 1.134× | 1/1 |
| che-2.geo | 213.1 | orjson | 189.4 | 1.125× | 1/1 |
| che-3.geo | 270.2 | orjson | 247.0 | 1.094× | 1/1 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 676.7 | orjson | 470.0 | 1.440× | 1/1 |
| botocore/endpoints | 89.6 | yyjson | 78.1 | 1.146× | 1/1 |
| botocore/partitions | 576.2 | orjson | 414.0 | 1.392× | 1/1 |
| botocore/sdk-default-configuration | 1,266.3 | orjson | 940.8 | 1.346× | 1/1 |
| schema/draft201909 | 842.4 | orjson | 604.5 | 1.393× | 1/1 |
| schema/draft202012 | 833.4 | orjson | 603.4 | 1.381× | 1/1 |
| schema/draft3 | 417.5 | orjson | 300.4 | 1.390× | 1/1 |
| schema/draft4 | 583.0 | orjson | 405.3 | 1.438× | 1/1 |
| schema/draft6 | 525.5 | orjson | 335.8 | 1.565× | 1/1 |
| schema/draft7 | 594.8 | orjson | 443.3 | 1.342× | 1/1 |
| pycountry/iso15924 | 408.4 | orjson | 422.5 | **0.967×∗** | 0/1 |
| pycountry/iso3166-1 | 388.9 | orjson | 402.7 | **0.966×∗** | 0/1 |
| pycountry/iso3166-2 | 192.7 | msgspec | 175.5 | 1.098× | 1/1 |
| pycountry/iso3166-3 | 712.7 | msgspec | 479.3 | 1.487× | 1/1 |
| pycountry/iso4217 | 423.3 | orjson | 374.3 | 1.131× | 1/1 |
| pycountry/iso639-3 | 186.1 | msgspec | 179.4 | 1.037×∗ | 1/1 |
| pycountry/iso639-5 | 664.5 | orjson | 480.1 | 1.384× | 1/1 |
| vega/anscombe | 302.7 | msgspec | 249.6 | 1.213× | 1/1 |
| vega/barley | 360.0 | msgspec | 227.8 | 1.580× | 1/1 |
| vega/burtin | 544.6 | orjson | 396.5 | 1.373× | 1/1 |
| vega/cars | 450.2 | orjson | 364.0 | 1.237× | 1/1 |
| vega/crimea | 393.1 | msgspec | 328.9 | 1.195× | 1/1 |
| vega/driving | 341.4 | orjson | 221.2 | 1.543× | 1/1 |
| vega/iris | 384.3 | msgspec | 303.4 | 1.267× | 1/1 |
| vega/ohlc | 318.7 | msgspec | 253.3 | 1.258× | 1/1 |
| vega/wheat | 261.1 | msgspec | 200.1 | 1.305× | 1/1 |
| vega/dataset_info | 1,994.7 | yyjson | 1,284.6 | 1.553× | 1/1 |
| vega/datasets | 475.6 | msgspec | 347.3 | 1.370× | 1/1 |
| vega/local_datasets | 701.5 | msgspec | 499.9 | 1.403× | 1/1 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 278.7 | msgspec | 212.2 | 1.313× | 1/1 |
| changing-requests | 145.9 | msgspec | 123.1 | 1.185× | 1/1 |
| records | 96.1 | orjson | 87.1 | 1.104× | 1/1 |
| wide-object | 107.9 | yyjson | 94.8 | 1.138× | 1/1 |
| integers | 419.5 | orjson | 362.1 | 1.159× | 1/1 |
| floats | 499.4 | orjson | 466.1 | 1.072× | 1/1 |
| utf8 | 1,261.0 | yapic.json | 1,558.1 | **0.809×** | 0/1 |
| escaped | 862.1 | orjson | 965.9 | **0.893×** | 0/1 |
| long-ascii | 15,121.0 | pydantic-core | 9,768.4 | 1.548× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| jiter | TypeError: 'str' object is not an instance of 'bytes' | apache_builds, canada, citm_catalog, github_events, google_maps_api_compact_response, google_maps_api_response, gsoc-2018, instruments, marine_ik, mesh, mesh.pretty, numbers, random, repeat, semanticscholar-corpus, tree-pretty, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, small-object, changing-requests, records, wide-object, integers, floats, utf8, escaped, long-ascii, adversarial, demo, flatadversarial, smalldemo, truenull, che-1.geo, che-2.geo, che-3.geo, botocore/_retry, botocore/endpoints, botocore/partitions, botocore/sdk-default-configuration, schema/draft201909, schema/draft202012, schema/draft3, schema/draft4, schema/draft6, schema/draft7, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso3166-3, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5, vega/anscombe, vega/barley, vega/burtin, vega/cars, vega/crimea, vega/driving, vega/iris, vega/ohlc, vega/wheat, vega/dataset_info, vega/datasets, vega/local_datasets |
| yapic.json | ValueError: expected int, got float | twitter |
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |

## CPython 3.12.14 · Default source build, bytes, cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 19/22 | 19 | 19 | 2 | 1 | 1.211× | 1.211 |
| Small corpus | 5/8 | 5 | 4 | 1 | 3 | 1.060× | 1.060 |
| Package data | 24/29 | 24 | 20 | 6 | 3 | 1.187× | 1.187 |
| Generated | 7/9 | 7 | 7 | 0 | 2 | 1.145× | 1.145 |
| All simdjson-data | 24/30 | 24 | 23 | 3 | 4 | 1.169× | 1.169 |
| All public files | 48/59 | 48 | 43 | 9 | 7 | 1.178× | 1.178 |
| All cases | 55/68 | 55 | 50 | 9 | 9 | 1.174× | 1.174 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.12.14 | 3.161× (22) | 4.024× (8) | 3.223× (29) | 5.200× (9) | 3.502× (68) |
| msgspec | 0.23.0 | 1.388× (22) | 1.301× (8) | 1.293× (29) | 1.799× (9) | 1.383× (68) |
| orjson | 3.13.0 | 1.292× (22) | 1.123× (8) | 1.262× (29) | 1.508× (9) | 1.284× (68) |
| ujson | 6.1.0 | 2.131× (22) | 1.828× (8) | 2.188× (29) | 2.397× (9) | 2.150× (68) |
| pydantic-core | 2.50.5 | 1.983× (22) | 1.912× (8) | 2.230× (29) | 2.324× (9) | 2.120× (68) |
| jiter | 0.21.0 | 1.413× (22) | 1.285× (8) | 1.387× (29) | 1.787× (9) | 1.430× (68) |
| python-rapidjson | 1.26 | 3.137× (22) | 2.566× (8) | 2.803× (29) | 4.600× (9) | 3.072× (68) |
| yyjson | 4.0.6 | 1.422× (10) | 1.523× (8) | 1.759× (23) | 1.868× (5) | 1.649× (46) |
| pyyjson | 0.2.0 | 1.949× (22) | 1.347× (8) | 1.843× (29) | 2.058× (9) | 1.835× (68) |
| pysimdjson | 8.0.0 | 1.870× (22) | 1.858× (8) | 2.051× (29) | 2.366× (9) | 2.005× (68) |
| cysimdjson | 26.27 | 2.001× (22) | 1.802× (8) | 2.029× (29) | 2.277× (9) | 2.023× (68) |
| yapic.json | 1.9.5 | 1.756× (22) | 2.010× (8) | 1.649× (29) | 2.038× (9) | 1.772× (68) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 548.8 | orjson | 465.2 | 1.180× | 1/1 |
| canada | 168.5 | yyjson | 173.2 | **0.973×∗** | 0/1 |
| citm_catalog | 394.1 | orjson | 315.7 | 1.249× | 1/1 |
| github_events | 567.9 | jiter | 532.6 | 1.066× | 1/1 |
| google_maps_api_compact_response | 280.8 | msgspec | 235.0 | 1.195× | 1/1 |
| google_maps_api_response | 472.8 | orjson | 373.5 | 1.266× | 1/1 |
| gsoc-2018 | 478.7 | jiter | 425.3 | 1.125× | 1/1 |
| instruments | 342.4 | orjson | 389.0 | **0.880×** | 0/1 |
| marine_ik | 169.2 | yyjson | 154.1 | 1.097× | 1/1 |
| mesh | 230.8 | orjson | 201.1 | 1.148× | 1/1 |
| mesh.pretty | 422.6 | orjson | 323.0 | 1.309× | 1/1 |
| numbers | 651.2 | orjson | 556.3 | 1.171× | 1/1 |
| random | 184.7 | orjson | 97.8 | 1.890× | 1/1 |
| repeat | 930.6 | orjson | 428.8 | 2.170× | 1/1 |
| semanticscholar-corpus | 104.9 | msgspec | 81.3 | 1.291× | 1/1 |
| tree-pretty | 661.7 | orjson | 527.1 | 1.255× | 1/1 |
| twitter | 313.0 | msgspec | 287.6 | 1.088× | 1/1 |
| twitter_api_compact_response | 681.9 | orjson | 571.2 | 1.194× | 1/1 |
| twitter_api_response | 739.0 | yapic.json | 467.9 | 1.579× | 1/1 |
| twitter_timeline | 506.8 | orjson | 480.6 | 1.054× | 1/1 |
| twitterescaped | 266.051 | orjson | 266.074 | **0.99991×∗** | 0/1 |
| update-center | 230.2 | msgspec | 215.0 | 1.071× | 1/1 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 302.4 | orjson | 236.3 | 1.280× | 1/1 |
| demo | 466.9 | orjson | 437.0 | 1.068× | 1/1 |
| flatadversarial | 176.7 | jiter | 189.3 | **0.933×** | 0/1 |
| smalldemo | 399.5 | msgspec | 302.6 | 1.320× | 1/1 |
| truenull | 1,158.0 | orjson | 943.2 | 1.228× | 1/1 |
| che-1.geo | 217.7 | pyyjson | 207.6 | 1.049×∗ | 1/1 |
| che-2.geo | 201.3 | orjson | 215.2 | **0.935×** | 0/1 |
| che-3.geo | 190.3 | orjson | 242.0 | **0.787×** | 0/1 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 615.5 | orjson | 545.5 | 1.128× | 1/1 |
| botocore/endpoints | 75.6 | jiter | 84.7 | **0.893×** | 0/1 |
| botocore/partitions | 428.9 | orjson | 469.4 | **0.914×** | 0/1 |
| botocore/sdk-default-configuration | 2,027.7 | jiter | 1,504.6 | 1.348× | 1/1 |
| schema/draft201909 | 795.6 | orjson | 689.2 | 1.154× | 1/1 |
| schema/draft202012 | 681.8 | orjson | 514.1 | 1.326× | 1/1 |
| schema/draft3 | 479.6 | msgspec | 343.9 | 1.394× | 1/1 |
| schema/draft4 | 586.3 | orjson | 404.8 | 1.449× | 1/1 |
| schema/draft6 | 644.2 | jiter | 479.6 | 1.343× | 1/1 |
| schema/draft7 | 413.4 | orjson | 413.7 | **0.999×∗** | 0/1 |
| pycountry/iso15924 | 402.6 | msgspec | 331.2 | 1.215× | 1/1 |
| pycountry/iso3166-1 | 281.7 | orjson | 332.2 | **0.848×** | 0/1 |
| pycountry/iso3166-2 | 124.9 | orjson | 121.1 | 1.031×∗ | 1/1 |
| pycountry/iso3166-3 | 520.2 | msgspec | 411.2 | 1.265× | 1/1 |
| pycountry/iso4217 | 438.7 | orjson | 424.8 | 1.033×∗ | 1/1 |
| pycountry/iso639-3 | 171.9 | orjson | 168.7 | 1.019×∗ | 1/1 |
| pycountry/iso639-5 | 670.4 | msgspec | 489.9 | 1.369× | 1/1 |
| vega/anscombe | 239.5 | msgspec | 180.1 | 1.330× | 1/1 |
| vega/barley | 308.2 | msgspec | 240.5 | 1.281× | 1/1 |
| vega/burtin | 623.5 | orjson | 428.2 | 1.456× | 1/1 |
| vega/cars | 419.4 | msgspec | 434.3 | **0.966×∗** | 0/1 |
| vega/crimea | 415.7 | msgspec | 309.8 | 1.342× | 1/1 |
| vega/driving | 290.3 | msgspec | 273.2 | 1.063× | 1/1 |
| vega/iris | 404.6 | msgspec | 287.0 | 1.410× | 1/1 |
| vega/ohlc | 398.6 | orjson | 291.9 | 1.366× | 1/1 |
| vega/wheat | 235.2 | msgspec | 203.5 | 1.156× | 1/1 |
| vega/dataset_info | 1,486.6 | jiter | 1,483.9 | 1.002×∗ | 1/1 |
| vega/datasets | 571.2 | orjson | 435.5 | 1.312× | 1/1 |
| vega/local_datasets | 729.6 | jiter | 502.2 | 1.453× | 1/1 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 252.6 | msgspec | 208.7 | 1.210× | 1/1 |
| changing-requests | 170.5 | msgspec | 189.6 | **0.899×** | 0/1 |
| records | 110.5 | msgspec | 87.0 | 1.270× | 1/1 |
| wide-object | 122.2 | yapic.json | 129.2 | **0.946×** | 0/1 |
| integers | 341.8 | orjson | 317.9 | 1.075× | 1/1 |
| floats | 645.0 | orjson | 610.6 | 1.056× | 1/1 |
| utf8 | 1,332.2 | orjson | 981.3 | 1.358× | 1/1 |
| escaped | 1,348.0 | orjson | 1,005.1 | 1.341× | 1/1 |
| long-ascii | 15,552.5 | jiter | 12,402.2 | 1.254× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |
