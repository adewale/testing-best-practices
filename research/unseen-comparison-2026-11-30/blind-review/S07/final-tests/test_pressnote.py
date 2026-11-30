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


def test_field_preserves_everything_after_the_first_colon():
    assert read_note("Press-Notes/1\nInk:  spot:blue: \t\n") == (
        ("Ink", "  spot:blue: \t"),
    )


def test_continuations_extend_the_latest_field_and_preserve_their_text():
    note = (
        "Press-Notes/1\n"
        "Run:first\n"
        "Run:second\n"
        "\t\tindented  \n"
        "\n"
        "\t\n"
        "\t part:three \t"
    )
    assert read_note(note) == (
        ("Run", "first"),
        ("Run", "second\n\tindented  \n\n part:three \t"),
    )


@pytest.mark.parametrize("ending", ["", "\n"])
def test_signature_only(ending):
    assert read_note("Press-Notes/1" + ending) == ()


@pytest.mark.parametrize(
    "note",
    [
        "",
        "Press-Notes/2\nTitle:hi",
        "Press-Notes/10\nTitle:hi",
        "Press-Notes/1 \nTitle:hi",
        "\nPress-Notes/1\nTitle:hi",
        "Press-Notes/1\n\tearly",
        "Press-Notes/1\nnameless",
        "Press-Notes/1\n:value",
    ],
)
def test_malformed_notes(note):
    with pytest.raises(ValueError):
        read_note(note)
