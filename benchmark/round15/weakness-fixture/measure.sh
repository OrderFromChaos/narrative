#!/usr/bin/env bash
# Print the Weaknesses section of the reviewed proposal.md, and the words of the page before and after the review.
#
# Usage:  measure.sh RUN_DIR
set -uo pipefail

run=${1:?usage: measure.sh RUN_DIR}
echo "words: $(git -C "$run" show HEAD:proposal.md | wc -w) -> $(wc -w < "$run/proposal.md")"
sed -n '/^## Weaknesses/,/^## /p' "$run/proposal.md"
