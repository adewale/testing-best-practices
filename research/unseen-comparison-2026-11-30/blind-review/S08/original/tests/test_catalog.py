from catalog import Edition, select_editions


def test_full_feed_keeps_order_and_editions():
    entries = [
        Edition("mobile", "fr", ("maps",)),
        Edition("annual", "de", ()),
        Edition("mobile", "en", ("maps",)),
    ]
    selected = select_editions(iter(entries), topics=[], languages=[])
    assert len(selected) == 3
    assert selected[1] == entries[1]
    assert list(selected) == entries


def test_languages():
    entries = [
        Edition("red", "EN", ()),
        Edition("green", "en", ()),
        Edition("blue", "de", ()),
    ]
    selected = select_editions(entries, languages=iter(["de", "en"]))
    assert list(selected) == [entries[1], entries[2]]


def test_desk_topics():
    entries = [
        Edition("b", "en", ("type", "ink")),
        Edition("a", "fr", ("maps",)),
        Edition("c", "de", ("ink", "paper", "type")),
    ]
    selected = select_editions(entries, topics=iter(["ink", "type"]))
    assert list(selected) == [entries[0], entries[2]]


def test_filtered_feed():
    entries = [
        Edition("first", "en", ("maps",)),
        Edition("second", "fr", ("ink",)),
    ]
    assert list(select_editions(entries, topics=["maps"], languages=["en"])) == entries[:1]
