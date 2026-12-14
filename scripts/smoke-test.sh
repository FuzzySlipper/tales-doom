#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [[ -d "$ROOT_DIR/.tales/rusty-tales/src/RustyTales.Cli" ]]; then
  TALES_ROOT="$ROOT_DIR/.tales/rusty-tales"
else
  TALES_ROOT="$ROOT_DIR/../rusty-tales"
fi
TALES_CLI="$TALES_ROOT/src/RustyTales.Cli"
GOLDEN_MAIN="$ROOT_DIR/tests/golden/e1m1-foundation.golden.txt"
GOLDEN_M3="$ROOT_DIR/tests/golden/e1m1-m3-combat-hazards.golden.txt"
SAVE_FILE="$(mktemp --suffix=.save.json)"
TMP_OUT="$(mktemp)"
TMP_M3="$(mktemp)"
LOAD_SCRIPT="$(mktemp --suffix=.txt)"
trap 'rm -f "$SAVE_FILE" "$TMP_OUT" "$TMP_M3" "$LOAD_SCRIPT"' EXIT

echo "1/5 Validating modules (doom-rules, doom-art, doom-e1m1)..."
dotnet run --no-build --project "$TALES_CLI" -- module validate "$ROOT_DIR/modules/doom-rules"
dotnet run --no-build --project "$TALES_CLI" -- module validate "$ROOT_DIR/modules/doom-art"
dotnet run --no-build --project "$TALES_CLI" -- module validate "$ROOT_DIR/modules/doom-e1m1"

echo "2/5 Checking campaign graph..."
dotnet run --no-build --project "$TALES_CLI" -- module graph "$ROOT_DIR/modules/doom-e1m1" --json >/dev/null

echo "3/5 Running deterministic E1M1 start-to-exit playtest + save..."
dotnet run --no-build --project "$TALES_CLI" -- play \
  --campaign "$ROOT_DIR/modules/doom-e1m1" \
  --modules "$ROOT_DIR/modules" \
  --modules "$ROOT_DIR/../rusty-tales/modules" \
  --seed 1 \
  --script "$ROOT_DIR/tests/smoke.txt" \
  --save "$SAVE_FILE" \
  --fail-on-refusal > "$TMP_OUT"

if [[ "${UPDATE_GOLDEN:-0}" == "1" || ! -f "$GOLDEN_MAIN" ]]; then
  mkdir -p "$(dirname "$GOLDEN_MAIN")"
  cp "$TMP_OUT" "$GOLDEN_MAIN"
  echo "Updated golden transcript: $GOLDEN_MAIN"
else
  diff -u "$GOLDEN_MAIN" "$TMP_OUT"
  echo "Golden transcript matched: $GOLDEN_MAIN"
fi

echo "4/5 Running deterministic M3 barrel blast, armor-split & on_stay nukage parity check..."
dotnet run --no-build --project "$TALES_CLI" -- play \
  --campaign "$ROOT_DIR/modules/doom-e1m1" \
  --modules "$ROOT_DIR/modules" \
  --modules "$ROOT_DIR/../rusty-tales/modules" \
  --seed 7 \
  --script "$ROOT_DIR/tests/m3-combat-hazards.txt" \
  --fail-on-refusal > "$TMP_M3"

if [[ "${UPDATE_GOLDEN:-0}" == "1" || ! -f "$GOLDEN_M3" ]]; then
  cp "$TMP_M3" "$GOLDEN_M3"
  echo "Updated golden transcript: $GOLDEN_M3"
else
  diff -u "$GOLDEN_M3" "$TMP_M3"
  echo "Golden transcript matched: $GOLDEN_M3"
fi

echo "5/5 Verifying save/load round-trip..."
printf "pose\ntallies\nstatus\n" > "$LOAD_SCRIPT"
dotnet run --no-build --project "$TALES_CLI" -- play \
  --campaign "$ROOT_DIR/modules/doom-e1m1" \
  --modules "$ROOT_DIR/modules" \
  --modules "$ROOT_DIR/../rusty-tales/modules" \
  --load "$SAVE_FILE" \
  --script "$LOAD_SCRIPT" \
  --fail-on-refusal

echo "ALL CHECKS PASSED."
