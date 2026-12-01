
# Narrative Python

**0% of reader effort on rote diffing, 100% on design.** (R2b-P0) Every rule below is a case of
that, or of the second principle, to prefer what the type checker and IDE can follow.

Four near-identical lines that differ in one token make the reader compare them token by token, and
every comparison is a chance to miss the difference. One parameterised call removes the comparison.

This is the root of DRY, of one-name-for-one-thing, of consistent ordering, and of the ban on
gratuitous variation. When two rules conflict, follow the rule under which the reader diffs less.

Second principle, for representation choices: **prefer what the type checker and IDE can follow**,
even when a looser form is more flexible. State in a `dict[str, Any]` passes `mypy --strict` only
with a `cast()` or a key lookup at every use. Typed attributes pass with neither. (R3-P2-rank)

**Take these steps in order.** (R11-steps-summary) Details are in **Procedures**, the last section.
1. Load `nar:core` and this skill before you plan a change, not only before you edit.
2. Make a batch of edits, then run `verify.py` once for the batch.
3. Open the output and review lists of that run in full. Do not filter the output with `grep`,
   `head`, or `tail`.
4. Fix every finding and answer every list entry from that one run, then run `verify.py` once more.
5. In the report, say how many entries of each list you checked, such as `checked 212 of 212 sentences`.

**This document applies to every file, however many there are.** Naming, layout, types, errors, and
docstrings apply to each module of a package exactly as they apply to a single-file program.

`architecture.md` adds what happens **between** files: which module may import which, where a shared
type belongs, when one file becomes several, and which modules may import a third-party dependency.
Open `architecture.md` when the program spans more than one module or imports a third-party
package. Skip it for a single-file program, where `architecture.md` doesn't apply.

The reason for each rule is in the rule's text, so follow the text and not the id after the rule. The
ids are provenance. They resolve in `benchmark/decisions.jsonl` in the source repository,
`github.com/OrderFromChaos/narrative`. That repository does not ship with the skill. **A rule
without an id or a linter behind the rule does not belong here.**

