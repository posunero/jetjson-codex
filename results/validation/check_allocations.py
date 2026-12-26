"""Optional CPython 3.13 check. Run in a fresh process with _testcapi available."""

import _testcapi
import gc
import json
import sys

import jetjson


def exercise(data, attempts):
    expected = json.loads(data)
    failures = 0
    decoded = 0
    loads = jetjson.loads
    fail = _testcapi.set_nomemory
    reset = _testcapi.remove_mem_hooks
    for i in range(attempts):
        jetjson.clear_cache()
        try:
            fail(i, i + 1)
            try:
                result = loads(data)
            finally:
                reset()
        except MemoryError:
            failures += 1
        else:
            assert result == expected
            del result
            decoded += 1
        # Every interrupted parse must leave the decoder safe to reuse.
        assert loads(data) == expected
    assert failures > 0 and failures + decoded == attempts
    return failures


def main():
    enabled = gc.isenabled()
    threshold = gc.get_threshold()
    gc.disable()
    docs = [
        b"[" * 70 + b"{}" + b"]" * 70,
        json.dumps({f"field-{i}": 8001 + i for i in range(90)}).encode(),
        json.dumps(
            ["a雪💭ɸµ" * 80, "abc\\\n" * 900, ["ρ" * 5000, 3.14159265]] * 6, ensure_ascii=False
        ).encode(),
        json.dumps([10**207, 1.234567, 2.23e-310, 10**80, True, "🇪🇸", None] * 40).encode(),
        json.dumps(
            [-(2**127), 2**128 - 1, 2**64, -(2**63) - 1, 10**22, "repeating label"] * 60
        ).encode(),
        bytearray(b'{"price":1200.123456789012345678901,"stock":[null,2,false]}'),
    ]
    nested = [
        b"[[" * 100 + b"{}" + b"]]" * 100 + b" " * 16384,
        b'{"k":' * 100 + b"[{}, [1,2], []]" + b"}" * 100 + b" " * 16384,
        json.dumps([{"id": i, "a": [{"x": [i, i + 1]}, {}, [], None]} for i in range(100)])
        .encode()
        .ljust(16384),
    ]
    try:
        attempts = 600
        failed = sum(exercise(data, attempts) for data in docs)
        # Keep unrelated collections out of the injection window while
        # exercising the code that checks for enabled cyclic GC.
        gc.set_threshold(10_000_000, 1000, 1000)
        gc.enable()
        failed += sum(exercise(data, attempts) for data in nested)
    finally:
        gc.set_threshold(*threshold)
        if not enabled:
            gc.disable()
        jetjson.clear_cache()
    print(
        f"CPython {sys.version.split()[0]} handled {failed} MemoryErrors in "
        f"{attempts * (len(docs) + len(nested))} allocation trials. All follow-up decodes matched."
    )


if __name__ == "__main__":
    main()
