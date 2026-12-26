# JetJSON throughput and ranking

## CPython 3.12.14 · Cyclic GC disabled

Each rate uses the median of 105 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 22/22 | 22 | 22 | 0 | 0 | 1.327× | 1.324 / 1.307 / 1.315 |
| Small corpus | 8/8 | 7 | 7 | 1 | 0 | 1.204× | 1.179 / 1.251 / 1.181 |
| Package data | 29/29 | 29 | 29 | 0 | 0 | 1.328× | 1.323 / 1.328 / 1.290 |
| Generated | 9/9 | 9 | 9 | 0 | 0 | 1.276× | 1.309 / 1.243 / 1.263 |
| All simdjson-data | 30/30 | 29 | 29 | 1 | 0 | 1.293× | 1.283 / 1.291 / 1.278 |
| All public files | 59/59 | 58 | 58 | 1 | 0 | 1.310× | 1.303 / 1.309 / 1.284 |
| All cases | 68/68 | 67 | 67 | 1 | 0 | 1.306× | 1.303 / 1.300 / 1.281 |

### Results by process

Each row uses only the samples from one process, across all its workloads.

| Process | Hash seed | Shuffle seed | First | Geometric mean |
|---:|---:|---:|---:|---:|
| 1 | 1234 | 137 | 67/68 | 1.303× |
| 2 | 42 | 173 | 68/68 | 1.300× |
| 3 | 8889 | 211 | 68/68 | 1.281× |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.12.14 | 3.576× (22) | 4.503× (8) | 3.436× (29) | 5.418× (9) | 3.816× (68) |
| msgspec | 0.23.0 | 1.528× (22) | 1.405× (8) | 1.409× (29) | 1.958× (9) | 1.510× (68) |
| orjson | 3.13.0 | 1.386× (22) | 1.250× (8) | 1.400× (29) | 1.655× (9) | 1.408× (68) |
| ujson | 6.1.0 | 2.346× (22) | 1.943× (8) | 2.324× (29) | 2.495× (9) | 2.304× (68) |
| pydantic-core | 2.50.5 | 2.179× (22) | 2.141× (8) | 2.371× (29) | 2.440× (9) | 2.288× (68) |
| jiter | 0.21.0 | 1.545× (22) | 1.392× (8) | 1.507× (29) | 1.880× (9) | 1.550× (68) |
| python-rapidjson | 1.26 | 3.430× (22) | 2.889× (8) | 3.089× (29) | 4.621× (9) | 3.344× (68) |
| yyjson | 4.0.6 | 1.831× (10) | 1.704× (8) | 1.960× (23) | 2.040× (5) | 1.893× (46) |
| pyyjson | 0.2.0 | 2.038× (22) | 1.508× (8) | 2.009× (29) | 2.217× (9) | 1.977× (68) |
| pysimdjson | 8.0.0 | 2.033× (22) | 2.154× (8) | 2.165× (29) | 2.431× (9) | 2.153× (68) |
| cysimdjson | 26.27 | 2.172× (22) | 1.951× (8) | 2.146× (29) | 2.369× (9) | 2.158× (68) |
| yapic.json | 1.9.5 | 1.935× (22) | 2.094× (8) | 1.871× (29) | 2.148× (9) | 1.952× (68) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 672.8 | msgspec | 489.7 | 1.374× | 3/3 |
| canada | 262.6 | orjson | 229.3 | 1.145× | 3/3 |
| citm_catalog | 459.9 | orjson | 320.5 | 1.435× | 3/3 |
| github_events | 685.8 | orjson | 552.4 | 1.241× | 3/3 |
| google_maps_api_compact_response | 269.9 | msgspec | 211.2 | 1.278× | 3/3 |
| google_maps_api_response | 563.1 | orjson | 406.5 | 1.385× | 3/3 |
| gsoc-2018 | 493.7 | jiter | 415.4 | 1.188× | 3/3 |
| instruments | 657.2 | orjson | 472.6 | 1.391× | 3/3 |
| marine_ik | 298.2 | jiter | 185.8 | 1.605× | 3/3 |
| mesh | 345.4 | orjson | 263.6 | 1.310× | 3/3 |
| mesh.pretty | 626.4 | orjson | 434.2 | 1.443× | 3/3 |
| numbers | 630.7 | orjson | 515.2 | 1.224× | 3/3 |
| random | 181.2 | msgspec | 131.1 | 1.382× | 3/3 |
| repeat | 1,108.2 | orjson | 566.6 | 1.956× | 3/3 |
| semanticscholar-corpus | 152.2 | msgspec | 140.6 | 1.082× | 3/3 |
| tree-pretty | 809.3 | orjson | 563.4 | 1.436× | 3/3 |
| twitter | 432.4 | orjson | 371.6 | 1.164× | 3/3 |
| twitter_api_compact_response | 585.2 | orjson | 435.9 | 1.342× | 3/3 |
| twitter_api_response | 718.6 | orjson | 540.2 | 1.330× | 3/3 |
| twitter_timeline | 449.7 | orjson | 363.6 | 1.237× | 3/3 |
| twitterescaped | 391.3 | orjson | 299.7 | 1.306× | 3/3 |
| update-center | 180.3 | msgspec | 152.1 | 1.186× | 3/3 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 311.6 | jiter | 249.2 | 1.250× | 3/3 |
| demo | 679.7 | orjson | 468.8 | 1.450× | 3/3 |
| flatadversarial | 227.8 | jiter | 189.0 | 1.205× | 3/3 |
| smalldemo | 357.9 | msgspec | 270.0 | 1.326× | 3/3 |
| truenull | 1,045.5 | orjson | 852.1 | 1.227× | 3/3 |
| che-1.geo | 229.3 | orjson | 219.7 | 1.044×∗ | 2/3 |
| che-2.geo | 239.2 | orjson | 216.0 | 1.107× | 3/3 |
| che-3.geo | 235.5 | orjson | 218.4 | 1.079× | 3/3 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 561.3 | orjson | 412.7 | 1.360× | 3/3 |
| botocore/endpoints | 122.2 | orjson | 108.8 | 1.123× | 3/3 |
| botocore/partitions | 628.3 | orjson | 453.5 | 1.386× | 3/3 |
| botocore/sdk-default-configuration | 1,824.3 | jiter | 1,120.3 | 1.628× | 3/3 |
| schema/draft201909 | 791.2 | orjson | 640.7 | 1.235× | 3/3 |
| schema/draft202012 | 806.0 | orjson | 614.9 | 1.311× | 3/3 |
| schema/draft3 | 363.3 | jiter | 288.3 | 1.260× | 3/3 |
| schema/draft4 | 564.2 | msgspec | 401.4 | 1.406× | 3/3 |
| schema/draft6 | 577.6 | orjson | 445.2 | 1.298× | 3/3 |
| schema/draft7 | 605.4 | orjson | 432.4 | 1.400× | 3/3 |
| pycountry/iso15924 | 423.3 | msgspec | 345.6 | 1.225× | 3/3 |
| pycountry/iso3166-1 | 327.5 | orjson | 305.4 | 1.072× | 3/3 |
| pycountry/iso3166-2 | 168.5 | msgspec | 119.4 | 1.412× | 3/3 |
| pycountry/iso3166-3 | 568.2 | orjson | 421.6 | 1.348× | 3/3 |
| pycountry/iso4217 | 385.2 | orjson | 321.2 | 1.199× | 3/3 |
| pycountry/iso639-3 | 145.4 | msgspec | 132.6 | 1.096× | 3/3 |
| pycountry/iso639-5 | 555.5 | orjson | 381.6 | 1.456× | 3/3 |
| vega/anscombe | 258.4 | msgspec | 214.4 | 1.205× | 3/3 |
| vega/barley | 356.3 | orjson | 227.0 | 1.570× | 3/3 |
| vega/burtin | 570.9 | msgspec | 399.6 | 1.428× | 3/3 |
| vega/cars | 437.7 | msgspec | 331.2 | 1.322× | 3/3 |
| vega/crimea | 365.6 | msgspec | 299.6 | 1.220× | 3/3 |
| vega/driving | 329.6 | msgspec | 226.6 | 1.455× | 3/3 |
| vega/iris | 378.8 | msgspec | 302.5 | 1.252× | 3/3 |
| vega/ohlc | 346.0 | msgspec | 261.1 | 1.325× | 3/3 |
| vega/wheat | 304.7 | msgspec | 236.1 | 1.291× | 3/3 |
| vega/dataset_info | 2,137.1 | jiter | 1,657.2 | 1.290× | 3/3 |
| vega/datasets | 512.8 | orjson | 342.0 | 1.500× | 3/3 |
| vega/local_datasets | 743.8 | orjson | 449.9 | 1.653× | 3/3 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 262.0 | msgspec | 168.0 | 1.560× | 3/3 |
| changing-requests | 172.8 | msgspec | 155.6 | 1.110× | 3/3 |
| records | 105.7 | msgspec | 78.3 | 1.349× | 3/3 |
| wide-object | 138.8 | yapic.json | 126.6 | 1.097× | 3/3 |
| integers | 360.5 | orjson | 293.4 | 1.229× | 3/3 |
| floats | 538.3 | orjson | 440.1 | 1.223× | 3/3 |
| utf8 | 1,081.7 | yapic.json | 770.9 | 1.403× | 3/3 |
| escaped | 1,132.4 | orjson | 876.0 | 1.293× | 3/3 |
| long-ascii | 16,674.6 | jiter | 12,969.1 | 1.286× | 3/3 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |

## CPython 3.15.2 · Cyclic GC disabled

Each rate uses the median of 105 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 22/22 | 22 | 22 | 0 | 0 | 1.330× | 1.325 / 1.299 / 1.276 |
| Small corpus | 8/8 | 8 | 8 | 0 | 0 | 1.223× | 1.189 / 1.252 / 1.229 |
| Package data | 29/29 | 26 | 28 | 1 | 0 | 1.343× | 1.311 / 1.350 / 1.285 |
| Generated | 9/9 | 8 | 8 | 1 | 0 | 1.235× | 1.247 / 1.223 / 1.227 |
| All simdjson-data | 30/30 | 30 | 30 | 0 | 0 | 1.301× | 1.287 / 1.287 / 1.264 |
| All public files | 59/59 | 56 | 58 | 1 | 0 | 1.321× | 1.299 / 1.317 / 1.274 |
| All cases | 68/68 | 64 | 66 | 2 | 0 | 1.310× | 1.292 / 1.305 / 1.268 |

### Results by process

Each row uses only the samples from one process, across all its workloads.

| Process | Hash seed | Shuffle seed | First | Geometric mean |
|---:|---:|---:|---:|---:|
| 1 | 1234 | 137 | 66/68 | 1.292× |
| 2 | 42 | 173 | 68/68 | 1.305× |
| 3 | 8889 | 211 | 66/68 | 1.268× |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.15.2 | 3.574× (22) | 4.595× (8) | 3.541× (29) | 5.059× (9) | 3.839× (68) |
| msgspec | 0.23.0 | 1.501× (22) | 1.445× (8) | 1.436× (29) | 1.857× (9) | 1.508× (68) |
| orjson | 3.13.0 | 1.391× (22) | 1.278× (8) | 1.418× (29) | 1.636× (9) | 1.419× (68) |
| ujson | 6.1.0 | 2.383× (22) | 1.909× (8) | 2.392× (29) | 2.392× (9) | 2.326× (68) |
| pydantic-core | 2.50.5 | 2.109× (22) | 2.041× (8) | 2.282× (29) | 2.279× (9) | 2.195× (68) |
| jiter | 0.21.0 | 1.475× (22) | 1.394× (8) | 1.430× (29) | 1.715× (9) | 1.475× (68) |
| python-rapidjson | 1.26 | 3.460× (22) | 3.077× (8) | 3.390× (29) | 4.599× (9) | 3.513× (68) |
| yyjson | 4.0.6 | 1.754× (10) | 1.632× (8) | 1.991× (23) | 1.996× (5) | 1.872× (46) |
| pyyjson | 0.2.0 | 2.034× (22) | 1.598× (8) | 2.178× (29) | 2.051× (9) | 2.038× (68) |
| pysimdjson | 8.0.0 | 2.092× (22) | 2.272× (8) | 2.323× (29) | 2.294× (9) | 2.236× (68) |
| cysimdjson | 26.27 | 2.164× (22) | 1.920× (8) | 2.224× (29) | 2.199× (9) | 2.163× (68) |
| yapic.json | 1.9.5 | 2.022× (22) | 2.109× (8) | 1.974× (29) | 2.206× (9) | 2.035× (68) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 559.4 | orjson | 390.1 | 1.434× | 3/3 |
| canada | 319.1 | orjson | 249.5 | 1.279× | 3/3 |
| citm_catalog | 373.6 | jiter | 287.8 | 1.298× | 3/3 |
| github_events | 608.4 | jiter | 548.3 | 1.110× | 3/3 |
| google_maps_api_compact_response | 288.1 | msgspec | 207.4 | 1.389× | 3/3 |
| google_maps_api_response | 509.4 | orjson | 396.0 | 1.286× | 3/3 |
| gsoc-2018 | 490.6 | jiter | 433.7 | 1.131× | 3/3 |
| instruments | 664.8 | orjson | 491.8 | 1.352× | 3/3 |
| marine_ik | 200.6 | msgspec | 147.5 | 1.360× | 3/3 |
| mesh | 358.9 | orjson | 252.1 | 1.424× | 3/3 |
| mesh.pretty | 548.9 | pysimdjson | 387.6 | 1.416× | 3/3 |
| numbers | 604.0 | orjson | 481.5 | 1.255× | 3/3 |
| random | 206.5 | msgspec | 151.4 | 1.365× | 3/3 |
| repeat | 1,002.0 | orjson | 522.6 | 1.917× | 3/3 |
| semanticscholar-corpus | 172.5 | msgspec | 146.2 | 1.180× | 3/3 |
| tree-pretty | 809.0 | orjson | 536.7 | 1.507× | 3/3 |
| twitter | 379.2 | orjson | 296.4 | 1.279× | 3/3 |
| twitter_api_compact_response | 591.8 | jiter | 468.3 | 1.264× | 3/3 |
| twitter_api_response | 759.1 | orjson | 581.4 | 1.306× | 3/3 |
| twitter_timeline | 444.9 | orjson | 376.2 | 1.183× | 3/3 |
| twitterescaped | 359.5 | orjson | 278.0 | 1.293× | 3/3 |
| update-center | 248.5 | msgspec | 174.3 | 1.425× | 3/3 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 328.6 | jiter | 256.9 | 1.279× | 3/3 |
| demo | 680.0 | jiter | 481.6 | 1.412× | 3/3 |
| flatadversarial | 244.4 | msgspec | 184.5 | 1.325× | 3/3 |
| smalldemo | 379.7 | msgspec | 308.1 | 1.232× | 3/3 |
| truenull | 1,024.6 | orjson | 781.9 | 1.310× | 3/3 |
| che-1.geo | 238.0 | orjson | 226.4 | 1.051× | 3/3 |
| che-2.geo | 224.7 | orjson | 207.2 | 1.085× | 3/3 |
| che-3.geo | 217.6 | orjson | 191.4 | 1.137× | 3/3 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 579.1 | orjson | 441.4 | 1.312× | 3/3 |
| botocore/endpoints | 130.5 | jiter | 125.6 | 1.039×∗ | 2/3 |
| botocore/partitions | 677.9 | orjson | 501.7 | 1.351× | 3/3 |
| botocore/sdk-default-configuration | 2,030.6 | jiter | 1,304.7 | 1.556× | 3/3 |
| schema/draft201909 | 844.9 | orjson | 667.2 | 1.266× | 3/3 |
| schema/draft202012 | 746.8 | orjson | 627.8 | 1.189× | 3/3 |
| schema/draft3 | 437.1 | jiter | 318.8 | 1.371× | 3/3 |
| schema/draft4 | 622.0 | jiter | 443.8 | 1.402× | 3/3 |
| schema/draft6 | 632.6 | orjson | 454.5 | 1.392× | 3/3 |
| schema/draft7 | 568.6 | orjson | 380.1 | 1.496× | 3/3 |
| pycountry/iso15924 | 427.6 | orjson | 352.2 | 1.214× | 3/3 |
| pycountry/iso3166-1 | 387.4 | orjson | 334.5 | 1.158× | 3/3 |
| pycountry/iso3166-2 | 192.9 | orjson | 127.6 | 1.512× | 3/3 |
| pycountry/iso3166-3 | 648.3 | jiter | 472.4 | 1.372× | 3/3 |
| pycountry/iso4217 | 449.4 | orjson | 367.3 | 1.224× | 3/3 |
| pycountry/iso639-3 | 161.4 | msgspec | 139.4 | 1.158× | 2/3 |
| pycountry/iso639-5 | 590.0 | orjson | 400.0 | 1.475× | 3/3 |
| vega/anscombe | 270.9 | msgspec | 203.7 | 1.330× | 3/3 |
| vega/barley | 390.7 | jiter | 242.5 | 1.611× | 3/3 |
| vega/burtin | 597.3 | msgspec | 407.2 | 1.467× | 3/3 |
| vega/cars | 431.5 | msgspec | 344.9 | 1.251× | 2/3 |
| vega/crimea | 388.9 | msgspec | 316.4 | 1.229× | 3/3 |
| vega/driving | 349.2 | msgspec | 266.2 | 1.312× | 3/3 |
| vega/iris | 390.9 | msgspec | 285.8 | 1.368× | 3/3 |
| vega/ohlc | 336.6 | msgspec | 275.6 | 1.221× | 3/3 |
| vega/wheat | 308.0 | msgspec | 225.0 | 1.369× | 3/3 |
| vega/dataset_info | 2,094.5 | jiter | 1,511.9 | 1.385× | 3/3 |
| vega/datasets | 575.4 | jiter | 384.0 | 1.499× | 3/3 |
| vega/local_datasets | 823.9 | jiter | 503.3 | 1.637× | 3/3 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 257.3 | msgspec | 174.0 | 1.479× | 3/3 |
| changing-requests | 197.0 | msgspec | 170.4 | 1.156× | 3/3 |
| records | 101.0 | msgspec | 75.8 | 1.333× | 3/3 |
| wide-object | 142.0 | yapic.json | 137.6 | 1.032×∗ | 2/3 |
| integers | 336.1 | orjson | 290.8 | 1.156× | 3/3 |
| floats | 574.5 | orjson | 509.0 | 1.129× | 3/3 |
| utf8 | 1,098.9 | ujson | 838.6 | 1.310× | 3/3 |
| escaped | 1,238.7 | orjson | 974.1 | 1.272× | 3/3 |
| long-ascii | 16,876.1 | jiter | 12,925.8 | 1.306× | 3/3 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |
