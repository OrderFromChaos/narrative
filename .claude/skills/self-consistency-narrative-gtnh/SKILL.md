---
name: self-consistency-narrative-gtnh
description: Check the narrative-gtnh skill's own files against its own rules, so no violation reaches agents that load it. Covers the prose of lang/java/rules/*.md, the Java documents and README, the Java code examples in those files, the Python scripts and the fixtures. Use when the user asks for a self-consistency pass, a self-evaluation, or to re-apply the rules to the skill.
---

# Self-consistency of narrative-gtnh

Agents copy the wording and the examples of `lang/java/rules/*.md`, so a violation there is copied into
new code. Run every step from the repository root. Edit `lang/java/`, then run `python3 build_skills.py`,
because `skills/` is generated. Change nothing that a rule does not require, and commit
nothing.

1. **New rules since the last pass.** `git log -1 --format=%cs -- lang/java core` gives the date. Read every
   record of `tests/benchmark/decisions.jsonl` from that date on, and look for examples that a new rule
   makes wrong.

2. **Prose of the docs.** The wording checks one code at a time, without NAR012, because the docs
   cite decision ids as provenance:

   ```bash
   for code in NAR013 NAR014 NAR015 NAR016 NAR018; do PYTHONPATH=core/tools:lang/python/tools python3 lang/python/tools/checks.py --select $code lang/java/rules/*.md lang/java/architecture.md lang/java/tooling.md lang/java/README.md; done
   PYTHONPATH=core/tools:lang/java/tools ~/.local/share/narrative/lintenv/bin/python core/tools/agentverbs.py lang/java/rules/*.md lang/java/architecture.md lang/java/tooling.md lang/java/README.md
   PYTHONPATH=core/tools:lang/java/tools ~/.local/share/narrative/lintenv/bin/python core/tools/agentverbs.py --review lang/java/rules/*.md lang/java/architecture.md lang/java/tooling.md lang/java/README.md
   ```

   Known and accepted: in the rule modules, the NAR014, NAR016 and NAR018 hits on the lines with the banned
   words as examples, the NAR017 misparses `value knowing` and `Comments thinking`, which the Python skill
   has too, the NAR017 misparse `each flagged` (`re-wraps each flagged javadoc paragraph`), and the
   NAR022 hit `its state` in the quoted Forge log message. In `lang/java/README.md`, the NAR014 hit on the list
   of findings. Take the steps of **Prose review** in `lang/java/rules/prose-review.md` for each pair of the review list.

3. **Java examples.** Write each fenced `java` block of `lang/java/rules/*.md` and `lang/java/*.md` to a `.java` file in the
   scratchpad, and run `javachecks.py` on them for the comment checks:

   ```bash
   PYTHONPATH=core/tools:lang/java/tools ~/.local/share/narrative/lintenv/bin/python lang/java/tools/javachecks.py <scratch>/examples/
   ```

   The blocks are fragments, so NAR118 on them is expected. Every other finding is a fault in an
   example. An inline example in backticks, such as `` `// the vendor closes idle sockets at 60 s` ``,
   is not covered. Read those by hand.

4. **Python scripts**, with the toolchain of the Python skill, from a scratch directory whose
   `pyproject.toml` is `lang/python/tools/pyproject-snippet.toml`. The scripts import modules of
   `core/tools/`, so `MYPYPATH` names both directories:

   ```bash
   cd <scratch> && MYPYPATH=<repo>/core/tools:<repo>/lang/java/tools PATH=<repo>/.lintenv/bin:$PATH <repo>/.lintenv/bin/python <repo>/verify.py --venv <repo>/.lintenv <repo>/lang/java/tools/javachecks.py <repo>/lang/java/tools/codeprose.py <repo>/lang/java/tools/check.py <repo>/tests/java/run_fixtures.py <repo>/tests/java/run_rewrap.py <repo>/tests/java/run_review.py
   ```

   All 7 checks must pass.

5. **Fixtures**: `python3 tests/java/run_fixtures.py --gradle <gradle>` must report 0 files with the wrong codes.
   One Gradle run at a time, at `nice -n 19`. `~/.local/share/narrative/lintenv/bin/python
   tests/java/run_rewrap.py` and `tests/java/run_review.py`, with the same interpreter, must each report 0
   cases wrong.

6. **Records and build**: `python3 verify_docs.py` must report 0 problems.

7. **Fix and report.** Fix a clear violation in place. A change to a rule must go to the user first. Run the steps
   again. After the user commits and pushes, the plugin `nar@narrative` updates itself.
