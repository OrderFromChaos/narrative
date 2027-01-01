#!/usr/bin/env bash
# Run the sessions of a queue file, at most JOBS at a time, each under a timeout of 70 minutes.
#
# Usage:
#   run_queue.sh QUEUE JOBS [RUNNER]
#   MIN_FREE_GB=14 START_GAP_S=300 run_queue.sh QUEUE 8 replay_run.sh
#
# Each line of QUEUE has the arguments of RUNNER, run_one.sh by default: `TASK ARM [K]`, or `SESSION_ID ARM` for
# replay_run.sh. Each session logs to ~/.cache/narrative-eval/readme-tables/logs/FIRST-SECOND[-THIRD].log.
#
# A session starts only when MemAvailable of /proc/meminfo is at least MIN_FREE_GB, and START_GAP_S seconds after the
# start of the session before. Measure the peak memory of one session, and set MIN_FREE_GB to that peak plus 10 GB, so
# the user can start other programs during the run. A session that has just started hasn't reached the peak, so the
# queue waits START_GAP_S seconds after each start, while the session reaches a build or a game, before the queue reads
# MemAvailable again. Both are 0 by default.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
logs="$HOME/.cache/narrative-eval/readme-tables/logs"
runner=${3:-run_one.sh}
min_free_kb=$(( ${MIN_FREE_GB:-0} * 1024 * 1024 ))
start_gap_s=${START_GAP_S:-0}
mkdir -p "$logs"

runSession() {
    local name="${1:0:8}-$2${3:+-$3}"
    local status=0
    timeout 70m "$here/$runner" "$@" > "$logs/$name.log" 2>&1 < /dev/null || status=$?
    echo "$(date +%H:%M:%S) $name exit $status"
}

availableKb() {
    awk '/^MemAvailable:/ {print $2}' /proc/meminfo
}

while read -r -a session; do
    [ ${#session[@]} -gt 0 ] || continue
    waiting=0
    while (( $(jobs -rp | wc -l) >= $2 )) || (( $(availableKb) < min_free_kb )); do
        if (( ! waiting )) && (( $(availableKb) < min_free_kb )); then
            echo "$(date +%H:%M:%S) ${session[0]:0:8}-${session[1]} waits for ${MIN_FREE_GB} GB of free memory"
            waiting=1
        fi
        sleep 10
    done
    runSession "${session[@]}" &
    sleep "$start_gap_s"
done < "$1"
wait
