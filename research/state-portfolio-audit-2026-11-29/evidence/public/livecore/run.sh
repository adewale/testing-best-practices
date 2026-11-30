#!/usr/bin/env bash
set -euo pipefail

source_root=$(realpath "${1:?pass the pinned livecore checkout directory}")
evidence_dir=$(realpath "$(dirname "$0")")
scratch_dir=$(mktemp -d)
trap 'rm -f "$scratch_dir/overlay.json" && rmdir "$scratch_dir"' EXIT

python3 - "$source_root" "$evidence_dir" "$scratch_dir/overlay.json" <<'PY'
import json
from pathlib import Path
import sys

source, evidence, overlay = map(Path, sys.argv[1:])
target = source / "internal/elfcore/state_publication_test.go"
witness = evidence / "publication_test.go"
overlay.write_text(json.dumps({"Replace": {str(target): str(witness)}}))
PY

cd "$source_root"
GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off "${GO:-go}" test -mod=readonly \
  -count=1 -overlay="$scratch_dir/overlay.json" \
  -run 'Test(InitialCoreIsReadable|PreserveCompletedCoreOnWriteFailure)$' \
  -v ./internal/elfcore
