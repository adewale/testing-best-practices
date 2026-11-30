import pytest

from pressnote import SIGNATURE_LINE, read_note


def test_producer_prefix():
    assert isinstance(SIGNATURE_LINE, bytes)
    assert SIGNATURE_LINE == b"Press-Notes/1\n"


def test_reader_handles_a_desk_note():
    note = (
        "Press-Notes/1\r\n"
        "Run: 14:30 Café proof  \r\n"
        "\tsecond line\r\n"
        "\r\n"
        "Run:evening\r\n"
        "Ink:"
    )
    assert read_note(note) == (
        ("Run", " 14:30 Café proof  \nsecond line"),
        ("Run", "evening"),
        ("Ink", ""),
    )


def test_continuations_follow_the_latest_field_across_empty_lines():
    note = (
        "Press-Notes/1\n"
        "Run:first\n"
        "Ink:blue\n"
        "Run:\n"
        "\t\tstart: here  \n"
        "\n"
        "\t\n"
        "\tend\t\n"
    )
    assert read_note(note) == (
        ("Run", "first"),
        ("Ink", "blue"),
        ("Run", "\n\tstart: here  \n\nend\t"),
    )


@pytest.mark.parametrize("ending", ["", "\n"], ids=["unterminated", "LF"])
def test_signature_only(ending):
    assert read_note("Press-Notes/1" + ending) == ()


@pytest.mark.parametrize(
    "note",
    [
        "",
        "Press-Notes/2\nTitle:hi",
        "Press-Notes/10\nTitle:hi",
        "press-notes/1\nTitle:hi",
        " Press-Notes/1\nTitle:hi",
        "Press-Notes/1 \nTitle:hi",
        "\nPress-Notes/1\nTitle:hi",
        "Press-Notes/1\n\tearly:value",
        "Press-Notes/1\nnameless",
        "Press-Notes/1\n:value",
        "Press-Notes/1\nTitle:hi\n ",
    ],
)
def test_malformed_notes(note):
    with pytest.raises(ValueError):
        read_note(note)
