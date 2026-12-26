"""Long-running differential and conformance checks, using only the standard library."""

import argparse
import json
import random
from collections import Counter
from pathlib import Path

import jetjson


def compare(a, b):
    if type(a) is not type(b):
        raise AssertionError((type(a), type(b)))
    if isinstance(b, dict):
        if list(a) != list(b):
            raise AssertionError("Dictionary keys or order differ")
        for k, v in b.items():
            compare(a[k], v)
    elif isinstance(b, list):
        if len(a) != len(b):
            raise AssertionError("List lengths differ")
        for x, y in zip(a, b):
            compare(x, y)
    elif a != b or (isinstance(b, float) and a.hex() != b.hex()):
        raise AssertionError((a, b))


def suite(directory):
    counts = Counter()
    for path in sorted(directory.glob("[yni]_*.json")):
        kind = path.name[0]
        try:
            jetjson.loads(path.read_bytes())
            accepted = True
        except jetjson.JSONDecodeError:
            accepted = False
        if kind != "i" and accepted != (kind == "y"):
            raise AssertionError(path)
        counts[kind, accepted] += 1
    if not counts["y", True] or not counts["n", False]:
        raise ValueError(f"Missing JSONTestSuite files under {directory}")
    print("JSONTestSuite", dict(counts))


def reject(token):
    raise ValueError(token)


def strict_pairs(pairs):
    # Check all pairs before duplicate keys can hide unpaired surrogates.
    for k, v in pairs:
        k.encode("utf-8")
        check_text(v)
    return dict(pairs)


def check_text(v):
    if isinstance(v, str):
        v.encode("utf-8")
    elif isinstance(v, list):
        for child in v:
            check_text(child)


def differential(data):
    try:
        text = data.decode("utf-8")
        expected = json.loads(text, parse_constant=reject, object_pairs_hook=strict_pairs)
        check_text(expected)
    except ValueError:
        try:
            jetjson.loads(data)
        except jetjson.JSONDecodeError:
            return False
        raise AssertionError(f"Accepted invalid document {data!r}") from None
    try:
        compare(jetjson.loads(data), expected)
    except Exception as exc:
        raise AssertionError(f"Incorrect decode for {data!r}") from exc
    return True


def mutations(rng, count):
    alphabet = b'[\n]\t{}""\\u,:truefalsnull.0123456789-+eE \r'
    tokens = [
        b"null",
        b"true",
        b"false",
        b"[]",
        b"{}",
        b"-0.0",
        b"83.4E+30",
        b'"abc\\u20ac\\n"',
        b'"\\uD83D\\uDE00"',
        b'""',
        b"[1,2,3]",
        b"1234567890123456789",
        b"-1234567.890123456789",
        b'{"a": [1, 2], "b":true}',
        b'{"\\u0061":null, "a":3}',
        *[json.dumps(s * 12, ensure_ascii=False).encode() for s in ["é", "猫", "😀", "aß語🚀"]],
    ]
    good = 0
    for i in range(count):
        if i % 8 == 0:
            data = b'"' + rng.randbytes(rng.randrange(48)) + b'"'
        elif i % 8 == 1:
            data = bytes(rng.choices(alphabet, k=rng.randrange(44)))
        else:
            data = rng.choice(tokens)
            for _ in range(rng.randrange(4)):
                if rng.getrandbits(1):
                    data = b"[" + data + b", " + rng.choice(tokens) + b"]"
                else:
                    data = b'{"id":42, "name":' + data + b',"active":true}'
            for _ in range(rng.randrange(5)):
                off = rng.randrange(len(data) + 1)
                length = rng.randrange(4)
                insert = rng.choice(
                    [b"", rng.randbytes(1), bytes([rng.choice(alphabet)]), rng.choice(tokens)]
                )
                data = data[:off] + insert + data[off + length :]
        good += differential(data)
        if i % 10007 == 0:
            jetjson.clear_cache()
    print(f"Matched {count:,} mutated inputs ({good:,} valid)")


def numbers(rng, count):
    for start in range(0, count, 1000):
        group = []
        for _ in range(min(count - start, 1000)):
            digits = rng.randrange(1, 24)
            s = str(rng.randrange(10 ** (digits - 1), 10**digits))
            point = rng.randrange(1, digits + 1)
            if point != digits:
                s = s[:point] + "." + s[point:]
            if rng.getrandbits(1):
                s += "e" + str(rng.randrange(-350, 320))
            group.append(("-" if rng.getrandbits(1) else "") + s)
        differential(("[" + ",".join(group) + "]").encode())
    print(f"Matched {count:,} numbers including float signs and rounding")


def unicode_sweep():
    for start in range(0, 0x110000, 32768):
        text = "".join(chr(i) for i in range(start, start + 32768) if not 0xD800 <= i <= 0xDFFF)
        for escape in (True, False):
            doc = json.dumps(text, ensure_ascii=escape).encode()
            for off in range(16):
                if jetjson.loads(b" " * off + doc) != text:
                    raise AssertionError((start, escape, off))
    print("Matched every Unicode scalar, raw and escaped, at 16 input offsets")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--suite", type=Path, help="path to JSONTestSuite/test_parsing")
    p.add_argument("--fuzz", type=int, default=10000)
    p.add_argument("--numbers", type=int, default=10000)
    p.add_argument("--seed", type=int, default=123)
    p.add_argument("--unicode", action="store_true")
    args = p.parse_args()
    if args.suite:
        suite(args.suite)
    rng = random.Random(args.seed)
    if args.fuzz:
        mutations(rng, args.fuzz)
    if args.numbers:
        numbers(rng, args.numbers)
    if args.unicode:
        unicode_sweep()


if __name__ == "__main__":
    main()
