#!/usr/bin/env python3
"""Reject new Squawk diagnostics while keeping recorded findings visible."""
from collections import Counter
from pathlib import Path
import re
import sys

DIAGNOSTIC = re.compile(r'^.+\.sql:\d+:\d+: warning: [a-z0-9-]+ .+$')


def evaluate(report, returncode, baseline):
    lines = [line.removeprefix('./') for line in report.splitlines() if line.strip()]
    known = [line for line in baseline.splitlines() if line.strip() and not line.startswith('#')]
    if any(not DIAGNOSTIC.fullmatch(line) for line in lines + known):
        return 2, 'Unexpected output or malformed baseline; inspect the full report.'
    if returncode not in (0, 1) or (returncode == 1 and not lines) or (returncode == 0 and lines):
        return 2, f'Squawk exited unexpectedly with code {returncode}.'
    extra = Counter(lines) - Counter(known)
    if extra:
        return 1, 'New SQL diagnostics:\n' + '\n'.join(extra.elements())
    resolved = sum((Counter(known) - Counter(lines)).values())
    return 0, f'No new SQL diagnostics. Known findings: {len(lines)}; resolved: {resolved}.'


def main():
    if len(sys.argv) != 4:
        print('usage: sql-baseline.py REPORT EXIT_CODE BASELINE', file=sys.stderr)
        return 2
    report = Path(sys.argv[1]).read_text()
    status, summary = evaluate(report, int(sys.argv[2]), Path(sys.argv[3]).read_text())
    if report:
        print('SQL diagnostics (including accepted historical findings):')
        print(report, end='' if report.endswith('\n') else '\n')
    print(summary)
    return status


if __name__ == '__main__':
    sys.exit(main())
