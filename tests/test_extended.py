"""Long numeric tokens and repeated strings with identical prefixes and suffixes."""

import json
import random

import pytest

import jetjson


@pytest.mark.parametrize("length", [1, 2, 3, 7, 8, 9, 14, 15, 16, 17, 18, 19, 23, 24, 32, 769])
def test_fraction_blocks_and_tails(length):
    for head in ("0.", "-0.", "12.", "-987.", "1000000000."):
        for fraction in ("0" * length, "0" * (length - 1) + "5", "9" * length):
            for exponent in ("", "e0", "E-310", "e+290"):
                token = head + fraction + exponent
                expected = float(token).hex()
                # Vary both the alignment and the amount of safely readable
                # input after the token. End-of-input has only a NUL sentinel.
                for pad in (0, 1, 7, 8, 15, 16):
                    doc = b" " * pad + token.encode() + b"\t" * pad
                    assert jetjson.loads(doc).hex() == expected
                assert jetjson.loads("[" + token + ",1234567890123456]")[0].hex() == expected
    for bad in (b"_", b"+", b"\x00", b"\xff", b".", b"e-+"):
        token = b"-87." + b"0" * length + bad + b"2" * 17
        with pytest.raises(jetjson.JSONDecodeError):
            jetjson.loads(token)


@pytest.mark.parametrize("bits", [64, 65, 89, 90, 91, 119, 120, 121, 126, 127, 128, 129])
def test_wide_integer_boundaries(bits):
    # Include both signs, changes in the number of 30-bit limbs, and the
    # exact endpoints of both signed and unsigned 128-bit integers.
    values = [sign * (2**bits + d) for sign in (-1, 1) for d in range(-33, 34)]
    doc = json.dumps(values, separators=(",", ":"))
    for source in (doc, doc.encode(), memoryview(doc.encode()), bytearray(doc.encode())):
        result = jetjson.loads(source)
        assert all(type(v) is int for v in result)
        assert result == values
    for v in values:
        spelling = str(v)
        assert jetjson.loads(spelling) == v
        for suffix in (".0", "E-6", ".23e+22"):
            token = spelling + suffix
            assert jetjson.loads(token).hex() == float(token).hex()


def test_long_decimal_tokens_and_wrapping():
    rng = random.Random(10923)
    values = []
    for n in range(18, 42):
        base = 10**n
        values.extend([base - 1, base, base + 1])
        values.extend(rng.randrange(base, 10 * base) for _ in range(48))
    # The low word can be zero, tiny, or near the unsigned maximum. The
    # high decimal prefix can end in any position in an eight-byte block.
    for multiple in (1, 2, 5, 53, 2**31 - 1, 2**60, 2**64 - 1):
        values.extend((multiple << 64) + d for d in (-1, 0, 1, 4096))
    values.extend(-v for v in values[:])
    body = json.dumps(values, separators=(",", ":")).encode()
    for padding in range(16):
        assert jetjson.loads(b" " * padding + body) == values
    for number in values[::37]:
        token = str(number)
        for bad in ("+", "x", ".e0", "e-", "_", "."):
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(token + bad)


@pytest.mark.parametrize("size", [8, 9, 12, 15, 16, 17, 20, 23, 24, 25, 31, 32, 33, 47, 48, 49])
def test_repeated_labels_with_shared_ends(size):
    # The first and last eight bytes alone cannot distinguish all labels.
    labels = []
    for i in range(512):
        part = f"{i:04x}"
        a = (size - len(part)) // 2
        value = "B" * a + part + "Z" * (size - a - len(part))
        labels.extend([value] * 4)
    labels.extend(labels[::-1])
    data = json.dumps(labels, separators=(",", ":")).encode()
    for offset in (0, 1, 7, 15):
        result = jetjson.loads(b" " * offset + data)
        jetjson.clear_cache()
        assert result == labels


def test_unique_and_repeating_values_can_alternate():
    varied = [f"transaction-{i:020d}" for i in range(8192)]
    others = [
        "",
        "agreed",
        "customer-feedback",
        "customer-feedback-extended",
        "a\tlonger\nlabel",
        "서울의 점심",
        "third \x00 alternative",
        "côte d’azur",
        "⚓" * 5,
        "C" * 64,
    ] * 1200
    rows = others + varied + others[::-1] + varied[::-1] + others
    for ascii_only in (True, False):
        body = json.dumps(rows, ensure_ascii=ascii_only)
        assert jetjson.loads(body) == rows
        assert jetjson.loads(body.encode()) == rows
        jetjson.clear_cache()


def test_labels_never_hide_broken_strings():
    for n in (9, 16, 17, 24, 31, 32, 48, 49):
        label = b"a" * n
        assert jetjson.loads(b"[" + b",".join([b'"' + label + b'"'] * 10) + b"]") == ["a" * n] * 10
        for pos in range(n):
            for token in (b"\x00", b"\x1f", b"\x81", b"\xf5", b'"'):
                with pytest.raises(jetjson.JSONDecodeError):
                    jetjson.loads(b'"' + label[:pos] + token + label[pos + 1 :] + b'"')


def test_wide_object_separators_duplicates_and_recovery():
    for n in (31, 32, 33, 63, 64, 65, 127, 128, 129, 256, 384, 1024):
        data = {f"k{i}": {"item": i, "value": [2**100 + i, "longer-category"]} for i in range(n)}
        body = b" " * 16384 + json.dumps(data, separators=(",", ":")).encode()
        for tail in (b",}", b",", b"", b',"next":[', b',"k0":{}', b',"k0":{} ,}'):
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(body[:-1] + tail)
        assert jetjson.loads(body) == data
        updated = jetjson.loads(body[:-1] + b',"k0":null,"k1":true}')
        assert updated == {**data, "k0": None, "k1": True}
        assert list(updated) == list(data)
