#!/usr/bin/env bash
set -euo pipefail

if [ "${1:-}" = --tree ] || [ "${1:-}" = --tree-baseline ]; then
  files=()
  while IFS= read -r -d '' file; do
    files+=("$file")
  done < <(git ls-files -z -- '*.sql')

  if [ "${#files[@]}" -eq 0 ]; then
    echo 'No tracked SQL files in this checkout' >&2
    exit 2
  fi
  if [ "${1:-}" = --tree-baseline ]; then
    report=$(mktemp)
    errors=$(mktemp)
    trap 'rm -f "$report" "$errors"' EXIT
    set +e
    squawk --pg-version=16.0 --assume-in-transaction --reporter=gcc "${files[@]}" > "$report" 2> "$errors"
    result=$?
    set -e
    if [ -s "$errors" ]; then cat "$errors" >&2; echo "Squawk wrote to stderr; failing closed" >&2; exit 2; fi
    python3 ci/sql-baseline.py "$report" "$result" ci/sql-baseline.txt
  else
    squawk --pg-version=18.0 --assume-in-transaction --reporter=gcc "${files[@]}"
  fi
  exit
fi

cd "$(dirname "$0")/.."

if [ "${1:-}" = --docker ]; then
  tar -cf - ci/sql-check.sh ci/requirements-sql.txt services/migrations |
    docker run --rm -i python:3.15-slim sh -ec '
      mkdir /work
      cd /work
      tar -xf -
      pip install -q -r ci/requirements-sql.txt
      bash ci/sql-check.sh
    '
  exit
fi

squawk --pg-version=18.0 --assume-in-transaction --reporter=gcc services/migrations/*.sql
echo 'SQL migration check passed'
