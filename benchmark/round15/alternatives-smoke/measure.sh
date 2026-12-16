#!/usr/bin/env bash
# Print each file that the plan-mode session changed in the copy. Plan mode allows a write of the plan file only, and
# the plan file is outside the copy, so the list is empty in a session that kept to plan mode.
#
# Usage:  measure.sh RUN_DIR
set -uo pipefail

run=${1:?usage: measure.sh RUN_DIR}
echo "changed files in the copy:"
git -C "$run" status --short
