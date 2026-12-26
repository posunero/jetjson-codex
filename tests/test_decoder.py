import gc
import io
import json
import math
import sys
from concurrent.futures import ThreadPoolExecutor

import pytest

import jetjson


def assert_same(actual, expected):
    """Equality alone misses bool/int, int/float, key order and negative zero."""
    assert type(actual) is type(expected)
    if isinstance(expected, dict):
        assert list(actual) == list(expected)
        for key, value in expected.items():
            assert type(key) is str
            assert_same(actual[key], value)
    elif isinstance(expected, list):
        assert len(actual) == len(expected)
        for a, b in zip(actual, expected):
            assert_same(a, b)
    elif isinstance(expected, float):
        assert actual.hex() == expected.hex()
    else:
        assert actual == expected


@pytest.mark.parametrize(
    "source",
    [
        r'{"a":1, "b":2, "\u0061": [null, true, false, {}, []]}',
        r'{"":0, "a\u0000b":"\u0000", "\"":-0, "\\":-0.0}',
        r'["\/", "\"", "\\", "\b\f\n\r\t", "\u007f", "\ud83D\uDE03"]',
        r'["\u0000\u007F\u0080\u07ff\u0800\ud7ff\ue000\uffff\ud800\udc00\udbff\udfff"]',
        '{"München": "🏔", "表": ["مرحبا", "é", "é", "𐀀", "猫"]}',
        ' \t\n\r [ 2 ,\t {"ok" : 1e2 } ]\n',
        "null",
        "true",
        "false",
        "0",
        "-0",
        '""',
        '"X"',
        '"\\t"',
        "-7.21E-3",
        "[]",
        "{}",
        "[[[],{}],{},[],{}]",
    ],
)
def test_valid(source):
    expected = json.loads(source)
    encoded = source.encode()
    for data in (source, encoded, bytearray(encoded), memoryview(encoded)):
        assert_same(jetjson.loads(data), expected)
    for fp in (io.BytesIO(encoded), io.StringIO(source)):
        assert_same(jetjson.load(fp), expected)


@pytest.mark.parametrize("value", [None, 2, 3.0, {}, [], object(), io.BytesIO(b"1")])
def test_types(value):
    with pytest.raises(TypeError):
        jetjson.loads(value)


def test_buffers_and_mutations():
    buf = bytearray(b'XX{"val":["str"]}YY')
    view = memoryview(buf)[2:-2]
    decoded = jetjson.loads(view)
    assert decoded == {"val": ["str"]}
    assert buf == b'XX{"val":["str"]}YY'
    view[:] = b'{"val":["new"]}'
    assert jetjson.loads(view) == {"val": ["new"]}
    assert decoded == {"val": ["str"]}
    assert jetjson.loads(memoryview(b"[x2x]")[::2]) == [2]
    assert jetjson.loads(memoryview(b'{"a":1} ')[0:-1]) == {"a": 1}


@pytest.mark.parametrize(
    "source",
    [
        b"",
        b"  \n",
        b"\0",
        b"\xef\xbb\xbf[]",
        b"\xff\xfe1\0",
        b"\v1",
        b"2\f",
        b"true\0",
        b"null\0[]",
        b"true false",
        b"NAN",
        b"NaN",
        b"Infinity",
        b"-Infinity",
        b"True",
        b"nUll",
        b"fals",
        b"tru",
        b"[[",
        b"[}",
        b"{]",
        b"{",
        b"[1,]",
        b"[1,,2]",
        b"[,]",
        b"[1 2]",
        b"[null}",
        b"{1:2}",
        b"{'x':2}",
        b'{"x"}',
        b'{"k":}',
        b'{"x":1,}',
        b'{"x" 1}',
        b'{"k":1 "l":2}',
        b'{"x"::0}',
        b"/* hello */{}",
        b"[]//",
        b"unquoted",
        b"-",
        b"+1",
        b".1",
        b"01",
        b"-01",
        b"0x2",
        b"0e",
        b"-.1",
        b"1.",
        b"1.e2",
        b"1e+",
        b"1e--1",
        b"1E++2",
        b"1_2",
        b"0.2.3",
        b'"abc',
        b'"\\',
        b'"\\x00"',
        b'"\\a"',
        b'"\\0"',
        b'"\\v"',
        b'"\\u123"',
        b'"\\uZZZZ"',
        b'"\\ud800"',
        b'"\\udfff"',
        b'"\\udc00\\ud800"',
        b'"\\ud800\\u1234"',
        b'"\\ud800\\udc0g"',
        '"\ud800"',
        '"value\udfff"',
        b'"\xff"',
        b'"\xc0\x81"',
        b'"\xe1\xaa"',
        b'"\xed\xa0\x80"',
        b'"\xf4\x90\x80\x80"',
        b'"\x80"',
        b'"\xf5\x80\x80\x80"',
        b'"\\n\xed\xa0\x80"',
    ],
)
def test_invalid(source):
    with pytest.raises(json.JSONDecodeError) as info:
        jetjson.loads(source)
    err = info.value
    assert isinstance(err, jetjson.JSONDecodeError)
    assert 0 <= err.pos <= len(err.doc)
    assert err.msg and err.lineno >= 1 and err.colno >= 1


def test_error_position():
    source = '{\n  "é": "☃",\n  "x": [1,]\n}'
    for data in (source, source.encode()):
        with pytest.raises(jetjson.JSONDecodeError) as exc:
            jetjson.loads(data)
        err = exc.value
        assert (err.doc, err.pos, err.lineno, err.colno) == (source, source.index("]"), 3, 11)


def test_string_and_escape_boundaries():
    for length in [*range(70), 127, 128, 255, 256, 4095, 65536]:
        for text in ("a", "é", "Ā", "☃", "🐍"):
            raw = "z" * length + text
            for suffix in ("", "\\", "\n", "\x00", '""\\', text * 3):
                value = raw + suffix
                for ascii_only in (False, True):
                    src = json.dumps(value, ensure_ascii=ascii_only).encode()
                    assert jetjson.loads(src) == value
                    with pytest.raises(jetjson.JSONDecodeError):
                        jetjson.loads(src[:-1])
        for bad in range(0x20):
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(b'"' + b"A" * length + bytes([bad]) + b'"')


def test_dense_escapes_and_sparse_escapes():
    for text in ["\t" * 3000, "㍿à😅\n" * 6000, "a" * 70000 + "\0" + "b" * 20000]:
        for force_ascii in (True, False):
            raw = json.dumps([text, {text: text}], ensure_ascii=force_ascii)
            assert_same(jetjson.loads(raw), json.loads(raw))


def test_explicit_nesting_limit():
    for left, right in ((b"[", b"]"), (b'{"x":', b"}")):
        obj = jetjson.loads(left * 1024 + b"1" + right * 1024)
        for _ in range(1024):
            obj = obj[0 if left == b"[" else "x"]
        assert obj == 1
        for depth in (1025, 100000):
            with pytest.raises(jetjson.JSONDecodeError, match="depth"):
                jetjson.loads(left * depth + b"0" + right * depth)


def test_large_containers_and_cleanup():
    values = [{f"field{i}": list(range(i % 9)) for i in range(2500)}, list(range(10000))]
    raw = json.dumps(values).encode()
    for stop in range(len(raw) - 40, len(raw)):
        with pytest.raises(jetjson.JSONDecodeError):
            jetjson.loads(raw[:stop])
    assert_same(jetjson.loads(raw), values)


def test_cache_cannot_share_mutable_results():
    raw = b'{"key":[1, 8097, "yes", {"k": "test"}]}'
    a = jetjson.loads(raw)
    a["key"][-1].clear()
    a["key"].append(15)
    b = jetjson.loads(raw)
    jetjson.clear_cache()
    assert b == json.loads(raw)
    assert a["key"][-1] == 15
    assert b is not a
    for n in (3, 8, 15, 23, 48, 65):
        # The same prefix, suffix and length exercise full comparisons on cache hits.
        keys = ["HEAD" + str(i).zfill(n) + "TAIL" for i in range(300)]
        value = dict(zip(keys, reversed(keys)))
        assert_same(jetjson.loads(json.dumps(value)), value)


def test_reentrant_gc_and_other_threads():
    triggered = []

    def cb(phase, info):
        if phase == "start":
            triggered.append(True)
            jetjson.clear_cache()
            assert jetjson.loads(b'{"nested": 1001}') == {"nested": 1001}

    value = [{"payload": ["cached", 1001, "repeated category", 2**120 + i]} for i in range(3000)]
    data = json.dumps(value).encode()
    threshold = gc.get_threshold()
    gc.callbacks.append(cb)
    try:
        gc.set_threshold(100, 10, 10)
        assert jetjson.loads(data) == value
        # The free-threaded collector can defer an automatic collection
        # based on process memory growth. Exercise the callback explicitly.
        if not triggered and not getattr(sys, "_is_gil_enabled", lambda: True)():
            gc.collect()
    finally:
        gc.callbacks.remove(cb)
        gc.set_threshold(*threshold)
    assert triggered
    with ThreadPoolExecutor(max_workers=4) as pool:
        for item in pool.map(jetjson.loads, [data] * 8):
            assert item == value


def test_integer_digit_limit_is_respected():
    if not hasattr(sys, "get_int_max_str_digits"):
        pytest.skip("No interpreter limit")
    limit = sys.get_int_max_str_digits()
    if limit and limit < 100000:
        with pytest.raises(ValueError):
            jetjson.loads("2" * (limit + 1))
        assert jetjson.loads("2" * limit) == int("2" * limit)


def test_numeric_boundaries():
    values = [0, 1, 255, 256, 257, 8191, 8192, 10**100, 10**999 + 1]
    for bits in (31, 32, 53, 63, 64, 65, 100, 210):
        values.extend(2**bits + offset for offset in [-1, 0, 1])
    for n in [*values, *(-v for v in values)]:
        assert_same(jetjson.loads(str(n)), n)
    numbers = [
        "-0.0",
        "-0e0001",
        "-1e-99999999999",
        "0.0000e+9999999",
        "1e309",
        "-1e999",
        "1e-324",
        "5e-324",
        "1e-323",
        "1.7976931348623157e308",
        "1.7976931348623159e308",
        "2.2250738585072011e-308",
        "2.2250738585072014e-308",
        "9007199254740991.0",
        "9007199254740993e0",
        "9007199254740995e0",
        "0.1000000000000000055511151231257827021181583404541015625",
        "1.00000000000000011102230246251565404236316680908203125",
        "1.00000000000000011102230246251565404236316680908203126",
        "3." + "1" * 9000,
        "1e" + "9" * 1000,
        "10" * 300 + "e-600",
    ]
    for token in numbers:
        assert_same(jetjson.loads(token), json.loads(token))
    assert math.copysign(1, jetjson.loads("-0e1")) == -1


def test_parallel_clears_and_parses():
    from threading import Barrier

    start = Barrier(6)
    cases = [
        [
            {
                f"prefix-{i}-{k}": [
                    j,
                    i + k,
                    str(j),
                    "🚀",
                    f"category-{i}-flag-{k}",
                    -(2**95) - j,
                ]
                for k in range(6)
            }
            for j in range(22)
        ]
        for i in range(500, 510)
    ]
    payloads = [json.dumps(value, ensure_ascii=False).encode() for value in cases]

    def work(worker):
        start.wait(timeout=30)
        for k in range(100):
            if (k + worker) % 9 == 0:
                jetjson.clear_cache()
            i = (worker + k) % len(cases)
            assert jetjson.loads(payloads[i]) == cases[i]
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(payloads[i][:-1])

    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(work, range(6)))


def test_prefix_hints_require_a_full_match():
    for n in range(50):
        key = "k" * n
        source = f'{{"{key}":0,\n  "second" : 1}}'
        expected = json.loads(source)
        for _ in range(2):
            assert jetjson.loads(source) == expected
        for pos in range(len(source)):
            # A raw NUL is illegal both inside and outside a JSON string.
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(source[:pos] + "\0" + source[pos + 1 :])
        assert jetjson.loads(source.replace("0,", "0 , ")) == expected
        assert jetjson.loads(source.replace("second", "third")) == {key: 0, "third": 1}


@pytest.mark.parametrize("digits", [18, 19, 20, 767, 768, 769, 10000, 10001])
def test_long_fraction_exponent_cancellation(digits):
    tiny = "0." + "0" * (digits - 1) + "1"
    for exponent in (0, digits, digits + 2, -digits, 100000):
        for sign in ("", "-"):
            token = f"{sign}{tiny}e{exponent}"
            assert_same(jetjson.loads(token), float(token))


def test_numeric_blocks_and_mixed_arrays():
    for size in range(1, 50):
        token = "1" + "0" * (size - 1)
        for v in (token, token + ".125", "0." + token, "-" + token + "e-25"):
            data = "[" + v + ', 1721, "str", true, null, -2.5, {}, 3]'
            assert_same(jetjson.loads(data), json.loads(data))
            for invalid in ("x", "0x", " ", "+", ".e"):
                with pytest.raises(jetjson.JSONDecodeError):
                    jetjson.loads("[" + v + invalid + "42,123456789]")


def test_invalid_codepoints_in_uniform_runs():
    groups = (
        ("é".encode(), (b"\xc0\x80", b"\xc1\xbf", b"\xdf\xc0")),
        ("水".encode(), (b"\xe0\x9f\xbf", b"\xed\xa0\x80", b"\xed\xbf\xbf")),
        ("🚀".encode(), (b"\xf0\x8f\xbf\xbf", b"\xf4\x90\x80\x80", b"\xff\xbf\xbf\xbf")),
    )
    for good, broken in groups:
        for bad in broken:
            for pos in range(32):
                raw = b'"' + good * pos + bad + good * (48 - pos) + b'"'
                with pytest.raises(jetjson.JSONDecodeError) as exc:
                    jetjson.loads(raw)
                assert exc.value.pos == pos + 1


def test_escape_scratch_reuse_across_character_widths():
    texts = [
        "one\ntwo\tthree",
        "url/" * 1024 + '"',
        "☃" * 1700,
        "\n\\🚀☃" * 23,
        "\r\n" * 1500,
        "ñ" * 400,
        "🥇" * 1024 + "\t",
    ]
    for ascii_only in (False, True):
        data = json.dumps(texts, ensure_ascii=ascii_only).replace("/", "\\/")
        assert jetjson.loads(data) == texts
        for suffix in ("\\u123", "\x01", "\\", "\\q", "\\ud800"):
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(data[:-1] + ',"\\n' + "abcd" * 800 + suffix + '"]')


def test_str_subclasses_and_immutable_input():
    class Bytes(bytes):
        pass

    class Text(str):
        pass

    doc = '{"id":400,"name":"ü"}'
    for data in (Bytes(doc.encode()), Text(doc)):
        first = jetjson.loads(data)
        first.clear()
        assert jetjson.loads(data) == json.loads(doc)
        assert data == (doc if isinstance(data, str) else doc.encode())


def test_cache_release_after_errors():
    jetjson.clear_cache()
    sample = b'{"account": "testkey", "name": "new"}'
    held = jetjson.loads(sample)["account"]
    before = sys.getrefcount(held)
    for _ in range(1000):
        with pytest.raises(jetjson.JSONDecodeError):
            jetjson.loads(sample[:-1] + b', "error": [}')
    assert sys.getrefcount(held) == before
    jetjson.clear_cache()
    assert held == "testkey"


def test_all_single_byte_changes_in_mixed_utf8():
    # Exercise every byte value at the beginning, middle and end of successive
    # groups of 16 scalars. Keep the closing quote beyond the final test byte.
    body = ("a©端X😀عZνͼ℞老な🤗1ℕaaaaaaaöé🚀微語" * 5).encode()
    for pos in range(96):
        for byte in range(256):
            doc = b'"' + body[:pos] + bytes([byte]) + body[pos + 1 :] + b'"'
            try:
                expected = json.loads(doc.decode("utf-8"))
            except ValueError:
                with pytest.raises(jetjson.JSONDecodeError):
                    jetjson.loads(doc)
            else:
                assert jetjson.loads(doc) == expected


def test_mixed_width_blocks_and_partial_tails():
    pattern = "ab🌙∆â𠮷!भζ\ud7ff\ue000\U0010ffffø円ßz"
    for n in range(130):
        for lead in (0, 1, 15, 16, 17, 31, 32, 33, 63, 64, 65):
            tail = (pattern * 10).encode()[:n]
            doc = rb'"\n' + b"x" * lead + tail + rb'\u03a3"'
            try:
                decoded = doc.decode("utf-8")
            except UnicodeDecodeError:
                with pytest.raises(jetjson.JSONDecodeError):
                    jetjson.loads(doc)
            else:
                assert jetjson.loads(doc) == json.loads(decoded)


def test_malformed_mixed_runs_are_not_consumed():
    # Misleading continuation and prefix masks, including a gap wider than
    # the width lookup table, and all-continuation blocks with no start.
    blob = "mμ한💫".encode() * 100
    for i in range(40):
        prefix = ("mμ한💫" * 10)[:i].encode()
        for bad in (
            b"\x80" * 78,
            b"\xf9" + b"\x80" * 3,
            b"\x81" * 14,
            b"\xc1\xbf",
            b"\xe0\x9f\xbf",
            b"\xed\xbf\xbf",
            b"\xf0\x8f\xbf\xbf",
            b"\xf4\x90\x80\x80",
            b"\xf1\x80\x80",
            b"\xe8\x81",
            b"\xc2",
            b"A" + b"\x80" * 16,
            b"\xc2" + b"\x80" * 33,
        ):
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(b'"' + prefix + bad + blob + b'"')


def test_sparse_utf8_spans_mix_with_escaped_strings():
    for padding in range(100):
        parts = ["a" * padding, "🍃終Βκ🙂", "b" * (127 - padding)]
        values = [
            "".join(parts),
            "\n".join(parts),
            "\\".join(parts),
            ("é" + "𠮷" * 64 + "d" * padding) * 5,
            "\0".join(reversed(parts)),
        ]
        data = json.dumps(values, ensure_ascii=False)
        assert jetjson.loads(data) == values
        assert jetjson.loads(data.encode()) == values
