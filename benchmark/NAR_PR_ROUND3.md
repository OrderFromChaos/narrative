# `nar:pr` round 3 rules

## Summary

- Recommendation: add the eight changes of this page to `page/categories/pr.md`. Each tested change closes at least 73%
  of the gap between the baseline and your body of GTNewHorizons/NotEnoughItems#1186, and four close 84% or more.
  In change 8, you added an image line in a table cell. I didn't test change 8.
- Status: you approved the wordings and the three choices on 2026-12-05. Three blind write agents with the new
  wordings wrote the test bodies without the game[^1]. The rules are tuned on #1186 alone.
- Next step: you approved the scores on 2026-12-05. The six changes are in `page/categories/pr.md`, `skills.toml`,
  the built `skills/pr/SKILL.md` and `benchmark/decisions.jsonl` of this worktree, uncommitted. You approved
  option A for each of the two clashes with older text, and both are in `pr.md` too. You approved the wording of
  change 7 and the addition of change 8 on 2026-12-05, and both are in the same files.

| Rule | Baseline of 3 bodies | Test of 3 bodies | Gap closed |
|---|---|---|---:|
| A row for each case | 0 of 3 pass | 3 of 3 pass | 100% |
| Image line without a description | recall 0.54 | recall 0.88 | 73% |
| Reason for each new dependency | 0 of 3 pass | 3 of 3 pass | 100% |
| Length | recall 0.57, precision 0.74 | recall 0.93, precision 0.85 | 84% of recall |
| No sentence about a table[^4] | 14 misses of 18 | 1 miss of 18 | 93% |

The image rule closes 100% of the gap without the Nether comparison, which neither arm could make. The baseline
bodies have 732 to 787 words, the test bodies 496 to 529, and your body 411[^2].

## Choices

1. **Cap of three rows and grouping by topic.** Your body has four rows. Each baseline agent puts several changes in
   one row under the cap of `R13-pr-summary`, and cites the cap and the list sentence of the rule. I suggest a summary
   without a cap and without a grouping by topic. A PR that fixes 6 bugs of a settings screen then has 6 rows.
2. **Code links for a cause.** Each baseline agent links the code of the cause by `R13-pr-code-evidence`: the depth
   test of NEI, `ChunkTrackerImpl` of Celeritas, or `useFogOcclusion()` of Angelica. Your body doesn't have a link. I
   suggest a cut of `R13-pr-code-evidence`, so a link to code goes in only when a maintainer asks for the cause.
3. **Changes in a rare situation.** You left four changes out of your body that a player sees only in a rare
   situation:
   - The marks of a chunk next to a chunk that the client hasn't loaded go away.
   - When the render distance is 5 chunks or less, the cull leaves out some marks on drawn terrain.
   - When the Fog Occlusion option of Angelica is off, Angelica draws terrain past the fog end, and the cull leaves out
     the marks there.
   - In the connected style, an area of marks doesn't have an outline along the edge of the cull.

   `R13-pr-side-effects` requires each of the four, and two baseline bodies have some of the four. I suggest change 6
   without a cut of rare situations. `R13-pr-side-effects` is there for the changes that the author didn't plan, and
   each of the four is such a change for a player.

## Changes

### 1. A row for each case

**Fault.** Each baseline summary has one row with the change for Blindness and the change for a low render distance as
lists. Your flag on the draft of 2026-12-04: "Why as a single cell with bullet points? Just make two table rows".

My first wording of change 1 had a row for each state after the PR, and two changes with one state shared a row.
In the screen of the summary, each of the 3 agents wrote one general state for Blindness, a render distance of 2
chunks and other fog, such as `The overlay has marks only on the terrain that Angelica draws`, and put the three in one
row. The wording below names the case, and gives the after of each case in the terms of the case. The settings screen
example of the rule had 6 bugs in one row, and goes with the grouping by topic.

> Before: **Open the summary with a before-and-after table ~~of three rows or fewer~~.** (R13-pr-summary) A reviewer
> reads the problem first, then the change. Put the main change in the first row. The left column has the problem
> before the PR~~, with a count when the PR fixes several cases of one problem, such as `6 cases`~~. The right column
> has the state after the PR. ~~When the PR has more than three changes, group the changes by topic, such as the cost
> of an item, or the items that a player can build. Give each topic one row, and write in each cell only what the
> changes of the topic have in common.~~ Give two or more facts of ~~a cell~~ as a list in the cell: `- fact<br>-
> fact`. ~~Two clauses joined by `and` are two facts: `The oven ran hot, and the timer reset.` → `- The oven ran
> hot.<br>- The timer reset.` Item 1 of the left cell and item 1 of the right cell are about one property, and so on
> for each item. Put a change only in the row of the topic of the change, and a bug fix in the row of the topic that
> the bug is about.~~
>
> After: **Open the summary with a before-and-after table*, and give each case of the change a row*.**
> (R13-pr-summary) *A case is a situation that a reader can set up to see the change, such as a setting or an effect
> on the player.* A reviewer reads the problem first, then the change. Put the main *case* in the first row. The left
> column has the problem *of the case* before the PR. The right column has the state *of the case* after the PR. *Write
> the state in the terms of the case, such as a distance or a count.* Give two or more facts of *one case* as a list in the cell:
> `- fact<br>- fact`.

> Before: ~~A summary with a row for each of 6 bugs of a settings screen and a row for each of 2 new sliders → one row
> for the bugs, and one row for the sliders. The fix to the default of the effects volume goes in the row of the
> sliders:~~
>
> ```
> | Before | After |
> |---|---|
> | A setting on the settings screen was lost or wrong in 6 cases. | - The game saves each setting.<br>- The settings screen has the saved value of each setting. |
> | - Music and effects shared one volume slider.<br>- Effects started at full volume. | - Music and effects have a slider each.<br>- Effects start at half volume. |
> ```
>
> After: *One row with `The departure board blanked in 2 cases` and `The board stays on while a bus is due` → a row for
> each case:*
>
> ```
> | Before | After |
> |---|---|
> | When the power saver is on, the departure board blanked after 30 s. | When the power saver is on, the departure board stays on while a bus is due within 10 minutes. |
> | When the departure board is at a depot, the board blanked at closing time. | When the departure board is at a depot, the board stays on until the last bus leaves. |
> ```

The description of `nar:pr` in `skills.toml` has `a before-and-after table of three rows or fewer`, and changes to `a
before-and-after table with a row for each case of the change`.

### 2. Image line without a description

**Fault.** Each baseline body has an image line, and a paragraph on the scene and on what the image shows. Two agents
also give the client settings in a footnote. Your flag on the draft of 2026-12-04: "The PR should literally include
the screenshot, not sure why it just describes the screenshot". The draft had a description and didn't have an image, because
`gh` can't upload an image and `R13-pr-ask-facts` doesn't allow a placeholder.

A new rule after `R13-pr-ask-facts`:

> **Put each screenshot in the body as an image line, and leave out a description of the image.** (R13-pr-image) The
> reader sees what the image shows. The caption of the image line may have the states side by side in the image in a few words, such as `![Oven light at 220 °C,
> before and after this PR](oven-light.png)`. The settings of the scene, such as the time of day, go in the caption
> only when the setting differs between the two sides of the image. `gh` can't upload an image, so the image line has the path of the
> screenshot. Before you open the PR, give the author the path of each screenshot, and the author drags the file
> into the GitHub editor.

> Before: Don't open a PR with a placeholder. When neither you nor the user can make or find a piece of evidence,
> leave the evidence out.
>
> After: Don't open a PR with a placeholder. *An image line with the path of a screenshot isn't a placeholder
> (R13-pr-image).* When neither you nor the user can make or find a piece of evidence, leave the evidence out.

### 3. Reason for each new dependency

**Fault.** The PR adds a compile-only dependency on Angelica 2.2.50 for `IrisApi.isShaderPackInUse()`. Baseline agent A
names the dependency under `R13-pr-side-effects` without a reason. Agent C leaves the dependency out as a tour of the
diff (`R13-pr-diff`), and agent B leaves the dependency out too. Your flags on the draft of 2026-12-04: "the maintainer
will want a justification for that", and "It's not clear still from the PR description why the Iris dep was added".
Your body has the dependency and the reason in a row of the summary.

A new rule after `R13-pr-summary`:

> **Give each new dependency of the PR a row of the summary, and give the reason for the dependency in the row.**
> (R13-pr-dependency) A maintainer weighs each new dependency, and the diff has the dependency without the reason.
> The reason is the fault that the PR would have without the dependency. A compile-only dependency gets a row too.
>
> ```
> | Before | After |
> |---|---|
> | The timetable app didn't depend on GeoTiles. | The timetable app has a new compile-only dependency on GeoTiles 3.2. When GeoTiles is missing, the timetable app draws each bus lane of the route map as a road. |
> ```

> Before: Leave out a list of changed classes and a list of commits.
>
> After: Leave out a list of changed classes and a list of commits. *A new dependency stays in the summary by
> R13-pr-dependency.*

### 4. Facts that a maintainer needs

**Fault.** Each baseline body has 732 to 787 words, and your body has 411. In the three bodies, 35 of the 81 units that
you cut or rewrote stay, and each section with such a unit has a rule of `pr.md` behind the section. Your note of 2026-12-05
gives the costs of length.

A new rule before `R13-pr-side-effects`:

> **Give the facts that a maintainer needs to judge the change, and leave out each fact that the maintainer gets
> from the diff, the images, or the names of the code.** (R13-pr-length) A long body has costs:
> - A maintainer puts off a PR that is hard to understand.
> - Each claim is one more chance of a wrong claim.
> - Among many details, a maintainer can miss the main change.
> - An AI writes more than the reader needs out of habit.

### 5. Cause in the summary

**Fault.** Each baseline agent writes a Cause section of 92 to 146 words with a code link, and cites the `Bug fix` item and
`R13-pr-code-evidence`. Your body has the cause as a clause of the summary row: "Due to an interaction with Angelica
(culling blocks out of visible range), this allowed seeing through walls".

> Before:
> - Bug fix
>   - symptom
>   - cause in ~~one short sentence or two~~, unless the whole cause is in the diff, such as a typo in the layout of a
>     structure
>
> After:
> - Bug fix
>   - symptom
>   - cause *as a clause in the row of the bug in the summary, such as `The timer reset on a restart, because the save
>     left out the timer`*, unless the whole cause is in the diff, such as a typo in the layout of a structure

When you take choice 2, `R13-pr-code-evidence` goes, and `R13-pr-changelog` and the `Bug fix` item stay as above.

### 6. Changes in the words of a player

**Fault.** Each baseline agent writes a section by `R13-pr-side-effects` with the rule of the cull in the code: the cull
distance as the smaller of the fog end and the render distance, a margin of 1 block, and a rebuild on the load of a
chunk. Your body doesn't have such a section.

> Before: **Give in the body each change of the diff that changes the game for a player or changes the behaviour for
> code of another project.** (R13-pr-side-effects) A refactor can change what a player sees, such as a new recipe
> order in a crafting menu after a change to the recipe registry. When the commits and the issue don't mention a
> change, ask the user whether the author meant the change.
>
> After: **Give in the body each change of the diff that changes the game for a player or changes the behaviour for
> code of another project.** (R13-pr-side-effects) A refactor can change what a player sees, such as a new recipe
> order in a crafting menu after a change to the recipe registry. *Write each change as what a player sees, and leave
> out the rule of the code behind the change, such as the formula of a distance.* When the commits and the issue
> don't mention a change, ask the user whether the author meant the change.

> Before: **List each related defect that stays after this PR in a section of the body, and give a link and one fact
> for each defect.** (R13-pr-scope) Fix a defect that is new in this PR in the same PR, or ask the user.
>
> After: **List each related defect that stays after this PR in a section of the body, and give a link and one fact
> for each defect.** (R13-pr-scope) Fix a defect that is new in this PR in the same PR, or ask the user. *Leave out a
> defect that you couldn't reproduce.*

### 7. Sentences about a table

**Fault.** Each body of the six changes has a sentence above the table of your measurements, such as `Each cell has
the value before this PR, then the value after this PR. The overlay has the connected style and a radius of 64
blocks.` Two baseline agents put the method of the measurements in a footnote, and cite the `Performance` item and
`R13-footnotes` of `nar:page`. Your body has the table alone. You asked for a rule against these sentences on
2026-12-05.

> **Leave out each sentence about how to read a table, or about how you measured the values.** (R13-pr-table-method)
> For example, leave out a sentence about:
> - the order of the two values in a cell
> - a setting that is the same in each row, such as the test phone
> - the statistic of each value, such as a median
>
> This rule replaces `R13-footnotes` of `nar:page` for such a sentence. Keep the conclusion of the table by `R13-tables`
> of `nar:page`. Put a setting that the maintainer needs in a column header when the setting is the same in each row,
> and in the row label when the setting differs between rows, such as `Depot, 40 departures`:
>
> ```
> | Departure board, 4G | Load time |
> |---|---:|
> | Depot, 40 departures | 1.8 s → 0.6 s |
> | Stop, 6 departures | 0.4 s → 0.3 s |
> ```

> Before:
> - Performance
>   - numbers before and after~~, at a stated load~~
>
> After:
> - Performance
>   - numbers before and after *in a table (`R13-pr-table-method`)*

Three write agents with the skill of changes 1 to 7 wrote a body each from the inputs of **Test**, without the facts file. Each run
took about 5 minutes.

| Skill | Misses of 18 method units | Bodies with a sentence about the table |
|---|---:|---:|
| Master `dfa4a25` | 14 | 3 of 3 |
| Changes 1 to 6 | 3 | 3 of 3 |
| Changes 1 to 7 | 1 | 0 of 3 |

Each body of changes 1 to 7 has a conclusion of the table, a row for each case, the reason for the dependency, and one
image line without a description. The bodies have 461 to 483 words.

### 8. Image in a table cell

You added this sentence on 2026-12-05. I didn't test the sentence.

> Before: **Put each screenshot in the body as an image line, and leave out a description of the image.**
> (R13-pr-image) The reader sees what the image shows. The caption of the image line may have the states side by side
> in the image in a few words, …
>
> After: **Put each screenshot in the body as an image line, and leave out a description of the image.**
> (R13-pr-image) The reader sees what the image shows. *You may put an image line in a table cell when the image shows
> the state of the cell, such as `![Oven light at 220 °C](oven-light-after.png)` in the `After` cell of the oven
> light.* The caption of the image line may have the states side by side in the image in a few words, …

## Screen of the summary

Each screen agent got the skill, a file of the facts of the PR, and the task to write the `Summary` section alone.
Each run took about a minute[^3].

| Skill | A row for each case | Reason for the dependency |
|---|---|---|
| Master `dfa4a25` | 0 of 3 | 0 of 3 |
| First wording: a row for each state after the PR | 0 of 3 | 3 of 3 |
| Wording of change 1: a row for each case | 3 of 3 | 3 of 3 |

Each summary of the wording of change 1 has a row for Blindness, a row for a render distance of 2 chunks, a row for
other fog, and a row for the dependency, as your body does. Each also has a fifth row for the rebuilds.

## Test

Each test agent wrote the title and the body from the diff, the report and your measurements. Each agent had the skill
of the approved wordings. In place of the game, each agent got 4 screenshots and the 2 x 2 grid of a baseline agent. Each run
took 5 to 6 minutes, and a baseline run took 22 to 34 minutes.

| Fault left in the test bodies | Bodies | Rule behind the fault |
|---|---|---|
| a sentence on the method of the table, such as `Each arrow goes from the value before this PR` | 3 of 3 | none. Change 7 is the fix |
| a section on the outline of the connected style | 2 of 3 | `R13-pr-side-effects`, choice 3 |
| an `Affected versions` section | 3 of 3 | the `Visual bug fix` item, `versions with the bug` |
| a row for the chunks next to an unloaded chunk | 1 of 3 | `R13-pr-side-effects`, choice 3 |

The test bodies leave out two facts of your body: the cleanup of the code, and the Nether fog at half the render
distance. The baseline bodies leave out both too.

Two conditions differ from the baseline. The test agents didn't take screenshots, so the image rule has a score on the
use of given screenshots only. Two of the 3 test agents read the facts file of the summary screen, which I left in the
folder of the evidence. The third agent didn't, and passes the rows rule and the dependency rule too.

## Weaknesses

- I tune the rules on #1186 alone. To score the rules outside the tuned unit, I need another PR.
- When you take choice 3 as I suggest, a test agent keeps the rare situations that you cut, so the recall of the length rules stays
  below 1 on 4 units.
- The test agents can't make the Nether comparison of your body. For the comparison, an agent needs a build with the shader
  check off, and the round has the two clients of the base and of the PR only. I score the reason for the
  dependency in text.
- `R13-pr-length` names the diff, the images and the names of the code as places where a maintainer gets a fact. An
  agent can cut a fact that is in the diff and that you kept, such as the cleanup of `endMobOverlayDraw()` in your
  Code Cleanup section. The baseline bodies don't have a Code Cleanup section.
- Change 7 puts a setting that is the same in each row in a column header. One agent of the test of change 7 put the
  Angelica version there, in `Flight, Angelica 2.2.50, overlay radius 64`, and your body leaves the version out.
- Each body of the test of change 7 has a row for the chunks next to an unloaded chunk, which you cut. One of the 3
  bodies of changes 1 to 6 has the row.

---

## Failure check

I took the **Failure check** of `new-narrative-rule` on each change.

| Check | Finding | Fix |
|---|---|---|
| Goodhart | `a caption of a few words` is a size. The cheapest way to meet the size is a caption of no use, such as `image`. | The caption has the states side by side in the image. |
| Goodhart | `R13-pr-length` doesn't have a size or a count. | none |
| Murphyjitsu: an example with the fault | The example of change 1 had two states after the PR in one row. | The example of change 1 has a row for each case. |
| Murphyjitsu: a reading that defeats the rule | The screen agents of `a row for each state after the PR` wrote one general state for three cases. | In change 1, the state of each case is in the terms of the case. |
| Murphyjitsu: a clash with another rule | `R13-footnotes` of `nar:page` puts each note on method in a footnote, and change 7 leaves out the method of a measurement. | Change 7 replaces `R13-footnotes` for such a sentence. |
| Murphyjitsu: a clash with another rule | `R13-tables` of `nar:page` has one conclusion for each table, and change 7 leaves out sentences about a table. | Change 7 has the sentence `Keep the conclusion of the table by R13-tables of nar:page`. |
| Murphyjitsu: an example with the fault | The first draft of change 7 had a sentence about how to read an arrow, and a sentence before the example table about how to read the table. | I cut both sentences after your flag and two passes of the critic of `new-narrative-rule`. |
| Murphyjitsu: a clash with another rule | `R13-pr-diff` leaves out a list of changed classes, and an agent took the dependency for a part of the diff. | Change 3 names the dependency in `R13-pr-diff`. |
| Murphyjitsu: a branch that can't happen | none | none |
| One word for each idea | `case` was a bug of a group (`6 cases`) and a situation (`the Blindness case`). | `case` for a situation that a reader can set up, and the count `6 cases` goes with the grouping. |
| Source of each sentence | Each new sentence is for each PR of a GTNH repository. | none |

## De-poisoning

These places of the skill conflict with a change, and change with the change:

| Place | Text | Change |
|---|---|---|
| `skills.toml`, `[pr]` description | `a before-and-after table of three rows or fewer` | 1 |
| `page/categories/pr.md`, the example of `R13-pr-summary` | 6 bugs of a settings screen in one row | 1 |
| `page/categories/pr.md`, the `Visual bug fix` item | `image of the bug and of the fix` | none. The item stays, and `R13-pr-image` covers the form |
| `page/categories/pr.md`, the paragraph after the example of `R13-pr-summary` | `Leave each old and new value and the history of each bug for the sections after the summary.` | 1. Option A of **Clashes with older text**, approved on 2026-12-05 |
| `page/categories/pr.md`, the `Visual bug fix` item | `versions with the bug` | 4. Option A of **Clashes with older text**, approved on 2026-12-05 |

## Clashes with older text

### Values in the summary

The paragraph after the rows rule has each old and new value in the sections after the summary. The rows rule asks
for the state of each case in the terms of the case, such as a distance, and your body has `4.5 blocks` in the
summary. Each test body has a value in the summary too.

- **Option A, suggested.** A table of values goes to the sections, and a value of one case may stay in the summary:

  > Before: Leave ~~each old and new value~~ and the history of each bug for the sections after the summary.
  >
  > After: Leave *a table of old and new values* and the history of each bug for the sections after the summary.

- **Option B.** All values may go in the summary, and only the history of a bug goes to the sections:

  > Before: Leave ~~each old and new value and~~ the history of each bug for the sections after the summary.
  >
  > After: Leave the history of each bug for the sections after the summary.

  When you take option B, an agent can put a table of 10 balance values into a summary cell.

### Versions with the bug

The `Visual bug fix` item asks for the versions with the bug. Each test body has an `Affected versions` section with
pack or NEI versions from the report or from the tags of the clone, and your body doesn't. Two agents didn't find a
commit that added the bug, and gave a range from the oldest tag of the clone.

- **Option A, suggested.** The versions stay when an agent can find the version by `R13-pr-ask-facts`, from `git tag
  --contains` on the commit that added the bug:

  > Before: versions with the bug
  >
  > After: *the first version with the bug, when one commit added the bug*

- **Option B.** The item goes. A maintainer gets the versions from the issue.

  > Before: ~~versions with the bug~~

## Revise input for a later round

The plan of this round had a second input: an agent with the skill revises the 1,502-word draft that you flagged. I
leave the input out of this round to save tokens. In a later round, I can score each rule of this page on the revision of a flagged
draft. The labels of this round fit that input too.

[^1]: The baseline agents wrote the title and the body from the diff of `0ba839a..f63296c`, the text of the report,
    and your flight measurements, and took screenshots in two dev clients of the base and of `f63296c`. The agents
    didn't get your body, your flags or a hypothesis. The labels of 56 units of the flagged draft were written before
    the first run. The bodies, the labels and the scores are in
    the folder `~/.local/share/narrative/eval-private/pr/trials/round3-nei1186-labels/` outside the repository.
[^2]: `structure.py` of the folder of footnote 1 counts the words of a body, and leaves out code blocks.
[^3]: The screen runs are in the folder `screen/` of `round3-nei1186/`. That folder is next to the folder of footnote 1.
[^4]: The method units are the six facts of the method that you cut: the style and the radius of the overlay, the
    Angelica version, the render distance of each row, the order of the values in a cell, the column of the overlay on
    minus off, and the median. The test column has the bodies of changes 1 to 7. The runs are `runs/method-A` to
    `runs/method-C` of the folder of footnote 1, and the scores are in `scores-method.md` of the folder of the labels.
