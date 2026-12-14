#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TALES_CLI="$ROOT_DIR/../rusty-tales/src/RustyTales.Cli"
GOLDEN="$ROOT_DIR/tests/golden/e1m1-foundation.golden.txt"
SAVE_FILE="$(mktemp --suffix=.save.json)"
TMP_OUT="$(mktemp)"
LOAD_SCRIPT="$(mktemp --suffix=.txt)"
trap 'rm -f "$SAVE_FILE" "$TMP_OUT" "$LOAD_SCRIPT"' EXIT

echo "1/4 Validating modules (doom-rules, doom-art, doom-e1m1)..."
dotnet run --no-build --project "$TALES_CLI" -- module validate "$ROOT_DIR/modules/doom-rules"
dotnet run --no-build --project "$TALES_CLI" -- module validate "$ROOT_DIR/modules/doom-art"
dotnet run --no-build --project "$TALES_CLI" -- module validate "$ROOT_DIR/modules/doom-e1m1"

echo "2/4 Checking campaign graph..."
dotnet run --no-build --project "$TALES_CLI" -- module graph "$ROOT_DIR/modules/doom-e1m1" --json >/dev/null

echo "3/4 Running deterministic E1M1 start-to-exit playtest + save..."
dotnet run --no-build --project "$TALES_CLI" -- play \
  --campaign "$ROOT_DIR/modules/doom-e1m1" \
  --modules "$ROOT_DIR/modules" \
  --modules "$ROOT_DIR/../rusty-tales/modules" \
  --seed 1 \
  --script "$ROOT_DIR/tests/smoke.txt" \
  --save "$SAVE_FILE" \
  --fail-on-refusal > "$TMP_OUT"

if [[ "${UPDATE_GOLDEN:-0}" == "1" || ! -f "$GOLDEN" ]]; then
  mkdir -p "$(dirname "$GOLDEN")"
  cp "$TMP_OUT" "$GOLDEN"
  echo "Updated golden transcript: $GOLDEN"
else
  diff -u "$GOLDEN" "$TMP_OUT"
  echo "Golden transcript matched: $GOLDEN"
fi

echo "4/4 Verifying save/load round-trip..."
printf "pose\ntallies\nstatus\n" > "$LOAD_SCRIPT"
dotnet run --no-build --project "$TALES_CLI" -- play \
  --campaign "$ROOT_DIR/modules/doom-e1m1" \
  --modules "$ROOT_DIR/modules" \
  --modules "$ROOT_DIR/../rusty-tales/modules" \
  --load "$SAVE_FILE" \
  --script "$LOAD_SCRIPT" \
  --fail-on-refusal

echo "ALL CHECKS PASSED."
