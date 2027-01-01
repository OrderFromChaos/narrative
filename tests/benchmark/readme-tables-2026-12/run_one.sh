#!/usr/bin/env bash
# Run one session of the re-run with run_fixture.py, and print the measurements.
#
# Usage:
#   run_one.sh TASK ARM [K]
#
# TASK is P1 to P20 or v5. ARM is nar, for the nar plugin of master, or none, for a session without a plugin. K numbers
# the V5 sessions of one arm. The session's folder is ~/.cache/narrative-eval/cleanup/readme-TASK-ARM[-K].
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
task=$1
arm=$2
name="readme-$task-$arm${3:+-$3}"
case $task in
P10 | P20) prompt="$here/prompts/$task-$arm.txt" ;;
v5) prompt="$here/prompts/v5-$arm.txt" ;;
*) prompt="$here/prompts/new-$arm.txt" ;;
esac
source=$([ "$arm" = nar ] && echo master || echo none)
exec python3 "$repo/tests/experiment/cleanup/run_fixture.py" "$HOME/.cache/narrative-eval/readme-tables/fixtures/$task" \
    --source "$source" --name "$name" --prompt-file "$prompt" --timeout-minutes 60 "${@:4}"
