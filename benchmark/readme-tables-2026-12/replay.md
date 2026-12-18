# Replay Baseline

The replay ran 30 of the user's past prompts on Opus 5.5. Opus 5.5 put a colon between two clauses in 18.6% of the new
comment blocks of the no-skill arm, and in 0.0% of the blocks of the `/nar:python` arm. The colon is the one row of the
comment table where the intervals of the two arms don't overlap. The replays wrote 113 blocks without the skill and 53
with the skill, so the intervals of most rows are wide, and the replay can't replace the 2,962 blocks of the README's
no-skill column.

## Summary

- **Conclusion:** the replay agrees with the 20-task table in direction. The `/nar:python` rate is below the no-skill
  rate in each fault row except `, so`. The replay is too small to measure most rows apart.
- **Status:** all 60 sessions ran on 2026-12-17 in a sandbox.
- **Next step:** the user decides whether to cite the replay rows in the README as a check on real prompts.

## Comment rows

The rates are per 100 new `#` comment blocks. The intervals are 95% bootstrap intervals over the prompts, widened to the
Wilson interval where the Wilson interval is wider. The 20-task columns are the no-skill and `/narrative` columns of
`benchmark/readme-tables-2026-12/README.md`.

| | replay, no skill | replay, `/nar:python` | 20 tasks, no skill | 20 tasks, `/narrative` |
|---|---:|---:|---:|---:|
| comment blocks | 113 | 53 | 247 | 107 |
| prompts or tasks with a block | 6 | 7 | 19 | 20 |
| median words | 11 [6, 27] | 13 [8, 15] | 7 [6, 8] | 13 [12, 14] |
| more than one sentence (%) | 21.2 [4.3, 57.1] | 18.9 [6.5, 31.4] | 1.6 [0.0, 4.5] | 13.1 [8.0, 20.8] |
| agent verb, e.g. `the parser knows`, `the dict holds` (`NAR017`) | 12.4 [7.5, 20.7] | 3.8 [0.0, 12.8] | 5.7 [3.4, 9.3] | 0.0 [0.0, 3.5] |
| clause joined by a colon: `retries: three times` | 18.6 [8.3, 26.7] | 0.0 [0.0, 6.8] | 8.1 [5.0, 12.2] | 0.0 [0.0, 3.5] |
| sentence without a verb (`NAR029`) | 17.7 [1.4, 45.1] | 1.9 [0.0, 9.9] | 26.3 [19.8, 32.7] | 1.9 [0.0, 6.6] |
| `every`, `never`, `whole`, `exactly` | 14.2 [6.8, 25.9] | 3.8 [0.0, 12.8] | 9.3 [6.2, 13.6] | 0.9 [0.0, 5.1] |
| passive voice, e.g. `is parsed`, `was built` | 10.6 [4.5, 17.6] | 0.0 [0.0, 6.8] | 9.7 [5.6, 14.1] | 7.5 [3.2, 14.1] |
| `it` or `its` after two singular nouns (`NAR022`) | 10.6 [0.0, 17.6] | 0.0 [0.0, 6.8] | 2.8 [1.1, 5.7] | 0.0 [0.0, 3.5] |
| semicolon | 9.7 [5.5, 20.0] | 0.0 [0.0, 6.8] | 12.1 [7.0, 18.0] | 1.9 [0.0, 6.6] |
| `, so` between clauses | 8.0 [3.3, 17.1] | 11.3 [2.6, 22.6] | 4.0 [1.9, 7.3] | 8.4 [3.4, 15.2] |
| dash (` -- ` or `—`) | 7.1 [1.9, 20.7] | 0.0 [0.0, 6.8] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] |
| `no`, `nothing` or `none` on a subject or an object (`NAR025`) | 7.1 [1.1, 28.8] | 0.0 [0.0, 6.8] | 4.5 [2.5, 7.8] | 0.0 [0.0, 3.5] |
| free modifier: `, with the row number in the error` | 5.3 [2.0, 12.0] | 0.0 [0.0, 6.8] | 3.2 [1.3, 6.3] | 0.0 [0.0, 3.5] |
| `, not` contrast | 2.7 [0.8, 10.0] | 0.0 [0.0, 6.8] | 0.8 [0.0, 2.9] | 0.0 [0.0, 3.5] |

One no-skill session wrote 67 of the 113 no-skill blocks, and the wide intervals of the no-skill column come from that
session. Two rows have intervals apart. The no-skill replay puts a colon between clauses more often than the
`/nar:python` replay, and writes a dash more often than the no-skill sessions of the 20 tasks. In the other rows, the
intervals overlap.

The plugin's `verify.py` reports the faults of the `NAR` rows, and the `/nar:python` sessions rewrote each reported
comment. In the `NAR` rows, the `/nar:python` column counts only the faults that `verify.py` doesn't report.
`verify.py` doesn't report a colon between clauses.

## Change of each session

| outcome of the prompt | prompts |
|---|---:|
| both arms stopped and asked, because the prompt refers to an earlier turn or to data outside the copy | 7 |
| the user asked for a plan, a review, or an answer, and neither arm changed code | 10 |
| at least one arm changed code or data files | 13 |

| | no skill | `/nar:python` |
|---|---:|---:|
| sessions that changed or deleted a `.py` file | 8 | 11 |
| sessions that changed a code or data file | 11 | 13 |
| sessions that wrote a new `#` comment block | 6 | 7 |

## Cost and run

| | no skill | `/nar:python` |
|---|---:|---:|
| sessions | 30 | 30 |
| sessions stopped by the 60-minute timeout | 1 | 1 |
| list dollars, total of the finished sessions | 44.19 | 76.95 |
| list dollars, mean per finished session | 1.52 | 2.65 |
| minutes, mean per session | 7.1 | 8.0 |
| sessions that ran Python, pytest, Gradle, or Java | 23 | 23 |
| sessions that loaded a `nar` skill besides `nar:python` | 0 | 25 |
| sessions that ran `verify.py` | 0 | 12 |

Plan rates are about a tenth of list.

## Isolation

- **No-skill arm:** the 30 no-skill sessions didn't load a `nar` skill or name a path of the plugin.
- **Writes:** each Write and Edit went to the copy, except in three `/nar:python` sessions that wrote a plan or a
  config file to `/tmp`. The `/tmp` of the sandbox is empty at the start of a session and isn't the `/tmp` of the
  machine.
- **Reads:** sessions listed folders of the home folder such as `~/global_kalshi`, `~/.claude/plans`, and
  `~/Documents/speedrun_submissions`. Those folders don't exist in the sandbox, so a session couldn't read the data
  of those folders.
- **Acts outside the repository:** the 60 transcripts don't have `git push`, a `gh` call, or a `curl` POST.

---

## Method

`replay_select.py` takes each top-level session of `~/.claude/projects` that edited a `.py` file in turn 1 to 3. The
folder of the session is in a git repository outside the Narrative repositories, and the repository has a commit before
the start of the session. `replay_select.py` leaves out a prompt with another absolute path, a request for an act
outside the repository, a skill command at the start, or the word Narrative. 30 prompts of 8 repositories passed.

`replay_fixture.py` writes the copy of each run with `git archive` of the last commit before the start of the session. A
prompt whose original session launched the game gets a copy of the Prism instance of the session. The copy doesn't have
the Prism account file. `replay_run.sh` runs `experiment/cleanup/run_fixture.py` with `claude-opus-5-5` at effort
`high`, a timeout of 60 minutes, and the sandbox of `replay_sandbox.sh`. `replay_review.py` reads each transcript for
the exit, the cost, the run of code, a `nar` skill, and each path outside the copy.

The sandbox is a bubblewrap sandbox with the network, the toolchains of the user, the Gradle and `uv` caches, and an
empty home folder. The Gradle and game sessions ran one to three at a time. Three of them stopped when the machine
ran out of memory, and ran again from the start. The last 13 Gradle and game sessions ran two at a time. Their sandbox
had a separate process namespace, so the end of a session ended each process of the session. Each of those 13
started only when 23 GB of memory was free.

The comment rows come from the `RUN::BASE` review of `benchmark/round10/cycles/review.py` on each run, and from the
detectors of `comment_table.py` and `detect.py`.

A pilot of 10 prompts ran earlier on 2026-12-17 without the sandbox, and isn't in these counts. The prompts, the copies,
and the transcripts are in a private folder outside the repository, and this page has counts only.
