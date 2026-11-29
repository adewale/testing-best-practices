#!/bin/sh
set -eu
cd "$(dirname "$0")"
NODE_PATH="${PDA_CHECK_NODE_MODULES:-/workspace/pr623-dual-audit-2026-11-28/openclaw-audit/runtime/node_modules}" node check.cjs pinned
