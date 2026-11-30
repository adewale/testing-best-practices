# Press production notes

The production desk exchanges small, line-oriented text notes. The `pressnote` module exports `SIGNATURE_LINE`, the exact ASCII byte string `b"Press-Notes/1\n"` that other writers prepend to their files.

Pass decoded text to `read_note(text)`. The first line must equal `Press-Notes/1`. The reader accepts LF and CRLF line endings and an optional final line ending. Empty physical lines are ignored.

A field line is a nonempty name, a colon, and its value. The first colon separates the name from the value. Values can be empty. A physical line beginning with a tab continues the preceding field. Insert a newline into the field value and append the characters following the one marker tab. Preserve value text, including spacing. Emit a tuple of `(name, value)` pairs in file order, including repeated field names.

A wrong or missing signature, a continuation before the first field, or a field with no name or separator raises `ValueError`. Exception wording is unspecified.

Run the local tests with `python -m pytest -q` from this directory.
