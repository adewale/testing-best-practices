"""Try a loader-failure fallback in a temporary copy of the declared search page."""

import asyncio
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory

from search_load import main as replay


def run(source, message):
    with TemporaryDirectory() as scratch:
        root = Path(scratch)
        (root / "static").mkdir()
        shutil.copyfile(source / "app.yaml", root / "app.yaml")
        html = (source / "static/search.html").read_text()
        prefix, opening, remainder = html.partition('<script type="text/javascript">')
        original_js, closing, suffix = remainder.partition("</script>")
        if not opening or not closing:
            raise ValueError("Inline search startup script is missing")
        guarded_js = (
            '\nif (typeof window.google === "undefined") {\n'
            '  document.getElementById("cse").textContent = ' + json.dumps(message) + ';\n'
            '} else {\n' + original_js + '\n}\n'
        )
        (root / "static/search.html").write_text(prefix + opening + guarded_js + closing + suffix)
        return asyncio.run(replay(root))


if __name__ == "__main__":
    sys.exit(run(Path(sys.argv[1]), sys.argv[2]))
