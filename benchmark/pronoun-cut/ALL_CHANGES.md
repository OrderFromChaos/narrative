# Pronoun-cut changes

The test files have 11 sentences with `its` or `their` that a session changed.[^files] Each row has the sentence of the
input, the sentence from the session without the rule `R16-pronoun-cut`, and the sentence from the session with the
rule.

## Pronoun cut

| Input | Without the rule | With the rule |
|---|---|---|
| A worktree then gets the file from its base commit | A worktree then gets the file from the base commit of the worktree | A worktree then gets the file from the base commit |
| a constant moved into its function stays ALL_CAPS | unchanged | a constant moved into a function stays ALL_CAPS |

## Noun written twice

| Input | Without the rule | With the rule |
|---|---|---|
| An ignored team runs its own billing, so its billing lines leave the report too. | An ignored team pays for its resources separately, so the billing lines of the team are dropped too. | Ignored teams run billing themselves, so the billing lines of an ignored team leave the report too. |

## Sentence reworded without the phrase

| Input | Without the rule | With the rule |
|---|---|---|
| the changes unpacked into their bounding box, or null above MAX_GRID_CELLS. | `grid` has the changes unpacked into the bounding box of the changes, or is null when the box has more than `MAX_GRID_CELLS` cells. | `grid` is null when the bounding box of the changes has more than `MAX_GRID_CELLS` cells. |
| Check each descriptive word against its source by step 2 of the rewrite. | unchanged | Check each descriptive word against the code, or against the documentation of the language or the library. |
| A one-off script may still use a banned one, with `# ruff: noqa: TID251` in its module. | unchanged | A one-off script may use a banned ORM when the script has `# ruff: noqa: TID251`. |
| errors='replace' keeps one bad byte from aborting a whole load -- the row it lands in is rejected on its own merits instead, and the other rows still arrive. | The default errors='strict' would raise UnicodeDecodeError at the first invalid UTF-8 byte and stop the load. | errors='replace' puts U+FFFD in place of the byte, and the row with the byte goes through the same checks as each other row. |
| A row that cannot be parsed is counted and dropped, because one bad row must not cost the whole fleet its check. | cut | A malformed row is counted in `malformed_rows` and left out of `by_device`. |

## Sentence cut

| Input | Without the rule | With the rule |
|---|---|---|
| Build the view, and unpack the changes into an array over their bounding box when the box has at most {@link #MAX_GRID_CELLS} cells. | cut | cut |
| Classify each device against its own tolerance, keeping going past the ones it cannot judge. | cut | cut |
| A mean outside the range of its own inputs is the classic sign of the window being taken from the wrong end or of a divisor that does not match the count summed. | cut | cut |

[^files]: Each session cleans up 20 sample files of one kind: pages, Python, or Java. The rows come from the 6 diffs
    `draft4-*.diff` in this folder and `part1-*-post-fplg.diff` in `benchmark/indicative-requirement/smoke/`. A row is a
    sentence with `its` or `their` on a line that a session removed. Neither session added a sentence with `their`. The
    session without the rule added one `its`, in the row under **Noun written twice**.
