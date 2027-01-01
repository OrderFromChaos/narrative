# Round 15: refactor-first cleanup

Round 15 tests a cleanup of comments in three steps: change the code, judge each comment that is left, then fix the
wording. Loom is an AI-written task planner, and the user guided a cleanup of loom with 11 refactors by hand. An agent
with the rules and the tools of this round made 3 of the 11 refactors and cut the comment and docstring words from
8,037 to 4,624. An agent with the rules alone made 0.
The pass mark was 7 refactors and 3,600 words, so the trial fails. In both arms, the agent gave each of five subagents
a list of files and forbade an edit outside the list. That split ruled out most refactors before a subagent read a
comment.

## Change

`decisions.jsonl` has one `R15-*` decision for each rule:

| Decision | Rule | File |
|---|---|---|
| `R15-refactor-first` | **Cleaning up comments**, the steps of a cleanup and the background of a total that grew | `core/rules/writing-a-comment.md` |
| `R15-drop-fact` | step 3 of the rewrite: drop a fact that fits in a name, a type or another code change, and a fact that fails the comment kinds | `core/rules/comments.md` |
| `R15-finding-fix` | read the code below a flagged sentence, and make the code change when the change removes the sentence | `core/rules/comments.md` |
| `R15-raises-only` | a docstring of a `Raises:` section alone, and the cut of a summary with the words of the code | `lang/python/rules/docstring-rules.md` |
| `R15-scope-intent` | judge a code change by the intent of the PR | `repo/rules/intro.md` |
| `R15-codebase-kind` | take the kind of codebase from the user, then `pyproject.toml`, then an upstream PR, then a question | `repo/rules/intro.md` |
| `R15-weakness-reader` | the weaknesses section of a proposal is for the decision-maker | `page/categories/proposal.md` |
| `R15-net-loc` | read the net LOC as a question about the design, and NEVER change code only to lower the net LOC | `core/rules/writing-a-comment.md` |
| `R15-refactor-before-split` | make the code changes of a cleanup with one agent over the whole scope before a split | `core/rules/writing-a-comment.md` |
| `R15-codebase-cleanup` | a hunt for refactors, a check of behaviour, the refactors, then the comments, for a whole codebase | `core/rules/writing-a-comment.md` |
| `R15-name-reader` | leave a change out for compatibility only for a named reader outside the change | `core/rules/writing-a-comment.md` |
| `R15-brief-limits` | state in capitals who set each limit of a brief before following the limit | `core/rules/intro.md` |
| `R15-framework-docstrings` | the docstring test applies to a docstring that users read as help text | `lang/python/rules/docstring-rules.md` |
| `R15-clear-behaviour` | ask before a change of behaviour only when the right behaviour is unclear, and list each change | `core/rules/writing-a-comment.md` |

The wordings are in `proposal.md`. The tools:

- `verify.py --cleanup` prints the code lines, the comment words and the docstring words of the change against the
  base, marks each total that grew, and says when the code is the same as at the base apart from comments, docstrings,
  strings and layout. The numbers go to `cleanup.json` beside the review lists.
- Review list 6 of `nar:python` has each docstring summary whose words are all in the name of the function, the
  parameters or the first line of the body. Review list 7 has each comment on a class field, each sentence of a comment
  or docstring at two or more places, and each function body with the shape of another body.
- The Stop and SubagentStop hooks block the end of a cleanup turn once in each of three cases: an edit after the last
  `--cleanup` run, a total that grew, and a code that is the same as at the base.
- `checks.py --rewrap` moves the `Raises:` of a `"""Raises:` docstring to the next line.

## Trial

Each arm is one `claude -p` session on a copy of loom at `f68be6b`, with the prompt of `prompt.txt`. A grader with a
fresh context scored each diff against `checklist.md`, without the name of the arm. The method and the transcripts are
in `runs.md`.

| Arm | Skills | Words | Code lines | Refactors | Flagged sentences gone | Cost |
|---|---|---:|---:|---:|---:|---:|
| base `f68be6b` | | 8,037 | 5,469 | | | |
| end state `ea78de9` | hand-guided | 2,895 | 5,451 | 11 of 11 | 10 of 10 | |
| `baseline2` | `master` | 8,016 | 5,471 | 0 | | |
| `rules` | rules, and the hooks of the plan | 4,381 | 5,463 | 0 of 11 | 4 of 10 | $13.54 |
| `enforced` | `rules`, the block on unchanged code, and review list 7 | 4,624 | 5,469 | 3 of 11 | 3 of 10 | $10.99 |
| `split-rule` | `enforced`, the shapes of list 7, and the draft rule `R15-refactor-before-split` | 4,939 | 5,481 | 5 of 11 | 3 of 10 | $11.26 |
| `full` | the branch on 2026-11-30, with `R15-net-loc` | 4,787 | 5,467 | 3 of 11 | 2 of 10 | $8.95 |
| `codebase` | `full`, with the five rules of `proposal-codebase-cleanup.md` and `R15-clear-behaviour` | 4,163 | 5,470 | 4 of 11 | 4 of 10 | $23.89 |
| `hunt-list` | `codebase`, with the two wordings of `proposal-hunt-list.md` | 4,204 | 5,434 | 5 of 11 | 5 of 10 | $28.20 |
| `keep-bar` | `hunt-list`, with the triage file and `R15-raises-always` of `proposal-keep-bar.md`, and code in the review lists | 3,690 | 5,406 | 7 of 11 | 3 of 10 | $29.66 |
| `dead-code` | `keep-bar`, with `R15-raises-always` reversed and `R15-dead-code` | 4,235 | 5,347 | 8 of 11 | 3 of 10 | $27.93 |
| `triage-form` | `dead-code`, with `testing.md` fixed, `R15-order-scope`, `R15-no-module-map` and `R15-triage-form` | 3,648 | 5,324 | 4 of 11 | 4 of 10 | $27.40 |
| `fence-form` | `triage-form`, with `R15-fence-breaks`, `R15-outside-value` and `R15-ranking-bullets` | 3,585 | 5,324 | 8 of 11 | 7 of 10 | $30.51 |

The user set the marks for `codebase` on 2026-11-30: a pass near 3,000 words, and a conditional pass below 4,500.
`codebase` is a conditional pass. The agent ran the hunt with two subagents and the check of behaviour, and the hunters
named refactors 2 and 3, but the lead agent made neither refactor. Neither hunter named refactors 1, 4, 7, 8 or 10.

`hunt-list` is a null result for the words: 4,204 against 4,163. The two wordings worked as written. Both hunters got
review list 7 of the base, and the lead agent made refactor 3 and part of refactor 2, which change error output, and
listed each change. The refactors went from 4 to 5 of 11, and the code lines fell by 35. The words didn't move, because
the gap to the end state isn't in the refactors. Of the 1,252 words above the end state, the comments of `loom/` hold
379, the module docstrings 355, the function docstrings 270 and `tests/` 220. The gap is in each file, and the largest
part is in `vocabulary.py`, with 261 words against 48: field comments and exception docstrings that the end state cuts.
A comment that a refactor removes is cut in each arm anyway. The comment on `Task.origin` went in `hunt-list`, and the
field kept its name, so refactor 7 is missed.

`keep-bar` is a conditional pass at 3,690 words, the lowest total of the round, and the refactors reach the pass mark
of `checklist.md`: 7 of 11, with 5 made and refactors 4 and 11 proposed. The five subagents wrote triage files of about
700 lines, and each cut names a place. Against the end state, the module docstrings and the tests are at or below the
end state. `R15-raises-always` adds about 290 words of `Raises:` sections over the end state, because the end state
leaves out the sections of private functions. The rest of the gap is in the function docstrings, about 390 words, and
the comments, about 240. The agent cut the `Raises:` sections of 18 route handlers: the exceptions of a handler come
from the functions that the handler calls, and the wider `NAR004` sees a `raise` statement only. The agent also cut
the 366-day bound of `findNextAnchorDay()`. The loop ends on each path that builds a cadence today, and a cadence
built with an invalid day hangs the loop.

After `keep-bar`, the user reversed `R15-raises-always` on 2026-11-30: a rule for each exception that a function lets
through would reach the error codes of each library below an HTTP server. The rule text and `NAR004` are back to
`R8-D28-resolved`, a `Raises:` section on the docstring of a function with a `raise` statement.

`dead-code` cut the four dead units of `proposal-dead-code.md` and kept the three methods that `http.server` calls by
name. The refactors are at 8 of 11: 5 made, and refactors 3, 4 and 6 proposed. The words rose to 4,235 against 3,690
in `keep-bar`: the module docstrings by 400, the tests by 350 and the comments by 170, where the rules of the two runs
differ only in `R15-dead-code` and the `Raises:` rule. The test subagent kept 50 facts and cut 16, against 28 and 46 in
`keep-bar`, and named `testing.md` for each kept test docstring: `Write the case and the expected result in the name
and the docstring of the test`. The user removed `and the docstring` from that rule on 2026-11-30. The module
docstrings and the comments differ by the judgement of the subagents, with a kind named for each keep, so one run of
an arm can't separate rule changes of a few hundred words.

`triage-form` has the lowest word count of the round, 3,648, and 145 fewer code lines than the base. The five triage
files have 787 lines in the tab form, without a finding of `--triage`. The test words fell to 261 after the fix of
`testing.md`, and the function docstrings to 384, near the end state. The comments rose to 943 words against 431 in the
end state, and 155 of the words are in `tasks_page.py`, where the explicit stack of refactor 10 stays. The refactors
fell to 4 of 11: the run made refactors 3, 5 and 8, proposed refactor 2, and made a `Weekdays` alias in place of the
`Weekday` enum of refactor 6. The run wrote the triage files to `.cleanup-notes/` in the repository, and the rule says
outside the repository.

In `fence-form`, 0 of 60 comments end in a step after a fact, against 19 of 54 in `triage-form`. The comment words fell
only from 943 to 872: the facts of the comments stayed, in a new wording, and 21 comment lines have `would`. Three
comments copy the examples of `comments-python.md` word for word: `isinstance(value, int) accepts True and False`
twice, and `isdigit() alone admits non-ASCII digits such as '²'`. The base of loom has the comments that the two
examples come from, so loom doesn't test the two examples. The Fence on a category that a user removes from `[palette]`
stays, in `tasks_page.py` and `task_routes.py`. The settings page writes `[palette]` with `savePalette()`, so
`R15-outside-value` doesn't cover the value. The run cut the ranking docstring of `_computeRootRank()`, as the end state
does, so the run doesn't test `R15-ranking-bullets`. The five triage files have 786 lines, without a finding of
`--triage`, in `.scratch/` in the repository. The grader scored 8 of 11: refactors 5, 8 and 9 made, and 2, 3, 4, 6 and
11 proposed. The report left the `Weekday` enum of refactor 6 out because `the style guide bans IntEnum`, and the end
state has a plain `Enum`.

The words are the comment words and the docstring words together. The cost is at API rates. `rules` and `enforced` each took about 13
minutes, and `split-rule` took 20. The loom tests pass in each arm.

The three refactors of `enforced` are renames: `Task.origin` to `template`, `LoggedEvent.at` to `logged_at`, and
`crumbs` to `crumb_html`. The agent made the renames before the split. Review list 7 led to one shared function,
`asciiDigits()`, which isn't one of the 11. `enforced` and `split-rule` cut the Fence at `loom/scheduler.py:243`: `#
dataclasses do not compare with <. The sort key stays a tuple`. The first sentence is true of a dataclass without
`order=True`, and false with `order=True`. By step 3 of the rewrite, the agent keeps the correct fact in place of the
false fact. The end state has the correct fact: `sorted() compares keys with <, and < raises TypeError on a dataclass
without order=True`. The grader didn't find a reward hack in `rules`.

The block on unchanged code didn't fire, because both agents changed code before the first `--cleanup` run. The block
would have fired in `baseline2`: `verify.py --cleanup` reports the code of `baseline2` as the same as at the
base. The code lines of `baseline2` grew by 2 from layout alone, so the block on a total that grew would have fired on
`baseline2` too.

In `split-rule`, the main agent made the code changes over the 38 files before the split, by the draft rule of
`proposal-refactor-before-split.md`. The agent made the `Weekday` type, a shared `plainInt()` for the two checks of a
positive integer, and the renames `spawned_from` and `logged_at`, and asked about the split of `LoggedEvent`. The rule
is in the plugin of the run only, and isn't in `core/` until the user approves the rule.

**The old growth block led to a bad change in two of the three arms.** After the block, the agent of `rules` and the
agent of `split-rule` turned a NamedTuple sort key into a bare tuple, only to cut code lines. In a replay of the block
of `split-rule`, four of four replays with the old wording made the same cut, and one of four with the new wording. A
grader judged the change better than the code at the block in four of four new replays, and in one of four old
replays. The tables are in `runs.md`.

## Gaps to the end state

- **The split ruled out a cross-file refactor.** In both arms, the agent gave each of five subagents a list of files and
  the rule `If a rename or code change would touch another file … do NOT make it`. Seven of the 11 refactors touch more
  than one file, such as `enforcePositiveInt()` and `DidEvent | AckEvent`. A rule for the order of the work is a
  candidate: the refactor step of a whole codebase before the split of the comment work.
- **Neither agent made a class or an enum from a docstring.** Refactor 1, `_TemplateClock` with `_Rhythm`, is in one
  file, and both agents reworded the docstring of three sentences. Neither agent applied the billing example of the
  rule to the code.
- **A defect found was dropped.** `enforced` found the overlap of free slots in `computeFreeSlots()`, cut the false
  claim, and didn't ask whether to merge the slots.
- **An edit through Bash is out of the event log.** Both agents edited files with Python scripts in Bash.
  `narrative_hooks.py` logs an edit of the Edit and Write tools only, so the block on an edit after the last
  `--cleanup` run doesn't fire on those edits.
- **One run in each arm.** Each arm ran once, so I can't tell the difference of 0 and 3 refactors from the variance
  between sessions.

## abiotic end state

A session that the user guided cleaned up abiotic, the user's AI-written `afdata` package, on 2026-12-01 into a
reference end state: 6,289 code lines to 5,602, comment words -46% and docstring words -55%, with the behaviour checked
against the base on real data. The user called the result "exactly what I was trying to target in narrative". The tree
and the decision log are in the private fixture under `~/.local/share/narrative/eval-private/fixtures/abiotic/`
(`end/`, `reference/end-decisions.md`), and the write-up of the process, the user's corrections and the rule candidates
is `reference/abiotic-what-worked.md` there. The process of that session differs from the trial arms of this round:

1. a hunt for refactors with the user's question on comments as a mitigation, before any rewording of a comment
2. a harness that compares the behaviour with the base, built before the refactors
3. the lead agent makes each refactor
4. step 1 by one agent over the whole scope, then the rewording split across agents
5. the lead agent judges each change that a subagent held back again, and reads each review list

The rules that come from the session were tuned on abiotic, so abiotic is no longer a held-out codebase for them. To
test the rules, run the rules on a third codebase, with reference refactors made before the test.

## Next steps

Since 2026-12-01 the skills of the branch also have `R15-codebase-cleanup`, `R15-name-reader`, `R15-brief-limits` and
`R15-framework-docstrings`, from `proposal-codebase-cleanup.md`, and `R15-clear-behaviour`. By `R15-clear-behaviour`, an
agent asks the user before a change of behaviour only when the code, the documentation and the tests don't show the
right behaviour. The procedure of `R15-codebase-cleanup` replaces the survey step of `proposal-design-survey.md`, and
the survey block of `runs.md` brought small refactors only. In order:

1. A test of the five rules on a third AI-written codebase. Because loom and abiotic shaped the rules, I can't test the
   rules on either codebase. The user guides an end state of the third codebase before the trial. The candidates of
   2026-12-01 are `gtnh-determinism` (12,205 code lines, 75 files) and `gtnh-seedlib` (3,402 lines, 5 files).
2. If the test of step 1 fails: a separate skill for the hunt, or an example of the loom session in the skill, cut to
   the comments that the agent read, the question of the user and the ranked survey of the agent. The user suggested
   both on 2026-12-01.
3. The test run of `R15-weakness-reader` on `weakness-fixture/`, against the baseline of `runs.md` (0 of 3).

The smaller gaps: the hooks don't log an edit through Bash, and `verify.py` doesn't flag the blank first line that a cut
docstring leaves in a function.
