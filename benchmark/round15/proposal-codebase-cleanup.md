# Codebase cleanup

I recommend a procedure for the cleanup of a whole codebase in `nar:core`, and three rules for the mistakes that agents
made in the guided cleanup of abiotic. The procedure puts a hunt for refactors and a check of behaviour before any
change of a comment. Your decisions are each wording, the number of reviewers in the hunt, and the question at the end
on fixes of a defect.

## Evidence

| Cleanup | How | Code lines | Comment and docstring words |
|---|---|---:|---:|
| loom, trial `full` | the skill of this branch, one agent | -2 | -40% |
| loom, end state | guided by you | -18 | -64% |
| abiotic, end state | guided by you, in the steps below | -687 (-11%) | -51% |

You called the abiotic result "exactly what I was trying to target in narrative". The steps of that session:
1. Two reviewers with a fresh context read every file with your question on comments as a mitigation, before any change.
   Their merged list had 16 refactors, and both lists named the large merges that the trial arms of loom missed.
2. A harness compared the outputs of the program with the base on a copy of real data, before the first refactor.
3. The lead agent made each refactor of the list in one tree.
4. One agent took step 1 of **Cleaning up comments** over the whole scope, and then three agents reworded the comments
   on separate files.
5. The lead agent judged each change that a subagent held back again, and read each review list.

You corrected four mistakes of the agents. Three are general and have a rule below. The fourth, a list of assumptions
with items that weren't assumptions, is in a separate session card.

## Wordings

### 1. Cleaning up a codebase

`core/rules/writing-a-comment.md`, a new section after **Cleaning up comments**. The new decision is
`R15-codebase-cleanup`. The section replaces the draft survey step of `proposal-design-survey.md`.

> ### Cleaning up a codebase
>
> **To clean up the comments of a whole codebase, hunt for refactors and build a check of behaviour before you change a
> comment.** (R15-codebase-cleanup)
>
> 1. **Hunt.** Give two subagents with a fresh context the scope and the question of the author of Narrative: `[are
>    there] situations where comments are used as a mitigation measure to avoid doing a code refactor?` Each subagent
>    reads every file, and returns a ranked list of refactors with the files, the comments that each refactor makes
>    unnecessary, and the net LOC. Merge the two lists.
> 2. **Build a check of behaviour.** Before the first refactor, run each entry point of the program on a copy of real
>    data, at the base and after each batch of changes, and compare the outputs. In a billing program, run each report
>    command and each export on a copy of the invoice data. Each difference is a change you meant, or a defect.
> 3. **Make the refactors of the list in one tree.** Leave out a refactor only when you find a reason against the
>    refactor during the work, and give the reason in the report.
> 4. **Take step 1 of Cleaning up comments over the whole scope with one agent**, then split steps 2 to 5 across
>    subagents by file.
> 5. **Judge each change that a subagent held back again.** Read each review list of the last `verify.py` run, and
>    measure with `--cleanup`.

### 2. The reader of a compatibility exclusion

The agents of abiotic made the decision in writing. The agent of step 1 listed each change under `Held back because
they change behaviour`, with a reason such as a change of the keys in a data file and an API, and the lead agent wrote
`each would change the files or API others read`. The rule acts at that written decision. A change that an agent never
names is out of reach of the rule.

`core/rules/writing-a-comment.md`, in **Cleaning up a codebase**. The new decision is `R15-name-reader`.

> **Leave a change out for compatibility only when you can name the reader that the change breaks.**
> (R15-name-reader) A reader in the same repository, such as the script of a page or a data file of the project, changes
> in the same diff. A reader outside the change, such as stored data that only a fresh download can rebuild, or a client
> in another repository, keeps the form of the base:
> - `amt` → `amount_cents` in invoice.json changes the report page and the sample invoices of the repository too
> - the same rename leaves the key of the invoice archives on each customer's disk, which the program reads back

### 3. The limits of a brief

`core/rules/intro.md`, after **Take these steps in order**. The new decision is `R15-brief-limits`.

> **Before you follow a limit of a brief, state in capitals who you take the limit to come from.** (R15-brief-limits) A
> limit is a rule of the brief against part of the work, such as a ban on renames. Write the assumption where the user reads
> the assumption, at the moment of the decision and in the report:
> - `ASSUMPTION: THE BAN ON RENAMES IS THE USER'S, SO I LEAVE THE RENAMES OUT`
> - `ASSUMPTION: AN AGENT WROTE THE BAN ON RENAMES, SO I MAKE THE RENAMES`

### 4. Help text in a docstring

`lang/python/rules/docstring-rules.md`, after the bullet on the `NAR116` list. The new decision is
`R15-framework-docstrings`.

> - **Take the docstring test for a docstring that users read as help text.** (R15-framework-docstrings) With a
>   command-line framework such as Typer or Click, the docstring of a command is the help text of the command. Cut a
>   help text with only the name of the command in other words: `"""Export the invoices."""` on `export_invoices()`
>   goes, and `--help` lists the command without a description.

## Questions

**The number of reviewers in the hunt.** The two reviewers of abiotic cost about 260,000 tokens each, and agreed on 15
of 16 refactors. One reviewer costs half, and finds less on a codebase that one reader doesn't cover. I recommend two.

**Fixes of a defect.** In step 1 of **Cleaning up comments**: `When the fix of a defect changes what the program
does, ask the user in the report, and make the fix only after the user approves the fix.` You chose that for the plan of
this round. In the abiotic session, you called a wider rule in my brief invented: `A change of behaviour waits for the
user's approval`. I wrote that wider rule from your choice on fixes of a defect. Keep the sentence on fixes of a
defect, or cut the sentence? The step 4 of the next steps in `README.md`, a rule that a change of an error message waits
for approval, comes from the same wider rule, and I recommend that the step goes.

## Test

The procedure comes from the sessions of loom and abiotic, so I need a third AI-written codebase to test the
procedure, with an end state that you guide before the trial. Of the candidates of 2026-12-01,
`gtnh-determinism` (12,205 code lines, 75 files) has the cross-file structure for the hunt, and `gtnh-seedlib` (3,402
lines, 5 files) costs less.

## Weaknesses

- **One codebase of evidence.** Each step comes from one session on abiotic. Loom had the hunt as your question late in
  the session, and not as a first step.
- **The hunt costs a fresh read of the scope twice.** When a codebase has several hundred files, a subagent can run out
  of context before the read ends. The procedure doesn't split a large scope.
- **The check of behaviour depends on data.** If a program has neither real data nor sample data, the only check of
  behaviour is the tests, and the refactors are less safe.
- **An assumption on a brief can be wrong.** An agent can take a limit that the user set for the limit of an agent.
  The assumption in capitals puts that decision in front of the user, who can correct the decision.
