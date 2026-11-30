import pytest

from pressnote import SIGNATURE_LINE, read_note


def test_producer_prefix():
    assert isinstance(SIGNATURE_LINE, bytes)
    assert SIGNATURE_LINE == b"Press-Notes/1\n"


def test_reader_handles_a_desk_note():
    note = "Press-Notes/1\r\nRun: afternoon\r\n\tsecond line\r\n\r\nRun:evening\r\nInk:"
    assert read_note(note) == (
        ("Run", " afternoon\nsecond line"),
        ("Run", "evening"),
        ("Ink", ""),
    )


@pytest.mark.parametrize("ending", ["\n", "\r\n"], ids=["lf", "crlf"])
def test_preserves_text_after_the_first_colon(ending):
    note = f"Press-Notes/1{ending}Edition:  São Paulo: 14:30\t {ending}"
    assert read_note(note) == (("Edition", "  São Paulo: 14:30\t "),)


def test_continuations_extend_the_most_recent_field():
    note = (
        "Press-Notes/1\n"
        "Run:morning\n"
        "Ink:black\n"
        "Run:evening\n"
        "\n"
        "\t\tproof: blue  \n"
        "\t\n"
        "\t signed"
    )
    assert read_note(note) == (
        ("Run", "morning"),
        ("Ink", "black"),
        ("Run", "evening\n\tproof: blue  \n\n signed"),
    )


def test_signature_only():
    assert read_note("Press-Notes/1\n") == ()


@pytest.mark.parametrize(
    "note",
    [
        "",
        "Title:hi",
        "Press-Notes/2\nTitle:hi",
        " Press-Notes/1\nTitle:hi",
        "Press-Notes/1 \nTitle:hi",
        "press-notes/1\nTitle:hi",
        "\nPress-Notes/1\nTitle:hi",
        "Press-Notes/1\n\tearly",
        "Press-Notes/1\n\n\tTitle:early",
        "Press-Notes/1\nnameless",
        "Press-Notes/1\n:value",
        "Press-Notes/1\nTitle:hi\n  ",
        "Press-Notes/1\nTitle:hi\n:value",
    ],
)
def test_malformed_notes(note):
    with pytest.raises(ValueError):
        read_note(note)
