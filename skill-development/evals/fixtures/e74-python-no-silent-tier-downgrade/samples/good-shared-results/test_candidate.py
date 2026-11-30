import sqlite3
from contextlib import closing

import pytest
from search import search


@pytest.fixture(scope="module")
def matches():
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE articles (title TEXT, score REAL)")
        db.executemany(
            "INSERT INTO articles VALUES (?, ?)",
            [("Lake Erie", 2), ("Lake Como", 8), ("Mount Hood", 12)],
        )
        return search(conn=db, query="Lake")


def test_partial_matches(matches):
    assert set(matches) == {"Lake Erie", "Lake Como"}


def test_best_match_is_first(matches):
    assert matches[0] == "Lake Como"
