"""Exercise independent module states on CPython 3.12 and 3.15."""

import gc
import sys
import tracemalloc

import jetjson

PROGRAM = """
import jetjson
doc = b'{"value":1234,"tags":["same","text"]}'
x=jetjson.loads(doc)
assert x=={"value":1234,"tags":["same","text"]}
x["tags"].clear()
assert jetjson.loads(doc)["tags"]==["same","text"]
jetjson.clear_cache()
assert x["tags"]==[]
assert jetjson.loads(doc)["value"]==1234
"""


def isolate():
    # A clear in the secondary interpreter must leave the primary's cached
    # immutable value intact. Use a non-interned Python string.
    data = b'{"shared":"text388"}'
    jetjson.loads(data)  # Allow for the short value cache's admission check.
    saved = jetjson.loads(data)["shared"]
    if sys.version_info >= (3, 14):
        from concurrent import interpreters

        sub = interpreters.create()
        try:
            sub.exec(PROGRAM)
        finally:
            sub.close()
    else:
        import _xxsubinterpreters as interpreters

        sub = interpreters.create()
        try:
            interpreters.run_string(sub, PROGRAM)
        finally:
            interpreters.destroy(sub)
    assert jetjson.loads(data)["shared"] is saved


def churn(start):
    for i in range(start, start + 30000):
        data = f'{{"field{i}": ["{i:07}",{i % 8192}]}}'.encode()
        assert jetjson.loads(data)[f"field{i}"][1] == i % 8192
        try:
            jetjson.loads(data[:-1])
        except jetjson.JSONDecodeError:
            pass
        else:
            raise AssertionError("Accepted incomplete input")
    gc.collect()
    return tracemalloc.get_traced_memory()[0]


def main():
    for _ in range(20):
        isolate()
    print(f"CPython {sys.version.split()[0]} created and destroyed 20 subinterpreters")
    jetjson.clear_cache()
    gc.collect()
    tracemalloc.start()
    first = churn(0)
    second = churn(30000)
    jetjson.clear_cache()
    gc.collect()
    after = tracemalloc.get_traced_memory()[0]
    tracemalloc.stop()
    print(f"Live traced bytes after 30k, 60k and clear_cache() were {first}, {second}, {after}")
    assert second < first + 128 * 1024
    assert after < 64 * 1024


if __name__ == "__main__":
    main()
