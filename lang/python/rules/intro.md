
# Narrative Python

**Spend the reader's effort on the design, and spare the reader any diff by rote.** (R2b-P0)
Every rule below is a case of this first principle or of the second principle, which is stated
once, below.

Four near-identical lines that differ in one token make the reader compare them token by token, and
each comparison is a chance to miss the difference. When one parameterised call replaces the four
lines, the reader doesn't compare lines.

These rules follow from the first principle:
- DRY (don't repeat yourself)
- one name for each thing
- one order for parallel items
- one form for parallel code

When two rules conflict, follow the rule under which the reader diffs less.

The second principle covers a representation choice. **Prefer a form that the type checker and the
IDE can follow**, even when a looser form is more flexible. A `dict[str, Any]` of state passes
`mypy --strict` only with a `cast()` or a key lookup at each use. Typed attributes pass with
neither. (R3-P2-rank)

**Take these steps in order.** (R11-steps-summary) Details are in **Procedures**, the last section.
1. Load `nar:core` and this skill before you plan a change.
2. Run `verify.py` once on the files of the task: after a batch of edits, or on the files of a
   review without edits.
3. Open the output and review lists of that run in full. Do not filter the output with `grep`, `head`, or `tail`. When
   the output is too long for the run's result, `verify.py` prints the path of `verify-output.txt`. Open the whole file.
   (R15-verify-output)
4. Fix every finding and answer every list entry from that one run, then run `verify.py` once more.
5. In the report, say how many entries of each list you checked, such as `checked 212 of 212 sentences`.

The rules of this skill apply to each module of a package as they apply to a single-file program.

`architecture.md` has the rules between files:
- which module may import which
- where a shared type belongs
- when one file becomes several
- which modules may import a third-party package

Open `architecture.md` when the program spans more than one module or imports a third-party
package.

The reason for each rule is in the rule's text. The id after a rule is provenance only. The ids
resolve in `tests/benchmark/decisions.jsonl` in the source repository,
`github.com/OrderFromChaos/narrative`. That repository does not ship with the skill. **Each rule of
this skill has an id, or a check of `verify.py` or of a linter.**
