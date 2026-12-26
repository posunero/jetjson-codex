"""Decode UTF-8 JSON into ordinary Python objects."""

from json import JSONDecodeError

from ._core import clear_cache, loads

__all__ = ["JSONDecodeError", "clear_cache", "load", "loads"]


def load(fp, /):
    """Read one JSON document from a binary or text file."""
    return loads(fp.read())
