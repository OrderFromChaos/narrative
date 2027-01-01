#!/usr/bin/env bash
# Run one replay session with run_fixture.py, in the private folder of the replay.
#
# Usage:
#   replay_run.sh SESSION_ID ARM
#
# ARM is nar, for the nar plugin of master, or none. The session's folder is
# ~/.local/share/agent-replay/runs/replay-SESSION8-ARM, where SESSION8 is the first 8 characters of SESSION_ID. The
# session runs in the sandbox of replay_sandbox.sh. The session can't reach GitHub: GH_CONFIG_DIR is an empty folder,
# and git can't use SSH.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
repo=$(cd "$here/../../.." && pwd)
private="$HOME/.local/share/narrative/eval-private/replay"
session=$1
arm=$2
name="replay-${session:0:8}-$arm"
fixture="$private/fixtures/$session"
runs="$HOME/.local/share/agent-replay/runs"
trial="$runs/$name"

mkdir -p "$fixture" "$runs/empty-gh-config"
printf '#!/usr/bin/env bash\nexec python3 "%s/replay_fixture.py" new %s "$1"\n' "$here" "$session" > "$fixture/new_run.sh"
printf '#!/usr/bin/env bash\nexec python3 "%s/replay_fixture.py" measure %s "$1"\n' "$here" "$session" > "$fixture/measure.sh"
chmod +x "$fixture/new_run.sh" "$fixture/measure.sh"
python3 "$here/replay_fixture.py" prompt "$session" "$arm" "$trial/repo" "$private/run-prompts/$name.txt"

source=$([ "$arm" = nar ] && echo master || echo none)
exec python3 "$repo/tests/experiment/cleanup/run_fixture.py" "$fixture" \
    --source "$source" --name "$name" --out "$runs" --prompt-file "$private/run-prompts/$name.txt" \
    --timeout-minutes 60 --wrapper "$here/replay_sandbox.sh" --no-confinement --env SHELL=/usr/bin/zsh \
    --allow-dir "$HOME/.gradle" --allow-dir "$HOME/.cache/uv" --allow-dir "$trial/instance" \
    --env "GH_CONFIG_DIR=$runs/empty-gh-config" --env "REPLAY_ARM=$arm" --env GIT_SSH_COMMAND=false \
    --env "PATH=$HOME/.nvm/versions/node/v24.12.0/bin:$HOME/.local/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin" \
    "${@:3}"
