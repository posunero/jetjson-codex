"""Audit one-decoder-per-process results and summarize elapsed and CPU times."""

import argparse
import csv
import io
import json
import statistics
from itertools import pairwise
from pathlib import Path

from first_pass import comparators
from isolated import LIFETIMES, SEEDS, validate
from summarize import require


def audited_trials(baseline, folder, tag):
    ref = json.loads((baseline / "raw" / f"{tag}-1.json").read_bytes())
    decoders = set(comparators(ref))
    trials = []
    for block in range(1, len(SEEDS) + 1):
        record = json.loads((folder / "raw" / f"{tag}-{block}.json").read_bytes())
        validate(ref, record, block)
        orders = [row["decoders"] for row in record["trials"]]
        require(all(set(column) == decoders for column in zip(*orders)), "Unbalanced positions")
        pairs = {p for order in orders for p in pairwise(order)}
        require(len(pairs) == len(decoders) * (len(decoders) - 1), "Unbalanced adjacent pairs")
        trials.extend(record["trials"])
    require(len({x["hash_seed"] for x in trials}) == len(trials), "Repeated seed")
    require(len({tuple(x["documents"]) for x in trials}) == len(trials), "Repeated order")
    return ref, trials


def summarize(times, label, clock):
    # Each trial includes every decoder once, with the same document order and hash seed.
    values = [t[label][clock] for t in times]
    first = sum(v == min(row[clock] for row in t.values()) for t, v in zip(times, values))
    q1, med, q3 = statistics.quantiles(values, n=4, method="inclusive")
    size = len(times) // len(SEEDS)
    by_block = [statistics.median(values[i : i + size]) for i in range(0, len(times), size)]
    return {
        "q1_ns": q1,
        "median_ns": med,
        "q3_ns": q3,
        "first": first,
        "block_medians_ns": by_block,
    }


def label(name):
    return "JetJSON" if name == "jetjson" else name


def ms(ns):
    return f"{ns / 1e6:.2f}"


def tables(info):
    lines = []
    for lifetime in LIFETIMES:
        rates = info[lifetime]
        description = "Release each result" if lifetime == "release" else "Keep all results"
        lines.extend(
            [
                f"## CPython {info['python']} · {description}",
                "",
                "| Decoder | Wall ms | Middle 50% | Wall first | CPU ms | Middle 50% | CPU first |",
                "|---|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for name in sorted(rates, key=lambda k: rates[k]["wall"]["median_ns"]):
            cells = [label(name)]
            for clock in ("wall", "cpu"):
                r = rates[name][clock]
                cells.extend(
                    [
                        ms(r["median_ns"]),
                        ms(r["q1_ns"]) + "–" + ms(r["q3_ns"]),
                        f"{r['first']}/{info['trials']}",
                    ]
                )
            lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    return lines


def report(stats):
    first = next(iter(stats.values()))
    n = first["trials"]
    lines = [
        "# One decoder per Python process",
        "",
        (
            f"Each decoder made {n} passes over 59 files ({first['bytes']:,} bytes) in each condition "
            "on each interpreter. Every pass started in a new process. Each process ran one decoder "
            "once through the files. This keeps one decoder’s allocations, garbage collections and "
            "caches from affecting the next decoder in the same process."
        ),
        "",
        (
            "Wall time measures elapsed time in the application. Process CPU time measures user and "
            "system CPU time charged to the process. Both clocks can vary with system load, CPU "
            "frequency and virtualization. The times exclude imports, file access, hash checks, "
            "decoder setup and a full collection before the pass. Cyclic GC stayed on."
        ),
        "",
        (
            "We used the 12 decoders that matched all 59 public inputs, including JetJSON. Each "
            "worker imported the same libraries. The parent checked the decoded values separately. "
            "Each worker checked the inputs and JetJSON binary against the reference run. "
            "There was no warm-up pass."
        ),
        "",
        (
            "In the release test, the caller dropped each result immediately. In the retention "
            "test, the caller appended every result to a list and stopped both clocks before "
            "releasing it. Wall time includes the two CPU clock reads."
        ),
        "",
        (
            "There were four blocks of 12 trials. Within a block each decoder ran once at every "
            "position and followed every other decoder exactly once for each condition. The two "
            "conditions took turns going first. Each trial used a different file order and Python "
            "hash seed, shared by all decoders in both conditions."
        ),
        "",
        (
            "Times are medians in milliseconds. The middle 50% shows the 25th and 75th percentiles "
            "using linear interpolation. First counts the trials with the shortest time. Small "
            "differences in medians can change across runs. All timings are included."
        ),
        "",
        (
            "[Individual times](samples.csv) · [Block medians and quartiles](summary.json) · "
            "[Raw records](raw) · [Runner](../isolated.py)"
        ),
        "",
    ]
    for info in stats.values():
        lines.extend(tables(info))
    return "\n".join(lines)


def outputs(baseline, folder, tags):
    out = io.StringIO(newline="")
    writer = csv.writer(out)
    writer.writerow(
        [
            "python",
            "block",
            "trial",
            "hash_seed",
            "lifetime",
            "position",
            "decoder",
            "wall_ns",
            "cpu_ns",
        ]
    )
    stats = {}
    for tag in tags:
        ref, trials = audited_trials(baseline, folder, tag)
        version = ref["versions"]["json"]
        size = sum(r["bytes"] for r in ref["cases"] if r["suite"] != "generated")
        require(size == 27083939, "Different input size")
        models = comparators(ref)
        info = {"python": version, "bytes": size, "trials": len(trials)}
        for i, t in enumerate(trials):
            block, index = divmod(i, len(models))
            for mode, samples in t["samples_ns"].items():
                for pos, (name, r) in enumerate(samples.items(), start=1):
                    writer.writerow(
                        [
                            version,
                            block + 1,
                            index + 1,
                            t["hash_seed"],
                            mode,
                            pos,
                            name,
                            r["wall"],
                            r["cpu"],
                        ]
                    )
        for mode in LIFETIMES:
            readings = [t["samples_ns"][mode] for t in trials]
            info[mode] = {
                name: {clock: summarize(readings, name, clock) for clock in ("wall", "cpu")}
                for name in models
            }
        stats[tag] = info
    return {
        "samples.csv": out.getvalue(),
        "summary.json": json.dumps(stats, indent=2) + "\n",
        "README.md": report(stats),
    }


def audit(baseline, folder, tags):
    for name, text in outputs(baseline, folder, tags).items():
        require((folder / name).read_bytes() == text.encode("utf-8"), f"Unexpected {name}")
    print("Individual-process trials, wall and CPU statistics, order and inputs verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="parent folder of main raw timings")
    parser.add_argument("folder", type=Path, help="parent folder of isolated raw timings")
    parser.add_argument("--groups", nargs="+", default=["cp312", "cp315"])
    args = parser.parse_args()
    data = outputs(args.baseline, args.folder, args.groups)
    for name, text in data.items():
        with (args.folder / name).open("xb") as stream:
            stream.write(text.encode("utf-8"))
    audit(args.baseline, args.folder, args.groups)
