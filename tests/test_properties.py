import json
import random

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from test_decoder import assert_same

import jetjson

scalars = (
    st.none()
    | st.booleans()
    | st.integers(min_value=-(10**200), max_value=10**200)
    | st.floats(allow_nan=False, allow_infinity=False)
    | st.text()
)
values = st.recursive(
    scalars,
    lambda child: st.lists(child, max_size=15) | st.dictionaries(st.text(), child, max_size=12),
    max_leaves=80,
)


@settings(max_examples=750, deadline=None, derandomize=True)
@given(values, st.booleans(), st.sampled_from([None, 0, 2]))
def test_round_trip(value, ascii_only, indent):
    encoded = json.dumps(value, ensure_ascii=ascii_only, indent=indent, allow_nan=False)
    assert_same(jetjson.loads(encoded), value)
    assert_same(jetjson.loads(encoded.encode()), value)


def test_decimal_table_and_group_boundaries():
    rng = random.Random(82731)
    for exponent in range(-350, 315):
        words = [
            f"{prefix}{rng.randrange(10 ** (length - 1), 10**length)}e{exponent}"
            for length in range(1, 23)
            for prefix in ("", "-")
        ]
        data = "[" + ",".join(words) + "]"
        assert_same(jetjson.loads(data), json.loads(data))
        for word in words[::6]:
            assert_same(jetjson.loads(word), float(word))


def test_utf8_rejection_at_different_alignments():
    for bad in (
        b"\xc0\x80",
        b"\xed\xa0\x80",
        b"\xf0\x80\x80\x80",
        b"\xe2",
        b"\xf4\x90\x80\x80",
        b"\xff",
    ):
        for n in range(65):
            for prefix in (b"", b"\\n", "ñé日本語😀".encode()):
                data = b'"' + prefix + b"x" * n + bad + b"X" * 64 + b'"'
                with pytest.raises(jetjson.JSONDecodeError):
                    jetjson.loads(data)


def test_decimals_near_binary_rounding_boundaries():
    # Start with exact halfway points between adjacent binary64 numbers.
    # Probe neighboring 18- and 19-digit decimals, using integer division to
    # round the exact rational value independently of a decimal parser.
    from fractions import Fraction

    for step in range(-1074, 972):
        unit = Fraction(1 << max(0, step), 1 << max(0, -step))
        low = (1 << 52) + (step & 1)
        midpoint = (2 * low + 1) * unit / 2
        order = len(str(midpoint.numerator)) - len(str(midpoint.denominator))
        scale = Fraction(10) ** order
        if midpoint < scale:
            order -= 1
        for precision in (18, 19):
            exponent = order - precision + 1
            factor = Fraction(10) ** exponent
            digits = int(midpoint / factor)
            for n in (digits, digits + 1):
                token = f"{n}e{exponent}"
                want = float(n * factor)
                assert jetjson.loads(token).hex() == want.hex()
                assert jetjson.loads("-" + token).hex() == (-want).hex()
