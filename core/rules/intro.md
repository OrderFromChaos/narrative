
# Narrative comments and prose

These rules cover these texts in each language, with or without a Narrative skill:
- comments
- docstrings
- error messages
- `--help` text
- published pages

In these rules, a docstring is the doc comment of the language, such as a javadoc in Java, and a
function is a function or a method. `nar:<language>` names the language skill of the file, such as
`nar:python` for Python and `nar:gtnh` for Java in a GTNH mod.

Load this skill together with the other skills for the text, and run the `verify.py` of one skill:
- For code in a language with a Narrative skill, load `nar:repo` and `nar:<language>`, and run the
  `verify.py` of `nar:<language>`.
- For code in a language without a Narrative skill, such as C, C++, JavaScript, or Verilog, load
  `nar:repo`, and run the `verify.py` of this skill.
- For a page outside a code repository, load `nar:page`, and run the `verify.py` of `nar:page`.

Run the `verify.py` of this skill with this command:

```bash
python3 "${CLAUDE_SKILL_DIR}/verify.py" . --since origin/main
```

**For a cleanup of comments, pass `--cleanup` to the `verify.py` that you run.** (R15-refactor-first, R15-cleanup-start)
`verify.py` prints the code lines, the comment words, and the docstring words of each changed file, at the base and now.
Then `verify.py` prints the net LOC (the change of the lines of code) and the net word count (the change of the comment
words and the docstring words) of the change. The base is the files at the start of the turn of the first `verify.py
--cleanup` run of the cleanup. A cleanup that `/nar:cleanup` starts ends with the lead subagent. A cleanup in the user's
session ends with the turn. A move of `HEAD` ends a cleanup too, and the next `--cleanup` run starts a new cleanup. To
measure a later turn or session of a cleanup from the same base, pass the `--cleanup-base` that the first run printed,
or the commit at the cleanup's start. When the run has `--since REF`, `verify.py` prints the net LOC and the net word
count since merge-base(HEAD, REF) on a second line, such as for a PR. Put both lines in the report. Pass each triage
file with `--triage`. A triage file must have a line with `cut` or `keep` and a reason for each fact of the comments, by
step 2 of **Cleaning up comments** in this skill. (R15-triage-form)

**Take these steps in order.** (R11-steps-summary) Details are in **Procedures**, the last section
of `nar:<language>`.
1. Load this skill and the other skills for the text before you plan a change.
2. Make a batch of edits, then run `verify.py` once for the batch.
3. Open the output and review lists of that run in full. Do not filter the output with `grep`, `head`, or `tail`. When
   the output is too long for the run's result, `verify.py` prints the path of `verify-output.txt`. Open the whole file.
   (R15-verify-output)
4. Fix each finding, and judge each entry of the review lists of that run. Then run `verify.py` once
   more.
5. In the report, say how many entries of each list you judged, such as `judged 212 of 212 entries`.

**Before you follow a limit of a brief, state in capitals who you take the limit to come from.** (R15-brief-limits) A
limit is a rule of the brief against part of the work, such as a ban on renames. Write the assumption in chat when you
decide, and again in the report:
- `ASSUMPTION: THE BAN ON RENAMES IS THE USER'S, SO I LEAVE THE RENAMES OUT`
- `ASSUMPTION: AN AGENT WROTE THE BAN ON RENAMES, SO I MAKE THE RENAMES`
