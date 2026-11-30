#!/bin/sh
set -eu

if [ "$#" -ne 1 ]; then
    echo "Usage: sh replay.sh /path/to/pinned/rogue_planet" >&2
    exit 2
fi

source_dir=$(cd "$1" && pwd)
evidence_dir=$(CDPATH= cd "$(dirname "$0")" && pwd)
work_dir=$(mktemp -d "${TMPDIR:-/tmp}/rogue-planet-state.XXXXXXXX")
trap 'rm -rf -- "$work_dir"' EXIT
cp -R "$source_dir/cmd" "$source_dir/pkg" "$source_dir/internal" "$source_dir/go.mod" "$source_dir/go.sum" "$work_dir/"
cp "$evidence_dir/state_audit_test.go" "$work_dir/cmd/rp/"
cd "$work_dir"

export GOTOOLCHAIN=local GOPROXY=off GOSUMDB=off GOWORK=off CGO_ENABLED=1
go_bin=${ROGUE_GO:-go}
"$go_bin" version
"$go_bin" test -mod=readonly -p 2 -count=1 -v -run '^(TestFetchFeed_PartialEntryStorageFailure|TestGenerateToFile)$' ./pkg/fetcher ./pkg/generator
"$go_bin" test -mod=readonly -p 2 -count=1 -v -run '^(TestAuditFeedRetry|TestAuditPublication)$' ./cmd/rp
