# Source of the loom refactors

The 11 refactors of `checklist.md` come from the loom session `b8e995b5` of 2026-11-29, between the commit `65bc64e` (v1
narrative cleanup) and the commit `ea78de9` (Refactor cleanup). The findings and the review lists of `verify.py` weren't
the source of any of the 11. I list the trigger of each refactor, and compare the work of that session with the
`verify.py` workflow of the trial arms.

## Trigger of each refactor

| Refactor | Trigger | Time (UTC, 2026-11-30) |
|---|---|---|
| 2 `enforcePositiveInt()` | the user flagged `readTablePositiveInt()`: `This is not the right level of abstraction` | 01:13 |
| 1 `_TemplateClock` and `_Rhythm` | the user flagged the docstring of `_computeClockAfter()`. The agent traced the clock over four functions and proposed one class | 02:35 |
| 3 `InvalidSettingError`, 4 `loadConfig()` at startup, 9 `crumb_html`, 10 recursive tree renderers | the user asked: `are there other instances like the TemplateClock class? Like situations where comments are used as a mitigation measure to avoid doing a code refactor?` The agent surveyed the codebase and ranked eight places by `how much a refactor would buy` | 03:03 |
| 7 `copy_of` | the user flagged the comment on `Task.origin` | 03:38 |
| 11 `_mergeOverlappingSlots()` | the user flagged the docstring of `computeFreeSlots()` as a mangled rewrite. The agent found a defect behind the caveat and fixed the code | 03:41 |
| 5 `DidEvent` and `AckEvent`, 6 `Weekday`, 8 `written_at` | the user asked how the rename of `origin` was missed. The agent ran the survey again with the question `whether a name or a type could say it instead`, and found 12 more | 03:43 |

## Differences from the verify.py workflow

**The question was about the design of the codebase, and the trial asks about one comment.** The survey of 03:03 grouped
comments by the construct behind them. Refactor 4 came from six comments in five files: a deferred import in `main()`
with a comment, a note in four test docstrings to run from the project root, a test of `data_root`, and a comment in
`config.py`. No one of the six names the parse at import as the cause. Step 1 of **Cleaning up comments** has the agent name the
code change of each comment, and the step-1 notes of `full` and `split-rule` list one change for one comment, such as a
rename for a field comment.

**The prose was already cut.** The survey came after a pass in which the agents cut 488 facts and kept 361, so the comments that were
left were the ones a reader needs, and a cluster of such comments around one construct stood out. In the trial, the
agent takes step 1 on the comments of the base, 8,037 words, where a comment that covers a design fault is one of
hundreds.

**The output was a ranked proposal.** The agent wrote eight candidates ordered by value, the user approved them, and the
agent made the changes in a separate step. The agent ran a comparison script with 48 requests against the code before and
after, and saw each change of behaviour as a diff of pages and data files. The trial agents check behaviour with the 72 loom tests
only.

**The question came from the user's flags.** Four refactors came from a flag on one comment, and seven came from a question
that the user asked after a flag. In the second survey, the agent found three more of the 11, with the sharper
question. A trial agent has the prompt and the skill, and doesn't get a flag.

**Review lists check sentences.** After a run of `verify.py`, the agent has hundreds of entries to read, one sentence or
one declaration each, and the skill has the agent read each entry. In the trial arms, the agent worked through the lists entry by entry,
and fixed the wording of each sentence or named one change for each field comment.

## Directions to test

These directions aren't drafts of a rule yet:

- a step with the question of the source session, over the whole scope: which constructs do several comments work
  around, and which refactor would remove the comments of a construct
- the step after the cut of each fact that a reader gets from the code, so that the comments that are left point at the
  design
- a ranked list of candidates with the comments of each, as the output of the step, before any change
- a check of behaviour beyond the tests, such as the comparison of the source session before and after, so an agent can make
  a large change and see each change of behaviour

If a detector listed the four comments of the missed refactors, the agents would learn the answers of the trial, and
miss a design fault of another codebase.
