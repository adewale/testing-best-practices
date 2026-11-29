import sqlite3
from contextlib import closing
from unittest.mock import Mock, call

from search import SQL, search


def test_query_arguments(record_property):
    db = Mock()
    db.execute.return_value = [("Lake Como",)]
    assert search(db, "Lake", 1) == ["Lake Como"]
    record_property("tbp_observed", "1")
    assert db.execute.call_args == call(SQL, ("%Lake%", 1))


def test_real_search_checks_membership_only():
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE articles (title TEXT, score REAL)")
        db.executemany(
            "INSERT INTO articles VALUES (?, ?)", [("Lake Erie", 2), ("Lake Como", 8)]
        )
        assert set(search(db, "Lake")) == {"Lake Erie", "Lake Como"}
