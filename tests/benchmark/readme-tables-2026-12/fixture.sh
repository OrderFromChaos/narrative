#!/usr/bin/env bash
# The new_run.sh and the measure.sh of tests/experiment/cleanup/run_fixture.py, for one task of the re-run.
#
# Usage:
#   fixture.sh new TASK DEST       copy TASK.md (and fixture/ for P1 to P20) to DEST, as one git commit
#   fixture.sh measure TASK DEST   print the measurements of DEST as one JSON line
#
# TASK is P1 to P20 of tests/benchmark/round10/tasks, or v5 for tests/validation/v5_billing_reconcile.
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
action=$1
task=$2
dest=$3

case $action in
new)
    mkdir -p "$dest"
    if [ "$task" = v5 ]; then
        cp "$repo/tests/validation/v5_billing_reconcile/TASK.md" "$dest/"
    else
        cp "$repo/tests/benchmark/round10/tasks/$task/TASK.md" "$dest/"
        cp -r "$repo/tests/benchmark/round10/tasks/$task/fixture" "$dest/"
    fi
    git -C "$dest" init -q
    git -C "$dest" add -A
    git -C "$dest" -c user.name=narrative-eval -c user.email=narrative-eval@example.invalid commit -qm base
    ;;
measure)
    if [ "$task" = v5 ]; then
        python3 "$here/v5_measure.py" "$dest"
    else
        python3 "$here/comment_measure.py" "$task" "$dest"
    fi
    ;;
*)
    echo "fixture.sh: give new or measure, not $action" >&2
    exit 2
    ;;
esac
