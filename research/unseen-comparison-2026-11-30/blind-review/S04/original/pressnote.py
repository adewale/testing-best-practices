"""Read the press desk's line-oriented note format."""

import re


_SIGNATURE = "Press-Notes/1"
SIGNATURE_LINE = (_SIGNATURE + "\n").encode("ascii")


def read_note(text: str) -> tuple[tuple[str, str], ...]:
    lines = re.split(r"\r?\n", text)
    if lines[0] != _SIGNATURE:
        raise ValueError("unrecognized note signature")

    fields: list[tuple[str, str]] = []
    for line in lines[1:]:
        if not line:
            continue
        if line.startswith("\t"):
            if not fields:
                raise ValueError("continuation has no field")
            name, value = fields[-1]
            fields[-1] = (name, value + "\n" + line[1:])
            continue

        name, separator, value = line.partition(":")
        if not name or not separator:
            raise ValueError("expected a named field")
        fields.append((name, value))

    return tuple(fields)
