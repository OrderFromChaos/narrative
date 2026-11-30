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

## Next steps

The skills of the branch have `R15-net-loc` and `R15-refactor-before-split` since 2026-11-30. In order:

1. The run `full` of 2026-12-01 made 3 of 11 refactors, against 5 of 11 in `split-rule` with the same rule of the
   split. Each setup ran once, so I can't tell the effect of a rule from the variance between sessions. The class or
   enum of refactors 1, 3, 5 and 6, and the parse at startup of refactor 4, are missing from each arm. The source of
   the 11 refactors is in `source-session.md`, and `proposal-design-survey.md` has a survey step.
2. A survey block at the end of a cleanup: a Stop block with the question of the user in the loom session. A replay of
   the end of `full` compares the question with a block for one more look, without the question.
3. A separate skill for the survey, called after the cleanup as a separate step, outside the steps of `nar:core`. The
   user suggested the skill on 2026-12-01, after the survey block brought small refactors only. If an agent with a
   separate skill finds more of the 11, the place of the survey in the pipeline is the problem, and the wording isn't.
4. If neither the block nor the skill brings the refactors: an example of the loom session in the skill, cut to the
   comments that the agent read, the question of the user, and the ranked survey of the agent. The user suggested the
   example on 2026-12-01. When the skill has the example, loom becomes training data, and a test of the example has to
   run on a second AI-written codebase, with reference refactors written before the run.
   The held-out codebase for that test is abiotic, a private fixture under
   `~/.local/share/narrative/eval-private/fixtures/abiotic/` since 2026-12-01: 6,289 code lines, 4,459 comment words and
   6,564 docstring words, and 74 tests. Its reference refactors are still to write.
5. A rule that a change of an error message that users see waits for the user's approval. In 7 of the 8 replays of the
   growth block, the agent changed such a message and reported the change only after the change.
6. The test run of `R15-weakness-reader` on `weakness-fixture/`, against the baseline of `runs.md` (0 of 3).
7. The reviewer variant of the plan, last, for the cost.

The smaller gaps: the hooks don't log an edit through Bash, and `verify.py` doesn't flag the blank first line that a cut
docstring leaves in a function.
