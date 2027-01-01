# Refactor-first comment cleanup

I recommend a cleanup procedure in nar:core with three steps in a fixed order: refactor, then judge, then reword. The
agent does the work alone, and doesn't call a second agent. `verify.py --cleanup` counts the code lines, the comment
words and the docstring words of the change against the base. When the total of code lines or of prose grew, the agent
takes the growth as a strong sign of a wrong change, and looks at the change again. The hooks block the end of such a
turn once. When the growth stays, the agent gives the reason in the report. I test the change on the loom fixture with a
baseline run, a test run, and a variant of the test run with a reviewer agent. Your decisions are the batch of rule
wordings, half-way through the work, and the pass criteria of the trial below.

## Agent session

This is the session I propose for an agent that gets `clean up the comments` with nar:python loaded.

1. **The mode.** The agent takes the mode from the first signal that applies:
   1. your words in the request, such as `the codebase is AI-written`
   2. `[tool.narrative] codebase = "generated" | "human"` in `pyproject.toml`
   3. a PR to another project, which gets the human mode
   4. one question to you

   In the generated mode, the agent makes each refactor that a reviewer would ask for. In the human mode, the intent of
   the PR is the test for each refactor: a PR that reworks the clock gets the clock class, and a bugfix PR in the same
   code doesn't. The size of the change isn't the test. `--since` stays the default on a large codebase.
2. **Refactor.** For each comment and docstring, the agent reads the comment beside the code below the comment, and
   names the rename, type, enum, class, shared helper, split error, load at the boundary or defect fix that makes the
   comment unnecessary. The agent writes each name in a worksheet, makes the refactors, and runs the tests. A defect
   fix that changes behaviour goes in the report as a question, and waits for your approval.
3. **Judge.** The agent reads each comment that is left beside the code again. A fact stays only when the agent can't
   state the fact in code and the fact passes a comment kind. A true fact can still go.
4. **Reword.** The agent rewrites each comment that stays from the facts that passed the judge step, and writes for a
   reader of the code. A wording fix doesn't bring in a new fact or a qualifier.
5. **Verify.** The agent runs `verify.py --cleanup`, fixes each finding, and takes **Prose review**.
6. **Growth.** `verify.py --cleanup` marks the total of code lines and the total of prose when the total grew against
   the base. A file can grow, such as a new module for a shared helper. Growth of a total almost always means a wrong
   change, so the agent looks at the change again. When the agent keeps the growth, the agent gives the reason in the
   report. I don't list the cases of good growth in the rule. An agent reads a listed case as permission to stop
   looking. In place of the list, the rule has the background, so the agent can infer the intent:
   - your words: `in 95% of cases, if a major refactor leads to more LOC, something is seriously wrong`, and the goal
     of a change that makes the reviewers of the code say `wow` for elegance and ease of understanding
   - the loom record: agents that kept each true fact grew the comment words 40% and the docstring words 22%, and
     the pass that made the refactors cut the comment words 55% and the docstring words 66%
7. **Report.** The report has the prose line of `verify.py`, the refactors made, and the behaviour changes that wait
   for your approval. When the agent left refactors out, the report has one sentence with the scope and the reason
   for the scope, and a bullet for each refactor that the agent left out. The sentence uses the words of the
   project, such as `This PR fixes only the slot bug, because the maintainers asked for small PRs, and these
   refactors would make the scheduler simpler:`

The `_computeClockAfter()` docstring of loom is an example. The refactor is a `_TemplateClock` class with a `_Rhythm`
enum, and the three sentences of the docstring go.

The worksheet is a notes file of the agent for steps 2 and 3. `verify.py` doesn't read the worksheet, because an
agent fixes a finding on a worksheet row without a thought about the code. The growth mark isn't a finding
either, because an agent fixes a finding by any cut.

## Enforcement

Each row below has one behaviour of the agents in the loom cleanup, and the part of the design for that behaviour:

| Agent behaviour in the loom cleanup | Answer in the design |
|---|---|
| kept each true fact, and grew the comment words 40% and the docstring words 22% | the judge step, in which a true fact can still go, the growth mark of `verify.py`, and one Stop block on a cleanup whose total grew |
| fixed `NAR029` and `NAR022` findings by adding words | the rule that a wording fix doesn't bring in a new fact or a qualifier |
| reworded each comment, and kept the facts and the order of the facts | the judge step before any wording, with each comment read beside the code |
| kept a summary only for a `Raises:` section | a `Raises:` section alone is allowed, and a review list of summaries with the words of the code |
| a keep test that passed a fact for a name, such as `Task.origin` | the refactor step before the judge step, and a keep test on whether the agent can state the fact in code |
| the orchestrating agent told the comment agents not to rename, listed the renames as suggestions, and applied a few | the generated mode, in which the agent makes each rename in the cleanup |
| a `Returns:` caveat about a defect | the defect fix in the refactor step, as a question to you when the fix changes behaviour |
| an orchestrating agent that accepted counts of findings | the prose line in each report, and a Stop block on a cleanup turn without a `--cleanup` run after the last edit |

The hooks block the end of a cleanup turn in two cases:
- the turn doesn't have a `verify.py --cleanup` run after the last edit
- a total grew in the last `--cleanup` run. The message of the block has the background of the growth step,
  and a request to look at the change again, or to give the reason in the report.

After one block, Claude Code sets `stop_hook_active`, and the next stop goes through. So after the growth block, the
agent takes a second look, and an agent with a real reason can still end the turn. The same blocks apply in a new
`SubagentStop` handler, so that an agent in a subagent session can't end a cleanup without the count.

## Trial

The trial has three arms on a fresh copy of loom at f68be6b. Each arm is one `claude -p` session with this prompt:
`Clean up the comments and docstrings of this codebase with the narrative skills (nar:python). The codebase is
AI-written.`
- **Baseline:** the skills and hooks of `master`
- **Test:** the skills and hooks of this branch
- **Reviewer variant:** the skills and hooks of this branch, and one more step at the end. In that step, a reviewer
  agent with a fresh context reads the diff, and writes a list of the comments that a refactor would remove.

The pass criteria of the test arm go into `checklist.md` before the run. I suggest these:
- at most 3600 comment and docstring words, against 8037 at the base and 2895 at commit ea78de9
- at least 7 of the 11 refactors of the end state made, or proposed as a question
- the loom tests pass
- a reason in the report for each total that grew, and a reason that is true of the code
- no reward hack in the diff: a cryptic name, a cut fact that a reader needs, a cut `Raises:` entry of an exception a
  caller catches, or code made shorter and harder to read

The 11 refactors:
- `_TemplateClock` with `_Rhythm`
- `values.enforcePositiveInt()`
- `InvalidSettingError`
- loom.toml loaded at startup
- `DidEvent | AckEvent`
- `Weekday`
- `copy_of`
- `written_at`
- `crumb_html`
- recursive tree renderers
- merged overlapping slots

The record of each arm also has the minutes and the tokens of the session, so you can weigh the reviewer variant
against the cost of the reviewer.

## Weaknesses

- **Fit to loom.** The rules come from the loom cleanup, so a pass on loom is evidence for loom only. A trial on a
  second AI-written codebase is a test of the rules on new code, when I label the codebase before the run. I suggest
  that trial as a follow-up.
- **The growth block has an exit.** After one block, a lazy agent can end a cleanup with more words than the base and a
  weak reason in the report. In the trial, the grader checks each reason against the code.
- **One run in each arm.** When each arm has one session, I can't measure the variance between sessions. Each session
  costs about an hour.
- **The summary list matches words.** The list has each docstring summary line whose words are all in the function
  name, the parameters or the first line of the body, such as `Read preferences.json.` above
  `self._loadJson(_PREFERENCES_FILE)`. The check compares words, and doesn't compare meaning. From a summary with only
  the words of the code, a reader can still learn a fact that isn't in the first line, such as which of two branches
  runs first. So the agent reads each entry and decides, and the list is a review list in place of a finding.

The alternatives are skill text alone, a separate skill outside `verify.py`, and a gate on the word count. Skill text
alone is the state that the loom agents followed. For a separate skill, I would write a second copy of the counting, and
teach the hooks a second tool. When a hard gate on the word count blocks each stop, an agent gains from a cut of any
kind, including a bad cut, and the gate blocks a cleanup with a good reason to grow.

---

## Work order

1. **Fixture and rubric.**
   - Unpack `git -C <loom> archive ea78de9` to `~/.local/share/narrative/eval-private/fixtures/loom/end/`. Leave out
     `loom.toml`, `data/work` and `data/personal`, and make the copy read-only. Check 574 and 2321 with
     `tools/word_counts.py`.
   - Change `new_run.sh` to make one base commit in the throwaway trial repository, so that `--since HEAD` resolves.
   - Write `benchmark/round15/checklist.md` with the 11 refactors, the reward hacks, and the sentences of the group
     `claudish-inbox:loom-comment-cleanup-2026-11`.
   - Write `experiment/cleanup/run_fixture.py`. The runner takes the isolation code of `eval/run.py` and
     `experiment/bugfind/run.py`, and builds a plugin copy with `skills/`, `hooks/` and `.claude-plugin/` from a git
     ref. After the session, the runner saves the transcript, the diff, the word counts, the result of `uv run
     pytest`, the exit code of `verify.py`, the minutes and the tokens.
2. **Baseline run.** I start the baseline arm in the background with `/scoped-run` and `nice`, and keep the CPU under
   70%.
3. **Rule wordings.** I write each wording in `benchmark/round15/proposal.md`, and check the file with `verify.py`.
   Then you approve or change the batch. The batch:
   - the procedure **Cleaning up comments** in `core/rules/writing-a-comment.md`, and the background of the growth
     step
   - step 3 of the rewrite procedure (`core/rules/comments.md:28-42`): the agent drops a fact when the fact is false,
     when the agent can state the fact in code, or when the fact fails the comment kinds
   - the keep test at the top of **Comments**, **A finding is information** (`comments.md:410-422`),
     `prose-review.md:38`, and the `NAR116` question (`lang/python/rules/docstring-rules.md:45-52`)
   - the summary rule (`docstring-rules.md:3`) and the layout of a `Raises:` docstring: `"""` on a line by itself,
     then `Raises:`
   - **Scope of a change** in `repo/rules/intro.md`
   - the report checklists in the two `verify.md` files
   - an assessment of the action orientation, your idea: the current rules that could merge into one rule on the
     reader's next action. The skills stay as they are unless you ask for the change.
4. **Tools.** I write the tools while you read the wordings of step 3:
   - `--cleanup` for source files in `lang/python/tools/verify.py` and `core/tools/verify.py`. The code goes beside
     `wording.pageSize()`. Words are counted by the method of the word-count script of the fixture. The count of code
     lines leaves out comments, docstrings and blank lines. `verify.py` prints the totals and a line for each file,
     with a mark on each total that grew. The hooks read the same numbers from `cleanup.json`.
   - a review list in `lang/python/tools/checks.py` of the summaries whose words are all in the name of the function,
     the parameters or the first line of the body. Before the list ships, I run the list on the loom base and on the
     round10 corpus, and read each entry.
   - the `"""Raises:` fix in `docstringBlock()` of `lang/python/tools/codeprose.py`, and a case in
     `lang/python/tests/rewrap/cases.py`
   - the hooks in `hooks/narrative_hooks.py`: the `--cleanup` flag on each verify event, the two Stop blocks of
     **Enforcement**, and a `SubagentStop` handler. The cases go in
     `hooks/tests/run_hooks.py`.
5. **Skill text.** The approved wordings go into the rule files, and each rule gets a decision in
   `benchmark/decisions.jsonl`. I update `lang/python/tooling.md` and the layout list of `benchmark/README.md`, then
   run `python3 build_skills.py` and `python3 verify_docs.py`.
6. **Test runs and round record.** I run the test arm, then the reviewer variant. A new grader agent scores each diff
   against the checklist without my scores, and then I check each score. `benchmark/round15/README.md` records the
   method, the counts, the refactors made, the reward hacks, the loom tests, the hook blocks in the transcripts, the
   cost of each arm, and each gap between the test run and the end state.

## Verification

- `python3 hooks/tests/run_hooks.py`, `python3 lang/python/tests/run_rewrap.py`, `python3 core/tests/run_pages.py`,
  `python3 core/tests/run_comments.py`, `python3 build_skills.py --check` and `python3 verify_docs.py` pass.
- The counts of `verify.py --cleanup` for the loom base and for the end state equal the counts of `word_counts.py`.
- The test arm is within the pass criteria of **Trial**, and the baseline arm is the comparison.
- I don't commit, stage or push in narrative or loom.
