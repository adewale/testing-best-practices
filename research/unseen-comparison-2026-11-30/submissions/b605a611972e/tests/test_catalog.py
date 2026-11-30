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


def test_languages_match_any_requested_exact_label():
    english = Edition("green", "en", ())
    german = Edition("blue", "de", ())
    entries = [
        Edition("red", "EN", ()),
        english,
        Edition("regional", "en-GB", ()),
        german,
        Edition("short", "e", ()),
    ]
    selected = select_editions(entries, languages=iter(["de", "en"]))
    assert list(selected) == [english, german]


def test_topics_match_any_requested_label():
    ink_only = Edition("b", "en", ("paper", "ink"))
    type_only = Edition("a", "fr", ("type",))
    both = Edition("c", "de", ("ink", "paper", "type"))
    entries = [ink_only, Edition("d", "es", ("maps",)), both, type_only]

    selected = select_editions(entries, topics=iter(["ink", "type"]))

    assert list(selected) == [ink_only, both, type_only]


def test_topic_labels_are_exact_and_case_sensitive():
    exact = Edition("daily", "en", ("ink",))
    entries = [
        Edition("monthly", "en", ("Ink",)),
        Edition("weekly", "en", ("inking",)),
        exact,
        Edition("mini", "en", ("in",)),
    ]

    assert list(select_editions(entries, topics=["ink"])) == [exact]


def test_filtered_feed_requires_both_facets():
    match = Edition("first", "en", ("maps",))
    entries = [
        Edition("language-only", "en", ("ink",)),
        match,
        Edition("topic-only", "fr", ("maps",)),
        Edition("neither", "de", ("ink",)),
    ]

    selected = select_editions(entries, topics=["maps"], languages=["en"])

    assert list(selected) == [match]
    assert list(select_editions(entries, topics=["ink"], languages=["fr"])) == []


def test_filtered_feed_keeps_every_matching_occurrence_in_order():
    first = Edition("zine", "en", ("maps",))
    annual = Edition("annual", "en", ("maps",))
    revision = Edition("zine", "en", ("maps", "ink"))
    entries = [first, Edition("skip", "fr", ("ink",)), annual, revision, first]

    selected = select_editions(iter(entries), topics=["maps"], languages=["en"])

    assert len(selected) == 4
    assert selected[2] == revision
    assert list(selected) == [first, annual, revision, first]
