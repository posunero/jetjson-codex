"""Short deterministic workload for the optional GCC profile-guided build."""

import gc
import importlib.util
import json
import random
import sys
from pathlib import Path


def samples():
    rng = random.Random(35)
    labels = [
        "production",
        "testing",
        "ok",
        "Oslo",
        "Lisboa",
        "España",
        "Γεια σου",
        "東京",
        "🍎🌿☔️",
        "🙂",
        "no changes\nthis week",
        'quote: "welcome"',
    ]

    def record(i):
        return {
            "sensor": i,
            "name": f"sensor {i:05d}",
            "available": i % 2 == 0,
            "address": None,
            "station": rng.choice(labels),
            "values": [round(rng.random(), 3), rng.randint(-12, 500), -1, None, False],
            "location": {"x": rng.random() * 100, "y": rng.randint(-9999999, 9999999)},
        }

    yield record(0)
    yield [record(i) for i in range(1200)]
    yield {f"row{i}": record(i) for i in range(500)}
    yield [rng.random() * 2 - 1 for _ in range(15000)]
    yield [rng.randrange(-(10**8), 10**8) for _ in range(16000)]
    yield [rng.choice(labels) * 25 for _ in range(1000)]
    yield [{f"measure_{j}": rng.choice(labels) for j in range(40)} for _ in range(500)]
    yield [[round(rng.random(), 4) for _ in range(3)] for _ in range(2000)]


def exercise(module):
    for sample in samples():
        for indent in (None, 2):
            for escape in (False, True):
                doc = json.dumps(sample, indent=indent, ensure_ascii=escape)
                for data in (doc, doc.encode()):
                    for _ in range(2 if len(doc) > 1000 else 100):
                        module.loads(data)


def train(path):
    spec = importlib.util.spec_from_file_location("jetjson._core", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Train both container layouts in the separate build process.
    enabled = gc.isenabled()
    try:
        gc.enable()
        exercise(module)
        gc.disable()
        exercise(module)
    finally:
        if enabled:
            gc.enable()


if __name__ == "__main__":
    train(Path(sys.argv[1]))
