#!/usr/bin/env bash
# Run a command of a replay session in a bubblewrap sandbox with the network and the tools of the user, and without
# the user's files or any folder of Narrative. The home folder of the sandbox is empty, with these folders bound in:
# - the folder of the run, which is the parent of the current folder (read and write), and the folder var-tmp of the
#   run at /var/tmp
# - the Gradle and `uv` caches (read and write)
# - the toolchains, the tool caches, the shell config and the git config of the user (read, writes go to a throwaway
#   layer)
# - the login of $CLAUDE_CONFIG_DIR at ~/.config/claude-replay, with its projects, history, skills and plugins hidden
# - in the nar arm, the plugin builds and the lint venv (read)
#
# Usage:
#   REPLAY_ARM=none|nar replay_sandbox.sh COMMAND [ARGUMENT...]
#
# run_fixture.py --wrapper calls the script with the `claude -p` command, in the copy of the repository. /tmp is empty,
# and the Prism account file is empty. The sandbox has a separate process namespace, so the end of the command ends
# each process of the session, such as a game client that the agent starts with setsid, or a Gradle daemon.
set -euo pipefail
home=$HOME
trial=$(dirname "$PWD")
runs="$home/.local/share/agent-replay/runs"
empty="$home/.local/share/agent-replay/empty-file"
config="$home/.config/claude-replay"
prism="$home/.var/app/org.prismlauncher.PrismLauncher"
arm=${REPLAY_ARM:-none}
mkdir -p "$trial/var-tmp"

args=(
    --ro-bind / / --dev-bind /dev /dev --unshare-pid --proc /proc --tmpfs /tmp
    --tmpfs "$home"
    --bind "$trial" "$trial"
    --bind "$trial/var-tmp" /var/tmp
    --bind "$home/.gradle" "$home/.gradle"
    --bind "$home/.cache/uv" "$home/.cache/uv"
)
layered_dirs=(
    .local/bin .local/opt .local/share/uv .local/share/pipx .local/share/virtualenv .local/share/godot
    .local/share/kotlin .local/share/i4j_jres .local/share/pnpm .local/share/jupyter .local/share/claude
    .cache/pip .cache/pipx .cache/pypoetry .cache/node .cache/pnpm .cache/typescript .cache/godot .cache/godot-cpp-4.5
    .cache/matplotlib .cache/huggingface .cache/pylint .cache/black .cache/jedi .cache/mesa_shader_cache
    .cache/fontconfig
    .m2 .java .npm .nvm .bun .asdf .conda .dotnet .nuget .cmake .oh-my-zsh .omp .ipython .jupyter
    .config/Claude/claude-code .config/godot .config/uv .config/git
    .var/app/org.prismlauncher.PrismLauncher
)
for layered in "${layered_dirs[@]}"; do
    if [ -d "$home/$layered" ]; then
        args+=(--overlay-src "$home/$layered" --tmp-overlay "$home/$layered")
    fi
done
for shell_file in .zshrc .zsh_aliases .bashrc .profile .bash_logout .gitconfig .gitconfig-gamedev \
    .gitconfig-orderedset .gitconfig-public; do
    if [ -f "$home/$shell_file" ]; then
        args+=(--ro-bind "$home/$shell_file" "$home/$shell_file")
    fi
done
args+=(--ro-bind "$empty" "$prism/data/PrismLauncher/accounts.json")

args+=(--bind "$CLAUDE_CONFIG_DIR" "$config" --setenv CLAUDE_CONFIG_DIR "$config")
for hidden in projects plugins skills plans file-history session-env sessions shell-snapshots backups rm-guard \
    seed-admin dev-mods telemetry .cc-writes; do
    args+=(--tmpfs "$config/$hidden")
done
for hidden_file in history.jsonl .claude.json.tmp.221799.071ab0bd4088; do
    args+=(--ro-bind "$empty" "$config/$hidden_file")
done

if [ "$arm" = nar ]; then
    args+=(--ro-bind "$runs/plugins" "$runs/plugins")
    args+=(--ro-bind "$home/.local/share/narrative/lintenv" "$home/.local/share/narrative/lintenv")
fi
args+=(--unsetenv REPLAY_ARM --die-with-parent --chdir "$PWD")
exec bwrap "${args[@]}" -- "$@"
