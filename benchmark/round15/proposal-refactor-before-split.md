# Refactor before a split

I recommend one new rule in **Cleaning up comments** of `nar:core`: one agent makes the code changes of step 1 over
the whole scope, runs the tests, and only then splits the work of steps 2 to 5 across subagents. Your decision is to
approve, change or drop the wording. After your approval, I test the rule with one more run of the loom trial and
score the run against `checklist.md`.

## Evidence

In both arms of the loom trial, the agent split the 38 files across five subagents before any code change. Each
subagent got a list of files and a ban on an edit outside the list. The brief of the arm with the rules alone had this
line:

> If a rename or code change would touch another file (a public name used elsewhere), do NOT make it; list it in your
> report as a proposal with the exact old/new names and files.

Seven of the 11 refactors of `checklist.md` change more than one file: `enforcePositiveInt()`,
`InvalidSettingError`, `loadConfig()` at startup, `DidEvent | AckEvent`, `Weekday`, `copy_of` and `written_at`. The
arm with the rules alone made 0 of the 11. The arm with the enforcement made the renames of `vocabulary.py` across the
files before the split, and made 3 of the 11, each a rename of that step. After the split, each agent made one or two
of the changes that the subagents proposed, such as `Task.color` → `Task.category`, and none of the 11.

## Wording

`core/rules/writing-a-comment.md`, after the steps of **Cleaning up comments**. The new decision is
`R15-refactor-before-split`.

> **Make the code changes of step 1 over the whole scope before you split the work.** (R15-refactor-before-split) A
> code change, such as a rename, a new type or a shared function, often changes several files. Take step 1 with one
> agent, over each file in the scope, and run the tests. Then you may split steps 2 to 5 across subagents. A subagent
> with a list of files can't make a change outside the list:
> - `credit_for` → `credits_invoice` changes `invoices.py`, `credit_notes.py` and `export.py`
> - a `RefundError` split from `BillingError` changes the module of the errors and each `except BillingError`

## Before and after on loom

| | Before | After the rule |
|---|---|---|
| Order of the work | the agent splits the files, and each subagent takes the steps 1 to 5 in its files | the agent reads each comment of the 38 files, makes the code changes, runs the tests, then splits steps 2 to 5 |
| Brief of a subagent | a ban on an edit outside the list, and a cross-file change as a proposal | the code changes are made, so the subagent judges and rewords the comments of its files |
| Refactors in reach | 4 of 11, each in one file | 11 of 11 |

## Weaknesses

- **One context for the whole scope.** Step 1 on loom means a read of about 8,000 words of comments beside the code
  in one agent. When a codebase has several hundred files, one agent can run out of context before the step ends. I
  haven't written a step for a large scope.
- **The rule doesn't fix refactor 1.** `_TemplateClock` with `_Rhythm` is in one file, and both agents reworded the
  docstring in place of a class. An agent that follows the new rule can still miss refactor 1.
- **One test run.** I run the trial once, so I can't tell the effect of the rule from the variance between sessions.
  A second run costs about $12 at API rates and 14 minutes.

In the alternative, each subagent lists the code changes for the files of the subagent, and the main agent makes the
changes of each list before steps 2 to 5. The two arms had that pattern for a change that crossed files, and the
lists led to one or two renames in each arm, none of them one of the 11 refactors.

## Test run

The run `split-rule` of `runs.md` had the rule in the plugin of the run. The main agent made the code changes over the
38 files, and gave only the tests to one subagent. A grader with a fresh context scored 5 of 11 refactors made or
proposed, against 3 of 11 in `enforced` and 0 of 11 in `rules`. The words grew to 4,939, against 4,624 in `enforced`.
