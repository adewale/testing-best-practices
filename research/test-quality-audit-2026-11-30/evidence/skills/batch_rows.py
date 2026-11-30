"""Run the published batch example's final SQL assertion against four row fixtures."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sqlite3


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("checkout", type=Path)
parser.add_argument("case", choices=("baseline", "fault", "allowed", "control"))
args = parser.parse_args()

guide = args.checkout / "skills/cloudflare/references/do-storage/testing.md"
section = guide.read_text().split("## Testing Alarms\n", 1)[1].split("\n## ", 1)[0]
submitted = re.findall(r'instance\.addItem\("([^"]+)"\)', section)
first, second = submitted
query = re.search(r'"(SELECT [^"]+ FROM processed_items)"', section).group(1)
expected_count = int(re.search(r'expect\(count\)\.toBe\((\d+)\)', section).group(1))
fixtures = {
    "baseline": [first, second],
    "fault": [first, first],
    "allowed": [second, first],
    "control": [first],
}
with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE processed_items (item TEXT, timestamp INTEGER)")
    db.executemany(
        "INSERT INTO processed_items VALUES (?, ?)",
        [(item, i) for i, item in enumerate(fixtures[args.case])],
    )
    count = db.execute(query).fetchone()[0]
    stored = [item for (item,) in db.execute("SELECT item FROM processed_items")]

accepted = count == expected_count
print(json.dumps({
    "case": args.case, "sqlite": sqlite3.sqlite_version, "query": query,
    "submitted": submitted, "stored": stored, "expected_count": expected_count,
    "count": count, "published_assertion_passed": accepted,
    "submitted_items_preserved": Counter(stored) == Counter(submitted),
}))
raise SystemExit(0 if accepted else 1)
