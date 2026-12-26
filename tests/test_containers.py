"""The two container construction orders must have identical visible behavior."""

import gc
import json
import weakref
from contextlib import contextmanager

import pytest
from test_decoder import assert_same

import jetjson


@contextmanager
def collector(enabled):
    previous = gc.isenabled()
    (gc.enable if enabled else gc.disable)()
    try:
        yield
        assert gc.isenabled() is enabled
    finally:
        (gc.enable if previous else gc.disable)()


@pytest.mark.parametrize("enabled", [True, False])
@pytest.mark.parametrize("size", [16383, 16384, 16385, 65536])
def test_boundary_and_order(enabled, size):
    data = (
        b'{"v":1,"x":[[1,2],{},{"ok":[false,null,{}]},3],'
        b'"v":{"b":[[],[]],"a":["s",{},1.25]},"z":[0,[],[0],{"y":"z"}]}'
    )
    padded = data.ljust(size)
    expected = json.loads(padded)
    with collector(enabled):
        first = jetjson.loads(padded)
        assert_same(first, expected)
        first["v"]["b"][0].append("changed")
        first["x"][2]["ok"].clear()
        assert_same(jetjson.loads(padded.decode()), expected)
        with pytest.raises(jetjson.JSONDecodeError):
            jetjson.loads(padded + b"0")
        assert_same(jetjson.loads(bytearray(padded)), expected)


@pytest.mark.parametrize("enabled", [True, False])
def test_nested_parents_and_recovery(enabled):
    row = {"i": 3000, "a": [], "b": [{}, [1, 2]], "flag": True, "µ": "🌳"}
    # Crossing both inline stack capacities exercises moving open frames.
    root = [{f"column{j}": [row, {"item": j}] for j in range(100)} for _ in range(3)]
    doc = b'{"outer":[' * 40 + json.dumps(root, ensure_ascii=False).encode() + b"]}" * 40
    expected = json.loads(doc)
    with collector(enabled):
        assert_same(jetjson.loads(doc), expected)
        for tail in (1, 2, 8, 55, 81, 501, 4097):
            with pytest.raises(jetjson.JSONDecodeError):
                jetjson.loads(doc[:-tail])
        assert_same(jetjson.loads(doc), expected)
        # The same malformed prefix must also recover from a depth failure.
        with pytest.raises(jetjson.JSONDecodeError, match="depth"):
            jetjson.loads(b'{"a":[' * 513 + b" " * 18000)
        assert_same(jetjson.loads(doc), expected)


@pytest.mark.parametrize("enabled", [True, False])
def test_decoded_values_can_participate_in_cycles(enabled):
    class Marker:
        pass

    def make_cycle():
        result = jetjson.loads(b'{"outer":[{"child":[1, 2]}, {"other": []}]}'.ljust(32768))
        marker = Marker()
        result["outer"][0]["child"].extend([result, marker])
        result["outer"][1]["other"].append(result["outer"])
        return weakref.ref(marker)

    with collector(enabled):
        probe = make_cycle()
        gc.collect()
        assert probe() is None


@pytest.mark.parametrize("enabled", [True, False])
def test_large_scalar_prefix_and_late_child(enabled):
    values = [*range(2000), [{}, [-1]], {}, [], None, True, False, {"k": -0.0}]
    data = json.dumps(values).encode()
    with collector(enabled):
        assert_same(jetjson.loads(data), values)
        assert_same(jetjson.loads(json.dumps([values, values])), [values, values])
        with pytest.raises(jetjson.JSONDecodeError):
            jetjson.loads(data.replace(b'"k":', b'"k",'))
