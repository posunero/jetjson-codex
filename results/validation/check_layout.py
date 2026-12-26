"""Compare large documents under both GC settings and stress failed open frames."""

import gc
import json
import random
import sys
import tracemalloc

import jetjson


def check_layouts(count):
    rng = random.Random(22101)
    words = [None, True, False, 0, 400, -0.0, 3.141592653589793, "z", "ñ☁東京", "a\tb\nc"]
    for j in range(count):
        entries = []
        for i in range(rng.randrange(8, 200)):
            a, b, c = rng.choices(words, k=3)
            record = {f"key-{i}": [a, b, c], "extra": [{}, [], [b]], "x": i * 10873}
            entries.append(rng.choice([record, [record, []], [a, record], [b, c], a, {}, []]))
        encoded = json.dumps(entries, ensure_ascii=j % 3 != 0, indent=2 if j % 5 == 0 else None)
        data = encoded.encode()
        # Duplicate keys can discard a complete container on either side.
        data = b'{"x":[{}],"x":' + data + b',"more":[0,{"s":[]}],"more":null}'
        data = data.rjust(rng.choice([4096, 16383, 16384, 16385, 32768]))
        expected = json.loads(data)
        if j % 5 == 0:
            jetjson.clear_cache()
        bad = data[: rng.randrange(data.index(b"{") + 1, len(data))].rjust(16384)
        for setter in (gc.disable, gc.enable):
            setter()
            result = jetjson.loads(data)
            assert result == expected
            # JSON roundtrips expose changes to key order, numeric types and signed zero.
            assert json.dumps(result) == json.dumps(expected)
            try:
                jetjson.loads(bad)
            except jetjson.JSONDecodeError:
                pass
            else:
                raise AssertionError("Truncation should be rejected")
    print(
        f"CPython {sys.version.split()[0]} matched {count} large trees and their truncations in both GC modes"
    )


def live_after_failures(data, count):
    for _ in range(count):
        try:
            jetjson.loads(data)
        except jetjson.JSONDecodeError:
            pass
        else:
            raise AssertionError("Accepted an unfinished tree")
    jetjson.clear_cache()
    gc.collect()
    return tracemalloc.get_traced_memory()[0]


def check_cleanup():
    # 900 open frames holding empty parents when the unfinished child fails.
    bad = b" " * 16384 + b'[{"value":' * 450 + b'[1,2,3,"'
    gc.enable()
    gc.collect()
    tracemalloc.start()
    a = live_after_failures(bad, 100)
    b = live_after_failures(bad, 1000)
    tracemalloc.stop()
    assert b < a + 65536, (a, b)
    print(f"Live traced bytes after 100 and 1,100 nested failures were {a} and {b}")


if __name__ == "__main__":
    enabled = gc.isenabled()
    try:
        check_layouts(2000)
        check_cleanup()
    finally:
        (gc.enable if enabled else gc.disable)()
