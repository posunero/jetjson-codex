"""Exercise exact integer boundaries and compact ASCII cache entries."""

import json
import random

import pytest

import jetjson


@pytest.mark.parametrize(
    "point",
    [
        -(10**20),
        -(10**19),
        -(2**63),
        10**18,
        2**63,
        10**19,
        2**64,
        2 * 2**64,
        5 * 2**64,
        10**20,
    ],
)
def test_integer_transition(point):
    # A wrapped decimal accumulator can have any value near zero. Both
    # valid 64-bit values and larger Python integers must remain exact.
    values = [point + offset for offset in range(-33, 34)]
    for item in values:
        data = str(item)
        for source in (data, data.encode(), bytearray(data.encode())):
            result = jetjson.loads(source)
            assert type(result) is int
            assert result == item
        for suffix in (".0", "e-17", ".2E+5"):
            assert jetjson.loads(data + suffix).hex() == float(data + suffix).hex()
    for separators in [(",", ":"), (", ", ": ")]:
        data = json.dumps({"ids": values}, separators=separators).encode()
        assert jetjson.loads(data)["ids"] == values


def test_integer_lengths_and_offsets():
    rng = random.Random(83573)
    for size in range(16, 26):
        values = [rng.randrange(10 ** (size - 1), 10**size) for _ in range(300)]
        values += [-n for n in values]
        body = json.dumps(values, separators=(",", ":")).encode()
        for offset in range(8):
            assert jetjson.loads(b" " * offset + body) == values
        for malformed in ("+", "+0", "-", "e+", ".e", "_1", "Z"):
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(f"[{values[0]}{malformed}]")


@pytest.mark.parametrize("size", range(1, 10))
def test_printable_ascii_in_every_position(size):
    # Vary both trailing bytes and input alignment. A string can end just
    # before the input sentinel or share an eight-byte load with more tokens.
    plain = "T" * size
    values = []
    for pos in range(size):
        for code in range(32, 128):
            values.append(plain[:pos] + chr(code) + plain[pos + 1 :])
    jetjson.clear_cache()
    body = json.dumps(values + values[::-1], ensure_ascii=False, separators=(",", ":"))
    for prefix in range(8):
        assert jetjson.loads((" " * prefix + body).encode()) == values + values[::-1]
    for n in range(8):
        sample = '"' + plain + '"' + " " * n
        assert jetjson.loads(sample) == plain
        assert jetjson.loads(memoryview(sample.encode())) == plain
    for code in range(32):
        invalid = ('["' + plain + chr(code) + '",123456789]').encode()
        with pytest.raises(jetjson.JSONDecodeError):
            jetjson.loads(invalid)


def test_short_values_after_collisions_and_cache_clears():
    # Much larger than the table, with adjacent repeats and one-byte changes.
    batch = [f"{i:08x}" for i in range(10000)]
    values = [value for value in batch for _ in range(3)]
    data = json.dumps(values, separators=(",", ":")).encode()
    for _ in range(3):
        decoded = jetjson.loads(data)
        assert decoded == values
        jetjson.clear_cache()
        assert decoded == values
        assert jetjson.loads(b'["x","xx","xxx","xxxx","xxxxx","xxxxxx","xxxxxxx","xxxxxxxx"]') == [
            "x" * i for i in range(1, 9)
        ]
