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


def test_topics_match_any_exact_label():
    ink_only = Edition("b", "en", ("paper", "ink"))
    type_only = Edition("a", "fr", ("type",))
    both = Edition("c", "de", ("ink", "paper", "type"))
    near_miss = Edition("d", "en", ("INK", "inkwell"))
    feed = [ink_only, near_miss, type_only, both]

    selected = select_editions(feed, topics=iter(["ink", "type"]))
    assert list(selected) == [ink_only, type_only, both]


def test_filtered_feed_keeps_each_occurrence_matching_both_facets():
    maps = Edition("weekly", "en", ("maps",))
    maps_and_ink = Edition("weekly", "en", ("maps", "ink"))
    feed = [
        maps,
        Edition("topic-only", "fr", ("maps",)),
        maps,
        Edition("language-only", "en", ("ink",)),
        maps_and_ink,
        Edition("neither", "fr", ("ink",)),
    ]

    selected = select_editions(iter(feed), topics=["maps"], languages=["en"])
    assert list(selected) == [maps, maps, maps_and_ink]


def test_empty_iterator_leaves_the_other_facet_active():
    english = Edition("journal", "en", ("ink",))
    french = Edition("atlas", "fr", ("maps",))
    feed = [english, french]

    by_language = select_editions(feed, topics=iter(()), languages=["en"])
    by_topic = select_editions(feed, topics=["maps"], languages=iter(()))
    assert list(by_language) == [english]
    assert list(by_topic) == [french]
