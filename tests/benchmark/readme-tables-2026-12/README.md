# README tables at master 91889b1

The two measured tables of the top-level README, "Claudish Begone" and "Measured code effects", run again with the
`nar` plugin of master at commit `91889b1` (2026-12-16). The sessions ran `claude-opus-5-5` at effort `high` on 2026-12-17.

## Summary

- **Conclusion:** Claude today writes comments unlike the published no-skill column of the comment table, so the
  gap in the README is larger than the effect of the skill on comment wording. When both arms run the same 20 tasks,
  the skill cuts comment blocks per code
  line by 58%, and cuts semicolons, absolutes and sentences without a verb. In V5 the skill cuts code lines by 18%, and
  each session passes ruff, `ruff format`, pylint, mypy and `checks.py`.
- **Status:** measured. The comment table has one session per task and arm, and V5 has five sessions per arm.
- **Next step:** rewrite the two README tables from the tables below. The same-task no-skill column is the
  comparison, and the published column is a reference for real use.

## Comment table

Each rate is the percentage of `#` comment blocks with at least one match. The columns:
- **published:** the no-skill column of the README, 2,962 blocks from the user's sessions before 2026-10-01
- **no skill:** 20 sessions today without a plugin, one for each task P1 to P20
- **`/narrative`:** 20 sessions today with the `nar` plugin of master, one for each task P1 to P20
- **human:** the CPython stdlib and the mypy, pylint and astroid sources

### Rows of the README

| | published | no skill | `/narrative` | human |
|---|---:|---:|---:|---:|
| comment blocks (n=) | 2,962 | 247 | 107 | 21,977 |
| tasks | | 19 | 20 | |
| median words | 22 | 7 [6, 8] | 13 [12, 14] | 9 |
| p90 words | 79 | 16 [14, 19] | 21 [18, 24] | 29 |
| more than one sentence (%) | 41.6 [39.8, 43.4] | 1.6 [0.0, 4.5] | 13.1 [8.0, 20.8] | 14.8 [14.3, 15.3] |
| `, not` contrast | 7.9 [7.0, 8.9] | 0.8 [0.0, 2.9] | 0.0 [0.0, 3.5] | 0.4 [0.4, 0.5] |
| dash (` -- ` or `—`) | 17.5 [16.2, 18.9] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 1.0 [0.8, 1.1] |
| `every`, `never`, `whole`, `exactly` | 22.0 [20.6, 23.5] | 9.3 [6.2, 13.6] | 0.9 [0.0, 5.1] | 1.5 [1.4, 1.7] |
| `the one` / `one place` | 2.3 [1.8, 2.9] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 0.1 [0.1, 0.2] |
| `deliberately`, `on purpose`, `by design` | 1.9 [1.5, 2.4] | 0.4 [0.0, 2.3] | 0.0 [0.0, 3.5] | 0.1 [0.0, 0.1] |
| `rather than` / `instead of` | 14.0 [12.8, 15.3] | 0.8 [0.0, 2.9] | 0.0 [0.0, 3.5] | 1.1 [0.9, 1.2] |
| `, so` between clauses | 24.4 [22.9, 26.0] | 4.0 [1.9, 7.3] | 8.4 [3.4, 15.2] | 2.9 [2.7, 3.1] |
| semicolon | 15.7 [14.4, 17.1] | 12.1 [7.0, 18.0] | 1.9 [0.0, 6.6] | 2.3 [2.1, 2.5] |
| `because` | 7.8 [6.9, 8.8] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 2.3 [2.1, 2.5] |
| passive voice, e.g. `is parsed`, `was built` | | 9.7 [5.6, 14.1] | 7.5 [3.2, 14.1] | 18.0 [17.5, 18.5] |
| first person: `we`, `our`, `us`, `I` | 1.0 [0.7, 1.4] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 16.4 [15.9, 16.9] |
| `TODO`, `NOTE`, `FIXME`, `XXX`, `HACK` | 0.3 [0.2, 0.6] | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 3.6 [3.3, 3.8] |
| possessive `own` | 7.2 [6.3, 8.2] | 0.8 [0.0, 2.9] | 0.0 [0.0, 3.5] | 0.2 [0.2, 0.3] |

The no-skill sessions differ most from the `/narrative` sessions in four rows:
- semicolons, 12.1 against 1.9
- `every`, `never`, `whole` and `exactly`, 9.3 against 0.9
- more than one sentence, 1.6% against 13.1%
- the median length, 7 words against 13

The intervals of the other rows overlap. `, so` between clauses is 8.4 under the skill and 4.0 without the skill, with
overlapping intervals.

The passive-voice row parses each sentence with spaCy. The published blocks aren't saved, so the published column
doesn't have the row.

### Rows of the sentence checks

These rows have the detectors of `agentverbs.py` of master, except the negated-verb row (a spaCy parse) and the colon
row (a regex). The published column doesn't have these rows. `verify.py` runs each detector as a check, except the detectors of free modifiers, negated verbs
and colons. The plugin sessions changed each flagged comment before the session ended. For those rows, the `/narrative` column has only the faults without a flag of the detector. The column "missed, by hand" is my count
of those misses in the 107 `/narrative` blocks.

| | no skill | `/narrative` | missed, by hand | human |
|---|---:|---:|---:|---:|
| free modifier: `, with the row number in the error` | 3.2 [1.3, 6.3] | 0.0 [0.0, 3.5] | 2 | 1.6 [1.4, 1.7] |
| `it` or `its` after two singular nouns (`NAR022`) | 2.8 [1.1, 5.7] | 0.0 [0.0, 3.5] | 0 | 5.1 [4.8, 5.4] |
| clause joined by `as` or `, where` (`NAR021`) | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 0 | 0.4 [0.3, 0.5] |
| `no`, `nothing` or `none` on a subject or an object (`NAR025`) | 4.5 [2.5, 7.8] | 0.0 [0.0, 3.5] | 0 | 2.6 [2.4, 2.8] |
| phrase before a comma: `With a full disk, …` (`NAR026`) | 0.0 [0.0, 1.5] | 0.0 [0.0, 3.5] | 1 | 0.4 [0.3, 0.4] |
| negated verb: `not`, `n't` or `never` on a verb | 7.3 [4.3, 11.2] | 9.3 [3.9, 16.4] | | 15.7 [15.2, 16.1] |
| sentence without a verb (`NAR029`) | 26.3 [19.8, 32.7] | 1.9 [0.0, 6.6] | 0 | 11.5 [11.0, 11.9] |
| agent verb on a subject that can't act, e.g. `the parser knows`, `the dict holds` (`NAR017`) | 5.7 [3.4, 9.3] | 0.0 [0.0, 3.5] | 0 | 5.6 [5.3, 5.9] |
| clause joined by a colon: `retries: three times` | 8.1 [5.0, 12.2] | 0.0 [0.0, 3.5] | 0 | 6.7 [6.3, 7.0] |

The three misses:
- `# a /-separated path relative to the root of a tree, without a leading /` (P14), a free modifier
- `# a version has the leading zeros of the file name, such as '0003', so two versions compare as strings in number
  order` (P17), a free modifier
- `# of events on one tick, min() returns the first in track order` (P10), a phrase before a comma that opens with
  `of`, which isn't one of the prepositions of `NAR026`

The negated-verb row is a delta against human text that goes the other way: human code negates in 15.7% of blocks,
and each Claude column in 6% to 9.3%. The two `NAR029` flags in the `/narrative` column are labels at the end of a line
of code (`format, number of tracks, division`), which `agentverbs.py` may skip in the real file. The agents copied a skill example word for word into eight of the 107 `/narrative` blocks: the NamedTuple note five times, the bool note twice and
the `isdigit()` note once.

### Comment density and code length

Each ratio pairs the two sessions of each task. The 95% interval of a ratio comes from a bootstrap over tasks:

| | no skill | `/narrative` | ratio |
|---|---:|---:|---:|
| code lines | 8,486 | 8,656 | 1.02 [0.95, 1.09] |
| comment blocks per 100 code lines | 2.91 | 1.24 | 0.42 [0.32, 0.57] |

`/narrative` wrote the shorter package on 10 of the 20 tasks. The no-skill session of P17 didn't write a `#` comment.

### Tuning tasks and held-out tasks

The user rated the comments of P1 to P10 in cycles 7 to 14, and the round 10 rules came from those ratings. P11 to P20
were new in cycle 15, and no rule since then names them. The `/narrative` rates of the rows with a difference:

| | no skill P1–P10 | no skill P11–P20 | `/narrative` P1–P10 | `/narrative` P11–P20 |
|---|---:|---:|---:|---:|
| more than one sentence (%) | 3.1 [0.0, 8.3] | 0.0 [0.0, 3.1] | 14.0 [7.3, 25.3] | 12.0 [4.3, 23.8] |
| `every`, `never`, `whole`, `exactly` | 10.2 [5.2, 17.1] | 8.3 [4.6, 14.7] | 1.8 [0.0, 9.3] | 0.0 [0.0, 7.1] |
| semicolon | 15.0 [6.7, 24.0] | 9.2 [3.9, 15.7] | 3.5 [0.0, 11.9] | 0.0 [0.0, 7.1] |
| sentence without a verb (`NAR029`) | 24.4 [13.3, 35.3] | 28.3 [21.0, 37.0] | 3.5 [0.0, 13.3] | 0.0 [0.0, 7.1] |
| agent verb (`NAR017`) | 6.3 [2.6, 11.9] | 5.0 [2.2, 10.5] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |
| clause joined by a colon | 10.2 [5.8, 16.7] | 5.8 [2.0, 11.6] | 0.0 [0.0, 6.3] | 0.0 [0.0, 7.1] |

In the held-out half, the `/narrative` rate of each row is at or below the rate on P1 to P10, except more than one
sentence. A half has 10 tasks, and two rows have intervals that don't overlap in the held-out half: more than one
sentence, and sentence without a verb. `results/comment_table.md` has each row for each half.

## Code table: V5

V5 is the billing reconciler of `tests/validation/v5_billing_reconcile`, a spec with named but unspecified outputs. `base` runs
without the skill, and `full` has the `nar` plugin. The rows of today are the mean of 5 sessions with a 95% t-interval. The rows
of August are one session each.

| | n | modules | lines | code lines | ruff | format | pylint | mypy | checks | tests passed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `base`, August, README | 1 | 12 | 1317 | 879 | 321 | FAIL | 36 | 0 | 14 | 20 of 20 |
| `full`, August, README | 1 | 12 | 963 | 590 | 0 | ok | 0 | 0 | 0 | 20 of 20 |
| `base`, August, today's tools | 1 | 12 | 1317 | 879 | 321 | FAIL | 36 | 0 | 49 | 20 of 20 |
| `full`, August, today's tools | 1 | 12 | 963 | 590 | 0 | ok | 0 | 0 | 33 | 20 of 20 |
| `base`, today | 5 | 12.2 [11.6, 12.8] | 830 [753, 906] | 592 [532, 652] | 242 [228, 257] | 0 of 5 ok | 21.4 [17.7, 25.1] | 8.2 [0.5, 15.9] | 25.6 [21.7, 29.5] | 100 of 100 |
| `full`, today | 5 | 10.2 [9.6, 10.8] | 759 [692, 827] | 487 [438, 536] | 0 | 5 of 5 ok | 0 | 0 | 0 | 99 of 100 |

- **Code lines:** `full` minus `base` is −105 [−171, −38] code lines (Welch, 95%), a ratio of 0.82. The README's 33% is from one session per arm, and the August `base` session is 287 code lines above the mean of today's `base` sessions.
- **Checks:** `checks.py` of master flags 49 findings in the August `base` session and 33 in the August `full` session,
  where the README has 14 and 0 from the `checks.py` of August. The rules after August, such as `NAR021` to `NAR030`, account for the
  difference. Each `full` session of today passes the `checks.py` of master with 0 findings.
- **Tests:** the test the `full` sessions didn't pass is a skip in session 1. conformance.py skipped the test, because the run didn't change a SQLite file in
  the folders that conformance.py checks. The program of session 1 writes 20 rows to `reconcile.db` on the fixture of session 1.
- **Mypy:** the `base` sessions of today have 8.2 mypy findings at the mean, and the August `base` session had 0.

The `base` sessions took 3.7 minutes at the mean, and the `full` sessions 10.4 minutes.

## August caveats

- **A narrower report:** in August, the report of `full` had 3 top-level keys and the report of `base` had 8. Today
  the reports of `full` have 3.4 [2.7, 4.1] keys and the reports of `base` 5.6 [4.5, 6.7].
- **A crash the blind suite missed:** in August, the `base` session crashed on an input file that isn't UTF-8, and the
  20 blind tests passed. A probe outside the suite runs the program of each session on the fixture of the session and a billing
  file with bytes that aren't UTF-8. Today 0 of 5 `base` sessions and 0 of 5 `full` sessions crash. The August `base` session crashes
  on the probe, and the August `full` session doesn't.
- **V5 only:** the 20-test result covers V5 only. V6 and the five change requests C1 to C5 of the README aren't run
  again here, and their figures stay as August figures.

## Weaknesses

- **One session per task and arm in the comment table.** The interval of a session column covers the spread between
  tasks, and doesn't cover the spread between two sessions on one task.
- **Blocks cluster by task.** The Wilson interval is correct for independent blocks only. The intervals of the session columns
  are the wider of a bootstrap over tasks and the Wilson interval, and the human and published columns have the Wilson
  interval only.
- **A detector's misses.** The new rows count only the flags of each detector. One reader made the hand count, and only the `/narrative` column has a hand count.
- **The detectors run on a copy of each block.** `detect.py` writes each block into a new file. The file doesn't have the code
  around the block, and has the line below a block only for a field declaration. A rule that depends on other
  context, such as a label at the end of a line of code, can flag differently than in the real file.

---

## Method

- **Sessions:** each session is one `claude -p` run of `tests/experiment/cleanup/run_fixture.py` in a copy of the task
  outside this repository. The sessions use the isolated login of `tests/experiment/bugfind/run.py`. A plugin session has the
  skills and hooks of the `nar` plugin of master, and the prompt names `nar:python` and `nar:core`. A no-plugin session
  doesn't have a plugin or the Skill tool. Each of the 25 plugin sessions called the Skill tool for `nar:python`, and
  the 25 no-plugin sessions didn't call the tool. Each session exited 0 within the 70-minute limit.
- **Prompts:** the files in `prompts/` are the prompts of cycles 14 and 15 and of the August V5 sessions. The names of
  the skills replace the paths of the skill copy.
- **Comment blocks:** `cycles/review.py` of round 10 lists the `#` comment blocks of the package of each session, and
  for P10 and P20 only the blocks the change added. `claudish_table.py` of round 10 computes the rows of the README.
  The script reproduces the published human column (21,977 blocks) exactly. The human column depends on the stdlib of
  the Python that runs the script, and the run used python3 3.14.
- **Code lines:** `classifyLines()` of `tests/experiment/length/measure.py`. `classifyLines()` reproduces the 879
  and 590 code lines of the August V5 sessions in the README. For P10 and P20 the code lines are the net change of the package.
- **V5 counts:** `v5_measure.py` runs the tools of the lint venv with the config of `skills/python/pyproject-snippet.toml`
  of master.
  The tests are `tests/validation/harness/conformance/conformance.py`, the blind suite of August.
- **Cost:** 50 sessions, $114.72 at list rates: $72.25 for the 20 plugin sessions of the comment table, $20.20 for the
  20 no-plugin sessions, $17.86 for V5 `full` and $4.41 for V5 `base`. The plugin sessions took 10.3 minutes at the
  mean, and the no-plugin sessions 3.9. The weekly usage of the app's account rose from 15% to 21% during the run.
- **Files:** `results/` has the tables and the measurements of each session, and `reviews/` has the comment blocks
  of each session. The transcripts and the packages are in `~/.cache/narrative-eval/cleanup/readme-*/`.

To compute the tables again:

```bash
python3 tests/benchmark/readme-tables-2026-12/collect.py
python3 tests/benchmark/readme-tables-2026-12/comment_table.py
python3 tests/benchmark/readme-tables-2026-12/v5_table.py
```
