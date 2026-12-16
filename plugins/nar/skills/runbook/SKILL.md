---
name: runbook
description: "Write or review a runbook in the Narrative house style: a step-by-step manual for a reader who acts on each step, with equipment or data at risk. No reader work, terse steps, one path in order, checks with actions, and hazards first. Loads $nar:page and $nar:core."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" runbook --codex
```

**Before you write or review a page, load the skills `$nar:core` and `$nar:page` by reading the installed skill instructions**, unless they are loaded already. This skill has the rules for the kind of page in the title
of this skill.

# Narrative: runbooks

A runbook, such as `docs/till-update.md` for backing up, updating, and restoring the software of a
shop's tills, is a step-by-step manual for a reader who acts on each step while equipment or data is
at risk.

**Write each step so that the reader can follow the step exactly as written.** (R13-runbook-no-work)
Leave these out of each step:
- a placeholder or a value to substitute
- a list of changes to apply to earlier steps
- a value to copy from another section into a command
- a choice made in an earlier step

Write out the steps in full for each shop, each till, and each update. Rewrite these as full steps:
- `For the north shop, use version 4.2 and profile north-0` →
  `till-update --version 4.2 --profile north-0` in each step of the north shop
- `Take steps 1-9 on the second till, with these changes` → steps 1 to 9 again, with the values of
  the second till

A step may point only to steps that the reader runs unchanged, such as `steps 1-3 of "Back up the
till database"`, or to a table cell with the exact value.

**Keep each step terse.** (R13-runbook-terse) Write each step as an imperative action, and add at
most one sentence on what the reader sees or where the output is, such as `The backup is in
D:\backups\north-2\.` Keep a sentence of explanation only for a risk to the equipment or the data,
such as a default that deletes data. Delete background that doesn't change a step, such as how the
backup tool compresses files, and delete the reasons for choosing a step.

**Give one path through the steps, in order.** (R13-runbook-one-path) Give one way to do each step:
the way that ran without an error on the equipment. Tell the reader to stop and ask on an error. Put
a fallback in a separate, labelled section. Put sections and steps in the order the reader performs
them, so each step uses only files and values from earlier steps. Put reference sections, such as a
restore, last.

**Give an action for each result of a check.** (R13-runbook-checks) In each step that checks a
result, give the expected result first, then each other result of earlier runs with the action for
that result. End the check with an instruction to stop and call the contact on any other result.

**Mark each hazard before the reader acts.** (R13-runbook-hazards) A hazard is a step that blocks normal operation, or a
step that can't be undone. Put a line with ⚠️ and a warning in bold before the step, such as
`⚠️ **The tills stop taking card payments until step 6.**`

**Write each setting of a dialog on a separate line**, as `Field: value`, and add `(default)` after
a default value. (R13-runbook-settings)

## Verify the page

For a cleanup of a page that exists, follow the steps of **To clean up a page** in `$nar:page`
(R14-cleanup-steps) up to the run of `verify.py`.

Run the `verify.py` of `$nar:page` on the page, with the command under **Verify a page** in
`$nar:page`. The folder of `$nar:page` is the base directory on the first line of `$nar:page` after the
skill loads. Follow **Prose review** of `$nar:core` for each review list in the output of
`verify.py`. Then check the page against the checklist of `$nar:page`, and against each rule of this
skill, one rule at a time.