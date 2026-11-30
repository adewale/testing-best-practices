"""Run the trusted NonEmptyList documentation example and emit observations for everystate."""
import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Generic, TypeVar


def load_example(text):
    examples = [code for code in re.findall(r"```python\n(.*?)\n```", text, re.DOTALL)
                if "class NonEmptyList(" in code]
    if len(examples) != 1:
        raise ValueError("expected one complete NonEmptyList example")
    # The historical example expects these imports and T in its surroundings.
    namespace = {"dataclass": dataclass, "Generic": Generic, "T": TypeVar("T")}
    exec(examples[0], namespace)  # noqa: S102 -- the probe runs the trusted published example itself.
    return namespace["NonEmptyList"]


def observations(constructor):
    source = ["one"]
    value = None
    result = "unread"

    def snapshot(action):
        state = {"phase": "raw" if value is None else "ready", "inputLength": len(source),
                 "valueLength": 0 if value is None else len(value.items), "result": result}
        return {"action": action, "state": state}

    yield snapshot(None)
    value = constructor(source)
    yield snapshot("Construct")
    source.clear()
    yield snapshot("ClearSource")
    try:
        result = value.first
    except IndexError:
        result = "index-error"
    yield snapshot("ReadFirst")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", help="trusted correctness-by-construction.md, or - for stdin")
    args = parser.parse_args()
    text = sys.stdin.read() if args.reference == "-" else Path(args.reference).read_text(encoding="utf-8")
    for observation in observations(load_example(text)):
        print(json.dumps(observation))
