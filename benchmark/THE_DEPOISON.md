# Examples against R14-needless-the

## Summary

35 examples in `core/rules`, `page/rules`, `page/categories` and `lang/*/rules` have `the` after the
arrow. Eight of the 35 break `R14-needless-the`. The project owner approved the eight fixes below on
2026-11-30, and the fixes are in the rule files. The other 27 keep `the`, because each sentence without
`the` isn't correct English, such as `the first bad row`, `the policy's timezone` and `check the
invoice against the order`.

## Suggested fixes

| # | Place | Today | Suggested |
|---|---|---|---|
| 1 | `core/rules/comments.md:116` | `the API returns 200 with an error body for a bad key` → `the API returns 200 with an error body for a bad key. Check the body too` | `API returns 200 with an error body for a bad key` → `API returns 200 with an error body for a bad key. Check the body too` |
| 2 | `core/rules/comments.md:191` | `totals are floats, as in the parser` → `the parser computes in float too` | `totals are floats, as in the parser` → `parser computes in float too` |
| 3 | `core/rules/comments.md:267` | `the fields that no parser reads` → `the fields that parseInvoice() doesn't read` | `fields that no parser reads` → `fields that parseInvoice() doesn't read` |
| 4 | `core/rules/comments.md:357` | `without the retry, the first request after idle time fails` → `the endpoint drops the first request after idle time. Retry once` | `without the retry, the first request after idle time fails` → `endpoint drops the first request after idle time. Retry once` |
| 5 | `page/categories/pr.md:13` | `Refactor HarvesterItem` → `Stop the harvester from losing durability in creative mode` | `Refactor HarvesterItem` → `Stop harvester from losing durability in creative mode` |
| 6 | `page/categories/pr.md:14` | `Cover changes` → `Keep the covers of a machine when the machine is picked up` | `Cover changes` → `Keep machine covers when the machine is picked up` |
| 7 | `page/rules/charts.md:14` | `Bus delays before a breakdown` → `Bus delays around the 5 breakdowns on route 12` | `Bus delays before a breakdown` → `Bus delays around 5 breakdowns on route 12` |
| 8 | `page/rules/rhetoric.md:10` | `The oven isn't the bottleneck, the proofing is` → `The oven waits on the proofing. Each tray is proofed before the oven is free.` | `Ovens aren't the bottleneck, proofing is` → `Ovens wait on proofing. Each tray is proofed before an oven is free.` |

## Notes on the fixes

- Fixes 1, 3 and 8 change the text before the arrow too, so the example shows only the fault of the
  rule of the example.
- Fixes 5 and 6 are titles of a PR, where an agent copies the form of the example.
- Fix 6 has a noun before a noun, `machine covers`. The rewrite `top layer edges` of the project
  owner has the same form.
- Fix 8 opens with `Ovens` in place of `The oven`, because an agent copies an example that opens
  with `The`.

## Examples after the pass of 2026-12-01

After `nar:pr` version 1, four agents took out about 180 needless `the` from the prose of
`core/rules`, `page/rules`, `page/categories` and `lang/python`. The agents left the 16 examples
below as they were, because a change to an example is the project owner's choice. Each row has the
passage before, with deleted words struck through, and the passage after, with added words in
italics. Rows 1, 10 and 12 to 16 are comments or docstrings in a code example. The project owner
approved the 16 rows on 2026-12-01, and the rows are in the rule files. The project owner
called the text after of row 1 terrible prose, and kept the row for the two removals. The form of that text,
a problem and a short fragment as the fix, is a Claudish flag in `eval/units/claudish_inbox.jsonl`.

| # | Place | Rule | Before | After |
|---|---|---|---|---|
| 1 | `core/rules/comments.md:120`, a good Fence comment | `R10-period-join`, and the logic | ~~we want to make sure~~ deleting an item ~~doesn't shift the unvisited~~ indices. ~~Therefore, walk~~ backwards | deleting an item *shifts later* indices. *Walk* backwards |
| 2 | `core/rules/comments.md:142` | `R14-needless-the` | NEVER write to ~~the~~ audited readings | NEVER write to audited readings |
| 3 | `page/rules/reader.md:18`, the example list of inferences | `R14-needless-the` | which stops cause ~~the~~ Monday delays. The user asked about ~~the~~ Monday delays | which stops cause Monday delays. The user asked about Monday delays |
| 4 | `page/rules/reader.md:20` | `R14-positive-form` | The cause of the delays ~~isn't known yet~~ | The cause of the delays *is still unknown* |
| 5 | `page/rules/diagrams.md:4` | `R14-positive-form` | The till ~~can't take an order while the shop is closed~~ | The till *takes orders only while the shop is open* |
| 6 | `page/rules/scope.md:21`, both sides of the arrow | `R14-positive-form` | Exports ~~before~~ this version ~~don't have~~ a route column → Exports ~~before~~ 1.1.0 ~~don't have~~ a route column | Exports *from* this version *on have* a route column → Exports *from* 1.1.0 *on have* a route column |
| 7 | `page/rules/terms.md:52` | `R14-short-phrase` | puts the late trip above the ~~trip on time~~ in 90% of pairs | puts the late trip above the *on-time trip* in 90% of pairs |
| 8 | `page/categories/brief.md:27` | `R14-positive-form` | ~~A driver change doesn't fix the Monday delay~~ | *Monday delays persist after a driver change* |
| 9 | `page/categories/pr.md:44` | `R14-needless-the` | #388 moves ~~the~~ harvester recipes | #388 moves harvester recipes |
| 10 | `lang/python/architecture.md:81` | `R14-needless-the`, the list case | Yes. The pattern and ~~the~~ fold are the PEP 503 rule. | Yes. The pattern and fold are the PEP 503 rule. |
| 11 | `page/rules/verify.md:19`, the bold sentence of `R13-look` | `R12-no-perception-verb` | **~~Look at~~ the page in a browser after a change to the style of a table or a chart** | ***Open* the page in a browser after a change to the style of a table or a chart** |
| 12 | `lang/python/rules/file-layout.md:24` | `R14-needless-the` | ~~the~~ workflow functions follow, in first-call order | workflow functions follow, in first-call order |
| 13 | `lang/python/rules/file-layout.md:31` | `R14-needless-the` | ~~the~~ types go LAST, after the high-level design | types go LAST, after the high-level design |
| 14 | `lang/python/rules/docstring-rules.md:24` | `R14-needless-the` | ~~The paths~~ inside a team sort by (-size, path) | *Paths* inside a team sort by (-size, path) |
| 15 | `lang/python/rules/module-docstring.md:29` | `R14-needless-the`, the list case | the file, ~~the~~ database or ~~the~~ arguments were unusable | the file, database or arguments were unusable |
| 16 | `lang/python/rules/module-docstring.md:20` | `R14-positive-form` | The program ~~does not modify~~ an existing table. | The program *leaves* an existing table *unchanged*. |

Notes:
- Row 1 is in the list of good Fence comments, so an agent copies `we want to make sure` and
  `Therefore`. The text before is correct: the loop walks backwards, so a deletion shifts only
  indices that the loop has visited. The project owner chose the text before for its forward order of
  reasoning (`R10-period-join`). The text after has the same order.
- Row 8 opens with `Monday delays` in place of `The Monday delay`, because an agent copies an example
  that opens with `The`.
- Row 11 changes a bold rule, and a change to a bold rule is a rule change.
- In rows 4, 5 and 16, `the` stays, because the sentence without `the` isn't correct English.
