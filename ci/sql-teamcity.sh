#!/usr/bin/env bash
# Analyze every tracked SQL file in the pinned container, then compare the
# diagnostics with the reviewed baseline. Unexpected errors fail the build.
set -euo pipefail
cd "$(dirname "$0")/.."
report=$(mktemp)
errors=$(mktemp)
trap 'rm -f "$report" "$errors"' EXIT
image=ghcr.io/sbdchd/squawk:2.74.0
if ! git ls-files -- "*.sql" | grep -q .; then echo "No tracked SQL files" >&2; exit 2; fi
set +e
{ git ls-files -z -- '*.sql' |
  tar --null -T - -cf - |
  docker run --rm -i --entrypoint sh "$image" -ec '
    mkdir /tmp/sql
    cd /tmp/sql
    tar -xf -
    find . -name "*.sql" -exec squawk --pg-version=16.0 --assume-in-transaction --reporter=gcc {} +
  ' > "$report"; } 2> "$errors"
squawk_exit=$?
set -e
if [ -s "$errors" ]; then cat "$errors" >&2; echo 'Analyzer pipeline wrote to stderr; failing closed.' >&2; exit 2; fi
python3 ci/sql-baseline.py "$report" "$squawk_exit" ci/sql-baseline.txt
