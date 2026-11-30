import pytest

from pressnote import SIGNATURE_LINE, read_note


def test_producer_prefix():
    assert SIGNATURE_LINE == b"Press-Notes/1\n"


def test_reader_handles_a_desk_note():
    note = "Press-Notes/1\r\nRun: afternoon\r\n\tsecond line\r\n\r\nRun:evening\r\nInk:"
    assert read_note(note) == (
        ("Run", " afternoon\nsecond line"),
        ("Run", "evening"),
        ("Ink", ""),
    )


def test_signature_only():
    assert read_note("Press-Notes/1\n") == ()


@pytest.mark.parametrize(
    "note",
    [
        "",
        "Press-Notes/2\nTitle:hi",
        "Press-Notes/1\n\tearly",
        "Press-Notes/1\nnameless",
        "Press-Notes/1\n:value",
    ],
)
def test_malformed_notes(note):
    with pytest.raises(ValueError):
        read_note(note)
