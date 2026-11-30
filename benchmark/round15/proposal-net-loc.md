# Net LOC wording

I recommend one change to the growth step of **Cleaning up comments**, and the same terms in the three sections on
`verify.py --cleanup`. The rule text then has the terms of the growth block of `hooks/narrative_hooks.py` of
2026-11-30, which you reviewed. Your decision is to approve, change or drop each wording.

## Evidence

In the loom trial, the growth block called a growth of 0.4% `a strong sign of a wrong change`. In two of the three
arms, the agent answered the block by cutting lines without a simpler design. You called that a bad change, and named
the measure the net LOC. In the replay of the block of `split-rule` in `runs.md`, the four replays of the trial's
message made 6 such cuts, and the four replays of the new message made 1. A grader judged the change better than the
code at the block in 4 of 4 replays of the new message, and in 1 of 4 replays of the trial's message. The rule text has
the wording of the trial, and an agent reads the rule text before the block.

## Wordings

### 1. The growth step

`core/rules/writing-a-comment.md`, the paragraph after the steps of **Cleaning up comments**. The new decision is
`R15-net-loc`.

- Now: `**A total that grew is a strong sign of a wrong change.** Look at the change again. When you keep the growth,
  give the reason in the report. The author of Narrative wrote: … The goal of a cleanup is code whose reviewers say
  wow for elegance and ease of understanding.` The paragraph ends with the record of the task planner.
- New:

> **Read the net LOC as a question about the design of the change.** (R15-refactor-first, R15-net-loc) The net LOC is
> the change of the code lines against the base, and the net word count is the change of the comment words and the
> docstring words. The author of Narrative wrote: `in 95% of cases, if a major refactor leads to more LOC, something is
> seriously wrong`, and `a professional programmer often is responsible for negative lines of code (when they clean up
> ridiculous and inelegant code that previous teams added)`. The goal of a cleanup is code whose reviewers say `wow`
> for elegance and ease of understanding. When the net LOC or the net word count is above zero, ask whether a reviewer
> would call the code simpler than at the base, and whether a larger change, such as a shared function or a type,
> would make the code simpler still. Make that change when you find one. When the net LOC or the net word count stays
> above zero, give the reason for the positive number in the report.
>
> **NEVER change code only to lower the net LOC.** A change for the number alone is REWARD HACKING. The net LOC goes
> down, and the code is harder to read, for example when a named helper function is inlined or a loop is packed into a
> comprehension.

Keep the record of the task planner at the end of the paragraph.

### 2. Step 4 of the procedure

`core/rules/writing-a-comment.md`, step 4 of **Cleaning up comments**.

- Now: `Run verify.py --cleanup. verify.py prints the code lines, the comment words and the docstring words of the
  change against the base, and marks each total that grew.`
- New: `Run verify.py --cleanup. verify.py prints the code lines, the comment words and the docstring words of each
  changed file against the base, and the net LOC and the net word count of the change.`

### 3. Verify in nar:python and nar:core

`lang/python/rules/verify.md`, and `core/rules/intro.md` without the docstring words.

- Now: `verify.py prints the code lines, the comment words and the docstring words of each changed file and of the
  change against HEAD, or against merge-base(HEAD, REF) with --since REF, and marks each total that grew. Put the line
  of the totals in the report.`
- New: `verify.py prints the code lines, the comment words and the docstring words of each changed file against HEAD,
  or against merge-base(HEAD, REF) with --since REF, and the net LOC and the net word count of the change. Put the
  net LOC and the net word count in the report.`

### 4. The line of verify.py --cleanup

`describeComparison()` of `core/tools/wording.py`. `verify.py` prints the line of each file as before.

- Now: `total: code lines 5,469 -> 5,471 (+2, grew), comment words 1,283 -> 1,259 (-2%), docstring words 6,754 ->
  6,757 (+3, grew)`
- New: `change: net LOC +2 (code lines 5,469 -> 5,471), net word count -21 (comment words 1,283 -> 1,259, docstring
  words 6,754 -> 6,757)`

`cleanup.json` keeps the keys `before`, `now` and `grew`, so I don't change the hooks.

## Weaknesses

- **The examples of a bad cut are invented.** `inlining a named helper function` and `packing a loop into a
  comprehension` aren't from a trial. An agent can take the two examples as the only bad cuts, and make a third kind.
  In the replay, the message with the same examples had 1 bad cut in 4 replays.
- **The replay had one block point, and the softer sentence.** The replays had `Don't change code only to lower the
  net LOC`, before the sentence in capitals. I wrote the message after you read the trial at that point. I haven't run agents
  with the rule text.
- **The net word count can be above zero in a good cleanup.** When a cleanup moves a fact from a name into a
  docstring, the net word count goes up. The question of the paragraph is the same for the net word count and the net
  LOC, and I haven't named a case of good growth in the paragraph.
