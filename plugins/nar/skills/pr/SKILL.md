---
name: pr
description: "Write or review the title and body of a pull request to a GTNH (GregTech New Horizons) mod or modpack repository in the Narrative house style. The title is an imperative clause of the visible change, the PR template's headings stay as written, the summary is a before-and-after table with a row for each topic of the change, evidence fits the kind of change, internals the reviewer reads in the diff stay out, and links come with the fact the reader needs. Loads $nar:page and $nar:core."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" pr --codex
```

**Before you write or review a page, load the skills `$nar:core` and `$nar:page` by reading the installed skill instructions**, unless they are loaded already. This skill has the rules for the kind of page in the title
of this skill.

# Narrative: pull requests

A pull request (PR) has a title and a body. The reviewer has the diff, and reviews each part of the
PR. Leave out a request to the reviewer, such as a request to rule on a value. Maintainers of a
modpack and authors of other mods or projects that call the changed code read only the PR body. A PR
body is a page under `$nar:page`, and **Exceptions to $nar:page** has the exceptions.

## Exceptions to $nar:page

**Write the title as an imperative clause of the change that a reader sees.** (R13-pr-title) Any
length is fine. Leave class names and code out of the title. This rule replaces
`R13-title-name` and `R13-heading-noun` for the title.
- `Refactor HarvesterItem` → `Stop harvester from losing durability in creative mode`
- `Cover changes` → `Keep machine covers when the machine is picked up`

**Use the headings of the PR template as written.** (R13-pr-template) Search the repository for the
template first: `.github/pull_request_template.md`, or a file in `.github/PULL_REQUEST_TEMPLATE/`.
Then search `.github` for the repo maintainer (e.g. `GTNewHorizons/.github`). Write only the summary
of `R13-pr-summary` under the `Summary` heading of a template. Put the rest of the body after the
summary, and give the rest headings by `R13-pr-no-wall`. Delete the HTML comments of the
template, and keep each heading and each checklist item.

**Don't write a wall of text.** (R13-pr-no-wall) A reviewer can't find a topic in a wall of text,
and a wall is a common sign of a body that an AI wrote. After the summary, give each topic that a
reader looks for a separate heading. Put the state before the PR and the state after the PR of one
topic in the section of the topic, such as old and new baking times in one table. Write each heading
by **Titles and headings** of `$nar:page`. Keep each section to a few short paragraphs, a table, or a
list. Split a paragraph with more than one topic.

**Changelog wording is allowed in a PR body.** (R13-pr-changelog) The content of a PR is a change,
so `R11-page-changelog` of `$nar:core` doesn't cover a PR body, and `verify.py --pr-body` doesn't run
`NAR015`. `Raise the fuel value of seed oil from 120 to 160 per bucket` is fine. Write the state
before the PR in the past tense. Write the state after the PR in the present tense in the `After`
column of the summary table, and in a paragraph from `After this PR,` to the end of the paragraph.
In a section with both states, open the first sentence about each state with `Before this PR,` or
`After this PR,`. The summary table has `Seed oil gave 120 per bucket` in the `Before` column, and
`Seed oil gives 160 per bucket` in the `After` column.

**Link the issue that the PR closes and each PR to merge first. Give in the body the fact that the
reader needs from each link.** (R13-pr-links) This rule replaces `R13-standalone` for the links of a
PR body. After a bare `Closes #412`, the reviewer has to open the issue.
- `Closes #412. The harvester loses durability in creative mode.`
- `Merge #388 first. Harvester recipes move to a new file in #388, and two of those recipes change
  in this PR.`

Put the issues that the PR closes under the heading `Closes issues`. The heading is in the present
tense, in place of a noun phrase of `R13-heading-noun`.

## PR rules

**Open the summary with a before-and-after table, and give each topic of the change a row.**
(R13-pr-summary) A topic is one thing that the PR changes for a player or for the code of another
project, such as ticket prices or the departure board in power-saver mode. A case is a setting or a
condition, such as a group of 5 at a ticket machine. Put the main topic in the first row. Give the
number of a case, such as a distance or a count, when the case has one. Give each case of a topic a
bullet in both cells, and keep the order of the cases in both cells. A cell with two cases is
`- case<br>- case`.

Child fares and group fares are both ticket prices, so give them one row and a bullet each:

```
| Before | After |
|---|---|
| - A child ticket on a night bus cost the adult fare.<br>- A group of 5 paid 5 adult fares. | - A child ticket on a night bus costs half the adult fare.<br>- A group of 5 or more pays 20% less. |
| When the power saver is on, the departure board blanked after 30 s. | When the power saver is on, the departure board stays on while a bus is due within 10 minutes. |
```

**Give each new dependency of the PR a row of the summary, and give the reason for the dependency in
the row.** (R13-pr-dependency) A maintainer weighs each new dependency, and the diff has the
dependency without the reason. The reason is the fault that the PR would have without the
dependency. A compile-only dependency gets a row too.

```
| Before | After |
|---|---|
| The timetable app didn't depend on GeoTiles. | The timetable app has a new compile-only dependency on GeoTiles 3.2. When GeoTiles is missing, the timetable app draws each bus lane of the route map as a road. |
```

Leave out each value that the PR doesn't change, including as the reason for a change, such as `The
menu had 12 loaves before this PR too`.
- `Loaves of 400 g to 1 kg can now have a sesame crust` → `Loaves can now have a sesame crust`,
  when the PR doesn't change the weights

The default of a new option may be a value before the PR, with that value as the reason for the
default: `The default of 20 is the minimum before this PR`. After the body is written, check each
sentence and each table of each section against other sections, and cut a sentence or a table with
the fact of another section. Leave the summary out of the check, because a summary has the facts of
the sections again.

When the diff, the commits, and the issue don't show the problem that the PR fixes, ask the person who
asked you for the PR, before you write the summary. Leave a table of old and new values and the history of
each bug for the sections after the summary. Put `[Breaking]` before the title of a PR with a break.

**Give the facts that a maintainer needs to judge the change, and leave out each fact that the
maintainer gets from the diff, the images, or the names of the code.** (R13-pr-length) A long body
has costs:
- A maintainer puts off a PR that is hard to understand.
- Each claim is one more chance of a wrong claim.
- Among many details, a maintainer can miss the main change.
- An AI writes more than the reader needs out of habit.

**Leave out each sentence about how to read a table, or about how you measured the values.** (R13-pr-table-method)
For example, leave out a sentence about:
- the order of the two values in a cell
- a setting that is the same in each row, such as the test phone
- the statistic of each value, such as a median

This rule replaces `R13-footnotes` of `$nar:page` for such a sentence. Keep the conclusion of the table by `R13-tables`
of `$nar:page`. Put a setting that the maintainer needs in a column header when the setting is the same in each row, and
in the row label when the setting differs between rows, such as `Depot, 40 departures`:

```
| Departure board, 4G | Load time |
|---|---:|
| Depot, 40 departures | 1.8 s → 0.6 s |
| Stop, 6 departures | 0.4 s → 0.3 s |
```

**Give in the body each change of the diff that changes the game for a player or changes the
behaviour for code of another project.** (R13-pr-side-effects) A refactor can change what a player
sees, such as a new recipe order in a crafting menu after a change to the recipe registry. Write each
change as what a player sees, and leave out the rule of the code behind the change, such as the
formula of a distance. When the commits and the issue don't mention a change, ask the user whether
the author meant the change.

**List each related defect that stays after this PR in a section of the body, and give a link and
one fact for each defect.** (R13-pr-scope) Fix a defect that is new in this PR in the same PR, or ask
the user. Leave out a defect that you couldn't reproduce.

```
- #57: the oven timer resets on a server restart. The defect is in the save code.
```

**Name a thing of the game by the common short name of the thing, and give the in-game name once in
parentheses when the two names differ.** (R13-pr-names) `Mega Apiary (Industrial Apicultural
Acclimatiser and Drone Domestication Station)`, then `Mega Apiary`.

**When the name of a thing new in this PR first appears in a section, write `new` before the name.**
(R13-pr-new) With `the`, a name refers to a thing that exists before the PR.
`the config "oven" section` → `new config "oven" section`.

**Leave out a tour of the diff, because the reviewer has the diff.** (R13-pr-diff) This is
`R13-reader-knows` for a PR. Leave out a list of changed classes and a list of commits. A new dependency stays in the summary
by R13-pr-dependency. Leave out a
fact that each player of the modpack knows, such as a restart of the server after an update of a
mod. When code of another project must change, give that code before and after the PR:
`registry.add(new HarvesterItem())` → `registry.add(HarvesterItem.of(config))`.

**Tick a checklist item of a template only for a step you took in this session, or for a statement
about the PR that is true.** (R13-pr-checklist) The author must tick each statement about the
author, such as the AI policy item of the GTNH template. Tell the user which items the author has to
tick.

## Kinds of change

Pick the kind of change of the PR from the list below, and give in the body each fact that the list
has for the kind. A PR can have two kinds of change, such as a bug fix and a new option.

- New visual feature
  - one screenshot
  - each mod or library to install for the feature
- New option or changed default
  - default, and reason for the default. For a list option, the default is the in-game names of the
    entries
  - range of a number option
- UI rework
  - before and after for each screen
  - each gameplay change in a separate paragraph
- Balance
  - old and new values in a table
- Break of a structure or a world
  - `[Breaking]` before the title
  - each build that stops working, named by what a player built, such as `a greenhouse with a glass
    roof`
- Removal, deprecation, or move
  - version that removes the thing
  - replacement
- Bug fix
  - symptom
  - cause as a clause after the bug in the summary, such as `The timer reset on a restart,
    because the save left out the timer`, unless the whole cause is in the diff, such as a typo in the
    layout of a structure
  - steps to reproduce, only for a bug without an issue. For a bug that you can show with a command,
    give the command and the output in code blocks
- Visual bug fix
  - image of the bug and of the fix
  - the first version with the bug, when one commit added the bug
- Performance
  - numbers before and after in a table (`R13-pr-table-method`)
- Change for other mods
  - mods affected
  - change each mod needs
  - backward compatibility
- Diagnostics or an error message
  - message before and after
  - exact trigger

**Make or find each piece of evidence of the list below yourself, and ask the user only for
evidence that you can't make or find.** (R13-pr-ask-facts)
- a screenshot: start the game or program from the build, and take a screenshot of the change. A
  screenshot in the issue can be the image before the PR.
- a measurement: run the benchmark or profiler on the build before and after the PR.
- the first version with a bug: run `git tag --contains` on the commit that added the bug.

Don't open a PR with a placeholder. An image line with the path of a screenshot isn't a placeholder
(R13-pr-image). When neither you nor the user can make or find a piece of evidence, leave the evidence
out.

**Put each screenshot in the body as an image line, and leave out a description of the image.**
(R13-pr-image) The reader sees what the image shows. You may put an image line in a table cell when
the image shows the state of the cell, such as `![Oven light at 220 °C](oven-light-after.png)` in
the `After` cell of the oven light. The caption of the image line may have the states side by side
in the image in a few words, such as `![Oven light at 220 °C, before and after this
PR](oven-light.png)`. The settings of the scene, such as the time of day, go in the caption only
when the setting differs between the two sides of the image. `gh` can't upload an image, so the
image line has the path of the screenshot. Before you open the PR, give the author the path of each
screenshot, and the author drags the file into the GitHub editor.

## Steps for a PR

1. Run `git diff $(git merge-base HEAD <base>)` for the diff of the PR. Find the PR template by
   `R13-pr-template`.
2. Pick the kind of change of the PR. Announce these inferences by `R14-announce-inference`:
   - kind of change of the PR
   - template, and path of the template
   - break, when the PR has a break
   - reason for the change
3. Write the title by `R13-pr-title`. Write the body into `.narrative_cache/pr-body.md`, and fill
   the template by `R13-pr-template` and `R13-pr-checklist`.
4. Verify the body by **Verify the PR body**.
5. Open the PR with the body file. An inline `--body` isn't checked.

```bash
gh pr create --title "<title>" --body-file .narrative_cache/pr-body.md
```

## Verify the PR body

Run the `verify.py` of `$nar:page` on the body file with `--pr-body`. The folder of this skill
doesn't have a `verify.py`. The folder of `$nar:page` is the base directory on the first line of
`$nar:page` after the skill loads.

```bash
python3 "<base directory of $nar:page>/verify.py" .narrative_cache/pr-body.md --pr-body --no-fix
```

Follow **Prose review** of `$nar:core` for each review list in the output of `verify.py`. Then check
the title and body against the checklist of `$nar:page`. Three items of the checklist change for a
PR:
- item 1, title: `R13-pr-title`. Item 1 still applies to each heading of the body.
- item 4, summary: `R13-pr-summary`
- item 5, material off the page: `R13-pr-links`

Then check the title and body against each rule of this skill, one rule at a time, and against the
items of the kind of change.

Then check the title and body against each rule in bold of `$nar:page`, and against each rule of
**Published prose** of `$nar:core`, one rule at a time. The checklist of `$nar:page` leaves out most
of those rules.