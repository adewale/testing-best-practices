# Invoice charge allocation

Invoice exports sometimes need to distribute one whole-cent charge over a set of existing invoice lines. Import `split_charge` from `allocation`.

`split_charge(cents, bases)` accepts a nonnegative integer charge and a finite iterable of `(line_code, basis)` pairs. Codes are nonempty strings. Each basis is a nonnegative integer. The result is a dictionary mapping every original code to its allocated whole cents. Dictionary iteration order has no contractual meaning.

Each line starts with the integer part of its exact proportional share. Distribute the remaining cents one per line, in descending order of the fractional part of that share. For equal fractions, the line supplied earlier receives priority. A line with zero basis receives zero cents and still appears in the result. A zero charge is valid when the total basis is positive.

An empty allocation, a zero total basis, a negative charge, a negative basis, or a repeated code raises `ValueError`. Callers do not use the error text. Other input types are outside this interface.

Run the local tests with `python -m pytest -q` from this directory.
