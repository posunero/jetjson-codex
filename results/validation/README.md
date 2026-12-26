# Decoder checks

All figures apply to JetJSON 0.1.4 on Linux x86-64. The [build manifest](../builds.json) gives SHA-256 hashes for the source archive, wheels and extension binaries. [Wheel logs](wheel-checks.txt) and [other checks](other-checks.txt) record the outcomes.

## Release matrix

| CPython | Regular build | Free-threaded build |
|---|---:|---:|
| 3.10.22 | 217 passed | — |
| 3.11.18 | 217 passed | — |
| 3.12.14 | 217 passed | — |
| 3.13.18 | 217 passed | 217 passed |
| 3.14.10 | 217 passed | 217 passed |
| 3.15.2 | 217 passed | 217 passed |

Each wheel was built from the source distribution with GCC 14.2.0 and profile-guided optimization. The test process imported the installed wheel. Its extension bytes were compared with the wheel entry. For the free-threaded builds the GIL remained disabled after import. The only shared library dependency recorded in each extension is libc.so.6. The newest glibc symbol version referenced is GLIBC_2.14. Older distributions can have additional requirements and were not tested. An offline installation check selected the expected ABI from all nine wheels for every interpreter. Each build also ran 20,000 mutations, 50,000 generated numbers, a Unicode sweep and the independent conformance suite.

The [JSONTestSuite revision](https://github.com/nst/JSONTestSuite/tree/1ef36fa01286573e846ac449e8683f8833c5b26a) has 95 required acceptances and 188 required rejections. All nine builds met every required outcome. Of the 35 implementation-defined files, JetJSON accepted 11 and rejected 24. These are reported separately.

## Extended checks

- Every release wheel matched the standard library on 5,148 documents across 149 workloads, once from UTF-8 bytes and once from Python strings. These workloads cover the primary 68, the additional 49 public files, the 22 documents sampled from parser packages and ten scalar cases. Type checks include key order and exact float representations. The changing-requests workload contains 5,000 separate messages.

- On each free-threaded wheel, eight workers shared the decoder while the GIL remained disabled. Each run checked 2,048 successful calls, 256 invalid inputs and 256 concurrent cache clears. Workers also modified returned lists to check that other results remained independent.

- The CPython 3.12 release wheel matched a strict reference on 1,000,000 mutated inputs, including 203,341 valid documents. Numeric checks covered 2,000,000 generated tokens with exact comparison of floating-point results and signed zero. The reference uses Python's JSON decoder with additional UTF-8, constant and surrogate checks.
- Every Unicode scalar was decoded both from JSON with raw UTF-8 and from ASCII-escaped JSON at 16 input alignments. JSON syntax still requires escaping quotes, backslashes and controls. Separate tests exercised 39,104 byte changes and clipped tails plus 200,000 mixed-width and escaped strings.
- The test suite includes 750 generated round trips, 16,368 decimal probes near binary64 rounding boundaries using exact fractions, large numbers, duplicate keys, buffer snapshots, deep nesting, malformed input, cache collisions, independent results, reentrancy and concurrent cache clears. Additional cases compare the exact binary64 results for fractions of 1 to 769 digits, including truncated tokens, extreme exponents and signed zero.
- The suite tests values near integer and floating-point boundaries, including the limits of signed and unsigned 64-bit integers and numbers that would wrap to a small integer. It checks every printable ASCII byte at every position in strings of lengths one to nine, eight alignments and 10,000 distinct eight-byte strings.
- CPython 3.12 and 3.15 each decoded 2,097,152 generated integers. The cases include the signed and unsigned 64-bit and 128-bit limits, changes in the number of Python integer digits and carries across the low 64 bits. Both interpreters decoded 1,048,576 string values each from UTF-8 bytes and again from Python text. We mixed frequent and unique strings and forced hash collisions by varying only their middle bytes.
- On CPython 3.12 and 3.15, 2,000 large documents and the same number of truncated inputs were each checked with cyclic GC both enabled and disabled. A memory check repeated 1,100 failed decodes with 900 open frames. The test suite also checks both sides of the 16 KiB cutoff and collection of cycles created by callers.
- CPython 3.12 and 3.15 each created and destroyed 20 subinterpreters with independent caches. A separate memory check exercised 60,000 changing keys with both successful and failed decodes per interpreter version. The traced memory readings in the log exclude the original module allocation and are diagnostic only.
- The regular CPython 3.13 wheel also ran on Debian's CPython 3.13.5. Out of 5,400 allocation trials, 1,752 induced a MemoryError. The inputs included repeated labels and integers beyond 64 bits. Every immediate retry succeeded and matched the correct result. This uses CPython's optional test extension in its own process.
- CPython 3.12 builds with all portable code, SIMD disabled, and AVX-512 disabled each passed the test suite and conformance checks, 100,000 mutations, 200,000 number checks and the Unicode sweep. These runs exercised fallback code on x86-64. Native execution was limited to Linux x86-64. No physical ARM or IBM Z machine, macOS or Windows system was tested.
- The same 217 tests and all required conformance cases passed on [five emulated targets](#emulated-linux-targets). Each also ran 10,000 mutations and 25,000 number checks. See the [emulation log](emulation.txt).
- Six additional CPython 3.12 builds using the Clang front ends in Zig 0.12.1 through 0.17.1 (Clang 17, 18, 19, 20, 21 and 22) passed the suite. A clean source installation using the default compiler settings also passed the conformance, mutation, number and Unicode checks.
- AddressSanitizer and UndefinedBehaviorSanitizer both ran on CPython 3.12 and 3.15. Each run passed 217 tests, conformance checks, 200,000 mutations, 250,000 number checks and the Unicode sweep. The 3.15 run also repeated the integer and string checks with the Python integer writer enabled. Neither sanitizer reported errors. LeakSanitizer was disabled. These checks cannot establish the absence of every bug.

## Reproduce

From the project directory with the desired Python version and a compatible wheel or source installation, install pytest and Hypothesis. Set SUITE to the test_parsing directory of the pinned JSONTestSuite checkout. The example below uses Bash.

    python -m pip install 'pytest>=8' 'hypothesis>=6'
    python -m pytest -q
    PYTHONMALLOC=debug python -X dev -m pytest -q
    python tools/check.py --suite "$SUITE" --fuzz 1000000 --numbers 2000000 --unicode --seed 404
    python results/validation/check_mixed.py
    PYTHONMALLOC=debug python -X dev results/validation/check_scalars.py
    PYTHONMALLOC=debug python -X dev results/validation/check_layout.py
    python -X dev results/validation/check_interpreters.py

To check the installed wheel against all inputs, first download the published datasets with the steps in the [measurement report](../README.md#reproduce-and-verify). Run the following with the same data directory. The script verifies the installed extension digest against the release manifest.

    python results/validation/check_inputs.py --data benchmarks/data

For the concurrent check, use a free-threaded interpreter with the GIL disabled.

    python -X dev results/validation/check_parallel.py

Run the interpreter check on CPython 3.12 or 3.15. To exercise allocation failures on CPython 3.13 with the optional _testcapi module, run the following as a separate command.

    python -X dev results/validation/check_allocations.py

The following Linux commands build a separate diagnostic extension. Use the python3-config that matches the active interpreter.

    out=$(mktemp -d)
    mkdir -p "$out/jetjson"
    cp src/jetjson/__init__.py "$out/jetjson/"
    gcc -fPIC -O1 -g -fno-omit-frame-pointer -fsanitize=address,undefined \
      -fno-sanitize-recover=all -std=c11 -shared $(python3-config --includes) \
      src/jetjson/decode.c -o "$out/jetjson/_core$(python3-config --extension-suffix)"
    (
      export PYTHONPATH="$out" PYTHONMALLOC=malloc
      export ASAN_OPTIONS=detect_leaks=0:halt_on_error=1:quarantine_size_mb=128
      export UBSAN_OPTIONS=print_stacktrace=1:halt_on_error=1
      export LD_PRELOAD=$(gcc -print-file-name=libasan.so)
      python -m pytest -q -p no:cacheprovider
      python tools/check.py --suite "$SUITE" --fuzz 200000 --numbers 250000 --unicode
      python results/validation/check_scalars.py
    )

To exercise the fallback implementations, compile the extension with one of the defines below. Omit the sanitizer flags and preload.

    -DJETJSON_PORTABLE
    -DJETJSON_NO_SIMD
    -DJETJSON_NO_AVX512

## Emulated Linux targets

The optional [architecture check](check_architectures.py) uses QEMU user-mode emulation. It verifies the interpreter version, reported architecture, byte order and loaded extension hash in a guest process. It then runs the conformance, mutation, numeric and unit tests. These are correctness checks. Emulated timings are excluded from every performance table.

For the x86-64 CPU models, the script requires the exact CPython 3.12 wheel in the build manifest. The models below covered three combinations of CPU features. The ordinary host supported all four listed instruction sets.

| QEMU CPU model | SSE2 | SSSE3 | AVX2 | AVX-512 VBMI2 |
|---|---|---|---|---|
| qemu64 | Yes | No | No | No |
| Nehalem | Yes | Yes | No | No |
| Haswell-noTSX | Yes | Yes | Yes | No |

For AArch64 and IBM Z (s390x), Zig cross-compiles the same C source against the corresponding target interpreter’s headers. This exercises the word-at-a-time implementation on little-endian ARM and the scalar scanner on big-endian IBM Z. Those cross builds are used only for verification. The bundled wheels target Linux x86-64.

To repeat these checks on Linux x86-64, use a CPython 3.12 virtual environment with JetJSON, pytest and Hypothesis installed. Put QEMU user-mode executables and Zig on PATH. We used QEMU 10.0.13, Zig 0.17.1, Debian’s libc6-arm64-cross and libc6-s390x-cross 2.41-11cross1, libgcc-s1-arm64-cross and libgcc-s1-s390x-cross 14.2.0-19cross1, and the CPython 3.12.14 Linux builds provided via uv. As above, SUITE points to the test_parsing directory.

    for model in qemu64 Nehalem Haswell-noTSX
    do
        python results/validation/check_architectures.py "$model" --suite "$SUITE"
    done

With the cross libraries installed under /usr, the following Bash commands prepare both interpreters and the correct native Hypothesis extension for each CPU in a temporary directory. For another layout, point --sysroot at the directory containing the target lib directory.

    guests=$(mktemp -d)
    for arch in aarch64 s390x
    do
        name=cpython-3.12.14-linux-$arch-gnu
        uv python install --install-dir "$guests" --no-bin --no-registry "$name"
        python -m pip install --only-binary=:all: --target "$guests/deps-$arch" \
            --platform "manylinux_2_17_$arch" --python-version 3.12 --implementation cp \
            --abi abi3 "hypothesis==6.179.0"
        python results/validation/check_architectures.py "$arch" --suite "$SUITE" \
            --prefix "$guests/$name" --sysroot "/usr/$arch-linux-gnu" \
            --test-path "$guests/deps-$arch"
    done
