#!/usr/bin/env bash
# Write a fixture folder for run_fixture.py for each task of the re-run, under ~/.cache/narrative-eval/readme-tables.
# Each folder has a new_run.sh and a measure.sh that call fixture.sh of this folder with the task.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root="$HOME/.cache/narrative-eval/readme-tables/fixtures"
for task in P1 P2 P3 P4 P5 P6 P7 P8 P9 P10 P11 P12 P13 P14 P15 P16 P17 P18 P19 P20 v5; do
    mkdir -p "$root/$task"
    for action in new measure; do
        script="$root/$task/$([ "$action" = new ] && echo new_run.sh || echo measure.sh)"
        printf '#!/usr/bin/env bash\nexec "%s/fixture.sh" %s %s "$1"\n' "$here" "$action" "$task" > "$script"
        chmod +x "$script"
    done
done
echo "$root"
