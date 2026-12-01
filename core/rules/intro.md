
# Narrative comments and prose

These rules cover comments, docstrings, javadoc, error messages, help text and published pages, in
every language of Narrative. For code, load this skill together with `nar:repo` and the language
skill, such as `nar:python` or `nar:gtnh`. For a page outside a code repository, load this skill
together with `nar:page`. Checks run through the `verify.py` of the language skill or of
`nar:page`. For a language without a Narrative skill, such as C, C++, JavaScript, or Verilog, load
this skill together with `nar:repo`, and run the `verify.py` of this skill:

```bash
python3 "${CLAUDE_SKILL_DIR}/verify.py" . --since origin/main
```

**For a cleanup of comments, pass `--cleanup`.** (R15-refactor-first, R15-cleanup-snapshot) `verify.py` prints the code
lines and comment words of each changed file against the snapshot of the session, and the net LOC and net word count
of the change. The snapshot is the files at the first load of a Narrative skill in the session. When the run has
`--since REF`, a second line has the whole change since merge-base(HEAD, REF), such as the change of a PR. When the
cleanup started in an earlier session, pass the commit of the start with `--cleanup-base`. Put the net LOC and net word
count in the report.
Pass each triage file of step 2 of **Cleaning up comments** with `--triage`. (R15-triage-form)

**Take these steps in order.** (R11-steps-summary) Details are in **Procedures**, the last section
of `nar:<language>`.
1. Load this skill and `nar:<language>` before you plan a change, not only before you edit.
2. Make a batch of edits, then run `verify.py` once for the batch.
3. Open the output and review lists of that run in full. Do not filter the output with `grep`,
   `head`, or `tail`.
4. Fix every finding and answer every list entry from that one run, then run `verify.py` once more.
5. In the report, say how many entries of each list you checked, such as
   `checked 212 of 212 sentences`.

**Before you follow a limit of a brief, state in capitals who you take the limit to come from.** (R15-brief-limits) A
limit is a rule of the brief against part of the work, such as a ban on renames. Write the assumption where the user
reads the assumption, at the moment of the decision and in the report:
- `ASSUMPTION: THE BAN ON RENAMES IS THE USER'S, SO I LEAVE THE RENAMES OUT`
- `ASSUMPTION: AN AGENT WROTE THE BAN ON RENAMES, SO I MAKE THE RENAMES`

In these rules, a docstring is the doc comment of the language, such as a javadoc in Java, and a
function is a function or a method. `nar:<language>` names the language skill of the file. For
Python the skill is `nar:python`, and for Java in a GTNH mod the skill is `nar:gtnh`.
