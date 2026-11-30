# Edition finder

The publishing desk selects items from an edition feed. Import `Edition` and `select_editions` from `catalog`.

An edition has a code, one language, and a tuple of topic labels. The query accepts a finite iterable of editions and optional keyword iterables `topics` and `languages` containing requested labels. Use exact, case-sensitive string equality. A missing or empty facet places no restriction. Within a requested facet, any one of its labels is sufficient. An edition must satisfy every active facet.

The result is a sequence of edition values in the original feed order. Preserve every matching occurrence, including different editions with the same code. Callers can iterate, index, and take the length. The concrete sequence type and object identity are unspecified.

Run the local tests with `python -m pytest -q` from this directory.
