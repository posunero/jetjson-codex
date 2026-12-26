"""Reproduce the independent sample from the other decoders' source distributions."""

import argparse
import bz2
import gzip
import hashlib
import io
import json
import lzma
import re
import sys
import tarfile
from pathlib import Path

from summarize import require

HERE = Path(__file__).resolve().parent
BENCH = HERE.parent / "benchmarks"
SOURCES = HERE / "fixtures" / "sources.json"
SELECTED = HERE / "fixtures" / "selected.json"
MIN_SIZE = 1024
MAX_SIZE = 10 * 1024 * 1024
PER_PACKAGE = 8
COMPRESSION = {".gz": gzip.GzipFile, ".bz2": bz2.BZ2File, ".xz": lzma.LZMAFile}
sys.path.insert(0, str(BENCH))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity(data):
    # Catch the same JSON with different whitespace, member order or escaping.
    obj = json.loads(data.decode("utf-8"))
    text = json.dumps(
        obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    return digest(text.encode("utf-8"))


def known_inputs(directory, fetch):
    from cases import corpus, generated, packages
    from holdout import inputs as extra_inputs
    from scalars import cases as scalar_cases

    known = set()
    for group in (
        corpus(directory, fetch, "corpus"),
        corpus(directory, fetch, "small"),
        packages(directory, fetch),
        extra_inputs(directory, fetch),
        generated(),
    ):
        for _, docs in group:
            for doc in docs:
                known.add(identity(doc))
    known.update(identity(doc) for _, doc in scalar_cases())
    return known


def contents(archive, member):
    """Read a single regular JSON member in memory. Never extract or execute code."""
    if not member.isfile() or member.size > MAX_SIZE:
        return None
    name = member.name.lower()
    extension = Path(name).suffix
    compressed = extension in COMPRESSION
    if not name.endswith(".json" + (extension if compressed else "")):
        return None
    with archive.extractfile(member) as data:
        if compressed:
            stream = (
                gzip.GzipFile(fileobj=data) if extension == ".gz" else COMPRESSION[extension](data)
            )
            with stream:
                return stream.read(MAX_SIZE + 1)
        return data.read(MAX_SIZE + 1)


def candidates(blob, seen):
    rows = []
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as archive:
        for member in archive:
            try:
                data = contents(archive, member)
                if data is None or not MIN_SIZE <= len(data) <= MAX_SIZE:
                    continue
                key = identity(data)
            except (ValueError, RecursionError, EOFError, OSError, lzma.LZMAError):
                # Some packages include intentionally malformed decoder tests.
                continue
            rows.append((len(data), member.name, key, data))
    unique = []
    for row in sorted(rows):
        if row[2] not in seen:
            seen.add(row[2])
            unique.append(row)
    return unique


def select(directory, fetch):
    from cases import read_file

    sources = json.loads(SOURCES.read_bytes())
    peers = json.loads((HERE / "decoders.json").read_bytes())["packages"]
    require(
        {k: v["version"] for k, v in sources.items()}
        == {k: v["version"] for k, v in peers.items()},
        "Wrong competitor releases",
    )
    seen = known_inputs(directory, fetch)
    sizes = {}
    files = []
    docs = {}
    for name, info in sorted(sources.items()):
        url = info["url"]
        path = directory / url.rsplit("/", 1)[1]
        matches = candidates(read_file(path, url, info["sha256"], fetch), seen)
        sizes[name] = len(matches)
        n = min(len(matches), PER_PACKAGE)
        for i in range(n):
            pos = round(i * (len(matches) - 1) / (n - 1)) if n > 1 else 0
            size, member, key, data = matches[pos]
            stem = Path(member).name.lower().split(".json", 1)[0]
            stem = re.sub("[^a-z0-9_.-]", "-", stem)[:48]
            label = f"{name}/{i + 1:02d}-{stem}"
            files.append(
                {
                    "name": label,
                    "member": member,
                    "bytes": size,
                    "sha256": digest(data),
                    "normalized_sha256": key,
                }
            )
            docs[label] = (data,)
    require(len(files) == len(docs) > 0, "No inputs or duplicate labels")
    return {"candidates": sizes, "files": files}, docs


def inputs(directory, fetch):
    selection, docs = select(directory, fetch)
    require(selection == json.loads(SELECTED.read_bytes()), "Unexpected fixture selection")
    yield from docs.items()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=BENCH / "data")
    parser.add_argument("--fetch", action="store_true")
    parser.add_argument("--output", type=Path, help="write a new selection file")
    args = parser.parse_args()
    selection, docs = select(args.data, args.fetch)
    if args.output:
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(selection, output, indent=2)
            output.write("\n")
    else:
        require(selection == json.loads(SELECTED.read_bytes()), "Unexpected fixture selection")
    print(selection["candidates"])
    print(f"{len(docs)} documents, {sum(len(doc) for (doc,) in docs.values()):,} bytes")
