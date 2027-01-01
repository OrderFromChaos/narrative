# Triage check

In a cleanup, step 2 of **Cleaning up comments** has the agent write a triage file before the agent changes a comment: a
file outside the repository with one line for each fact of each comment and docstring, the verdict `cut` or `keep`, and
the reason. The findings of `verify.py` are a separate output. I recommend a fixed form for the lines of the triage
file, and a check in `verify.py --cleanup` that each keep line has a kind and each cut line has a place. In the loom
runs `keep-bar` and `dead-code`, a keep line didn't have a kind in about 50% and 24% of the keeps. The subagents of
`dead-code` kept the cadence table of `loom/recurring.py` and the restated docstrings of `pullAhead()` and
`delayToNow()`, and the end state cuts the three.

## Wording

**A triage line in a fixed form** (`R15-triage-form`). The first paragraph of step 2 of **Cleaning up comments** in
`core/rules/writing-a-comment.md` becomes:

> **Judge each fact in a triage file.** Before you change the wording of a comment, write one line for each fact of each
> comment and docstring that is left. Write the lines in a file outside the repository. Separate the fields of a line
> with a tab: the file and the line, `cut` or `keep`, the reason, and the fact. Pass each triage file to `verify.py
> --cleanup` with `--triage`. (R15-triage-file, R15-triage-form)

The reasons of step 2 don't change: a place or an item of **Never** for a cut, and a kind for a keep.

**The check.** `verify.py --cleanup --triage FILE` reads each line of each triage file, and prints a finding for each of
these lines:

- a line without four fields, or with a verdict other than `cut` and `keep`
- a keep whose reason doesn't start with a kind of the list below
- a cut whose reason doesn't have a name in backticks, `the name`, `the type`, `the next lines`, `the language`, or an
  item of **Never**

The kinds are the four kinds of **Comment kinds**, the items of **A body earns its place** in the docstring rules, a
`Raises:` entry, and the summary and the usage example of NAR009:

| Kind | Rule |
|---|---|
| `Source`, `Fence`, `Decoding aid`, `Marker` | **Comment kinds** |
| `ordering`, `unit`, `nullability`, `provenance`, `failure case`, `sample`, `outside constraint`, `caller guarantee` | **A body earns its place** |
| `Raises` | `NAR004` |
| `module summary`, `usage example` | `NAR009` |

## Test

I recommend one loom run with the check, scored against `dead-code`: the share of keep lines with a kind, the words of
each kind of comment, and the refactors of the blind grade. Each run had five subagents for the comments, so each
subagent passes one triage file.

## Weaknesses

- **A false reason passes the check.** An agent can write `Source` on the keep of an illustration, such as `(dishes: a
  pile of copies shows how far behind you are)` in `loom/recurring.py`. Then the line has the kind, and a reader of the
  triage file sees the illustration beside the word `Source`.
- **A true fact can be outside each kind of the list.** In `dead-code`, `placement is greedy` on `loom/scheduler.py` was
  kept as a property of the design, and the list doesn't have such a kind. The agent then names the closest kind, or
  leaves the finding with a reason. A finding left with a reason is allowed for each check.
- **A reviewer subagent is the alternative.** A subagent with a fresh context reads each keep line beside the code, and
  checks the reason. The subagent judges the truth of the reason, and costs one more agent for each run.

---

## Evidence

I counted the keep lines of the triage files of the two runs, and took a line as a line with a kind when the reason has
a word of the table, such as `Fence` or `unit`. The count is rough: `keep: mode semantics` in `keep-bar` counts as a
line without a kind.

| Run | Keep lines | Without a kind |
|---|---:|---:|
| `keep-bar` | 209 | 105 |
| `dead-code` | 321 | 78 |

The lines of `keep-bar` have the form `file:line keep: reason`, and the lines of `dead-code` have the form `file:line |
keep | reason`. Each subagent picked a form, so a check can't read the files of the runs without a fixed form.
