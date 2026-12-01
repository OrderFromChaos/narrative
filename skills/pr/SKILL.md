---
name: pr
description: Write or review the title and body of a pull request to a GTNH (GregTech New Horizons) mod or modpack repository in the Narrative house style. The title is an imperative clause of the visible change, the PR template's headings stay as written, the summary is a before-and-after table of three rows or fewer, evidence fits the kind of change, internals the reviewer reads in the diff stay out, and links come with the fact the reader needs. Loads nar:page and nar:core.
---
**Before you write or review the page, load the skills `nar:core` and `nar:page` with the Skill
tool**, unless they are loaded already. `nar:core` has sentence rules, and `nar:page` has rules for
each page. This skill adds rules for one kind of page.

# Narrative: pull requests

A pull request (PR) has a title and a body. The reviewer has the diff, and reviews each part of the
PR. Leave out a request to the reviewer, such as a request to rule on a value. Maintainers of a
modpack and authors of other mods or projects that call the changed code get the change without the
diff. A PR body is a page under `nar:page`, and **Exceptions to nar:page** has the exceptions.

## Exceptions to nar:page

**Write the title as an imperative clause of the change that a reader sees.** (R13-pr-title) Any
length is fine. Leave class names and code out of the title. This rule replaces
`R13-title-name` and `R13-heading-noun` for the title.
- `Refactor HarvesterItem` → `Stop harvester from losing durability in creative mode`
- `Cover changes` → `Keep machine covers when the machine is picked up`

**Use the headings of the PR template as written.** (R13-pr-template) Search the repository for the
template first: `.github/pull_request_template.md`, or a file in `.github/PULL_REQUEST_TEMPLATE/`.
Then search `.github` for the repo maintainer (e.g. `GTNewHorizons/.github`). Keep the text under
the `Summary` heading of a template to the summary of `R13-pr-summary`. Put the rest of the body
after the summary, and give the rest headings by `R13-pr-no-wall`. Delete the HTML comments of the
template, and keep each heading and each checklist item.

**Don't write a wall of text.** (R13-pr-no-wall) A reviewer can't find a topic in a wall of text,
and a wall is a common sign of a body that an AI wrote. After the summary, give each topic that a
reader looks for a separate heading. Put the state before the PR and the state after the PR of one
topic in the section of the topic, such as old and new baking times in one table. Write each heading
by **Titles and headings** of `nar:page`. Keep each section to a few short paragraphs, a table or a
list. Split a paragraph with more than one fact for the reader.

**Changelog wording is allowed in a PR body.** (R13-pr-changelog) The content of a PR is a change,
so `R11-page-changelog` of `nar:core` doesn't cover a PR body, and `verify.py --pr-body` doesn't run
`NAR015`. `Raise the fuel value of seed oil from 120 to 160 per bucket` is fine. Write the state
before the PR in the past tense, and the state after the PR in the present tense, in the summary
table and in each heading, such as `Closes issues`. In a section with both states, open each switch
of state with `Before this PR,` or `After this PR,`. Otherwise give each state a separate section,
with the state in the heading, such as `Limits before this PR`. In the summary table: `Seed oil gave
120 per bucket` in the `Before` column, and `Seed oil gives 160 per bucket` in the `After` column.

**Link the issue that the PR closes, each PR to merge first, and each line of code you point to.
Give in the body the fact that the reader needs from each link.** (R13-pr-links)
This rule replaces `R13-standalone` for a PR body. After a bare `Closes #412`, the reviewer has to
open the issue.
- `Closes #412. The harvester loses durability in creative mode.`
- `Merge #388 first. #388 moves harvester recipes, and this PR changes two of those recipes.`

Put the issues that the PR closes under the heading `Closes issues`. The heading is in the present
tense, in place of a noun phrase of `R13-heading-noun`.

## PR rules

**Open the summary with a before-and-after table of three rows or fewer.** (R13-pr-summary) A
reviewer needs the problem before the change. Put the main change in the first row. The left column
has the problem before the PR and one count of the problem, such as the number of separate rules.
The right column has the state after the PR. When the PR has more than three changes, group the
changes by topic, such as the cost of an item, or the items that a player can build. Give each topic
one row, and name in the row what the changes of the topic have in common. A cell has only what the
changes of the topic have in common. The two cells of a row are about one topic, such as the volume
of the music before and after the PR. Give two or more facts of a cell as a list in the cell:
`- fact<br>- fact`. Two clauses joined by `and` are two facts: `The oven ran hot, and the timer
reset.` → `- The oven ran hot.<br>- The timer reset.` Item 1 of the left cell and item 1 of the
right cell are about one property, and so on for each item. Put a change only in the row of the
topic of the change, and a bug fix in the row of the topic that the bug is about.

Leave out each value that the PR doesn't change, also as the reason for a change, such as `The menu
had 12 loaves before this PR too`. The default of a new option may be a value before the PR, with
that value as the reason for the default: `The default of 20 is the minimum before this PR`. After
the body is written, check each sentence and each table of each section against other sections, and
cut a sentence or a table with the fact of another section. Leave the summary out of the check,
because a summary has the facts of the sections again.
- `Loaves of 400 g to 1 kg can now have a sesame crust` → `Loaves can now have a sesame crust`,
  when the PR doesn't change the weights

When the diff, commits and issue don't show the problem, ask the user. Leave the value of each item
and the history of each bug for the sections after the summary. Put `[Breaking]` before the title of
a PR with a break.

A summary with a row for each of 6 bugs of a settings screen and a row for each of 2 new sliders →
one row for the bugs, and one row for the sliders. The fix to the default of the effects volume goes
in the row of the sliders:

```
| Before | After |
|---|---|
| A setting on the settings screen is lost or wrong in 6 cases. | The game saves each setting, and the settings screen has the saved value of each setting. |
| Music and effects share one volume slider, and effects start at full volume. | Music and effects have a slider each, and effects start at half volume. |
```

**List each change in the diff that a player or another project sees, and give each change in the
body.** (R13-pr-side-effects) A refactor can change what a player sees, such as a new recipe order
in a crafting menu after a change to the recipe registry. When the commits and issue don't mention a
change, ask the user whether the author meant the change.

**List each related defect that the PR leaves alone in a section of the body, and give a link and
one fact for each defect.** (R13-pr-scope) A reviewer then doesn't ask for the fix of the defect
in the same PR. A fault that the PR adds isn't a related defect. Fix the fault in the PR, or ask
the user.

```
- #57: the oven timer resets on a server restart. The fault is in the save code.
```

**Name a machine or an item by the name that players use, and give the in-game name once when the
two names differ.** (R13-pr-names) `Mega Apiary (Industrial Apicultural Acclimatiser and Drone
Domestication Station)`, then `Mega Apiary`.

**When the name of a thing that the PR adds first appears in a section, write `new` before the
name.** (R13-pr-new) A reader takes `the` before a name for a thing that exists before the PR.
`the config "oven" section` → `new config "oven" section`.

**Leave out a tour of the diff, because the reviewer has the diff.** (R13-pr-diff) This is
`R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
the diff. Give the cause of a bug in at most two sentences. When the whole cause is in the diff,
such as a typo in the layout of a structure, leave the cause out. Leave out a fact that each player
of the modpack knows, such as a restart of the server after an update of a mod. When code of another
project must change, give that code before and after the PR: `registry.add(new HarvesterItem())` →
`registry.add(HarvesterItem.of(config))`.

**When the reviewer has to check the cause of a bug or a behaviour, link the lines of code at a
pinned commit.** (R13-pr-code-evidence) Link the lines at the commit of the base branch, such as
`https://github.com/<owner>/<repo>/blob/<commit>/src/oven/Oven.java#L40-L42`. Quote the lines in a
code block only when a sentence or a table of the body doesn't have the fact of the lines. For a bug
without an issue, give a reproduction as the command and output, each in a code block.

**Tick a checklist item of a template only for a step you took in this session, or for a statement
about the PR that is true.** (R13-pr-checklist) The author must tick each statement about the
author, such as the AI policy item of the GTNH template. Tell the user which items the author has to
tick.

## Kinds of change

Pick the kind of change of the PR, and give each item of the kind in the body. A PR can have two
kinds of change, such as a bug fix and a new option.

- New visual feature
  - one screenshot
  - each dependency
- New option or changed default
  - default, and reason for the default. For a list option, the default is the names of the things
    on the list, without internal names of the entries
  - range of a number option, and an empty cell in place of a range for an option of another kind
- UI rework
  - before and after for each screen
  - each gameplay change in a separate paragraph
- Balance
  - old and new values in a table
- Break of a structure or a world
  - `[Breaking]` before the title
  - each build that stops working, named by what a player built, such as `a greenhouse with a glass
    roof`, in place of a condition on the share of each block
- Removal, deprecation or move
  - version that removes the thing
  - replacement
- Bug fix
  - symptom
  - cause in at most two sentences, unless the whole cause is in the diff
  - steps to reproduce, only for a bug without an issue
- Visual bug fix
  - image of the bug and of the fix
  - versions with the bug
- Performance
  - numbers before and after, at a stated load
- Change for other mods
  - mods affected
  - change each mod needs
  - backward compatibility
- Library break
  - calling code before and after
- Diagnostics or an error message
  - message before and after
  - exact trigger

**Make or find each piece of evidence of the list below yourself, and ask the user only for
evidence that you can't make or find.** (R13-pr-ask-facts)
- a screenshot: start the game or program from the build, and take a screenshot of the change. A
  screenshot in the issue can be the image before the PR.
- a measurement: run the benchmark or profiler on the build before and after the PR.
- the first version with a bug: run `git tag --contains` on the commit that added the bug.
- a fact from an issue or a PR: link the issue or PR, and give the fact in the body
  (`R13-pr-links`).

Don't open a PR with a placeholder. When neither you nor the user can make or find a piece of
evidence, leave the evidence out.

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

Run the `verify.py` of `nar:page` on the body file with `--pr-body`. The folder of this skill
doesn't have a `verify.py`. The folder of `nar:page` is the base directory on the first line of
`nar:page` after the skill loads.

```bash
python3 "<base directory of nar:page>/verify.py" .narrative_cache/pr-body.md --pr-body --no-fix
```

Take **Prose review** of `nar:core` on the lists of the run. Then check the title and body against
the checklist of `nar:page`. Three items of the checklist change for a PR:
- item 1, title: `R13-pr-title`. A heading still follows item 1.
- item 4, summary: `R13-pr-template`
- item 5, material off the page: `R13-pr-links`

Then check the title and body against each rule of this skill, one rule at a time, and against the
items of the kind of change.

Then check the title and body against each rule in bold of `nar:page`, and against each rule of
**Published prose** of `nar:core`, one rule at a time. The checklist of `nar:page` leaves out most
of those rules.