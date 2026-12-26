"""Broad checks of integer limits and printable string cache boundaries."""

import json
import random
import sys

import jetjson


def check_integers(rng):
    limits = [2**63, 2**64, 10**19, 10**20]
    count = 0
    for batch in range(256):
        width = (63, 64, 65, 66, 67, 80, 96, 128)[batch % 8]
        values = [rng.getrandbits(width) for _ in range(1536)]
        values.extend(rng.choice(limits) + rng.randint(-100_000, 100_000) for _ in range(512))
        values.extend([-n for n in values])
        rng.shuffle(values)
        data = json.dumps(values, separators=(",", ":") if batch % 2 else None)
        source = b" " * (batch % 16) + data.encode()
        result = jetjson.loads(source)
        assert result == values and all(type(n) is int for n in result)
        count += len(values)
    print(
        f"Checked {count:,} signed and unsigned integer values on CPython {sys.version.split()[0]}"
    )


def check_strings(rng):
    chars = "".join(chr(i) for i in range(32, 128) if i not in (34, 92))
    count = 0
    for batch in range(128):
        parts = ["".join(rng.choices(chars, k=i % 10)) for i in range(2048)]
        parts += [value for value in rng.choices(parts, k=512) for _ in range(4)]
        rng.shuffle(parts)
        data = json.dumps(parts, ensure_ascii=False, separators=(",", ":"))
        source = b" " * (batch % 16) + data.encode()
        if batch % 9 == 0:
            jetjson.clear_cache()
        assert jetjson.loads(source) == parts
        assert jetjson.loads(data) == parts
        count += len(parts)
    print(f"Checked {count:,} short string values as both bytes and str")


def check_wide(rng):
    count = 0
    boundaries = [2**k for k in (63, 64, 89, 90, 119, 120, 127, 128)]
    for batch in range(256):
        digits = 19 + batch % 21
        floor = 10 ** (digits - 1)
        values = [rng.randrange(floor, floor * 10) for _ in range(1024)]
        values.extend(rng.choice(boundaries) + rng.randrange(-100_000, 100_000) for _ in range(512))
        # Exercise all carries between the lower and upper 64-bit halves.
        values.extend((rng.getrandbits(64) << 64) + rng.randint(-100, 100) for _ in range(512))
        values += [-v for v in values]
        rng.shuffle(values)
        doc = json.dumps(values, separators=(",", ":"))
        result = jetjson.loads(" " * (batch % 16) + doc)
        assert result == values and all(type(v) is int for v in result)
        count += len(values)
    print(f"Checked another {count:,} signed and unsigned integers near 128-bit limits")


def check_labels(rng):
    count = 0
    alphabet = "".join(chr(i) for i in range(32, 128) if i not in (34, 92))
    for batch in range(128):
        words = ["".join(rng.choices(alphabet, k=rng.randrange(9, 50))) for _ in range(1024)]
        # Repeating just the ends of a string can cause hash and size collisions.
        words += ["abcdefgh" + str(i).zfill(8) + "ABCDEFGH" for i in range(1024)]
        pool = rng.sample(words, k=(8, 32, 128, 512)[batch % 4])
        words.extend(rng.choices(pool, k=2048))
        if batch % 2:
            rng.shuffle(words)
        doc = json.dumps(words, separators=(",", ":"))
        if batch % 3 == 0:
            jetjson.clear_cache()
        result = jetjson.loads(doc)
        assert jetjson.loads(b" " * (batch % 16) + doc.encode()) == words
        if batch % 5 == 0:
            jetjson.clear_cache()
        assert result == words
        count += len(words)
    print(f"Checked another {count:,} string values of 9 to 49 bytes as both bytes and str")


if __name__ == "__main__":
    random_source = random.Random(33247)
    check_integers(random_source)
    check_strings(random_source)
    check_wide(random_source)
    check_labels(random_source)
