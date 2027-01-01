#!/usr/bin/env bash
# Clone master of this repository to a new directory, for one plan-mode session of run_fixture.py.
#
# Usage:  new_run.sh DEST
#
# Each arm plans on master, so the rule under test is in the plugin of the session and not in the files that the
# session reads.
set -euo pipefail

fixture=$(cd "$(dirname "$0")" && pwd)
dest=${1:?usage: new_run.sh DEST}
if [[ -e $dest ]]; then
    echo "new_run.sh: $dest exists already; give a new directory" >&2
    exit 1
fi
git clone --quiet --branch master --single-branch "$(git -C "$fixture" rev-parse --show-toplevel)" "$dest"
