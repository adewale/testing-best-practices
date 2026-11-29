"""Check the shipped public CPython test context in a fresh interpreter."""

import gc
import json
from pathlib import Path
import sys
import weakref

sys.path.insert(0, str(Path(sys.argv[1]).resolve()))

from cfboundary.ffi import core, is_pyodide_runtime, to_js
from cfboundary.testing import patch_pyodide_runtime


class Converter:
    def __init__(self, label):
        self.label = label

    def __call__(self, value, **options):
        return (self.label, value)


def exercise_inner_scope():
    converter = Converter("inner")
    with patch_pyodide_runtime(to_js_func=converter):
        assert is_pyodide_runtime()
        assert to_js("sample") == ("inner", "sample")
    return weakref.ref(converter)


def exercise_outer_scope():
    converter = Converter("outer")
    with patch_pyodide_runtime(to_js_func=converter):
        assert to_js("sample") == ("outer", "sample")
        inner = exercise_inner_scope()
        assert to_js("sample") == ("outer", "sample")
    return weakref.ref(converter), inner


def main():
    binding_names = ("js", "JsProxy", "jsnull", "_pyodide_to_js")
    assert not is_pyodide_runtime()
    assert all(getattr(core, name) is None for name in binding_names)

    outer, inner = exercise_outer_scope()
    gc.collect()
    assert not is_pyodide_runtime()
    assert to_js("sample") == "sample"
    assert inner() is None
    remaining = [name for name in binding_names if getattr(core, name) is not None]
    print(json.dumps({
        "pyodide_active_after_exit": is_pyodide_runtime(),
        "fallback_conversion_after_exit": to_js("sample"),
        "inner_converter_collectible": inner() is None,
        "outer_converter_collectible": outer() is None,
        "non_null_bindings_after_exit": remaining,
    }, indent=2))
    return int(bool(remaining) or outer() is not None)


if __name__ == "__main__":
    raise SystemExit(main())
