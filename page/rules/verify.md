## Verify a page

**Check the whole page in each turn with a change to the page.** (R13-whole-page) Run `verify.py` on
the whole page without `--since`, and apply the rules of this skill to the whole page once, after
the last edit of the turn. `verify.py` runs only the wording checks of `wording.py` and
`agentverbs.py` on a page, and runs without a `pyproject.toml`.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" docs/report.html --no-fix
```

For a cleanup, add `--prose-cleanup`. The last review list of the run has one entry for each section of the page. Label
each entry `keep`, `move`, or `cut` (R14-triage). The cleanup's base is the page at the start of the run's turn. In a
later turn of the same cleanup, pass the `--cleanup-base` that the first run printed, so the word counts cover the whole
cleanup.

A path of `-` is a page read from stdin, such as a draft that is not in a file yet. Take the steps
of **Prose review** (R10-prose-inventory) of `nar:core` for each review list of the run, and handle
each finding as R15-finding-fix of `nar:core` says.

**Take a screenshot of the page in a headless browser after a change to the style of a table or a
chart**, before you publish. (R13-look) Check each table and chart in the screenshot. A cell style
can break the columns of a table.

After the prose review, check the page against the rules of this skill with this checklist, one item at a time, and fix
each failure.

1. The title must be a noun phrase of two to five words, without:
   - a clause
   - a question
   - a finding
   - a word for the writer's work, such as `checked` or `read` (R13-heading-subject)

   Each heading must have the same form.
2. The page must not have any of these forms:
   - a promotional word or an intensifier (R13-promo-words, R13-importance)
   - a tagline heading, such as `Built for speed` (R13-tagline)
   - a denied strawman, such as `Not just X, but Y` (R13-strawman)
   - a question before the question's answer, such as `The result?` (R13-question-setup)
   - a label and a colon in running prose, such as `The fix: one line.` (R13-label-colon)
   - a closing line with a summary of the section, such as `In short, …` (R13-kicker)
   - a signpost, such as `Here's what you need to know` (R13-signposts)
   - a run of fragments, such as `Simple. Fast. Reliable.` (R13-fragments)
   - an exclamation mark (R13-punctuation)
   - an announcement of an end, such as `No more waiting` (R13-before-after)
   - two titles for one page, section, or card (R14-one-title)
3. Each term must be the system's name, the name that the readers use in their work, or a plain
   description. A coined term must recur on the page and have a definition at first use. Each term
   must have one meaning on the page.
4. The summary, if the page has one, must have the conclusion, status, and next step.
5. The page must not refer to material off the page or to the session.
6. Each section, paragraph, table, chart and table row must have a use for the reader. A paragraph
   must not have the values of a chart or a table in words, and data on one question must be in one
   chart or table.
7. Each note on method or provenance must be in a footnote.
8. Each chart must pass **Charts**, and must have these parts:
   - a title
   - axis labels with units
   - a legend inside the chart
   - gridlines
   - a colour for each series
   - one mark size
   - data up to the newest reading on the page (R13-update-all)

   Each diagram must pass **Diagrams**, and each table must pass **Tables**.
9. For a cleanup, the reply to the user must have the `keep`, `move`, or `cut` label of each
   section, and the share of the page that you cut or moved.
