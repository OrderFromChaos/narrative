---
name: repo
description: "The Narrative rules for a change in a code repository, such as a change to code, comments, docstrings, error messages or a README. The rules cover the scope of a change, and apply to the lines you changed, checked with verify.py --since. $nar:python and $nar:gtnh load this skill between $nar:core and the rules of the language. For C, C++, JavaScript, TypeScript, or Verilog, load this skill directly, and run the verify.py of $nar:core."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" repo --codex
```

**Before you write or review anything, load the skill `$nar:core` by reading the installed skill instructions**, unless
`$nar:core` is loaded already. This skill has the rules for a change in a code repository.

# Narrative: changes in a code repository

These rules cover a change in a code repository. A change can touch:
- code, comments, docstrings and javadoc
- error messages and help text
- pages such as a README or a file under `docs/`

`$nar:python` and `$nar:gtnh` load this skill, and this skill loads `$nar:core`. For a change in a
language without a Narrative skill, such as C, C++, JavaScript, or Verilog, load this skill
directly. For a page outside a repository, such as a findings page or a proposal, load `$nar:page` in
place of this skill.

## Scope of a change

**Give a change one intent.** (R15-scope-intent) When the change goes in a PR, give the PR that intent alone. Judge each
code change by the intent of the change. In a PR that reworks the billing clock, move the clock code into a new
`BillingClock` class. In a PR that fixes one late-fee bug in the same code, leave the clock code in place. In a
repository with commits, run `verify.py` with `--since`, as under **Verify** in `$nar:<language>`, so the checks and the
review lists cover only the lines you changed. For a language without a Narrative skill, run the `verify.py` of
`$nar:core`.

**Take the kind of codebase from the first of these signals that the task has:** (R15-codebase-kind)
1. the user's words, such as `the code is AI-generated`
2. `codebase = "generated"` or `codebase = "human"` under `[tool.narrative]` in the `pyproject.toml` of a Python project
3. a PR to another project, whose codebase you take as human
4. one question to the user

In a generated codebase, make each code change that a reviewer would ask for, such as a change that
makes a comment unneeded or a cut of dead code (R15-dead-code), inside the scope of the user's
request. In a human codebase, keep to the intent of the change, and list in the report each code
change that you left out.

When you rewrite part of a page, the rules of this skill and of `$nar:core` cover the section you
changed. (R10-published-prose, R13-repo-scope) When the other sections are clearly written by an
LLM, suggest a cleanup of those sections in the report, and leave them unchanged. Check the other
sections of a page that a person wrote only when the user asks.