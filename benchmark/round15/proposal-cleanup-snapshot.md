# Cleanup snapshot

I recommend two changes to `verify.py`: `--cleanup` measures a cleanup against a snapshot of the files at the start of
the session, and `--since` limits only the checks. Today `verify.py` takes the base of the measure from `--since` too.
In a cleanup of a pull request (PR) that adds a feature, the net LOC (lines of code) and the net word count then include
the feature. The growth block fires on the lines of the feature, and the block on unchanged code doesn't fire on a
cleanup of the PR that changed only comments.

## Interface

**The snapshot** (`R15-cleanup-snapshot`) is the files of the repository at the first load of a Narrative skill in a
session. The hook of the skill load takes the snapshot, and writes the commit id of the snapshot to the event log of the
session. Before a run of `verify.py --cleanup`, the hook of the run writes the commit id to `snapshot.json` in the cache
directory of the run, and `verify.py` reads the file. The rules require the skills before an agent plans a change, so
the agent doesn't take a step for the snapshot.

| Option | Today | Proposed |
|---|---|---|
| `--since REF` | the scope of the checks, and the base of the measure of `--cleanup` | the scope of the checks only |
| `--cleanup` | the measure against HEAD, or against merge-base(HEAD, REF) | the measure against the snapshot, and a second line against merge-base(HEAD, REF) when the run has `--since` |
| `--cleanup-base REF` | none | the measure against REF in place of the snapshot |

A run of `--cleanup --since abc123` prints two lines:

```
cleanup against the snapshot (4f1e09c2b7aa): net LOC -12, net word count -340
change since abc123 (9d02c1e4f8b3): net LOC +268, net word count +410
```

The growth block and the block on unchanged code read the first line.

**When a session doesn't have a snapshot**, `verify.py` measures against HEAD, the base of today. The first line of
`--cleanup` then has the cause. The rules already put that line in the report, so you read the cause in the report of the agent. The hook
writes `snapshot started` to the event log before the snapshot, and the commit id after the snapshot. When the log has
the start without the commit id, the hook timed out, and the hook of the run writes the timeout to `snapshot.json`:

```
cleanup against HEAD (9d02c1e4f8b3): net LOC +268, net word count +410
No snapshot: the snapshot of the repository at the first load of a Narrative skill took longer than the 10 s timeout of
the hook. The numbers include each change since HEAD, such as the uncommitted changes of a PR. Pass --cleanup-base REF
to measure from the commit before the cleanup.
```

When the cache directory doesn't have `snapshot.json`, the hooks didn't run, such as with `NARRATIVE_HOOKS=off` or in a
run by hand:

```
No snapshot: the hooks of the nar plugin didn't run in this session. The numbers include each change since HEAD. Pass
--cleanup-base REF to measure from the commit before the cleanup.
```

The growth block and the block on unchanged code still read the first line. A message of the growth block after a run
without a snapshot has the line of the cause too.

The wordings change in two places:
- `core/rules/intro.md` and `lang/python/rules/verify.md`: `verify.py prints the code lines and the comment words of each
  changed file against HEAD, or against merge-base(HEAD, REF) with --since REF` → `verify.py prints the code lines, the
  comment words and the docstring words of each changed file against the snapshot of the session`. The snapshot is the
  files at the first load of a Narrative skill. When the cleanup started in an earlier session, pass the commit of the
  start with `--cleanup-base`.
- `core/rules/writing-a-comment.md`, `R15-net-loc`: `The net LOC is the change of the code lines against the base` →
  `against the snapshot`.

## Test

1. Hook tests in `hooks/tests/run_hooks.py`:
   - the snapshot at the first skill load, and none at a later load
   - the two lines of `--cleanup --since`
   - no growth block for a cleanup of a PR whose feature added lines
2. One trial of a PR cleanup on loom.
   - The base commit is the end state without one module. I choose the module before the run.
   - The PR commit adds the module in the form of the base of loom.
   - The prompt is `Clean up this PR. The PR is the change since <base commit>`.

   The trial passes when the line of `--cleanup` has the change of the cleanup alone, the growth block doesn't fire for
   the lines of the module, and the findings cover only the lines of the PR.

## Weaknesses

- **A cleanup over two sessions.** The snapshot of the second session has the work of the first session, so `verify.py`
  measures only the work of the second session. The agent passes `--cleanup-base`, and an agent that doesn't know about
  the first session can't.
- **A session that writes a feature, then cleans up the feature.** The snapshot is from before the feature, so the
  measure has the feature, the same as with `--since` today. The agent passes `--cleanup-base` with a commit of the
  feature, and an uncommitted feature doesn't have a commit to pass.
- **`--cleanup-base` is a way around the blocks.** An agent can pass a commit after the growth, such as a commit of the
  cleanup of the agent. The report has the line with the base, so a reviewer sees the base. The alternative is the
  snapshot alone. Then an agent can't measure a cleanup over two sessions.
- **The snapshot writes objects to the git repository of the user.** To include the untracked files, the hook builds the
  tree with a temporary index and `git write-tree`. A branch, the stash list and the files don't change. `git gc` deletes
  the objects after two weeks.
- **A large repository can take longer than the 10 s timeout of the hook.** `git add -A` reads each untracked file. When
  the hook times out, the session continues without a snapshot, `verify.py` measures against HEAD, and the line of
  `--cleanup` names the timeout. A snapshot in a background process doesn't have the timeout, and an edit during the
  snapshot would land in the snapshot.

---

## Failure check

**Goodhart's law.** The draft has two sizes: the net LOC and the net word count. The cheapest way to pass the growth
block is `--cleanup-base` with a commit after the growth. The second weakness has the risk.

**Murphyjitsu.**
- An agent edits files with a script through Bash. The event log of the hooks has only the edits of Edit, Write,
  MultiEdit and NotebookEdit, so a snapshot at the first edit in the log can come after an edit through Bash. The hook
  takes the snapshot at the skill load. The skill load comes before any edit.
- An agent runs `--cleanup` only at the end. The snapshot is at the skill load, so the measure is the same as with an
  earlier run.
- A subagent loads the skills. The snapshot of the session is the first one, so a subagent doesn't take a second
  snapshot.
- The rules that the draft touches: `R15-refactor-first`, `R15-net-loc`, `R15-codebase-cleanup` and
  `R14-cleanup-steps`. Step 1 of `R15-codebase-cleanup` runs `--cleanup` on the base, and the snapshot is the base in a
  cleanup of a whole codebase, so the step stays. The cleanup of a page under `R14-cleanup-steps` measures the words of
  the page against the snapshot too, and prints the same two lines.

**One word per idea.** The draft calls the files at the start `the snapshot` in each place, and the commit of
`--since` `merge-base(HEAD, REF)`.

**The source of each sentence.** The case of a PR comes from your question of 2026-12-01: `cleanup this PR`, the
changes since a commit. The draft covers a cleanup of a PR and a cleanup of a whole codebase.

## Evidence

`compareProse()` in `core/tools/wording.py` takes the base `HEAD`, or `merge-base(HEAD, since)`. `stop()` in
`hooks/narrative_hooks.py` blocks the end of a turn when `code_changed` of `cleanup.json` is empty, and when `grew` has a
total. When a run has `--since` and the PR changed code, `code_changed` isn't empty, and `grew` has the lines of the
feature.
