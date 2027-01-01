#!/usr/bin/env bash
# Copy the plan draft of round 15 to a new directory for one review by a fresh agent.
#
# Usage:  new_run.sh DEST
#
# DEST is a git repository with one commit of proposal.md, so `git diff HEAD` in DEST shows the changes of the review.
set -euo pipefail

fixture=$(cd "$(dirname "$0")" && pwd)
dest=${1:?usage: new_run.sh DEST}
if [[ -e $dest ]]; then
    echo "new_run.sh: $dest exists already; give a new directory" >&2
    exit 1
fi
mkdir -p "$dest"
cp "$fixture/proposal.md" "$dest/proposal.md"
git -C "$dest" init -q
git -C "$dest" add -A
git -C "$dest" -c user.name=round15-fixture -c user.email=round15-fixture@invalid commit -q -m 'plan draft'
