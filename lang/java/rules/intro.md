
# Narrative Java

**Write code so that a reader spends effort on the design and none on comparing near-identical lines.** (R2b-P0)

Four near-identical lines that differ in one token make the reader compare them token by token, and a reader can
miss the difference in any comparison. When the code makes one parameterised call in place of the four lines, the
reader doesn't need to compare them.

These rules follow from the principle:
- DRY
- one name for each thing
- a consistent order
- no gratuitous variation

When two rules conflict, follow the rule that leaves fewer near-identical lines to compare.

**Prefer a form that javac and the IDE can follow, such as a type in place of a string key, even when a looser form is
more flexible.** (R3-P2-rank)

<!-- cut: hunt -->**Take these steps in order.** (R11-steps-summary) The details are in **Procedures**, the last section.
1. Load `nar:core` and this skill before you plan a change or start a review.
2. After your edits, run `verify.py` once for all edits since the last run. For a review without edits, run
   `verify.py` once on the files under review.
3. Open the output and the review lists of that run in full. Don't filter the output with `grep`, `head`, or `tail`.
   When the output is too long for the run's result, `verify.py` prints the path of `verify-output.txt`. Open the whole
   file. (R15-verify-output)
4. Fix each finding and answer each list entry of that run, then run `verify.py` once more.
5. In the report, give the number of entries that you answered in each list, such as `answered 212 of 212 entries`.<!-- end cut -->

`architecture.md` has the rules between packages:
- which package may use which
- where a shared type belongs
- when to split a class
- how a mod contains an optional mod

Open `architecture.md` when the change spans more than one package or touches another mod. `tooling.md` has the job
of each tool, and each tool default that conflicts with a rule of this skill. Open `tooling.md` before you change a
config.

The reason for each rule is in the text of the rule, so follow the text and not the id after the rule. Each id is the
key of an entry in `tests/benchmark/decisions.jsonl` in `github.com/OrderFromChaos/narrative`. That repository doesn't ship
with the skill. **Each rule of this skill has an id or a check behind the rule.**
