### Verify

Run `verify.py` from the root of the mod, and don't run Spotless, javac, Checkstyle, PMD, or `javachecks.py`
directly.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" . README.md --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" --since origin/dev
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" src
```

**To check only what changed, pass `--since` with the commit before your edits**, in any repository: `--since HEAD`
for uncommitted edits, or `--since main` on a branch. In a repository with no commits, name the changed files as
paths, and do not filter the output. In a stacked PR, pass `--since` with the branch that you created the PR's branch
from, such as the branch of PR 2 for PR 3. (R11-since-any)

**In a PR to another project, pass `--since` with the base branch.** Upstream code breaks some rules of this skill.
`verify.py` then reports findings only on lines that the diff against `merge-base(HEAD, base)` adds or changes, and on
each line of an untracked file, and the author of the PR must fix only those findings. For each finding, read the line
of the base branch in `git diff`. List each finding whose line on the base branch breaks the rule too under `upstream
findings kept`, and ask the user once whether to fix those findings. (R11-upstream-ask)

**Ask the user before you name an identifier in an upstream convention, when `verify.py` flags the name as
`NAR130`.** For example, GT5's `MultiblockTooltipBuilder` has about 40 `TT_*` fields, such as `TT_machineType`. A new
`TT_parallels` field beside those fields breaks the Java naming convention. If the user approves, add the finding to
the keep-list that **noqa** describes. (J1-F06, J1-no-noqa)

`verify.py` runs one Gradle invocation with the init script `narrative.init.gradle`, at every
level of **Scope**:

1. `spotlessApply` (or `spotlessCheck` under `--no-fix`)
2. `compileJava` with the raw-type and unchecked warnings of javac
3. Checkstyle and PMD with the configs in `lang/java/tools/` beside `verify.py`

`javachecks.py` then reads the comments, runs the prose checks, and merges the three reports into
one list with NAR codes. When Gradle succeeds, `verify.py` writes seven lists to
`.narrative_cache/review-lists.txt`, the input to **Prose review**. Each language of the run has a heading in the file,
and a named page is under `other`, with an eighth list of the sections:

- sentences of comments and javadocs
- every verb whose subject cannot act
- every sentence with a pronoun
- every sentence with a free modifier
- each javadoc and member comment, and each method over 20 body lines (`NAR116`)
- each method and constructor with more than 3 parameters (`NAR131`)
- the refactor candidates of **Prose review** in `nar:core` (R15-refactor-first)

The `NAR116` list comes from the PMD report, and the `NAR131` list from the Checkstyle report, so a run with
`--prose-only` doesn't have these two lists. The file and the number of entries in each list are on the last line of the
output of the language. When Gradle fails, such as on code that does not compile, `verify.py` writes the lists without
`NAR116` and `NAR131`. When `--since` is given, the lists cover only the changed lines of the code and the pages. Otherwise each list
stops after 1000 entries, and the last line of the list has the command or the option for the rest. (J1-F01, J1-F09, J1-F14, J1-F15, J1-F16,
R11-same-workflow)

| exit | meaning |
|---|---|
| 0 | every check passed. Warnings may be printed |
| 1 | at least one finding, or the code does not compile or is not formatted |
| 2 | one of the causes in the list after this table |

`verify.py` exits 2 when:

- the toolchain, `gradle.properties`, `gradlew`, or a report is missing
- `enableModernJavaSyntax` or `forceToolchainVersion` has a value that no level of **Scope** lists
- `--since` doesn't name a commit
- the diff doesn't change a line
- `javachecks.py` stopped before the count line of the findings
- the review lists could not be written

Pass `--max-workers 1` on a busy machine. The job of each tool, the code table, and the tool defaults
that break rules of this skill are in `tooling.md`. Open `tooling.md` before you change a config.

**After an edit of comments or pages only, pass `--prose-only`.** Gradle does not run, so `verify.py` only re-wraps
the comments, runs the prose checks, and writes the five review lists without a Gradle report, in a few seconds.
Make the last run before the report a run without `--prose-only`.

`--since HEAD` covers the uncommitted edits of every language in one run. Name each changed page too, such as
`README.md`. Run `verify.py src` only when the user asks for the whole mod, because the run re-wraps the comments of
each file below `src`.
`--project DIR` makes `verify.py` check the mod in DIR. `--cache-dir DIR` puts `.narrative_cache`
in DIR, for a checkout that the agent may not write to. Pass `-` as a path to make `verify.py` read a page from
stdin, such as a draft that is not in a file yet.

Before the report, for each test that you wrote or changed, name the behaviour under test and whether the cases of
the test come from a generator, from boundary values, or from both. When a test has only one source, add the other.
(J1-P36)
