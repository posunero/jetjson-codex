# JetJSON

JetJSON decodes a UTF-8 JSON document into ordinary Python dictionaries, lists, strings, numbers, booleans and `None`. It is a CPython C extension with no third-party runtime dependencies.

## Install

The complete ZIP includes the profile-guided wheels used in the main benchmarks. On glibc-based Linux x86-64 with CPython 3.10 through 3.15, run this command from the extracted directory.

```sh
python -m pip install --no-index --find-links ./wheels jetjson==0.1.4
```

To compile from source, use CPython 3.10 or newer, a C11 compiler and Python development headers. The [optimized build](#optional-optimized-build) is available for GCC on Linux. For a standard build, run the following from the source directory.

```sh
python -m pip install .
```

You can also pass the source archive or a matching wheel directly to `pip install`. A wheel needs to match your Python ABI, operating system and CPU architecture. The free-threaded Python ABI uses a `t` suffix.

## Use

```python
import jetjson

order = jetjson.loads(b'{"id":42,"items":["tea","rice"],"paid":true}')
assert order["items"][1] == "rice"

try:
    jetjson.loads('{"price": 2.}')
except jetjson.JSONDecodeError as error:
    print(error.msg, error.lineno, error.colno)

with open("orders.json", "rb") as file:
    orders = jetjson.load(file)
```

- `loads(data, /)` accepts `bytes`, `str`, `bytearray` and `memoryview`. Pass UTF-8 bytes directly when you have them. Mutable buffers and views are copied. Avoid changing an exporter during the call.
- `load(fp, /)` calls `fp.read()` once. The entire document and result must fit in memory.
- `clear_cache()` releases the decoder's cached short strings, field prefixes and small integers. It leaves objects returned to callers intact.

## Behavior and limits

JetJSON requires a single JSON value. It rejects comments, trailing commas, trailing content, raw control characters in strings, BOMs, invalid UTF-8, unpaired surrogates and the nonstandard literals `NaN` and `Infinity`. A decoding error is an instance of the standard library's `json.JSONDecodeError`. The position is a character offset. For malformed UTF-8, the error's `doc` uses replacement characters.

Objects preserve insertion order. The final value wins for a duplicate key. Numbers written without a decimal point or exponent become Python integers, subject to the interpreter's decimal digit limit. Other numbers become binary64 floats with Python's overflow and underflow behavior, including infinity for `1e400` and signed zero for `-1e-400`.

The decoder accepts at most 1,024 open arrays and objects. It builds the entire result eagerly. For hostile inputs, set a size limit before decoding. The package provides decoding only. It has no encoder, custom hooks or streaming interface.

## Implementation

The parser makes a forward pass with an explicit stack. It collects references for each open container so it can allocate lists at their final size and presize large dictionaries. Repeated field layouts are hints. The decoder compares each candidate prefix through the colon before reusing the corresponding key. Every call produces fresh mutable containers.

Allocation order matters for cyclic garbage collection. On regular CPython with GC enabled, documents of at least 16 KiB can reserve a parent before decoding its children. This applies to objects with a nested container and to arrays starting with a container. It lets the collector visit those parents first. Other containers use the size known at their closing token. The free-threaded collector uses a different traversal, so that build always waits for the closing token. The decoder never changes GC settings.

On x86-64 the scanner uses SSE2. Supported compilers build additional paths for AVX2 string scans, SSSE3 runs of uniform-width characters and AVX-512 VBMI2 mixed-width UTF-8. The decoder checks CPU features at runtime and retains scalar fallbacks. No special compiler flags or CPU extensions beyond the platform baseline are required.

The number reader processes eight decimal digits per word. For long fractions it examines two words together. It constructs Python integers directly within the signed and unsigned 64-bit ranges. On little-endian GCC and Clang builds with 128-bit integer support, it extends that conversion through the signed and unsigned 128-bit ranges. Larger integers use CPython's decimal conversion.

Floating-point conversion uses exact small powers of ten and an integer product with a bounded rounding error. Ambiguous rounding, extreme exponents and long significands go through CPython's decimal conversion. The checked-in table is reproducible with `python tools/make_powers.py`.

Each interpreter has a bounded cache for immutable scalars. On little-endian GCC and Clang builds, ASCII values up to eight bytes can be compared in one word. A separate table handles repeated ASCII values of 9 to 32 bytes. The decoder stops checking that table for the rest of the document when most probes miss. Hashes only select candidates. Every cache hit requires an exact comparison.

The cache can retain key text and field prefixes of up to 48 input bytes, unescaped ASCII values up to 32 bytes, other unescaped strings up to 48 bytes and integers from 257 to 8,191. It never retains an input buffer or a decoded list or dictionary. Use `clear_cache()` after sensitive workloads. On free-threaded CPython each active call has an exclusive cache, with up to four idle caches retained per interpreter. Clearing the pool invalidates outstanding caches when the calls finish.

The extension uses CPython-specific APIs including `_PyDict_NewPresized` and, on CPython 3.10 through 3.12, `_PyLong_FromByteArray` for wide integers. Build a wheel for each ABI. Regular CPython builds hold the GIL while decoding. Free-threaded builds support concurrent calls without enabling the GIL.

## Optional optimized build

For native builds with GCC on Linux, enable profile-guided optimization. This compiles twice and runs a small synthetic training set from `tools/train.py` between passes. The training step must be able to run the target binary.

```sh
CC=gcc JETJSON_PGO=1 python -m pip install --no-cache-dir .
```

## Verification

```sh
python -m pip install ".[test]"
python -m pytest -q
python tools/check.py --fuzz 100000 --numbers 200000 --unicode
```

For the independent [JSONTestSuite](https://github.com/nst/JSONTestSuite/tree/1ef36fa01286573e846ac449e8683f8833c5b26a), add `--suite /path/to/JSONTestSuite/test_parsing` to the last command. The checker requires acceptance of every `y_` case and rejection of every `n_` case. It reports the implementation-defined `i_` cases separately.

See [the benchmark instructions](benchmarks/README.md) for a reproducible comparison. Throughput depends on the input, interpreter, compiler and machine.
