"""Private reviewer probes exercising the public APIs, independent of the curated edits."""

import argparse
from fractions import Fraction
import importlib.util
from itertools import product
import json
from pathlib import Path
import sys


def equal(actual, expected):
    if actual != expected:
        raise AssertionError(f"got {actual!r}, expected {expected!r}")


def expect_value_error(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def allocation_checks(api):
    split = api.split_charge

    def fractional_rank():
        equal(split(2, [("heavy", 3), ("light", 2)]), {"heavy": 1, "light": 1})

    def input_order_tie():
        equal(split(1, [("zed", 1), ("ant", 1)]), {"zed": 1, "ant": 0})

    def zero_kept():
        equal(split(3, [("blank", 0), ("bill", 2)]), {"blank": 0, "bill": 3})

    def duplicate_code():
        expect_value_error(split, 4, [("bill", 2), ("bill", 2)])

    def grid():
        codes = ("zed", "ant", "oak")
        for weights in product(range(4), repeat=3):
            total = sum(weights)
            if not total:
                continue
            for cents in (*range(11), 10**34 + 19):
                shares = [Fraction(cents * weight, total) for weight in weights]
                whole = [share.numerator // share.denominator for share in shares]
                # Stable sorting of the displayed fractions retains input-order ties.
                priority = sorted(range(3), key=lambda i: shares[i] - whole[i], reverse=True)
                for index in priority[: cents - sum(whole)]:
                    whole[index] += 1
                result = split(cents, iter(zip(codes, weights)))
                if not isinstance(result, dict):
                    raise AssertionError("API promises a dictionary")
                equal(result, dict(zip(codes, whole)))
        for cents, rows in [(1, []), (1, [("a", 0)]), (-1, [("a", 2)]), (2, [("a", -1)])]:
            expect_value_error(split, cents, iter(rows))

    return [fractional_rank, input_order_tie, zero_kept, duplicate_code, grid]


def catalog_checks(api):
    entry = api.Edition
    select = api.select_editions

    def any_topic():
        edition = entry("one", "en", ("clay",))
        equal(list(select([edition], topics=["ink", "clay"])), [edition])

    def every_facet():
        entries = [entry("only-topic", "fr", ("clay",)), entry("only-lang", "en", ()), entry("both", "en", ("clay",))]
        equal(list(select(entries, topics=["clay"], languages=["en"])), entries[-1:])

    def exact_language():
        entries = [entry("one", "EN", ()), entry("two", "en", ())]
        equal(list(select(entries, languages=["en"])), entries[1:])

    def repeated_codes():
        entries = [entry("same", "fr", ()), entry("same", "en", ())]
        equal(list(select(entries)), entries)

    def grid():
        entries = [entry("same", "de", ("Ink", "clay")), entry("same", "fr", ()), entry("one", "en", ("ink",)), entry("same", "de", ("Ink", "clay"))]
        for topics, langs in product([(), ("ink",), ("clay", "Ink"), ("ink", "ink"), ("unlisted",)], [(), ("en",), ("de", "fr"), ("EN",), ("en", "en")]):
            wanted = [e for e in entries if (not topics or any(label in e.topics for label in topics)) and (not langs or e.language in langs)]
            result = select(iter(entries), topics=iter(topics), languages=iter(langs))
            equal(list(result), wanted)
            equal(len(result), len(wanted))
            for index, edition in enumerate(wanted):
                equal(result[index], edition)
        equal(list(select(iter(()))), [])

    return [any_topic, every_facet, exact_language, repeated_codes, grid]


def note_checks(api):
    read = api.read_note
    header = "Press-Notes/1"

    def embedded_colon():
        equal(read(header + "\nTime:08:15"), (("Time", "08:15"),))

    def one_marker():
        equal(read(header + "\nRun:A\n\t\tindent"), (("Run", "A\n\tindent"),))

    def signature_bytes():
        if not isinstance(api.SIGNATURE_LINE, bytes):
            raise AssertionError("writers are promised bytes")
        equal(api.SIGNATURE_LINE, b"Press-Notes/1\n")

    def repeated_fields():
        equal(read(header + "\nRun:b\nRun:a"), (("Run", "b"), ("Run", "a")))

    def grid():
        for newline, value, continuation, final in product(["\n", "\r\n"], ["", "  tail  ", "a:b:c", "\tö"], ["", "text", "\ttext", "  : "], [False, True]):
            expected = (("Title", value + "\n" + continuation + "\nend"), ("Ink", "  "), ("Title", ""))
            lines = [header, "Title:" + value, "", "\t" + continuation, "\tend", "Ink:  ", "Title:"]
            equal(read(newline.join(lines) + (newline if final else "")), expected)
        for text in ["", "Press-Notes/2", header + "\n\tbefore", header + "\nmissing", header + "\n:value"]:
            expect_value_error(read, text)

    return [embedded_colon, one_marker, signature_bytes, repeated_fields, grid]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices="ABC")
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    checks = {"A": allocation_checks, "B": catalog_checks, "C": note_checks}
    spec = importlib.util.spec_from_file_location("review_product", args.source)
    api = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = api
    spec.loader.exec_module(api)
    results = {}
    for probe in checks[args.case](api):
        try:
            probe()
        except Exception as error:
            results[probe.__name__] = {"error": type(error).__name__, "message": str(error)}
        else:
            results[probe.__name__] = "passed"
    print(json.dumps(results, sort_keys=True))
    sys.exit(any(status != "passed" for status in results.values()))
