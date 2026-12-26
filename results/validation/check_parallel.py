"""Check simultaneous calls, evictions and cache clearing on free-threaded CPython."""

import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import jetjson

WORKERS = 8
ITERATIONS = 256


def sample(i):
    # Distinct middle bytes can collide in the long ASCII value cache.
    rows = [
        {
            "category": f"ABCDEFGH-{i:02d}-abcdefgh",
            "label": f"category number {j % 13}",
            "name": ("東京", "Νίκος", "café", "🚕")[j % 4],
            "values": [i, 257 + j, 2**64 + j, 2**128 - 1 - j, -(2**127) + j],
        }
        for j in range(256)
    ]
    doc = json.dumps(rows, separators=(",", ":"), ensure_ascii=(i % 2 == 0))
    raw = doc.encode()
    return (doc, raw, memoryview(raw), bytearray(raw)), rows


def main():
    if not hasattr(sys, "_is_gil_enabled") or sys._is_gil_enabled():
        raise RuntimeError("Use a free-threaded CPython with the GIL disabled")
    cases = [sample(i) for i in range(WORKERS)]
    start = threading.Barrier(WORKERS)

    def work(worker):
        start.wait(timeout=60)
        for i in range(ITERATIONS):
            inputs, expected = cases[(i + worker) % WORKERS]
            if i % 8 == worker:
                jetjson.clear_cache()
            output = jetjson.loads(inputs[(i // WORKERS) % len(inputs)])
            assert output == expected
            # Other calls must be independent of this mutation.
            output[0]["values"].clear()
            if i % 8 == (worker + 1) % WORKERS:
                try:
                    jetjson.loads(inputs[1][:-1])
                except jetjson.JSONDecodeError:
                    pass
                else:
                    raise AssertionError("Accepted a truncated document")

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        list(pool.map(work, range(WORKERS)))
    assert not sys._is_gil_enabled()
    jetjson.clear_cache()
    total = WORKERS * ITERATIONS
    print(
        f"CPython {sys.version.split()[0]} with GIL disabled, {WORKERS} workers, "
        f"{total:,} valid calls, {total // 8} truncations and {total // 8} concurrent clears"
    )


if __name__ == "__main__":
    main()
