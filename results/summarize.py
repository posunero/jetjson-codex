"""Recompute the pooled comparisons from benchmarks/run.py timing logs."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from itertools import chain
from math import isclose
from pathlib import Path
from statistics import geometric_mean, median

HERE = Path(__file__).resolve().parent
LABELS = {
    "corpus": "Main corpus",
    "small": "Small corpus",
    "packages": "Package data",
    "input": "Local file",
    "generated": "Generated",
    "simdjson": "All simdjson-data",
    "public": "All public files",
    "all": "All cases",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def speed(rate):
    peer = max((key for key in rate if key != "jetjson"), key=rate.get)
    return rate["jetjson"] / rate[peer], peer


def pooled(paths, builds):
    runs = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
    first = runs[0]
    system = first["system"]
    if builds:
        require(system["binary_sha256"] in builds, "Unexpected extension digest")
    fixed = {k: v for k, v in first["parameters"].items() if k != "seed"}
    count = fixed["rounds"]
    ids = [(row["suite"], row["name"]) for row in first["cases"]]
    require(len(set(ids)) == len(ids) > 0, "Missing or duplicate cases")
    for run in runs:
        require(
            all(run["system"][k] == val for k, val in system.items() if k != "hash_seed")
            and all(run["parameters"][k] == val for k, val in fixed.items())
            and first["corpus_revision"] == run["corpus_revision"]
            and first["benchmark_sha256"] == run["benchmark_sha256"]
            and first["versions"] == run["versions"],
            "Different systems, settings, builds or versions",
        )
        require(ids == [(r["suite"], r["name"]) for r in run["cases"]], "Different cases")
    rows = []
    for group in zip(*(run["cases"] for run in runs)):
        ref = group[0]
        name = ref["name"]
        size = ref["bytes"] * ref["repeats"]
        peers = ref["samples_ns"].keys()
        for row in group:
            require(
                all(
                    row[key] == ref[key]
                    for key in ("bytes", "repeats", "documents", "input_sha256", "excluded")
                )
                and row["samples_ns"].keys() == peers
                and row["median_MB_s"].keys() == peers
                and peers | row["excluded"].keys() == first["versions"].keys()
                and not peers & row["excluded"].keys(),
                f"Inconsistent participants or input for {name}",
            )
            for peer, times in row["samples_ns"].items():
                require(
                    len(times) == count
                    and min(times) > 0
                    and isclose(row["median_MB_s"][peer], size * 1000 / median(times)),
                    f"Unexpected samples for {peer} on {name}",
                )
        rates = {
            peer: size
            * 1000
            / median(chain.from_iterable(row["samples_ns"][peer] for row in group))
            for peer in peers
        }
        ratio, other = speed(rates)
        by_run = [speed(row["median_MB_s"])[0] for row in group]
        rows.append(
            {
                "suite": ref["suite"],
                "name": name,
                "bytes": ref["bytes"],
                "documents": ref["documents"],
                "fastest_peer": other,
                "ratio": ratio,
                "ratios_by_run": by_run,
                "MB_s": rates,
                "excluded": ref["excluded"],
            }
        )
    return {
        "versions": first["versions"],
        "system": {k: v for k, v in system.items() if k != "hash_seed"},
        "corpus_revision": first["corpus_revision"],
        "benchmark_sha256": first["benchmark_sha256"],
        "settings": fixed,
        "seeds": [[r["system"]["hash_seed"], r["parameters"]["seed"]] for r in runs],
        "rows": rows,
    }


def by_suite(rows):
    suites = defaultdict(list)
    for row in rows:
        suites[row["suite"]].append(row)
    if "corpus" in suites and "small" in suites:
        suites["simdjson"] = suites["corpus"] + suites["small"]
        if "packages" in suites:
            suites["public"] = suites["simdjson"] + suites["packages"]
    if len(suites) > 1:
        suites["all"] = rows
    return {k: suites[k] for k in LABELS if k in suites}


def summary(rows):
    ratios = [r["ratio"] for r in rows]
    process_ratios = list(zip(*(r["ratios_by_run"] for r in rows)))
    wins = Counter("jetjson" if r["ratio"] > 1 else r["fastest_peer"] for r in rows)
    peers = defaultdict(list)
    for row in rows:
        for peer, rate in row["MB_s"].items():
            if peer != "jetjson":
                peers[peer].append(row["MB_s"]["jetjson"] / rate)
    return {
        "cases": len(rows),
        "first": sum(v > 1 for v in ratios),
        "above_1.05": sum(v > 1.05 for v in ratios),
        "within_5_percent": sum(0.95 <= v <= 1.05 for v in ratios),
        "below_0.95": sum(v < 0.95 for v in ratios),
        "first_in_every_run": sum(min(r["ratios_by_run"]) > 1 for r in rows),
        "first_by_run": [sum(v > 1 for v in run) for run in process_ratios],
        "geomean": geometric_mean(ratios),
        "geomeans_by_run": [geometric_mean(run) for run in process_ratios],
        "pairwise": {
            k: {"geomean": geometric_mean(v), "qualified": len(v), "first": wins[k]}
            for k, v in peers.items()
        },
    }


def details(group_name, data):
    version = data["system"]["python"].split()[0]
    scenario = {
        "wheel-bytes": "Optimized wheel, bytes, cyclic GC enabled",
        "wheel-text": "Optimized wheel, str, cyclic GC enabled",
        "source-bytes": "Default source build, bytes, cyclic GC enabled",
    }.get(group_name)
    heading = f"CPython {version}"
    if scenario:
        heading += f" · {scenario}"
    else:
        heading += " · Cyclic GC enabled" if data["settings"]["gc"] else " · Cyclic GC disabled"
    samples = data["settings"]["rounds"] * len(data["seeds"])
    lines = [
        f"## {heading}",
        "",
        f"Each rate uses the median of {samples} batch times. A ratio above 1 favors JetJSON.",
        "The best peer is the fastest other decoder with matching output for that case.",
        "",
        "| Group | First | First in every process | Over 1.05× | 0.95–1.05× | Under 0.95× | Geometric mean | Mean by process |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for key, group in data["summary"].items():
        run_stats = " / ".join(f"{v:.3f}" for v in group["geomeans_by_run"])
        lines.append(
            f"| {LABELS[key]} | {group['first']}/{group['cases']} | {group['first_in_every_run']} "
            f"| {group['above_1.05']} | {group['within_5_percent']} | {group['below_0.95']} "
            f"| {group['geomean']:.3f}× | {run_stats} |"
        )
    if len(data["seeds"]) > 1:
        group = data["summary"].get("all") or next(iter(data["summary"].values()))
        lines += [
            "",
            "### Results by process",
            "",
            "Each row uses only the samples from one process, across all its workloads.",
            "",
            "| Process | Hash seed | Shuffle seed | First | Geometric mean |",
            "|---:|---:|---:|---:|---:|",
        ]
        for i, (hash_seed, shuffle_seed) in enumerate(data["seeds"]):
            lines.append(
                f"| {i + 1} | {hash_seed} | {shuffle_seed} | "
                f"{group['first_by_run'][i]}/{group['cases']} | "
                f"{group['geomeans_by_run'][i]:.3f}× |"
            )
    columns = [
        key for key in ("corpus", "small", "packages", "generated", "all") if key in data["summary"]
    ]
    lines += [
        "",
        "### Results by decoder",
        "",
        "The ratios below compare JetJSON directly with each listed decoder on its qualifying cases.",
        "The count in parentheses gives the number of matching cases. A dash indicates no comparison.",
        "",
        "| Decoder | Version | " + " | ".join(LABELS[k] for k in columns) + " |",
        "|---|---|" + "---:|" * len(columns),
    ]
    for peer, ver in data["versions"].items():
        if peer == "jetjson":
            continue
        cells = []
        for key in columns:
            item = data["summary"].get(key, {}).get("pairwise", {}).get(peer)
            cells.append(f"{item['geomean']:.3f}× ({item['qualified']})" if item else "—")
        lines.append(f"| {peer} | {ver} | " + " | ".join(cells) + " |")
    lines += [
        "",
        "### Results by case",
        "",
        "Rates use decimal MB/s. The last column counts how many processes put JetJSON first.",
        "An asterisk marks a gap within 5%. Bold ratios show cases where another decoder led.",
        "Rankings use the original elapsed times. Extra digits separate very close values.",
    ]
    for key, cases in by_suite(data["rows"]).items():
        if key in ("simdjson", "public", "all"):
            continue
        lines.extend(
            [
                "",
                f"#### {LABELS[key]}",
                "",
                "| Case | JetJSON MB/s | Best peer | Peer MB/s | Ratio | First |",
                "|---|---:|---|---:|---:|---:|",
            ]
        )
        for row in cases:
            rates = row["MB_s"]
            best = row["fastest_peer"]
            star = "∗" if 0.95 <= row["ratio"] <= 1.05 else ""
            wins = sum(x > 1 for x in row["ratios_by_run"])
            digits = 5 if abs(row["ratio"] - 1) < 0.0005 else 3
            decimals = 3 if round(rates["jetjson"], 1) == round(rates[best], 1) else 1
            ratio = f"{row['ratio']:.{digits}f}×{star}"
            if row["ratio"] < 1:
                ratio = f"**{ratio}**"
            lines.append(
                f"| {row['name']} | {rates['jetjson']:,.{decimals}f} "
                f"| {best} | {rates[best]:,.{decimals}f} "
                f"| {ratio} | {wins}/{len(data['seeds'])} |"
            )
    excluded = defaultdict(list)
    for row in data["rows"]:
        for peer, reason in row["excluded"].items():
            excluded[peer, reason].append(row["name"])
    if excluded:
        lines.extend(
            [
                "",
                "### Excluded results",
                "",
                "| Decoder | Reason | Cases |",
                "|---|---|---|",
            ]
        )
        for (peer, reason), files in sorted(excluded.items()):
            reason = reason.replace("|", "/").replace("\n", " ")
            lines.append(f"| {peer} | {reason} | {', '.join(files)} |")
    else:
        lines.extend(["", "All participating decoders returned matching values on all cases."])
    return "\n".join(lines)


def save(data, dest):
    dest.mkdir(parents=True, exist_ok=True)
    table = "# JetJSON throughput and ranking\n\n" + "\n\n".join(
        details(name, d) for name, d in data.items()
    )
    (dest / "tables.md").write_text(table + "\n", encoding="utf-8")
    (dest / "summary.json").write_text(
        json.dumps(
            {k: {key: v for key, v in d.items() if key != "rows"} for k, d in data.items()},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    all_peers = dict.fromkeys(peer for d in data.values() for peer in d["versions"])
    with (dest / "throughput.csv").open("w", encoding="utf-8", newline="") as file:
        out = csv.writer(file)
        fields = ["suite", "name", "bytes", "documents", "fastest_peer", "ratio"]
        out.writerow(
            [
                "run_group",
                "python",
                *fields,
                "first_in_runs",
                "total_runs",
                *(f"{peer}_MB_s" for peer in all_peers),
            ]
        )
        for group, d in data.items():
            for row in d["rows"]:
                out.writerow(
                    [
                        group,
                        d["system"]["python"].split()[0],
                        *(row[k] for k in fields),
                        sum(x > 1 for x in row["ratios_by_run"]),
                        len(d["seeds"]),
                        *(row["MB_s"].get(peer, "") for peer in all_peers),
                    ]
                )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=HERE / "raw")
    parser.add_argument("--out", type=Path, default=HERE)
    parser.add_argument("--groups", nargs="+", default=["cp312", "cp315"])
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--builds", type=Path, help="check binary hashes against builds.json")
    args = parser.parse_args()
    builds = set()
    if args.builds:
        info = json.loads(args.builds.read_text(encoding="utf-8"))
        builds = {r["binary_sha256"] for r in info["wheels"]}
    data = {}
    for group in args.groups:
        paths = [args.raw / f"{group}-{i + 1}.json" for i in range(args.runs)]
        item = pooled(paths, builds)
        if item["settings"]["suite"] == "all" and not item["settings"]["case"]:
            expected = {"corpus": 22, "small": 8, "packages": 29, "generated": 9}
            require(
                Counter(r["suite"] for r in item["rows"]) == expected,
                "Incomplete all-workloads report",
            )
        item["summary"] = {k: summary(v) for k, v in by_suite(item["rows"]).items()}
        data[group] = item
        for key, s in item["summary"].items():
            print(f"{group} {key:10} {s['first']}/{s['cases']} first, {s['geomean']:.3f}x")
    save(data, args.out)


if __name__ == "__main__":
    main()
