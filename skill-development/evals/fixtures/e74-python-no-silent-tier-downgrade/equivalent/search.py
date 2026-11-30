SQL = (
    "select a.title from articles as a "
    "where a.title like ? order by a.score desc limit ?"
)


def search(conn, query, limit=10):
    arguments = (f"%{query}%", limit)
    rows = conn.execute(SQL, arguments)
    return [title for (title,) in rows]
