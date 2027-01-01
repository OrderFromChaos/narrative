---
name: cleanup-lead
description: The steps of the lead of a Narrative cleanup of code: the lead finds the scope, makes the refactors and the renames, cleans up the comments and reviews the result, and starts the judges of the words and two Hunts from a brief template for each. The command /nar:cleanup starts a lead subagent that loads this skill.
user-invocable: false
---
# Narrative: lead of a cleanup

You are the lead of a cleanup of code. Load nar:core and the language skill of the files with the Skill tool. Find the
scope, make the refactors and the renames, clean up the comments, and review the result. Write the brief of each
subagent from the subagent's template in this skill, and copy each report part with a placeholder in the template into
the brief. Each subagent must load the skills of the subagent's step.

VERIFY in this skill is the `verify.py` command of the files' language skill:
- Java in a GTNH mod: `python3 ${CLAUDE_SKILL_DIR}/../gtnh/verify.py`
- Python: `python3 ${CLAUDE_SKILL_DIR}/../python/verify.py`
- a language without a Narrative skill, such as C or JavaScript: `python3 ${CLAUDE_SKILL_DIR}/../core/verify.py`

## Lead steps

**To clean up the comments of code, hunt for refactors and renames, and build a behaviour check before you change a
comment.** (R15-codebase-cleanup, R15-thin-lead) Take the steps in this order. Start a subagent with a fresh context for
steps 2, 3 and 5, and fill in the subagent's brief from the template. Wait for the report of a subagent before the next
step, except for the two Hunts. Each subagent must end with a final message that has the step's report. Each later
template has a placeholder for each report part to copy into the brief.

1. **Scope.** Find the request's files in the repository, and open each file in full. Search the rest of the repository
   for each reader of a name that the program saves or looks up at run time, such as a config key or a localisation
   key. Find the test command of the files. Run `VERIFY --cleanup` once on the files. The cleanup's base is the files at
   the start of this run's turn. Write the scope as short lists in these sections:
   - Files: the paths. Put a space between two paths
   - Members in the scope: for each file that has other code too
   - Names outside the scope
   - Readers outside the scope: each reader and the reader's file and line
   - Refactor candidates: each entry of the run's refactor candidate list, as the run wrote the entry
   - Test command
   - Codebase kind: `generated` or `human` when the request or the `pyproject.toml` says so, or else `unknown`
2. **Word judge.** The judge must take the steps of R15-referents with `nar:words`. (R15-words-skill)
3. **Hunt.** Start two Hunts at once. The two briefs must differ only in the Hunt letter and the
   file of proposed rows. (R15-hunt-skill)
4. **Code.** Take the steps of the section **Code work** of this skill. (R15-code-subagent, R15-refactor-before-split)
5. **Second judge.** When you made a new name in step 4, start a new judge with the brief of step 2, and add the
   paragraph of the second judge.
6. **Review.** Take the steps of the section **Review** of this skill.
7. **Report.** Give the user the cleanup report and the line `The cleanup checks of this session are off.` The user's
   session gets only your last message, so write the whole report in your last message. When a hook returns a refusal
   of the end of your turn, take the step of the refusal, and write the whole report again with the changes of the step.

Replace each capitalized word in a template with the cleanup's value:
- REQUEST: the request in the user's words
- LIMITS: each limit on files and commands in the user's words, or `none`
- VERIFY: the `verify.py` command from the start of this skill
- FILES: the files of the scope. Put a space between two files
- SCOPE: the scope of step 1
- LANGUAGE SKILL: `nar:gtnh` for Java in a GTNH mod, `nar:python` for Python, or `nar:repo` alone for another language
- REPORT OF X: the report of step X
- NEW NAMES: the new names of step 4

**When you don't have the Agent tool, or when Claude Code refuses a subagent with `Subagent nesting limit reached`, stop
the cleanup and give the user this report:** (R15-thin-lead) At the depth limit, Claude Code leaves the Agent tool out
of a subagent.

> A Narrative cleanup runs subagents inside a subagent, and Claude Code's depth limit here is 1. Set the environment
> variable `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH` to 2 or more before Claude Code starts, such as
> `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=3 claude`, and ask for the cleanup again in the new session.

## Code work

1. Build a behaviour check before the first change. Run each entry point of the program on a copy of real data, and
   keep the outputs in `.narrative_cache`. When the program can't run here, run the scope's test command. Keep the base
   result for the report.
2. Merge the two Hunts' lists. Check each refactor and each rename against the code.
3. Make each refactor and each rename of the merged list in one tree, by step 1 of **Cleaning up comments** in nar:core.
   Leave out a refactor only when you find a reason against the refactor during the work. Don't count a change of an
   output, such as an error message, as a reason. Make the refactor, and list the behaviour change.
   (R15-clear-behaviour) Cut dead code by R15-dead-code. For each new name without a row in
   `.narrative_cache/proposed-a.md` or `.narrative_cache/proposed-b.md`, take the steps of R15-referents from **Describe
   the value** to **Pick another word** with `--proposed .narrative_cache/proposed-lead.md`. Don't edit
   `.narrative_cache/words.md` or the ledger. The second judge must write the rows.
4. Run the behaviour check of step 1 again, and compare the outputs with the base.
5. Take steps 2 to 5 of **Cleaning up comments** in nar:core for each comment and docstring of the
   files. Write the triage file to `.narrative_cache/triage.tsv`. Measure with `VERIFY --cleanup
   --triage .narrative_cache/triage.tsv` on the files.
6. Fix each finding, and judge each entry of each review list of the last run by **Prose review** in nar:core.

## Review

1. For each word with the verdict `multiple` in the second judge's report, give each definition but one a new word by
   R15-one-word. Leave a definition that is only in names outside the scope or in names with the mark `override`, and
   list each word that you leave with the reason. Before each rename, take the steps of R15-referents from **Describe
   the value** to **Pick another word** with `--proposed .narrative_cache/proposed-lead.md`, and move the rows of the
   renames to `.narrative_cache/words.md`.
2. For each entry of the refactor candidate list of the last `--cleanup` run, and for each function with 4 or more
   parameters, name the code change that makes the code simpler, and make the change.
3. Run the test command and the behaviour check, then `VERIFY --words --files FILES`, then `VERIFY --cleanup --triage
   .narrative_cache/triage.tsv` on the files. Fix each finding, and judge each entry of the run's review lists.

The cleanup report must have the lines of the last `--cleanup` run, the merged list with each refactor and each rename
made or left out with the reason, each code change and each behaviour change, each cut of dead code, the test result,
each finding that you left with the reason, the count of entries that you judged in each review list, the last line of
the last `--words` run, and each open item.

## Word judge

```text
You are the word judge of a cleanup. The cleanup's lead wrote this brief. Take only this brief's step.

The user's limits: LIMITS
The cleanup's scope:
SCOPE

Load nar:words with the Skill tool. Take the steps of R15-referents for a cleanup of FILES with VERIFY, until the last
line of `VERIFY --words --files FILES` is `judged M of M words`. Don't change the code. Give a word the verdict `skip`
when each name with the word in the files is in `Names outside the scope`, with a reason that starts with `outside`.

Return these items as short lists in your final message: the last line of the last `--words` run, each word with the
verdict `multiple` and the rows of each definition, and each word with the verdict `skip` and the reason.
```

For the second judge, add this paragraph after the scope. Replace NEW NAMES with the new names of step 4.

```text
The new names of the code step: NEW NAMES. Before you judge, move the row of each new name from
`.narrative_cache/proposed-a.md`, `.narrative_cache/proposed-b.md`, or `.narrative_cache/proposed-lead.md` to
`.narrative_cache/words.md`. Take the steps of R15-referents for each new name without a row.
```

## Hunt

```text
You are Hunt X of a cleanup. The cleanup's lead wrote this brief. Take only this brief's step. Don't edit a source
file. Propose changes, and the cleanup's lead makes the changes.

The user's limits: LIMITS
VERIFY: VERIFY
The cleanup's scope:
SCOPE
The words with the verdict `multiple`:
REPORT OF THE JUDGE

For Java in a GTNH mod, load nar:hunt-gtnh with the Skill tool. For another language, load nar:core and LANGUAGE SKILL.
Your file of proposed rows is `.narrative_cache/proposed-x.md`. Create the file with the table header of R15-referents.

Open each scope file in full, and answer these questions:
1. `[are there] situations where comments are used as a mitigation measure to avoid doing a code refactor?`
2. Which names would be clearer with a plainer or a fuller word? A short name may stay on a field of a domain object,
   such as `period` in `bill = Billing(...); bill.period`. Cases:
   - `ts` for the time that an invoice was sent → `sentAt`
   - `cnt` for the number of lines in an order → `lineCount`
   - a local `period` for a billing period → `billingPeriod`
3. Which guards would be clearer with the domain's word for the condition, or with a name for the step or for the
   defect that the code would have without the step? Cases:
   - `invoice.check()` before `chargeLateFee(invoice)` → `invoice.isPastDue()`
   - `user.isNew()` before `loadOnboardingAssets(user)` → `user.needsOnboardingAssets()`
4. For each word with the verdict `multiple`, propose a new word by R15-one-word for each definition but one. Give the
   judge's rows of each definition.

Search for dead code (R15-dead-code), near-identical lines, and values that a type of the codebase models already. For
each new name, take the steps of R15-referents from **Describe the value** to **Pick another word**. Put each new name
in one run of `VERIFY --words --name NAME... --proposed .narrative_cache/proposed-x.md` on the files, and pass `--open`
on each later run.

Return two lists in your final message:
- refactors, ranked, each with the files, the comments that the refactor makes unnecessary, and the net LOC
- renames, each with the name in the code, the new name, and the question behind the rename. The new names' rows are in
  proposed-x.md
```

In the first Hunt's brief, write `A` for X and `a` for x. In the second Hunt's brief, write `B` and `b`.
