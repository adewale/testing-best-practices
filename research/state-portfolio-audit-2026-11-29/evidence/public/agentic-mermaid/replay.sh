#!/usr/bin/env bash
set -euo pipefail

revision=${3:-a772f35aeede5fd5bf96daf01bf4454348886025}
repository=$(git -C "${1:?supply an agentic-mermaid Git checkout}" rev-parse --show-toplevel)
dependencies=$(realpath "${2:-$repository/node_modules}")
evidence=$(cd -- "$(dirname -- "$0")" && pwd)
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT

git -C "$repository" archive "$revision" -- src shared assets package.json tsconfig.json | tar -x -C "$scratch"
ln -s "$dependencies" "$scratch/node_modules"
cp "$evidence/witness.ts" "$scratch/witness.ts"
printf 'Revision %s\n' "$(git -C "$repository" rev-parse --verify "$revision^{commit}")"
"$dependencies/.bin/esbuild" "$scratch/witness.ts" --bundle --platform=node --format=esm \
  --packages=external --log-level=warning --outfile="$scratch/witness.mjs"
node "$scratch/witness.mjs"
