"""Pinned public corpus and deterministic synthetic workloads. No data in the wheel."""

import hashlib
import io
import json
import random
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVISION = "4197c425e857f0ec38e89822fdd0bd9ea21f4daf"
BASE = f"https://raw.githubusercontent.com/simdjson/simdjson-data/{REVISION}/jsonexamples/"
DIGESTS = {
    "corpus": json.loads((HERE / "sha256.json").read_text(encoding="utf-8")),
    "small": json.loads((HERE / "small.json").read_text(encoding="utf-8")),
}


def read_file(path, url, digest, fetch):
    if path.exists():
        data = path.read_bytes()
    elif fetch:
        with urllib.request.urlopen(url, timeout=90) as response:
            data = response.read()
    else:
        raise FileNotFoundError(f"Missing {path}. Use --fetch to download the corpus.")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected contents in {path}")
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(data)
    return data


def corpus(directory, fetch, suite):
    for name, digest in DIGESTS[suite].items():
        path = directory / name
        yield path.stem, (read_file(path, BASE + name, digest, fetch),)


def packages(directory, fetch):
    """Read public JSON fixtures from versioned wheels without executing package code."""
    manifest = json.loads((HERE / "packages.json").read_text(encoding="utf-8"))
    for package, meta in manifest.items():
        path = directory / meta["url"].rsplit("/", 1)[-1]
        data = read_file(path, meta["url"], meta["sha256"], fetch)
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            for filename in sorted(z.namelist()):
                if not filename.endswith(".json"):
                    continue
                file = Path(filename)
                if package == "botocore" and file.parent != Path("botocore/data"):
                    continue
                if package == "jsonschema_specifications":
                    label = "schema/" + file.parent.name
                else:
                    label = package.removesuffix("_datasets") + "/" + file.stem
                yield label, (z.read(filename),)


def encode(obj, *, escape=False):
    return json.dumps(obj, ensure_ascii=escape, separators=(",", ":"), allow_nan=False).encode()


def generated():
    rng = random.Random(1729)
    yield "small-object", (b'{"id":1932,"val":"Joe","leaf":true,"tags":["red","blue",null]}',)
    # Distinct requests, larger than any one cache of short strings. Includes
    # changing field order, optional fields, mixed scripts and high-cardinality IDs.
    records = []
    for i in range(5000):
        fields = [
            ("id", rng.getrandbits(53)),
            ("name", f"customer-{i}"),
            ("paid", bool(i % 2)),
            ("amount", round(rng.uniform(0, 20000), 2)),
            ("codes", [i % 7, i % 24, i % 90]),
            ("city", rng.choice(["Zürich", "大阪", "Lima", "Mumbai", "اليوم"])),
        ]
        if i % 3:
            fields.append(("memo", None))
        if i % 5 == 0:
            rng.shuffle(fields)
        records.append(dict(fields))
    yield "changing-requests", tuple(map(encode, records))
    yield "records", (encode(records),)
    yield "wide-object", (encode({f"key{i}": i for i in range(10000)}),)
    yield "integers", (encode([rng.randrange(-(10**8), 10**8) for _ in range(30000)]),)
    yield "floats", (encode([rng.uniform(-1, 1) for _ in range(15000)]),)
    text = [f"中文{i} 🤣!!éÆ{(i * 57) % 1024}こんにちは" * 3 for i in range(2000)]
    yield "utf8", (encode(text),)
    yield "escaped", (encode(text, escape=True),)
    yield "long-ascii", (encode("abcdefghijklmnop" * 32768),)
