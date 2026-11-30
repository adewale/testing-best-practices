from pressnote import SIGNATURE_LINE, read_note


def test_g1():
    assert read_note("Press-Notes/1\nTime:15:30:00") == (("Time", "15:30:00"),)


def test_g2():
    assert read_note("Press-Notes/1\nType:x\n\t\t indent") == (("Type", "x\n\t indent"),)


def test_p1():
    assert SIGNATURE_LINE == b"Press-Notes/1\n"


def test_p2():
    assert read_note("Press-Notes/1\nSpot:red\nSpot:blue") == (("Spot", "red"), ("Spot", "blue"))
