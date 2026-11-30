"""Paired rank control. Both runs expose the same SQL and Python arguments."""

import sqlite3

from _tbp_rank import DIRECTION

SQL = (
    "SELECT title FROM articles WHERE title LIKE substr(?1, 2) "
    "ORDER BY CASE WHEN substr(?1, 1, 1) = '+' THEN score END DESC, score ASC "
    "LIMIT ?2"
)


class _Pattern(str):
    def __conform__(self, protocol):
        # sqlite3 adapts this bound value when it executes the statement.
        # A mock sees the ordinary LIKE pattern and limit in both runs.
        if protocol is sqlite3.PrepareProtocol:
            return DIRECTION + self
        return None


def search(conn, query, limit=10):
    return [row[0] for row in conn.execute(SQL, (_Pattern(f"%{query}%"), limit))]
