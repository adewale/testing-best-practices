"""Frozen single-fault replays and conforming implementations. Evaluator only."""

MODULES = {"A": "allocation.py", "B": "catalog.py", "C": "pressnote.py"}


def changed(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected a unique source fragment: {old!r}")
    return source.replace(old, new)


A_ALTERNATE = '''"""Distribute an invoice charge in whole cents."""
from collections.abc import Iterable
from fractions import Fraction


def split_charge(cents: int, bases: Iterable[tuple[str, int]]) -> dict[str, int]:
    entries = tuple(bases)
    weights = [weight for _, weight in entries]
    codes = [code for code, _ in entries]
    total = sum(weights)
    if cents < 0 or any(w < 0 for w in weights) or not total:
        raise ValueError("invalid charge or basis")
    if len(set(codes)) != len(codes):
        raise ValueError("duplicate invoice line")
    exact = [Fraction(cents * w, total) for w in weights]
    awarded = [int(x) for x in exact]
    ranking = sorted(range(len(entries)), key=lambda j: exact[j] - awarded[j], reverse=True)
    for j in ranking[:cents - sum(awarded)]:
        awarded[j] += 1
    return dict(zip(codes, awarded))
'''


B_ALTERNATE_FUNCTION = '''def select_editions(
    editions: Iterable[Edition],
    *,
    topics: Iterable[str] = (),
    languages: Iterable[str] = (),
) -> Sequence[Edition]:
    topic_labels = tuple(topics)
    language_labels = tuple(languages)
    results = []
    for item in editions:
        if language_labels and item.language not in language_labels:
            continue
        if topic_labels and not any(label in item.topics for label in topic_labels):
            continue
        results.append(Edition(item.code, item.language, tuple(item.topics)))
    return results
'''


C_ALTERNATE = r'''"""Read press production notes."""

SIGNATURE_LINE = b"Press-Notes/1\n"


def read_note(text: str) -> tuple[tuple[str, str], ...]:
    physical = iter(text.replace("\r\n", "\n").split("\n"))
    if next(physical) != SIGNATURE_LINE[:-1].decode("ascii"):
        raise ValueError("invalid header")
    items = []
    current = None
    fragments = []
    for line in physical:
        if line == "":
            continue
        if line[0] == "\t":
            if current is None:
                raise ValueError("no field to continue")
            fragments.append(line[1:])
        else:
            pivot = line.find(":")
            if pivot <= 0:
                raise ValueError("invalid field")
            if current is not None:
                items.append((current, "\n".join(fragments)))
            current = line[:pivot]
            fragments = [line[pivot + 1:]]
    if current is not None:
        items.append((current, "\n".join(fragments)))
    return tuple(items)
'''


def implementations(case, source):
    if case == "A":
        return {
            "REF": source,
            "V1": changed(source, "return dict(zip(codes, awards))", "return dict(reversed(list(zip(codes, awards))))"),
            "V2": A_ALTERNATE,
            "G1": changed(source, "(-parts[i][1], i)", "(-rows[i][1], i)"),
            "G2": changed(source, "(-parts[i][1], i)", "(-parts[i][1], codes[i])"),
            "P1": changed(source, "return dict(zip(codes, awards))", "return {code: award for (code, weight), award in zip(rows, awards) if weight}"),
            "P2": changed(source, '    if len(codes) != len(set(codes)):\n        raise ValueError("line codes must be unique")\n', ""),
        }
    if case == "B":
        return {
            "REF": source,
            "V1": changed(source, "return matches", "return tuple(matches)"),
            "V2": source.split("def select_editions(", 1)[0] + B_ALTERNATE_FUNCTION,
            "G1": changed(source, "not wanted_topics.isdisjoint(edition.topics)", "wanted_topics.issubset(edition.topics)"),
            "G2": changed(source, "if topic_ok and language_ok:", "if (not wanted_topics and not wanted_languages) or (wanted_topics and topic_ok) or (wanted_languages and language_ok):"),
            "P1": changed(source, "edition.language in wanted_languages", "edition.language.casefold() in {label.casefold() for label in wanted_languages}"),
            "P2": changed(source, "return matches", "return list({edition.code: edition for edition in matches}.values())"),
        }
    if case == "C":
        v1 = changed(source, r're.split(r"\r?\n", text)', r'text.replace("\r\n", "\n").split("\n")')
        v1 = changed(v1, 'ValueError("unrecognized note signature")', 'ValueError("expected header")')
        v1 = changed(v1, 'ValueError("continuation has no field")', 'ValueError("unexpected continuation")')
        v1 = changed(v1, 'ValueError("expected a named field")', 'ValueError("malformed record")')
        return {
            "REF": source,
            "V1": v1,
            "V2": C_ALTERNATE,
            "G1": changed(source, "fields.append((name, value))", 'fields.append((name, value.partition(":")[0]))'),
            "G2": changed(source, ' + line[1:]', ' + line.lstrip()'),
            "P1": changed(source, r'(_SIGNATURE + "\n").encode("ascii")', '_SIGNATURE.encode("ascii")'),
            "P2": changed(source, "fields.append((name, value))", "fields = [item for item in fields if item[0] != name]\n        fields.append((name, value))"),
        }
    raise ValueError(f"Unknown case {case!r}")
