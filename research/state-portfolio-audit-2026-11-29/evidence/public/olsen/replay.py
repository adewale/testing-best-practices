"""Run the timeline witness against a pinned Olsen checkout using a Go overlay."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(sys.argv[1]).resolve()
evidence = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as scratch:
    overlay = Path(scratch, "overlay.json")
    overlay.write_text(json.dumps({"Replace": {
        str(root / "internal/explorer/olsen_timeline_audit_test.go"):
        str(evidence / "timeline_test.go")
    }}))
    result = subprocess.run(
        [os.environ.get("GO", "go"), "test", "-mod=readonly", "-overlay", str(overlay),
         "./internal/explorer", "-run", "^TestAuditUnknownYearTimeline$", "-count=1", "-v"],
        cwd=root,
    )
    sys.exit(result.returncode)
