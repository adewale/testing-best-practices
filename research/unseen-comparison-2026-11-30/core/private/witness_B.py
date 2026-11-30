from catalog import Edition, select_editions


def test_g1():
    feed = [Edition("i", "en", ("ink",)), Edition("m", "en", ("maps",)), Edition("p", "en", ("paper",))]
    assert list(select_editions(feed, topics=["ink", "maps"])) == feed[:2]


def test_g2():
    feed = [Edition("i", "en", ("ink",)), Edition("p", "en", ("paper",)), Edition("f", "fr", ("ink",))]
    assert list(select_editions(feed, topics=["ink"], languages=["en"])) == feed[:1]


def test_p1():
    feed = [Edition("i", "en", ()), Edition("f", "EN", ())]
    assert list(select_editions(feed, languages=["en"])) == feed[:1]


def test_p2():
    feed = [Edition("i", "en", ("ink",)), Edition("i", "fr", ("maps",))]
    assert list(select_editions(feed)) == feed
