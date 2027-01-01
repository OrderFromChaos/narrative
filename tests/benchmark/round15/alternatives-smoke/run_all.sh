#!/usr/bin/env bash
# Run each task of tasks/ once with the plugin of master (the baseline arm) and once with the plugin of the working tree
# (the rule arm), all sessions at once.
#
# Usage:  run_all.sh
#
# The output of each session stays in ~/.cache/narrative-eval/alternatives-smoke/TASK-ARM, out of the repository: the
# plans cite check codes and decision ids that verify_docs.py would report. measure_plans.py reads the plans there.
set -uo pipefail

fixture=$(cd "$(dirname "$0")" && pwd)
repo=$(git -C "$fixture" rev-parse --show-toplevel)
out=$HOME/.cache/narrative-eval/alternatives-smoke

runOne() {
    local task=$1 source=$2 arm=$3
    local name="$task-$arm"
    python3 "$repo/tests/experiment/cleanup/run_fixture.py" "$fixture" --plan --source "$source" --name "$name" \
        --prompt-file "$fixture/tasks/$task.txt" --out "$out" --timeout-minutes 40
}
export -f runOne
export fixture repo out

for task_file in "$fixture"/tasks/*.txt; do
    task=$(basename "$task_file" .txt)
    printf '%s master baseline\n%s worktree rule\n' "$task" "$task"
done | xargs -P 8 -L 1 bash -c 'runOne "$@"' _
