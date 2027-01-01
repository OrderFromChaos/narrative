# Narrative: pages

These rules cover a page that people read, such as:
- an HTML report
- a findings page
- a proposal
- a runbook
- a README

`nar:core` covers each sentence. This skill covers these parts of a page:
- reader
- scope
- structure
- titles
- register
- terms
- charts and diagrams

A category skill, such as `nar:proposal`, `nar:brief`, or `nar:runbook`, has the rules for one kind
of page, on top of the rules of this skill.

In these rules, the reader is the target audience of the page, which you must name before you write
(R13-name-reader).

**Before you plan the page, load `nar:core`, and load the category skill of the page when one
exists.** (R13-steps)

**To write a new page, name the reader and the question that you answer on the page, write the page,
and run `verify.py` once.** (R13-steps) Fix each finding, take **Prose review** of `nar:core`, and
check the page against the checklist at the end of this skill.

**To clean up a page, choose to keep, move, or cut each section before you reword a sentence.**
(R14-cleanup-steps)
1. Name the reader and the question that you answer on the page.
2. Label each section `keep`, `move`, or `cut` (R14-triage).
3. Move each `move` section to the page named in the section's label, cut each `cut` section, and
   check that each moved fact is on that page.
4. Replace each word that is relative to the time of writing (R14-dated).
5. Run `verify.py --prose-cleanup`, fix each finding, and take **Prose review**.
