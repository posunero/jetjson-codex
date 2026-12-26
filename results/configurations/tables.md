# JetJSON throughput and ranking

## CPython 3.12.14 · Cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 21/22 | 21 | 21 | 0 | 1 | 1.224× | 1.224 |
| Small corpus | 7/8 | 7 | 7 | 0 | 1 | 1.175× | 1.175 |
| Package data | 27/29 | 27 | 27 | 1 | 1 | 1.271× | 1.271 |
| Generated | 9/9 | 9 | 8 | 1 | 0 | 1.221× | 1.221 |
| All simdjson-data | 28/30 | 28 | 28 | 0 | 2 | 1.211× | 1.211 |
| All public files | 55/59 | 55 | 55 | 1 | 3 | 1.240× | 1.240 |
| All cases | 64/68 | 64 | 63 | 2 | 3 | 1.238× | 1.238 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.12.14 | 3.186× (22) | 4.876× (8) | 3.493× (29) | 5.413× (9) | 3.737× (68) |
| msgspec | 0.23.0 | 1.417× (22) | 1.400× (8) | 1.427× (29) | 1.984× (9) | 1.484× (68) |
| orjson | 3.13.0 | 1.346× (22) | 1.266× (8) | 1.412× (29) | 1.592× (9) | 1.394× (68) |
| ujson | 6.1.0 | 2.228× (22) | 1.980× (8) | 2.398× (29) | 2.423× (9) | 2.293× (68) |
| pydantic-core | 2.50.5 | 2.067× (22) | 2.206× (8) | 2.453× (29) | 2.414× (9) | 2.287× (68) |
| jiter | 0.21.0 | 1.477× (22) | 1.457× (8) | 1.554× (29) | 1.781× (9) | 1.545× (68) |
| python-rapidjson | 1.26 | 3.097× (22) | 3.123× (8) | 3.233× (29) | 4.485× (9) | 3.316× (68) |
| yyjson | 4.0.6 | 1.476× (10) | 1.789× (8) | 1.913× (23) | 2.062× (5) | 1.802× (46) |
| pyyjson | 0.2.0 | 1.865× (22) | 1.531× (8) | 2.082× (29) | 2.184× (9) | 1.950× (68) |
| pysimdjson | 8.0.0 | 1.960× (22) | 2.198× (8) | 2.243× (29) | 2.480× (9) | 2.171× (68) |
| cysimdjson | 26.27 | 2.034× (22) | 2.026× (8) | 2.225× (29) | 2.416× (9) | 2.161× (68) |
| yapic.json | 1.9.5 | 1.790× (22) | 2.104× (8) | 1.903× (29) | 2.117× (9) | 1.915× (68) |
| simplejson | 4.3.0 | 3.277× (22) | 4.945× (8) | 3.477× (29) | 5.348× (9) | 3.764× (68) |
| jsonyx | 2.8.0.post1 | 2.805× (22) | 3.334× (8) | 3.160× (29) | 3.405× (9) | 3.090× (68) |
| pyjson5 | 2.1.0 | 4.336× (22) | 4.199× (8) | 4.371× (29) | 5.268× (9) | 4.448× (68) |
| msgspec-direct | 0.23.0 | 1.421× (22) | 1.437× (8) | 1.438× (29) | 1.943× (9) | 1.491× (68) |
| jiter-keys | 0.21.0 | 1.433× (22) | 1.646× (8) | 1.570× (29) | 1.873× (9) | 1.569× (68) |
| jiter-none | 0.21.0 | 1.748× (22) | 1.691× (8) | 1.759× (29) | 1.992× (9) | 1.776× (68) |
| pydantic-keys | 2.50.5 | 1.930× (22) | 2.346× (8) | 2.201× (29) | 2.430× (9) | 2.153× (68) |
| pydantic-none | 2.50.5 | 2.091× (22) | 2.367× (8) | 2.208× (29) | 2.257× (9) | 2.194× (68) |
| rapidjson-native | 1.26 | 2.719× (20) | 2.658× (8) | 3.073× (29) | 4.153× (8) | 3.017× (65) |
| pysimdjson-loads | 8.0.0 | 1.950× (22) | 2.487× (8) | 2.213× (29) | 2.623× (9) | 2.203× (68) |
| yapic-default | 1.9.5 | 1.842× (20) | 1.643× (8) | 1.786× (25) | 2.039× (9) | 1.819× (62) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 578.6 | orjson | 512.1 | 1.130× | 1/1 |
| canada | 148.8 | yyjson | 166.9 | **0.892×** | 0/1 |
| citm_catalog | 417.9 | orjson | 287.6 | 1.453× | 1/1 |
| github_events | 698.0 | jiter-keys | 646.4 | 1.080× | 1/1 |
| google_maps_api_compact_response | 274.8 | msgspec-direct | 231.4 | 1.187× | 1/1 |
| google_maps_api_response | 627.5 | orjson | 439.7 | 1.427× | 1/1 |
| gsoc-2018 | 470.4 | jiter-none | 386.1 | 1.218× | 1/1 |
| instruments | 596.8 | orjson | 503.7 | 1.185× | 1/1 |
| marine_ik | 190.2 | yyjson | 153.0 | 1.243× | 1/1 |
| mesh | 296.6 | orjson | 229.9 | 1.290× | 1/1 |
| mesh.pretty | 584.0 | pysimdjson-loads | 460.9 | 1.267× | 1/1 |
| numbers | 608.0 | yyjson | 501.8 | 1.212× | 1/1 |
| random | 145.5 | msgspec-direct | 122.0 | 1.192× | 1/1 |
| repeat | 826.7 | jiter | 437.1 | 1.891× | 1/1 |
| semanticscholar-corpus | 94.7 | msgspec-direct | 87.4 | 1.084× | 1/1 |
| tree-pretty | 706.3 | orjson | 628.4 | 1.124× | 1/1 |
| twitter | 399.8 | orjson | 325.3 | 1.229× | 1/1 |
| twitter_api_compact_response | 673.8 | orjson | 553.0 | 1.219× | 1/1 |
| twitter_api_response | 704.1 | orjson | 549.4 | 1.282× | 1/1 |
| twitter_timeline | 452.9 | orjson | 418.8 | 1.081× | 1/1 |
| twitterescaped | 332.9 | orjson | 273.0 | 1.220× | 1/1 |
| update-center | 204.2 | msgspec | 158.6 | 1.288× | 1/1 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 320.3 | msgspec-direct | 276.7 | 1.158× | 1/1 |
| demo | 797.2 | orjson | 548.0 | 1.455× | 1/1 |
| flatadversarial | 279.7 | jiter | 193.3 | 1.447× | 1/1 |
| smalldemo | 350.2 | msgspec | 305.3 | 1.147× | 1/1 |
| truenull | 1,050.3 | orjson | 897.1 | 1.171× | 1/1 |
| che-1.geo | 261.3 | orjson | 241.6 | 1.082× | 1/1 |
| che-2.geo | 262.3 | pyyjson | 239.6 | 1.095× | 1/1 |
| che-3.geo | 237.9 | orjson | 253.4 | **0.939×** | 0/1 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 631.5 | orjson | 487.6 | 1.295× | 1/1 |
| botocore/endpoints | 75.3 | yyjson | 83.6 | **0.901×** | 0/1 |
| botocore/partitions | 581.3 | orjson | 524.5 | 1.108× | 1/1 |
| botocore/sdk-default-configuration | 1,835.8 | jiter-keys | 1,203.3 | 1.526× | 1/1 |
| schema/draft201909 | 761.0 | orjson | 680.3 | 1.119× | 1/1 |
| schema/draft202012 | 825.3 | orjson | 694.0 | 1.189× | 1/1 |
| schema/draft3 | 397.7 | msgspec-direct | 300.8 | 1.322× | 1/1 |
| schema/draft4 | 658.3 | msgspec-direct | 410.6 | 1.603× | 1/1 |
| schema/draft6 | 564.6 | orjson | 432.9 | 1.304× | 1/1 |
| schema/draft7 | 615.9 | orjson | 487.1 | 1.264× | 1/1 |
| pycountry/iso15924 | 458.9 | orjson | 365.9 | 1.254× | 1/1 |
| pycountry/iso3166-1 | 404.3 | orjson | 331.1 | 1.221× | 1/1 |
| pycountry/iso3166-2 | 151.7 | jiter-keys | 132.1 | 1.148× | 1/1 |
| pycountry/iso3166-3 | 703.5 | msgspec-direct | 545.0 | 1.291× | 1/1 |
| pycountry/iso4217 | 410.2 | orjson | 378.1 | 1.085× | 1/1 |
| pycountry/iso639-3 | 149.5 | orjson | 156.7 | **0.954×∗** | 0/1 |
| pycountry/iso639-5 | 538.6 | msgspec-direct | 434.7 | 1.239× | 1/1 |
| vega/anscombe | 282.5 | msgspec | 221.2 | 1.277× | 1/1 |
| vega/barley | 343.1 | msgspec | 236.1 | 1.454× | 1/1 |
| vega/burtin | 594.4 | yapic-default | 359.3 | 1.654× | 1/1 |
| vega/cars | 448.9 | msgspec | 339.5 | 1.322× | 1/1 |
| vega/crimea | 405.2 | msgspec | 285.7 | 1.418× | 1/1 |
| vega/driving | 400.7 | msgspec | 289.3 | 1.385× | 1/1 |
| vega/iris | 400.6 | msgspec-direct | 340.7 | 1.176× | 1/1 |
| vega/ohlc | 372.1 | msgspec | 309.0 | 1.204× | 1/1 |
| vega/wheat | 309.2 | msgspec | 253.6 | 1.220× | 1/1 |
| vega/dataset_info | 2,475.7 | jiter-keys | 1,855.0 | 1.335× | 1/1 |
| vega/datasets | 593.9 | msgspec | 411.2 | 1.444× | 1/1 |
| vega/local_datasets | 738.5 | jiter | 494.1 | 1.495× | 1/1 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 290.3 | msgspec-direct | 196.0 | 1.481× | 1/1 |
| changing-requests | 192.5 | msgspec-direct | 176.6 | 1.090× | 1/1 |
| records | 86.9 | jiter | 66.6 | 1.305× | 1/1 |
| wide-object | 132.5 | yapic.json | 127.1 | 1.042×∗ | 1/1 |
| integers | 368.1 | orjson | 300.2 | 1.226× | 1/1 |
| floats | 485.5 | pyyjson | 426.8 | 1.138× | 1/1 |
| utf8 | 788.3 | yapic-default | 692.5 | 1.138× | 1/1 |
| escaped | 1,204.1 | orjson | 868.3 | 1.387× | 1/1 |
| long-ascii | 15,465.3 | jiter | 12,437.5 | 1.243× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| rapidjson-native | ValueError: different floating-point result | canada, mesh.pretty, floats |
| yapic-default | ValueError: expected str, got date | pycountry/iso3166-3, vega/cars, vega/crimea, vega/ohlc |
| yapic-default | ValueError: expected str, got datetime | github_events, update-center |
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |

## CPython 3.15.2 · Cyclic GC enabled

Each rate uses the median of 17 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 17/22 | 17 | 16 | 2 | 4 | 1.144× | 1.144 |
| Small corpus | 8/8 | 8 | 8 | 0 | 0 | 1.187× | 1.187 |
| Package data | 26/29 | 26 | 25 | 1 | 3 | 1.269× | 1.269 |
| Generated | 9/9 | 9 | 9 | 0 | 0 | 1.225× | 1.225 |
| All simdjson-data | 25/30 | 25 | 24 | 2 | 4 | 1.155× | 1.155 |
| All public files | 51/59 | 51 | 49 | 3 | 7 | 1.210× | 1.210 |
| All cases | 60/68 | 60 | 58 | 3 | 7 | 1.212× | 1.212 |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.15.2 | 3.443× (22) | 4.803× (8) | 3.515× (29) | 5.370× (9) | 3.831× (68) |
| msgspec | 0.23.0 | 1.411× (22) | 1.464× (8) | 1.444× (29) | 1.843× (9) | 1.483× (68) |
| orjson | 3.13.0 | 1.281× (22) | 1.316× (8) | 1.383× (29) | 1.620× (9) | 1.369× (68) |
| ujson | 6.1.0 | 2.216× (22) | 1.899× (8) | 2.407× (29) | 2.441× (9) | 2.283× (68) |
| pydantic-core | 2.50.5 | 2.085× (22) | 2.266× (8) | 2.304× (29) | 2.348× (9) | 2.232× (68) |
| jiter | 0.21.0 | 1.472× (22) | 1.388× (8) | 1.458× (29) | 1.738× (9) | 1.488× (68) |
| python-rapidjson | 1.26 | 3.350× (22) | 3.191× (8) | 3.208× (29) | 4.726× (9) | 3.422× (68) |
| yyjson | 4.0.6 | 1.439× (10) | 1.721× (8) | 1.909× (23) | 1.940× (5) | 1.766× (46) |
| pyyjson | 0.2.0 | 1.950× (22) | 1.652× (8) | 2.161× (29) | 2.022× (9) | 2.008× (68) |
| pysimdjson | 8.0.0 | 1.971× (22) | 2.499× (8) | 2.323× (29) | 2.427× (9) | 2.235× (68) |
| cysimdjson | 26.27 | 2.054× (22) | 1.964× (8) | 2.198× (29) | 2.369× (9) | 2.143× (68) |
| yapic.json | 1.9.5 | 1.953× (22) | 2.175× (8) | 2.045× (29) | 2.170× (9) | 2.045× (68) |
| simplejson | 4.3.0 | 3.437× (22) | 5.518× (8) | 3.524× (29) | 5.452× (9) | 3.904× (68) |
| jsonyx | 2.8.0.post1 | 2.930× (22) | 3.523× (8) | 3.102× (29) | 3.516× (9) | 3.143× (68) |
| pyjson5 | 2.1.0 | 4.545× (22) | 4.379× (8) | 4.468× (29) | 5.689× (9) | 4.628× (68) |
| msgspec-direct | 0.23.0 | 1.509× (22) | 1.404× (8) | 1.386× (29) | 1.891× (9) | 1.487× (68) |
| jiter-keys | 0.21.0 | 1.489× (22) | 1.573× (8) | 1.478× (29) | 1.881× (9) | 1.541× (68) |
| jiter-none | 0.21.0 | 1.867× (22) | 1.757× (8) | 2.019× (29) | 1.950× (9) | 1.928× (68) |
| pydantic-keys | 2.50.5 | 1.955× (22) | 2.358× (8) | 2.120× (29) | 2.236× (9) | 2.106× (68) |
| pydantic-none | 2.50.5 | 2.297× (22) | 2.377× (8) | 2.405× (29) | 2.489× (9) | 2.377× (68) |
| rapidjson-native | 1.26 | 2.942× (20) | 2.847× (8) | 3.207× (29) | 3.875× (8) | 3.150× (65) |
| pysimdjson-loads | 8.0.0 | 1.981× (22) | 2.779× (8) | 2.335× (29) | 2.469× (9) | 2.277× (68) |
| yapic-default | 1.9.5 | 1.940× (20) | 1.772× (8) | 1.889× (25) | 2.091× (9) | 1.918× (62) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 486.7 | msgspec | 455.0 | 1.070× | 1/1 |
| canada | 158.5 | yyjson | 238.1 | **0.666×** | 0/1 |
| citm_catalog | 396.7 | orjson | 288.3 | 1.376× | 1/1 |
| github_events | 792.9 | orjson | 730.9 | 1.085× | 1/1 |
| google_maps_api_compact_response | 242.8 | jiter-keys | 189.9 | 1.279× | 1/1 |
| google_maps_api_response | 433.9 | orjson | 425.0 | 1.021×∗ | 1/1 |
| gsoc-2018 | 556.1 | msgspec | 456.3 | 1.219× | 1/1 |
| instruments | 665.3 | jiter | 488.1 | 1.363× | 1/1 |
| marine_ik | 145.6 | yyjson | 158.2 | **0.920×** | 0/1 |
| mesh | 292.7 | orjson | 212.6 | 1.377× | 1/1 |
| mesh.pretty | 500.6 | pysimdjson | 399.2 | 1.254× | 1/1 |
| numbers | 742.5 | orjson | 624.6 | 1.189× | 1/1 |
| random | 193.2 | msgspec-direct | 212.1 | **0.911×** | 0/1 |
| repeat | 1,064.8 | yapic-default | 459.6 | 2.317× | 1/1 |
| semanticscholar-corpus | 99.8 | msgspec-direct | 94.6 | 1.054× | 1/1 |
| tree-pretty | 704.3 | orjson | 573.2 | 1.229× | 1/1 |
| twitter | 422.1 | orjson | 423.6 | **0.996×∗** | 0/1 |
| twitter_api_compact_response | 734.1 | orjson | 533.1 | 1.377× | 1/1 |
| twitter_api_response | 953.6 | orjson | 750.3 | 1.271× | 1/1 |
| twitter_timeline | 610.0 | orjson | 532.5 | 1.146× | 1/1 |
| twitterescaped | 365.8 | orjson | 291.5 | 1.255× | 1/1 |
| update-center | 94.6 | msgspec | 145.4 | **0.651×** | 0/1 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 329.9 | jiter | 294.3 | 1.121× | 1/1 |
| demo | 788.6 | msgspec-direct | 621.1 | 1.270× | 1/1 |
| flatadversarial | 216.6 | msgspec-direct | 204.2 | 1.061× | 1/1 |
| smalldemo | 396.3 | msgspec | 332.3 | 1.193× | 1/1 |
| truenull | 1,081.7 | orjson | 762.3 | 1.419× | 1/1 |
| che-1.geo | 249.3 | orjson | 220.7 | 1.129× | 1/1 |
| che-2.geo | 253.1 | msgspec-direct | 203.9 | 1.241× | 1/1 |
| che-3.geo | 228.5 | yyjson | 208.1 | 1.098× | 1/1 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 684.7 | orjson | 582.6 | 1.175× | 1/1 |
| botocore/endpoints | 96.3 | orjson | 87.9 | 1.096× | 1/1 |
| botocore/partitions | 713.8 | orjson | 524.0 | 1.362× | 1/1 |
| botocore/sdk-default-configuration | 2,392.5 | jiter | 1,629.0 | 1.469× | 1/1 |
| schema/draft201909 | 973.2 | jiter | 624.3 | 1.559× | 1/1 |
| schema/draft202012 | 852.5 | jiter | 699.4 | 1.219× | 1/1 |
| schema/draft3 | 432.8 | msgspec-direct | 316.5 | 1.367× | 1/1 |
| schema/draft4 | 547.8 | jiter | 393.0 | 1.394× | 1/1 |
| schema/draft6 | 560.3 | jiter | 466.1 | 1.202× | 1/1 |
| schema/draft7 | 645.3 | orjson | 450.6 | 1.432× | 1/1 |
| pycountry/iso15924 | 463.8 | msgspec-direct | 367.8 | 1.261× | 1/1 |
| pycountry/iso3166-1 | 378.8 | orjson | 363.2 | 1.043×∗ | 1/1 |
| pycountry/iso3166-2 | 162.2 | msgspec-direct | 187.2 | **0.866×** | 0/1 |
| pycountry/iso3166-3 | 595.4 | msgspec | 448.7 | 1.327× | 1/1 |
| pycountry/iso4217 | 449.8 | msgspec | 356.5 | 1.262× | 1/1 |
| pycountry/iso639-3 | 122.8 | msgspec | 137.5 | **0.893×** | 0/1 |
| pycountry/iso639-5 | 616.7 | orjson | 478.1 | 1.290× | 1/1 |
| vega/anscombe | 328.8 | msgspec | 268.2 | 1.226× | 1/1 |
| vega/barley | 404.4 | orjson | 264.0 | 1.532× | 1/1 |
| vega/burtin | 786.1 | jiter | 505.0 | 1.557× | 1/1 |
| vega/cars | 443.0 | msgspec-direct | 471.3 | **0.940×** | 0/1 |
| vega/crimea | 440.5 | msgspec-direct | 322.9 | 1.364× | 1/1 |
| vega/driving | 360.7 | msgspec | 294.3 | 1.226× | 1/1 |
| vega/iris | 424.0 | jiter-keys | 339.2 | 1.250× | 1/1 |
| vega/ohlc | 356.7 | orjson | 274.0 | 1.302× | 1/1 |
| vega/wheat | 332.1 | msgspec-direct | 289.9 | 1.145× | 1/1 |
| vega/dataset_info | 2,501.4 | jiter-keys | 1,809.9 | 1.382× | 1/1 |
| vega/datasets | 626.5 | orjson | 411.9 | 1.521× | 1/1 |
| vega/local_datasets | 945.9 | orjson | 602.2 | 1.571× | 1/1 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 338.0 | msgspec | 237.5 | 1.423× | 1/1 |
| changing-requests | 234.3 | msgspec | 197.1 | 1.189× | 1/1 |
| records | 137.0 | msgspec-direct | 83.8 | 1.634× | 1/1 |
| wide-object | 144.6 | yyjson | 134.9 | 1.072× | 1/1 |
| integers | 318.3 | orjson | 300.1 | 1.061× | 1/1 |
| floats | 648.9 | orjson | 581.8 | 1.115× | 1/1 |
| utf8 | 1,178.9 | ujson | 1,088.4 | 1.083× | 1/1 |
| escaped | 1,392.7 | orjson | 1,065.1 | 1.308× | 1/1 |
| long-ascii | 15,464.9 | jiter | 12,343.8 | 1.253× | 1/1 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| rapidjson-native | ValueError: different floating-point result | canada, mesh.pretty, floats |
| yapic-default | ValueError: expected str, got date | pycountry/iso3166-3, vega/cars, vega/crimea, vega/ohlc |
| yapic-default | ValueError: expected str, got datetime | github_events, update-center |
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |
