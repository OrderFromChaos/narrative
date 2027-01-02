### Verify

Run `verify.py`. Do not call tools by hand.

```
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" . README.md --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" . --since origin/main
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" .
```

Pass `verify.py` any path. Every Python file below that path is checked, and each file of another language that
`verify.py` reads. Run `verify.py` from the
project root, because the default `--config` is `./pyproject.toml`. `verify.py` rewrites files with
`checks.py --rewrap`, `ruff check --fix`, and `ruff format`, unless you pass `--no-fix`. For each
tool that fails, `verify.py` prints that tool's output. Pass `--cache-dir DIR` to put
`.narrative_cache` in DIR, such as when you may not write in the checkout. A path of `-` is a
page read from stdin, such as an unsaved draft.

`--since HEAD` covers the uncommitted edits of every language in one run. Name each changed page too, such as
`README.md`. Run `verify.py .` only when the user asks for the whole project, because the run re-wraps the comments of
each file in the project.

**To check only what changed, pass `--since` with the commit before your edits**, in any repository: `--since HEAD`
for uncommitted edits, or `--since main` on a branch. In a repository with no commits, name the changed files as
paths, and do not filter the output. In a stacked PR, pass `--since` with the branch that you created the PR's branch
from, such as the branch of PR 2 for PR 3. (R11-since-any)

**In a PR to another project, pass `--since` with the base branch.** Upstream code already breaks
some rules of this skill, so leave a finding on a line outside the changes of the PR. `verify.py`
reports only lines added or changed since `merge-base(HEAD, base)`, and each line of an untracked
file. A finding on a `def` or `class` line counts for every line of the
definition, and a finding in a comment or docstring counts for every line of the passage. When
`--since` is given, `verify.py` applies a fix of `ruff check` only when the fix edits a changed
line, and `ruff format` formats only changed lines. When the project's `pyproject.toml` is not a
Narrative config, pass `--config` with a copy of `pyproject-snippet.toml` named `pyproject.toml`,
outside the project. When the base version of a changed line or definition has a reported finding
too, such as a function over the length limit before the PR, list the finding under
`upstream findings kept`, and ask the user once whether to fix those findings. (R11-upstream-ask)
(R11-since, R11-same-workflow)

**For a cleanup of comments, pass `--cleanup`.** (R15-refactor-first, R15-cleanup-start) `verify.py` prints the number
of code lines, comment words, and docstring words of each changed file, against the base of the cleanup, and the net LOC
and net word count of the change. The base is the files at the start of the turn of the first `verify.py --cleanup` run
of the cleanup. A cleanup that `/nar:cleanup` starts ends with the lead subagent. A cleanup in the user's session ends
with the turn. A move of `HEAD` ends a cleanup too, and the next `--cleanup` run starts a new cleanup. When the run has
`--since REF`, `verify.py` prints a second line with the same counts for the change since `merge-base(HEAD, REF)`, such
as a whole PR. To measure a later turn or session of a cleanup from the same base, pass the `--cleanup-base` that the
first run printed, or the commit at the cleanup's start. Put the net LOC and net word count in the report. Pass with
`--triage` each file of `keep` and `cut` lines from step 2 of **Cleaning up comments** in `nar:core`. (R15-triage-form)

`verify.py` resolves every tool to an absolute path. **Do not replace `verify.py` with a loop that greps tool output
for findings.**
When a missing binary or config produces empty output, such a loop reads the empty output as a pass.

`verify.py` runs these tools in this order, so that a fix by one tool doesn't undo a fix by an earlier tool:

1. `checks.py --rewrap`
2. `ruff check --fix`
3. `ruff format`
4. `pylint`
5. `mypy --strict`
6. `checks.py`
7. `vermin`
8. `agentverbs.py`

A run with exit 0 or 1 writes seven lists to `.narrative_cache/review-lists.txt`, the input to **Prose
review**. Each language of the run has a heading in the file, and a named page is under `other`:

- every sentence of every comment and docstring
- every verb whose subject cannot act
- every sentence with a pronoun
- every sentence with a free modifier
- each docstring and member comment, and each function over 20 body lines (`NAR116`)
- each docstring summary line whose words are all in the name of the function, the parameters, or the first line of
  the body (R15-raises-only)
- the refactor candidates of **Prose review** in `nar:core` (R15-refactor-first):
  - each comment on a class field
  - each sentence of a comment or docstring in two or more places
  - each function body that matches another body after `verify.py` blanks the names, except a name after `.`, the
    strings, and the numbers

The file and number of entries in each list are on the last line of the output. When `--since` is
given, the lists cover only changed lines of code and pages. Otherwise each list stops after 1000
entries, and the last line of the list has the command or the option for the rest. `verify.py` keeps spaCy results of each comment in
`.narrative_cache/`, in the current directory or in the `--cache-dir` directory, so a run after a
small change parses only changed comments. (R11-lists-on-failure, R11-page-inventory,
R11-list-pages, R11-prose-cache)

| exit | meaning |
|---|---|
| 0 | every tool passed |
| 1 | at least one tool had a finding |
| 2 | toolchain or config is missing, so `verify.py` didn't check a file, or review lists could not be written |

The job of each tool, and the tool defaults that break rules of this skill, are in `tooling.md`. For
example, `ruff check --fix` collapses blank lines after imports, and the `SIM114` fix merges branches
and loses type narrowing. Open `tooling.md` before you change config.

