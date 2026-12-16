---
name: brief
description: "Write or review a findings brief in the Narrative house style: a page on an investigation in progress, such as a root-cause analysis, kept current. Current best understanding only, a status on each claim, data sources first, an executive summary, one fact on one page, and next steps. Loads $nar:page and $nar:core."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" brief --codex
```

**Before you write or review a page, load the skills `$nar:core` and `$nar:page` by reading the installed skill instructions**, unless they are loaded already. This skill has the rules for the kind of page in the title
of this skill.

# Narrative: findings pages

A findings page is a page on an investigation in progress, such as a root-cause analysis, for the
people who work on the problem. Examples are `Route 12 Delays`, `Oven Temperature Drift`, and
`Collapsed Sourdough`.

**Keep the page current.** (R13-brief-current) Update the page when new data arrives, before you end
the turn. When you add new text, delete:
- superseded text, such as stale counts
- finished plans
- answered questions

**Give each claim a status, and change the status with the data.** (R13-brief-status) Give each
claim one of the statuses `confirmed`, `strong evidence`, or `hypothesis`. Before you give a claim a
status, check the data already collected, such as exports, logs, and photos.

**Describe data sources before the data.** (R13-brief-sources) Put each source on a separate line,
and give the source a status (R13-brief-status). A timetable from another city's bus operator has
the status `hypothesis`.

**Open with the title and an executive summary**, as under **Structure** in `$nar:page`.
(R13-brief-summary)

**State a fact on one page, and link to that page from other pages.** (R13-brief-one-page) For
example, a page on route 12 delays has the conclusions, and links to a depot logs page with the GPS
charts, route maps, and fault codes.

**List the next investigation steps, and record what the user ruled out.** (R13-brief-next) Leave a
ruled-out question closed. For example, after the result `Monday delays persist after a driver
change`, list the driver as a ruled-out cause.

**Put the runs of an investigation in one test-plan table.** (R13-test-plan) Give the table a row
for each planned or finished run, and a column for each condition the runs vary. Write yes or no in
each condition cell, and give each of the two values a colour, such as green for yes and grey for
no. Add a Done column with the date of each finished run, and a Result column. Give each run a fixed
name that is unique on the page, such as `Bake 2`. When a condition of a new run doesn't have a
column, add the column, or split a column with two conditions, such as `New flour and long proof`
into `New flour` and `Long proof`.

| Run | New flour | Long proof | Steam | Done | Result |
|---|---|---|---|---|---|
| Bake 1 | no | no | no | 05-16 | loaf collapsed to 6 cm |
| Bake 2 | yes | no | no | not yet | |
| Steam test | yes | yes | yes | not yet | |

## Verify the page

For a cleanup of a page that exists, follow the steps of **To clean up a page** in `$nar:page`
(R14-cleanup-steps) up to the run of `verify.py`.

Run the `verify.py` of `$nar:page` on the page, with the command under **Verify a page** in
`$nar:page`. The folder of `$nar:page` is the base directory on the first line of `$nar:page` after the
skill loads. Follow **Prose review** of `$nar:core` for each review list in the output of
`verify.py`. Then check the page against the checklist of `$nar:page`, and against each rule of this
skill, one rule at a time.