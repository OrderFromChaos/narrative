# Narrative: changes in a code repository

These rules cover a change in a code repository. A change can touch:
- code, comments, docstrings and javadoc
- error messages and help text
- pages such as a README or a file under `docs/`

`nar:python` and `nar:gtnh` load this skill, and this skill loads `nar:core`. For a change in a
language without a Narrative skill, such as C, C++, JavaScript, or Verilog, load this skill
directly. A page outside a repository, such as a findings page or a proposal, follows `nar:page` in
place of this skill.

## Scope of a change

**Fit a change in one PR, and give the PR one intent.** (R15-scope-intent) Judge each code change by the intent of
the PR. The size of the change isn't the test. A PR that reworks the billing clock gets the `BillingClock` class. A PR
that fixes one late-fee bug in the same code doesn't. When the codebase is large, run `verify.py` with `--since`, as
under **Verify** in `nar:<language>`, so the checks and the lists cover only the lines you changed. For a language
without a Narrative skill, run the `verify.py` of `nar:core`.

**Take the kind of codebase from the first signal on this list:** (R15-codebase-kind)
1. the user's words, such as `the codebase is AI-written`
2. `codebase = "generated"` or `codebase = "human"` under `[tool.narrative]` in the project's `pyproject.toml`
3. a PR to another project, which is a human codebase
4. one question to the user

In a generated codebase, make each code change that a reviewer would ask for, in the scope the user asked for. In a
human codebase, keep to the intent of the PR, and list in the report each code change that you left out.

When you rewrite part of a page, the rules cover the section you changed. (R10-published-prose, R13-repo-scope) If the
rest of the page is clearly written by an LLM, suggest cleaning the rest, and do not change the rest unasked. A page
that a person wrote and you did not change is left as written, unless the user asks for the page to be checked.