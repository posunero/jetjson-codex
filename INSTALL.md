# JetJSON 0.1.4

Choose one of the installation methods below from the directory you extracted. A virtual environment keeps JetJSON separate from other projects.

## Linux on x86-64

For glibc-based Linux and CPython 3.10 through 3.15, this command installs a profile-guided wheel offline. The installer chooses the correct ABI, including the free-threaded ABI on CPython 3.13 through 3.15.

    python -m pip install --no-index --find-links ./wheels jetjson==0.1.4

## Compile from source

Use CPython 3.10 or newer, a C11 compiler and Python development headers.

    python -m pip install .

For GCC on Linux, you can instead build with profile-guided optimization. The build executes a synthetic training workload on the local CPU.

    CC=gcc JETJSON_PGO=1 python -m pip install --no-cache-dir .

## Decode a document

    import jetjson

    data = jetjson.loads(b'{"items":["tea","coffee"],"paid":true}')
    print(data["items"][1])

JetJSON decodes complete UTF-8 documents into ordinary Python values. The [API reference](README.md) covers supported inputs, stricter behavior than Python's standard library, retained scalar values and limits.

## Check your workload

Use a representative UTF-8 file containing one JSON value.

    python benchmarks/run.py --input orders.json --gc --only json

Add any alternatives you already have installed to the end of the command, for example orjson and msgspec. The [measurement report](results/README.md) includes the exact comparison settings and the [validation notes](results/validation/README.md) document the correctness checks.

To verify the bundled wheels, benchmark files and reported figures, run the following command. It does not require third-party packages or a download.

    python results/verify.py --wheels wheels

Use the included SHA256SUMS to check file integrity after extraction.
