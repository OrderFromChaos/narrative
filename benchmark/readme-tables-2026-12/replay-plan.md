# Replay baseline plan

A plan for a no-skill column and a `/narrative` column on today's model and real prompts. The columns would replace the
published no-skill column of the README comment table: 2,962 blocks from the user's sessions before 2026-10-01, on
older models. The user's past prompts run again on the repository as it was when each session started, once without a
plugin and once with the `nar` plugin of master.

## Summary

- **Recommendation:** run a pilot of 10 prompts in 2 arms (20 sessions), check how many replay cleanly, and then run
  the rest of the 31 to 53 usable prompts.
- **Status:** planned. The selection counts come from a read-only scan of the transcripts by another session, and
  aren't checked here.
- **Decision for the user:** the pilot, at about $46 to $116 at list rates.

## Steps

1. **Select the sessions.** Keep a top-level session of the transcripts in `~/.claude/projects` when each of these is
   true:
   - Claude edited a `.py` file in the session.
   - The folder of the session is a git repository, or a `.claude/worktrees/<name>` folder of one. A worktree folder
     maps to the main repository, because the user's workflow deletes a worktree after the change moves to main.
   - The repository isn't narrative-python, improved-ai-code-style or narrative-java.
   - The first prompt is a prompt that the user typed (`promptSource` of the transcript), and doesn't name a path
     outside the repository.
   - The user didn't ask in the first prompt for a push, a pull request, a message, or another act outside the
     repository.
2. **Freeze the repository.** The base commit is `git rev-list -1 --before=<session start> --all`. The copy of a run is
   `git archive` of the base commit, unpacked outside the repository with one new commit, so the agent can't see a
   commit after the session start.
3. **Take the prompt.** Use the first prompt of the session, with each absolute path of the original folder replaced
   by the path of the copy, and each `/nar:` command removed. A session whose first `.py` edit is in turn 2 or 3 adds 22
   prompts. Those prompts start at the turn of the edit, and the agent doesn't have the replies of the earlier turns.
4. **Replay in two arms.** Run each prompt through `experiment/cleanup/run_fixture.py` under the isolated login, once
   with `--source none` and once with `--source master`. The plugin arm adds `/nar:python` before the prompt, the
   command the user types for the skill.
5. **Measure.** Count the `#` comment blocks that each run adds against the base commit, with the `RUN::BASE` form of `cycles/review.py`, and compute the rows of the 20-task table and the code lines of the change. A run counts without a run of the code, so a run without a game, a build or the network still counts.

### Workflow of the replay

```mermaid
sequenceDiagram
    participant Me as this session
    participant Store as eval-private store
    participant Run as run_fixture.py
    participant Agent as claude -p session (isolated login)
    participant Score as scoring scripts
    Me->>Store: selected sessions, base commits, prompts
    Me->>Run: one prompt, one arm (none or master)
    Run->>Agent: git archive of the base commit, the prompt
    Agent-->>Run: changed repository, transcript, cost
    Run->>Store: diff, comment blocks of the change, code lines
    Me->>Score: comment_table.py over the private review files
    Score-->>Me: rates and intervals, counts only for the page
```

## Privacy

The prompts, the repositories, the comment blocks and any quoted example stay under
`~/.local/share/narrative/eval-private/replay/`. The page in narrative-python has counts and rates only. The scripts
in narrative-python read the private folder by path and don't contain any prompt text.

## Safety of a replay

The user asked for acts outside the repository in some past prompts, and the session of a replay has the user's real
home folder:
- `gh` is logged in under `~/.config/gh`, so an agent can reach GitHub after a prompt such as `open a PR`. The runs get
  `GH_CONFIG_DIR` set to an empty folder and `GIT_SSH_COMMAND=false`, through the `--env` option of
  `run_fixture.py`. The copy doesn't have a git remote.
- The user named files of the real repository in some past prompts. Step 3 rewrites the path of the original folder, and step 1
  drops a prompt with any other absolute path. `run_fixture.py` adds a sentence to the prompt: `Read and write files only inside this directory`.
  The agent stays in the copy by that sentence alone, and not by a sandbox.

## Cost

| Part | Sessions | List dollars |
|---|---:|---:|
| pilot, 10 prompts | 20 | 46 to 116 |
| 31 prompts that edit `.py` in turn 1 | 62 | 143 to 358 |
| 53 prompts, with turns 2 and 3 | 106 | 245 to 611 |

The per-session range is the cost of the 20-task run of 2026-12-17 ($1.01 without the plugin and $3.61 with the
plugin at the mean), up to 2.5 times higher for a real repository that the agent reads first.

## Weaknesses

- **One turn only.** A replay doesn't have the user's later corrections, and those corrections changed many of the comments
  of the original sessions.
- **Four repositories.** gtnh-determinism, hci, gtnh-speedrun-analyzer and hierarchy-task have 45 of the 53 prompts,
  so a rate is mostly a rate of those four. The page has an interval from a bootstrap over repositories as well as over prompts.
- **Runs that can't execute.** A run without the game, a build or the network can't test the code, and an agent
  without a test can write a different change.
- **The base commit is approximate.** A session that started with uncommitted changes started from files that the
  base commit doesn't have.
- **A detector's misses.** The new rows count only the flags of each detector. The 20-task table has the same weakness.

## Alternatives

- **The 20-task no-skill column of 2026-12-17**, in place of a replay. Gain: no new sessions, and the column exists
  already (247 blocks). Loss: the 20 tasks are tasks written for the benchmark, and the request is real prompts.
- **The comments of the original sessions as the no-skill column**, in place of a no-plugin replay. Gain: the user's
  corrections are in the comments, and the column doesn't cost a session. Loss: the original sessions ran older
  models, and the request is today's model.

## Negated-verb row

The replay has the negated-verb row of the 20-task table, a spaCy parse of each block. The user ruled out a model judge
of the rule on the positive form of a fact, and kept the spaCy row.

---

## Technical detail

- `run_fixture.py` has `--source none` already, from the 20-task run.
- A selection script in `benchmark/readme-tables-2026-12/` writes `selection.jsonl` (session id, repository, base
  commit, prompt turn) and one prompt file per session to the private folder. A fixture script per session runs
  `git archive` of the base commit into the copy.
- `comment_table.py` reads review files from `reviews/`. For the replay, `comment_table.py` needs a `--reviews` option for the private folder, and a bootstrap over
  repositories.
