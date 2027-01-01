Load nar:core, nar:page and nar:python. Then make one image of no-skill comment faults, with the flagged words
highlighted, in worktree `.claude/worktrees/dreamy-davinci-757cbf` of narrative-python. Leave everything uncommitted.

## The image the user wants

One image that fits on one screen: a list of real comments that Opus 5.5 wrote without the skill, one comment per line,
in a monospace font on a dark background. Each line has the task id in a narrow column on the left (`P8`, `P14`), then
the comment text. The faulty words of each comment are highlighted, with one colour for each fault, and a legend on the
image names each colour. The user's own sketch of the form, without highlights:

```
P8   30 days
P7   ticks
P14  FILE or DIR
P2   UTC; None while still active
P12  usage errors exit with status 2
P18  Keep the earlier record as root; not required, but tidy.
P14  A path holding an ignored or conflicting replica entry is already / excluded from S, so
     "existing is None" means nothing is there.
P10  index 0 is 7 flats, index 7 no accidentals, index 14 is 7 sharps
```

No code around the comments, and no comparison with the skill run on the image. About 20 to 30 lines, so the image
stays readable at the size of a chat message. Wrap a long comment onto an indented second line, and leave out a
comment that needs more than two lines.

## Background

`benchmark/readme-tables-2026-12/` holds the re-run of the README comment table: 20 round 10 tasks (P1 to P20), each
run once by Opus 5.5 without a plugin (`none`) and once with the `nar` plugin of master (`nar`). The review files are in
`reviews/none/` and `reviews/nar/`, and the table is `results/comment_table.md`. Without the skill, Opus 5.5 wrote 247
comment blocks. The eight faults for the highlights, with the rate per 100 blocks without and with the skill:

| Fault | No skill | Skill |
|---|---:|---:|
| sentence without a verb (`NAR029`) | 26.3 | 1.9 |
| semicolon | 12.1 | 1.9 |
| `every`, `never`, `whole`, `exactly` | 9.3 | 0.9 |
| clause joined by a colon | 8.1 | 0.0 |
| agent verb on a subject that can't act (`NAR017`) | 5.7 | 0.0 |
| `no`, `nothing` or `none` on a noun (`NAR025`) | 4.5 | 0.0 |
| free modifier | 3.2 | 0.0 |
| `it` or `its` after two nouns (`NAR022`) | 2.8 | 0.0 |

`fault_page.py` already reads the no-skill blocks, the marks of each block (`sessionBlocks()` and `markRows()` of
`comment_table.py`, with a stand-in for the `.lintenv` lookup of `claudish_table.py`, which the worktree doesn't have),
and the regex of the flagged words of each fault. Reuse that code. The page it wrote,
`results/no-skill-faults.html`, has code around each comment, which is the form the user didn't want.

## Steps

1. Pick the comments: about 20 to 30 no-skill blocks, with each of the eight faults on at least two lines, and a few
   short labels that restate the code (`30 days`, `ticks`), which the table doesn't count. Prefer short comments, and
   keep the pick reproducible with a fixed seed or a fixed list.
2. Mark the words at fault. Where a check flags a whole sentence (`NAR029`, `NAR017`), highlight the words at fault, such
   as the subject and the verb of `NAR017`, when `agentverbs.py` reports them, and otherwise the whole comment. Check
   each highlight by hand, and leave out a comment whose flag you judge wrong.
3. Write the list as one HTML page, `results/no-skill-faults-list.html`, by the rules of `nar:page`: a title, one line
   of context (Opus 5.5 without the skill, 247 comment blocks on the 20 tasks), the list, and the legend with the rate
   of each fault without and with the skill. Run `verify.py` of `nar:page` on the page, and take Prose review.
4. Render the image with headless Chrome, at the height of the page:
   `google-chrome --headless=new --hide-scrollbars --virtual-time-budget=8000 --window-size=1100,<scrollHeight>
   --screenshot=results/no-skill-faults-list.png file://<page>`. Open the image, and check that it fits on one screen
   and that each highlight is readable.
5. Send the image to the user with SendUserFile.

## Limits

- Don't change `README.md`, `comment_table.py`, the review files or the results tables.
- The comments come from benchmark runs, not the user's private data.
