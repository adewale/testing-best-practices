import pytest

from catalog import Edition, select_editions


@pytest.mark.parametrize(
    "query", [{}, {"topics": [], "languages": []}], ids=["omitted", "empty"]
)
def test_full_feed_keeps_order_and_editions(query):
    entries = [
        Edition("mobile", "fr", ("maps",)),
        Edition("annual", "de", ()),
        Edition("mobile", "en", ("maps",)),
    ]
    selected = select_editions(iter(entries), **query)
    assert len(selected) == 3
    assert selected[1] == entries[1]
    assert list(selected) == entries


def test_languages_match_any_exact_label():
    english = Edition("green", "en", ())
    german = Edition("blue", "de", ())
    entries = [
        Edition("red", "EN", ()),
        english,
        Edition("regional", "en-GB", ()),
        Edition("short", "e", ()),
        Edition("padded", " en ", ()),
        german,
    ]
    selected = select_editions(entries, languages=iter(["de", "en"]))
    assert list(selected) == [english, german]


def test_topics_match_any_exact_label():
    ink = Edition("daily", "en", ("paper", "ink"))
    both = Edition("weekly", "de", ("ink", "paper", "type"))
    typography = Edition("annual", "fr", ("type", "print"))
    near_misses = Edition("index", "en", ("maps", "INK", "inking", "in", " ink "))
    feed = [ink, near_misses, both, typography]
    selected = select_editions(feed, topics=iter(["ink", "type"]))
    assert list(selected) == [ink, both, typography]


ATLAS = Edition("atlas", "en", ("maps",))
GUIDE = Edition("guide", "fr", ("maps",))
WEEKLY = Edition("weekly", "en", ())
JOURNAL = Edition("journal", "de", ("ink",))


@pytest.mark.parametrize(
    ("topics", "languages", "expected"),
    [
        pytest.param(("maps",), ("en",), [ATLAS], id="both-facets-active"),
        pytest.param(("maps",), (), [ATLAS, GUIDE], id="empty-languages"),
        pytest.param((), ("en",), [ATLAS, WEEKLY], id="empty-topics"),
        pytest.param(("ink",), ("fr",), [], id="no-edition-satisfies-both"),
    ],
)
def test_editions_must_match_every_active_facet(topics, languages, expected):
    entries = [ATLAS, GUIDE, WEEKLY, JOURNAL]
    selected = select_editions(
        iter(entries), topics=iter(topics), languages=iter(languages)
    )
    assert list(selected) == expected


def test_filtered_sequence_preserves_matching_occurrences():
    english = Edition("weekly", "en", ("ink",))
    french = Edition("weekly", "fr", ("ink",))
    annual = Edition("annual", "fr", ("ink",))
    excluded = Edition("weekly", "de", ("ink",))
    feed = [english, french, excluded, english, annual]

    selected = select_editions(
        iter(feed), topics=iter(["ink"]), languages=iter(["fr", "en"])
    )

    assert len(selected) == 4
    assert selected[1] == french
    assert list(selected) == [english, french, english, annual]
