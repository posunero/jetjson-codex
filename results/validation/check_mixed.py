"""Differential checks for substitutions, clipped tails and mixed-width text."""

import json
import random

import jetjson


def compare(data):
    raw = b'"' + data + b'"'
    try:
        expected = json.loads(raw.decode("utf-8"))
        expected.encode("utf-8")
    except ValueError:
        expected = None
    try:
        actual = jetjson.loads(raw)
    except jetjson.JSONDecodeError:
        actual = None
    if actual != expected:
        raise AssertionError((raw, actual, expected))


def all_bytes():
    text = "a©端X😀عZνͼ℞老な🤗1ℕ" + "a" * 7 + "öé🚀微語"
    blob = (text * 10).encode()
    total = 0
    for position in range(128):
        for c in range(256):
            compare(blob[:position] + bytes([c]) + blob[position + 1 : 204])
            total += 1
    for n in range(132):
        for pad in range(48):
            compare(b"x" * pad + blob[:n])
            total += 1
    print("Passed", total, "substitutions and truncations")


def random_cases(n):
    rng = random.Random(2026)
    boundaries = [127, 128, 0x7FF, 0x800, 0xD7FF, 0xE000, 0xFFFF, 0x10000, 0x10FFFF]
    alphabet = "123abcd()/*, e¥¼ệǡύд٩🍅🦈🎑あか℗ア〄®中" + "".join(map(chr, boundaries))
    seq = ["".join(rng.choices(alphabet, k=rng.randrange(4, 350))).encode() for _ in range(450)]
    for i in range(n):
        body = rng.choice(seq)
        if i % 5:
            pos = rng.randrange(len(body))
            body = (
                body[:pos] + rng.randbytes(rng.randrange(1, 10)) + body[pos + rng.randrange(0, 6) :]
            )
        pre = rng.choice(
            [b"", rb"\n", rb"foo\/bar", rb"\u0000", rb"\ud83d\ude04", b" " * rng.randrange(1, 106)]
        )
        post = rng.choice([b"", rb"\u12cd", rb"\n", rb"\/", b"XYZ"])
        compare(pre + body + post)
    print("Passed", n, "mixed-width and escape tests")


if __name__ == "__main__":
    all_bytes()
    random_cases(200000)
