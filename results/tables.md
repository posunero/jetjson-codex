# JetJSON throughput and ranking

## CPython 3.12.14 · Cyclic GC enabled

Each rate uses the median of 105 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 21/22 | 19 | 21 | 1 | 0 | 1.279× | 1.248 / 1.271 / 1.253 |
| Small corpus | 8/8 | 8 | 7 | 1 | 0 | 1.223× | 1.252 / 1.239 / 1.185 |
| Package data | 29/29 | 27 | 27 | 2 | 0 | 1.317× | 1.305 / 1.304 / 1.289 |
| Generated | 9/9 | 8 | 8 | 1 | 0 | 1.258× | 1.234 / 1.234 / 1.235 |
| All simdjson-data | 29/30 | 27 | 28 | 2 | 0 | 1.264× | 1.249 / 1.263 / 1.235 |
| All public files | 58/59 | 54 | 55 | 4 | 0 | 1.290× | 1.276 / 1.283 / 1.261 |
| All cases | 67/68 | 62 | 63 | 5 | 0 | 1.285× | 1.271 / 1.276 / 1.257 |

### Results by process

Each row uses only the samples from one process, across all its workloads.

| Process | Hash seed | Shuffle seed | First | Geometric mean |
|---:|---:|---:|---:|---:|
| 1 | 1234 | 137 | 64/68 | 1.271× |
| 2 | 42 | 173 | 66/68 | 1.276× |
| 3 | 8889 | 211 | 65/68 | 1.257× |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.12.14 | 3.366× (22) | 4.482× (8) | 3.489× (29) | 5.674× (9) | 3.788× (68) |
| msgspec | 0.23.0 | 1.484× (22) | 1.404× (8) | 1.390× (29) | 2.053× (9) | 1.497× (68) |
| orjson | 3.13.0 | 1.356× (22) | 1.288× (8) | 1.396× (29) | 1.628× (9) | 1.398× (68) |
| ujson | 6.1.0 | 2.265× (22) | 1.909× (8) | 2.342× (29) | 2.574× (9) | 2.290× (68) |
| pydantic-core | 2.50.5 | 2.113× (22) | 2.141× (8) | 2.381× (29) | 2.433× (9) | 2.269× (68) |
| jiter | 0.21.0 | 1.515× (22) | 1.438× (8) | 1.501× (29) | 1.902× (9) | 1.545× (68) |
| python-rapidjson | 1.26 | 3.273× (22) | 2.904× (8) | 3.060× (29) | 4.844× (9) | 3.303× (68) |
| yyjson | 4.0.6 | 1.516× (10) | 1.690× (8) | 1.915× (23) | 1.993× (5) | 1.789× (46) |
| pyyjson | 0.2.0 | 1.979× (22) | 1.531× (8) | 2.045× (29) | 2.347× (9) | 1.991× (68) |
| pysimdjson | 8.0.0 | 1.987× (22) | 2.178× (8) | 2.174× (29) | 2.506× (9) | 2.152× (68) |
| cysimdjson | 26.27 | 2.057× (22) | 1.952× (8) | 2.133× (29) | 2.500× (9) | 2.130× (68) |
| yapic.json | 1.9.5 | 1.856× (22) | 2.076× (8) | 1.872× (29) | 2.264× (9) | 1.938× (68) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 606.4 | msgspec | 464.4 | 1.306× | 3/3 |
| canada | 165.3 | yyjson | 172.7 | **0.957×∗** | 1/3 |
| citm_catalog | 449.1 | orjson | 295.9 | 1.518× | 3/3 |
| github_events | 691.6 | orjson | 551.2 | 1.255× | 3/3 |
| google_maps_api_compact_response | 258.7 | msgspec | 209.2 | 1.237× | 3/3 |
| google_maps_api_response | 550.7 | orjson | 439.2 | 1.254× | 2/3 |
| gsoc-2018 | 564.3 | jiter | 491.2 | 1.149× | 3/3 |
| instruments | 615.3 | orjson | 454.9 | 1.353× | 3/3 |
| marine_ik | 202.2 | yyjson | 164.7 | 1.228× | 3/3 |
| mesh | 319.1 | orjson | 255.1 | 1.251× | 3/3 |
| mesh.pretty | 598.6 | orjson | 451.9 | 1.325× | 3/3 |
| numbers | 561.9 | orjson | 493.5 | 1.139× | 3/3 |
| random | 199.4 | orjson | 142.7 | 1.398× | 3/3 |
| repeat | 1,093.5 | orjson | 566.8 | 1.929× | 3/3 |
| semanticscholar-corpus | 102.8 | msgspec | 86.4 | 1.190× | 3/3 |
| tree-pretty | 528.0 | orjson | 367.7 | 1.436× | 3/3 |
| twitter | 313.8 | orjson | 255.5 | 1.228× | 3/3 |
| twitter_api_compact_response | 455.8 | orjson | 353.9 | 1.288× | 3/3 |
| twitter_api_response | 736.9 | orjson | 566.5 | 1.301× | 3/3 |
| twitter_timeline | 471.0 | orjson | 375.6 | 1.254× | 3/3 |
| twitterescaped | 318.1 | orjson | 271.4 | 1.172× | 3/3 |
| update-center | 169.3 | msgspec | 138.7 | 1.221× | 2/3 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 328.2 | jiter | 254.4 | 1.290× | 3/3 |
| demo | 663.5 | msgspec | 460.4 | 1.441× | 3/3 |
| flatadversarial | 232.1 | msgspec | 182.5 | 1.272× | 3/3 |
| smalldemo | 374.4 | msgspec | 293.3 | 1.276× | 3/3 |
| truenull | 1,017.2 | orjson | 750.1 | 1.356× | 3/3 |
| che-1.geo | 222.4 | orjson | 212.9 | 1.045×∗ | 3/3 |
| che-2.geo | 244.8 | orjson | 221.7 | 1.104× | 3/3 |
| che-3.geo | 231.4 | orjson | 219.0 | 1.057× | 3/3 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 596.7 | orjson | 453.1 | 1.317× | 3/3 |
| botocore/endpoints | 83.7 | jiter | 81.8 | 1.023×∗ | 1/3 |
| botocore/partitions | 657.4 | orjson | 508.1 | 1.294× | 3/3 |
| botocore/sdk-default-configuration | 2,064.4 | jiter | 1,329.4 | 1.553× | 3/3 |
| schema/draft201909 | 785.9 | orjson | 637.1 | 1.234× | 3/3 |
| schema/draft202012 | 816.6 | orjson | 636.2 | 1.284× | 3/3 |
| schema/draft3 | 389.9 | msgspec | 307.4 | 1.268× | 3/3 |
| schema/draft4 | 586.5 | orjson | 398.4 | 1.472× | 3/3 |
| schema/draft6 | 629.6 | orjson | 461.9 | 1.363× | 3/3 |
| schema/draft7 | 560.3 | orjson | 407.4 | 1.375× | 3/3 |
| pycountry/iso15924 | 424.6 | orjson | 343.5 | 1.236× | 3/3 |
| pycountry/iso3166-1 | 362.6 | orjson | 313.6 | 1.156× | 3/3 |
| pycountry/iso3166-2 | 220.6 | msgspec | 171.0 | 1.290× | 3/3 |
| pycountry/iso3166-3 | 591.5 | msgspec | 445.0 | 1.329× | 3/3 |
| pycountry/iso4217 | 417.6 | orjson | 349.3 | 1.196× | 3/3 |
| pycountry/iso639-3 | 162.5 | msgspec | 158.4 | 1.026×∗ | 2/3 |
| pycountry/iso639-5 | 576.6 | orjson | 391.8 | 1.472× | 3/3 |
| vega/anscombe | 265.1 | msgspec | 219.7 | 1.207× | 3/3 |
| vega/barley | 392.7 | msgspec | 256.2 | 1.533× | 3/3 |
| vega/burtin | 632.3 | orjson | 415.4 | 1.522× | 3/3 |
| vega/cars | 449.2 | msgspec | 392.6 | 1.144× | 3/3 |
| vega/crimea | 428.1 | msgspec | 331.8 | 1.290× | 3/3 |
| vega/driving | 367.3 | msgspec | 271.2 | 1.354× | 3/3 |
| vega/iris | 404.6 | msgspec | 322.5 | 1.254× | 3/3 |
| vega/ohlc | 348.2 | msgspec | 280.3 | 1.243× | 3/3 |
| vega/wheat | 329.3 | msgspec | 223.7 | 1.472× | 3/3 |
| vega/dataset_info | 2,419.3 | jiter | 1,777.8 | 1.361× | 3/3 |
| vega/datasets | 548.3 | orjson | 355.3 | 1.543× | 3/3 |
| vega/local_datasets | 829.2 | jiter | 511.1 | 1.622× | 3/3 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 235.1 | msgspec | 163.5 | 1.438× | 3/3 |
| changing-requests | 179.3 | msgspec | 159.6 | 1.124× | 3/3 |
| records | 104.8 | orjson | 71.9 | 1.457× | 3/3 |
| wide-object | 120.1 | yapic.json | 119.4 | 1.006×∗ | 1/3 |
| integers | 308.4 | orjson | 271.0 | 1.138× | 3/3 |
| floats | 498.6 | orjson | 452.5 | 1.102× | 3/3 |
| utf8 | 1,223.9 | orjson | 881.2 | 1.389× | 3/3 |
| escaped | 1,123.3 | orjson | 756.4 | 1.485× | 3/3 |
| long-ascii | 16,331.2 | jiter | 12,684.7 | 1.287× | 3/3 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |

## CPython 3.15.2 · Cyclic GC enabled

Each rate uses the median of 105 batch times. A ratio above 1 favors JetJSON.
The best peer is the fastest other decoder with matching output for that case.

| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |
|---|---:|---:|---:|---:|---:|---:|---:|
| Main corpus | 20/22 | 18 | 20 | 0 | 2 | 1.259× | 1.291 / 1.214 / 1.236 |
| Small corpus | 8/8 | 7 | 8 | 0 | 0 | 1.192× | 1.187 / 1.184 / 1.215 |
| Package data | 28/29 | 28 | 28 | 1 | 0 | 1.319× | 1.316 / 1.288 / 1.306 |
| Generated | 9/9 | 8 | 8 | 1 | 0 | 1.208× | 1.214 / 1.175 / 1.249 |
| All simdjson-data | 28/30 | 25 | 28 | 0 | 2 | 1.241× | 1.262 / 1.206 / 1.230 |
| All public files | 56/59 | 53 | 56 | 1 | 2 | 1.279× | 1.288 / 1.246 / 1.267 |
| All cases | 65/68 | 61 | 64 | 2 | 2 | 1.269× | 1.278 / 1.236 / 1.265 |

### Results by process

Each row uses only the samples from one process, across all its workloads.

| Process | Hash seed | Shuffle seed | First | Geometric mean |
|---:|---:|---:|---:|---:|
| 1 | 1234 | 137 | 64/68 | 1.278× |
| 2 | 42 | 173 | 62/68 | 1.236× |
| 3 | 8889 | 211 | 64/68 | 1.265× |

### Results by decoder

The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.
The count in parentheses gives the number of matching cases. A dash indicates no comparison.

| Decoder | Version | Main corpus | Small corpus | Package data | Generated | All cases |
|---|---|---:|---:|---:|---:|---:|
| json | 3.15.2 | 3.505× (22) | 4.508× (8) | 3.502× (29) | 5.154× (9) | 3.798× (68) |
| msgspec | 0.23.0 | 1.444× (22) | 1.364× (8) | 1.429× (29) | 1.806× (9) | 1.471× (68) |
| orjson | 3.13.0 | 1.356× (22) | 1.254× (8) | 1.406× (29) | 1.656× (9) | 1.401× (68) |
| ujson | 6.1.0 | 2.290× (22) | 1.904× (8) | 2.454× (29) | 2.400× (9) | 2.322× (68) |
| pydantic-core | 2.50.5 | 2.099× (22) | 2.062× (8) | 2.271× (29) | 2.227× (9) | 2.183× (68) |
| jiter | 0.21.0 | 1.466× (22) | 1.391× (8) | 1.404× (29) | 1.681× (9) | 1.456× (68) |
| python-rapidjson | 1.26 | 3.290× (22) | 2.942× (8) | 3.233× (29) | 4.556× (9) | 3.365× (68) |
| yyjson | 4.0.6 | 1.483× (10) | 1.613× (8) | 1.937× (23) | 1.920× (5) | 1.769× (46) |
| pyyjson | 0.2.0 | 1.977× (22) | 1.593× (8) | 2.160× (29) | 2.075× (9) | 2.014× (68) |
| pysimdjson | 8.0.0 | 2.021× (22) | 2.267× (8) | 2.334× (29) | 2.237× (9) | 2.208× (68) |
| cysimdjson | 26.27 | 2.085× (22) | 1.870× (8) | 2.205× (29) | 2.185× (9) | 2.121× (68) |
| yapic.json | 1.9.5 | 1.938× (22) | 2.060× (8) | 1.982× (29) | 2.223× (9) | 2.007× (68) |

### Results by case

Rates use decimal MB/s. The last column counts how many processes put JetJSON first.
An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.
Rankings use the original elapsed times. Extra digits separate very close values.

#### Main corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| apache_builds | 631.5 | msgspec | 480.4 | 1.315× | 3/3 |
| canada | 199.9 | yyjson | 248.5 | **0.805×** | 0/3 |
| citm_catalog | 430.1 | orjson | 320.5 | 1.342× | 3/3 |
| github_events | 620.1 | jiter | 559.6 | 1.108× | 2/3 |
| google_maps_api_compact_response | 307.3 | jiter | 229.1 | 1.341× | 3/3 |
| google_maps_api_response | 618.7 | orjson | 457.0 | 1.354× | 3/3 |
| gsoc-2018 | 566.0 | jiter | 454.7 | 1.245× | 3/3 |
| instruments | 702.3 | orjson | 541.7 | 1.297× | 3/3 |
| marine_ik | 137.7 | yyjson | 146.8 | **0.938×** | 0/3 |
| mesh | 342.7 | orjson | 260.7 | 1.315× | 3/3 |
| mesh.pretty | 561.5 | yyjson | 400.8 | 1.401× | 3/3 |
| numbers | 627.7 | orjson | 503.8 | 1.246× | 3/3 |
| random | 219.9 | msgspec | 156.5 | 1.405× | 3/3 |
| repeat | 1,170.7 | orjson | 587.3 | 1.993× | 3/3 |
| semanticscholar-corpus | 108.2 | msgspec | 94.1 | 1.150× | 3/3 |
| tree-pretty | 675.7 | orjson | 542.5 | 1.246× | 3/3 |
| twitter | 394.9 | orjson | 366.0 | 1.079× | 2/3 |
| twitter_api_compact_response | 652.0 | jiter | 438.8 | 1.486× | 3/3 |
| twitter_api_response | 806.2 | orjson | 540.3 | 1.492× | 3/3 |
| twitter_timeline | 554.0 | orjson | 452.4 | 1.225× | 3/3 |
| twitterescaped | 324.8 | orjson | 281.5 | 1.154× | 3/3 |
| update-center | 219.0 | msgspec | 185.4 | 1.181× | 3/3 |

#### Small corpus

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| adversarial | 330.5 | jiter | 242.9 | 1.361× | 3/3 |
| demo | 657.4 | msgspec | 493.5 | 1.332× | 3/3 |
| flatadversarial | 240.9 | jiter | 190.9 | 1.262× | 3/3 |
| smalldemo | 383.4 | msgspec | 325.6 | 1.177× | 3/3 |
| truenull | 977.2 | orjson | 813.9 | 1.201× | 3/3 |
| che-1.geo | 235.4 | orjson | 214.7 | 1.097× | 2/3 |
| che-2.geo | 216.1 | orjson | 205.8 | 1.050× | 3/3 |
| che-3.geo | 215.9 | orjson | 197.7 | 1.092× | 3/3 |

#### Package data

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| botocore/_retry | 627.2 | jiter | 454.0 | 1.381× | 3/3 |
| botocore/endpoints | 91.7 | jiter | 95.9 | **0.956×∗** | 0/3 |
| botocore/partitions | 744.6 | jiter | 517.9 | 1.438× | 3/3 |
| botocore/sdk-default-configuration | 2,151.2 | jiter | 1,424.2 | 1.510× | 3/3 |
| schema/draft201909 | 797.1 | orjson | 638.4 | 1.249× | 3/3 |
| schema/draft202012 | 809.8 | orjson | 673.0 | 1.203× | 3/3 |
| schema/draft3 | 449.3 | jiter | 318.7 | 1.410× | 3/3 |
| schema/draft4 | 561.6 | jiter | 430.9 | 1.303× | 3/3 |
| schema/draft6 | 622.0 | jiter | 456.1 | 1.364× | 3/3 |
| schema/draft7 | 561.9 | orjson | 402.6 | 1.396× | 3/3 |
| pycountry/iso15924 | 434.4 | msgspec | 361.2 | 1.203× | 3/3 |
| pycountry/iso3166-1 | 404.5 | orjson | 359.6 | 1.125× | 3/3 |
| pycountry/iso3166-2 | 177.0 | msgspec | 132.4 | 1.337× | 3/3 |
| pycountry/iso3166-3 | 614.1 | jiter | 446.2 | 1.376× | 3/3 |
| pycountry/iso4217 | 438.4 | msgspec | 366.5 | 1.196× | 3/3 |
| pycountry/iso639-3 | 148.3 | msgspec | 135.4 | 1.095× | 3/3 |
| pycountry/iso639-5 | 593.8 | orjson | 409.9 | 1.449× | 3/3 |
| vega/anscombe | 271.0 | msgspec | 196.6 | 1.379× | 3/3 |
| vega/barley | 379.1 | orjson | 250.5 | 1.513× | 3/3 |
| vega/burtin | 626.3 | jiter | 399.4 | 1.568× | 3/3 |
| vega/cars | 470.5 | orjson | 383.1 | 1.228× | 3/3 |
| vega/crimea | 479.5 | msgspec | 346.5 | 1.384× | 3/3 |
| vega/driving | 287.0 | msgspec | 217.2 | 1.321× | 3/3 |
| vega/iris | 348.1 | msgspec | 288.1 | 1.208× | 3/3 |
| vega/ohlc | 328.6 | msgspec | 267.4 | 1.229× | 3/3 |
| vega/wheat | 297.9 | msgspec | 219.4 | 1.358× | 3/3 |
| vega/dataset_info | 2,273.8 | jiter | 1,699.5 | 1.338× | 3/3 |
| vega/datasets | 498.1 | orjson | 340.6 | 1.463× | 3/3 |
| vega/local_datasets | 792.9 | jiter | 532.6 | 1.489× | 3/3 |

#### Generated

| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |
|---|---:|---|---:|---:|---:|
| small-object | 284.6 | msgspec | 191.3 | 1.487× | 3/3 |
| changing-requests | 197.7 | msgspec | 175.2 | 1.129× | 3/3 |
| records | 121.7 | msgspec | 91.2 | 1.335× | 3/3 |
| wide-object | 140.4 | yapic.json | 127.6 | 1.101× | 3/3 |
| integers | 290.7 | orjson | 283.6 | 1.025×∗ | 1/3 |
| floats | 491.6 | orjson | 435.6 | 1.129× | 3/3 |
| utf8 | 1,109.4 | ujson | 997.9 | 1.112× | 3/3 |
| escaped | 1,256.1 | orjson | 949.2 | 1.323× | 3/3 |
| long-ascii | 16,600.4 | jiter | 12,700.1 | 1.307× | 3/3 |

### Excluded results

| Decoder | Reason | Cases |
|---|---|---|
| yyjson | ValueError: different str value | citm_catalog, github_events, gsoc-2018, random, repeat, semanticscholar-corpus, twitter, twitter_api_compact_response, twitter_api_response, twitter_timeline, twitterescaped, update-center, changing-requests, records, utf8, escaped, pycountry/iso15924, pycountry/iso3166-1, pycountry/iso3166-2, pycountry/iso4217, pycountry/iso639-3, pycountry/iso639-5 |
