# SQL diagnostic baseline

The TeamCity SQL check still runs Squawk 2.74.0 on every tracked SQL file in each selected branch. The existing PostgreSQL 16 schema and generated dump produce the diagnostics in `sql-baseline.txt`. They are printed in full: these are known findings, not fixes to the schema.

`sql-baseline.py REPORT EXIT_CODE ci/sql-baseline.txt` fails on any new or repeated diagnostic, unexpected output, or analyzer failure. Diagnostics match by file, position, rule, and message. A line-number change can require a deliberate baseline review, even if the underlying finding is unchanged. Removing a finding does not fail the build; the number of resolved findings is reported. Do not update the baseline merely to make a build green: review each new finding and fix the SQL or explain an intentional exception.

`bash ci/sql-check.sh --tree-baseline` runs the same check when `squawk` 2.74.0 and Python 3 are on PATH. The unmodified `--tree` mode continues to fail on all Squawk findings. Baselines describe known debt, not a clean schema or proof that a migration is safe.

TeamCity invokes `ci/sql-teamcity.sh` when that file exists in the checked-out branch. For older branches without it, the existing Squawk step still runs and reports its findings without baseline comparison. This keeps SQL analysis enabled across branches during rollout.
