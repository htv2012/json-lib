"""Retrieve values from deeply nested JSON-like objects."""

from collections.abc import Mapping, Sequence
from typing import Any

SEPARATOR = "."


def get_value(
    json_object: Mapping[str, Any] | Sequence[Any],
    path: str,
    *,
    default: Any = None,
    separator: str = SEPARATOR,
    allow_negative_index: bool = False,
) -> Any:
    """
    Retrieve a value from a nested dict/list structure using a delimited path.

    :param json_object: Root mapping or sequence decoded from JSON.
    :param path: Delimited key/index path (e.g. Response.Node.Name).
    :param default: Fallback value when the path is missing or invalid.
    :param separator: Delimiter separating path segments (defaults to '.').
    :param allow_negative_index: Whether list indices like "-1" are allowed.
    :return: The matched value, or ``default`` if not found.

    >>> get_value({"a": {"b": {"c": 5}}}, "a.b.c")
    5
    >>> get_value({"a.b": {"c": 5}}, "a.b/c", separator="/")
    5
    >>> get_value([{"name": "Ada"}], "0.name")
    'Ada'
    """
    # Validate parameters
    if json_object is None or isinstance(json_object, (int, float, bool, str)):
        raise TypeError(
            f"Expect json_object not None and not an int, but got {json_object!r}"
        )
    if not isinstance(separator, str):
        raise TypeError(f"Expect string separator, but got {separator!r}")
    if not separator:
        raise ValueError(f"Expect non-empty separator, but got {separator!r}")
    if not isinstance(path, str):
        raise TypeError(f"Expect string path, but got {path!r}")

    # Get the value
    indices = path.split(separator)
    current: Any = json_object
    for index in indices:
        if isinstance(current, Sequence) and not isinstance(
            current, (str, bytes, bytearray, memoryview)
        ):
            if " " in index:
                raise ValueError(f"Expect int without spaces, but got {index!r}")
            try:
                index = int(index)
            except ValueError:
                return default
            if index < 0 and not allow_negative_index:
                return default

            try:
                current = current[index]
            except IndexError:
                return default
        elif isinstance(current, Mapping):
            try:
                current = current[index]
            except KeyError:
                return default
        else:
            return default

    return current
