# Hooks

The plugin also has hooks, and `install.sh` doesn't install the hooks. Apart from the plan-mode checks, the hooks
refuse a tool call only after a session loads one of the skills. After that, these are refused:

- `verify.py` output piped into `grep`, `head`, `tail` or another filter, and `grep -v` over finding codes
- a check run by hand that `verify.py` also runs, such as `ruff check`, `mypy` or `./gradlew spotlessApply`
- the end of a turn with an edit of a source file in that turn and without a `verify.py` run that checks the file
  since the edit, or with the review lists of a run of that turn unread. A run on named files
  counts only for those files, a run on a directory counts for the files below the directory, and a run without a path
  counts for the whole project. A path with a variable or a wildcard of the shell counts for every file. A directory of
  Java files counts also when `verify.py` leaves the directory out because the project lacks a `gradle.properties`. For a
  `.py` or `.java` file, only a run without `--prose-only` counts. The second end of the same turn is allowed, so Claude can still stop to ask you a question

Only the `verify.py`, `checks.py`, `javachecks.py` and `agentverbs.py` of the plugin or of `install.sh` count, so a
script of your project with one of those names, or a `verify.py` in another clone of this repository, is not affected. Claude doesn't need to read a `verify.py` run that
doesn't write review lists, such as a run that ends with exit 2. After a compaction, Claude gets the names of the Narrative skills to load
again. In a checkout of this repository, the hooks refuse only a write of a plan before a load of `nar:proposal`.

In plan mode, Claude gets a note at each prompt to load `nar:proposal` before Claude writes the plan. A write of the
plan file is refused until the session loads `nar:proposal`. A load by the Skill tool or by `/nar:proposal` at the
start of a prompt counts.

To clean up the comments and the code of a package or a codebase, type `/nar:cleanup` and the files or the package. A
lead subagent runs the steps of the cleanup in subagents, so the context of your session stays small. When you ask for a
cleanup in other words, Claude suggests the command, and Claude can't run the command.

After a `verify.py --cleanup` or `--prose-cleanup` run, the hooks also check the cleanup at the end of the turn. A
cleanup of `/nar:cleanup` ends with the lead subagent, and a cleanup in your session ends with the turn. A cleanup also
ends when `HEAD` moves, such as at your commit after a review. A later run starts a new cleanup, measured against the
files at the start of the turn of that run, unless the run gets the `--cleanup-base` that the first run printed.

When Python 3.11 or later isn't on the path as `python3`, `python` or `py -3`, or Git Bash isn't installed on Windows, the
hooks don't refuse a tool call. To turn the hooks off, set the variable `NARRATIVE_HOOKS` to `off`, for example
in `~/.claude/settings.json`:

```json
{
  "env": { "NARRATIVE_HOOKS": "off" }
}
```

The hooks are in `hooks/narrative_hooks.py`, and `python3 tests/hooks/run_hooks.py` tests them.

## Hook options

Each option is a boolean, and each option is on by default. Set an option in `~/.claude/settings.json`, or with
`claude plugin configure nar@narrative`:

```json
{
  "pluginConfigs": { "nar@narrative": { "options": { "plan_proposal": false } } }
}
```

`"all_hooks": false` and `NARRATIVE_HOOKS=off` both turn off all hooks. Each hook then exits before the hook reads the input
or another option. Each other option turns off one group of checks:

| Option | Turns off |
|---|---|
| `plan_proposal` | note and refusal of a plan write in plan mode before a load of `nar:proposal` |
| `verify_output` | refusal of a pipe or a redirect of `verify.py` output, a filter on `verify-output.txt`, and `grep -v` over finding codes |
| `checks_by_hand` | refusal of `checks.py`, `agentverbs.py`, `ruff`, `mypy`, `pylint`, `vermin`, and Gradle checks by hand |
| `turn_end` | refusal of a turn end or a subagent end with an edit after the last `verify.py` run, or with unread review lists or `verify-output.txt` |
| `cleanup` | refusal of a turn end after a `--cleanup` run with the code of the base or without a measurement, the note to suggest `/nar:cleanup`, and the refusal of a second cleanup lead |
| `pr_body` | refusal of `gh pr create` and `gh pr edit` with an unchecked body |
| `compaction_reminder` | note after compaction with the Narrative skills to load again |

When a group is off, the hook still writes the events of the session to the log. A check that you turn on again
mid-session reads the events of the whole session.
