# Design survey

I recommend a survey of the design as a step of **Cleaning up comments**, before any change of code, and a cleanup that
runs `verify.py` only after the survey and the code changes. In the survey, the agent asks your question of the loom
session over the whole scope, and ranks each refactor found. Your decisions are the wording of the step, the order of
the steps, and the option for `verify.py`.

## Evidence

- **The refactors of loom came from a question about the design.** In the loom session, four of the 11 refactors came
  from your survey question, and three more from the survey with a sharper question. None came from a finding or a
  review list. The details are in `source-session.md`.
- **An agent can find a refactor behind several comments by a survey.** The parse of loom.toml at import came from six
  comments in five files. Step 1 of the procedure is about one comment at a time, and the agent of each arm missed the
  refactor.
- **The output of verify.py leads to sentence work.** One `--cleanup` run on the loom copy of `baseline2` gives 1,030
  entries of review lists. The 44 refactor candidates come after 982 entries about sentences and declarations. In
  `full`, the agent read the lists for the first time after the edits of step 1.
- **Agents read the output as a list of findings to fix.** You named this on 2026-12-01. In the first loom pass, the
  agents fixed most `NAR029` and `NAR022` findings by adding words, and the comment words grew 38%.

## The survey step

`core/rules/writing-a-comment.md`, a new step of **Cleaning up comments**. The new decision is `R15-design-survey`.

> **Survey the design of the scope before you change the code.** (R15-design-survey) Read the code and the comments of
> each file in the scope, and ask the question of the author of Narrative: `[are there] situations where comments are
> used as a mitigation measure to avoid doing a code refactor?` Group the comments by the construct behind each comment.
> Comments in several files can point to one construct: `amounts are in cents` in `invoices.py`, `refunds.py` and
> `export.py` → a `Cents` type. Write each candidate in the notes file, with the comments behind the
> candidate and the code change, and rank the candidates by how much simpler the code gets.

The example is from a billing program. I left kinds of construct out of the step.

## The order of the steps

**Option A, recommended: cut, survey, change, reword.** The order of the loom session.

1. **Cut.** Read each comment beside the code, and cut each fact that a reader gets from the code. Don't change any
   wording yet.
2. **Survey,** by the step above, on the comments that are left.
3. **Change the code** in the order of the ranking, and run the tests. A change of behaviour waits for the user's
   approval.
4. **Judge again.** Cut each comment that a code change of step 3 made unnecessary.
5. **Reword** the comments that are left.
6. **Measure** with `verify.py --cleanup`, the first run of `verify.py` in the cleanup.
7. **Report** each candidate of the survey, with the change made, or the reason to leave the change out.

After the cut, each comment with a fact that a reader can't get from the code is left, such as `None on an ack` in
loom. The agent surveys those comments.

**Option B: survey, change, cut, reword.** The order of the approved procedure, with the survey as step 1. The survey
reads every comment of the base, 8,037 words in loom, where a comment that covers a design fault is one of hundreds.

## verify.py in a cleanup

**Option 1, recommended: verify.py runs after the code changes.** In the skill text of **Cleaning up comments**, the
first run of `verify.py` is the measure step. I leave the output of the tool unchanged. I change only skill text for
this option, and I can test the option with one trial run.

**Option 2: a separate output for a cleanup.** `--cleanup` prints the refactor candidates and the net LOC first, and
writes the sentence lists to a second file that the reword step reads.

**Option 3: a separate tool for the survey.** A `survey.py` prints the comments of the scope grouped by file and by
construct, without findings, and `verify.py` stays the check of the wording.

Options 2 and 3 change the tools. After a trial of option 1, I can read in the transcripts whether the agents still
turn the survey into work on findings.

## Test

The loom trial is the development set for this step: you read the loom session, and the step comes from that session.
If the trial passes on loom, the step can work. Whether the step works on other code needs a test on a second
AI-written codebase, with the reference refactors written before the run, by me or by you.

## Weaknesses

- **The cut can remove a comment that points at a design fault.** In `full`, the agent cut `None on an ack` without the
  split of `LoggedEvent`. Option A puts the survey after the cut. The agent then surveys only the comments that pass
  the keep test.
- **The question comes from your words in one session.** A survey with the question is the closest copy of the loom
  session. The loom session also had your flags on single comments, and a trial agent doesn't get a flag.
- **One agent reads the whole scope.** The survey has the context limit of `R15-refactor-before-split`.
- **A ranking by how much simpler the code gets is a judgement.** An agent can rank a rename above a class.
