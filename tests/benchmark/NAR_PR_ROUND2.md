# `nar:pr` rule changes

## Summary

**Applied on 2026-11-30 as version 1 of `nar:pr`.** The project owner approved the round 16 trial
skill for deployment. `pr.md`, `nar:page` and `nar:core` have each suggested change below, except the
withdrawn ones. The rules are tuned on #3312 alone.

`P1`, `P4` to `P27`, and `P29` to `P48` are suggested changes, and each change waits for a ruling by
the project owner[^3]. `P1` and `P4` to `P8` change `page/categories/pr.md` for the faults of three
blind trials of 2026-11-23[^1]. `P9` is a new rule of `nar:page` that the project owner asked for on
2026-11-29. `P10` to `P12` change `pr.md` after the ruling of 2026-11-30 on walls of text, and after
the layout of Realistic-World-Gen-2 #12[^4]. `P13` changes the order of the summary, and `P14` to
`P16` change the wording, after flags of the project owner on 2026-11-30. `P15` is a new rule of
`nar:page`. `P17` to `P20` come from the flags of the project owner on round 8 of #3312, on
2026-11-30. `P27` and `P29` to `P31` come from the flags on round 9, `P32` to `P36` from the flags
on round 10, `P37` to `P39` from the flags on round 11, `P40` from a flag on round 12, and `P41` to
`P47` from the recurring flags of round 14. After the rulings, an agent writes the three trial
bodies again, and each change that passes gets a test.

## P1: impact statement

**Fault.** `R13-pr-readers` asks for each reader. Each trial body has a line for each reader. Some
lines don't have an action, such as `Players and modpack maintainers don't need to act`. In one
body, the reviewer has a made-up task. In #3312, the line for the players has three actions in one
bullet. An earlier draft of `P1` asked for numbered steps for each reader. The project owner on
2026-11-30: "I think this rule leads to a bunch of slop, like explaining the user impacts and the
dev impacts separately. Best to keep it to a single impact statement", and "Users aren't reading the
PR bodies".

**Today.**

> **Name each reader of the PR and what each reader must do.** (R13-pr-readers) This is
> `R13-name-reader` for a PR. The readers are the reviewer, the players, the maintainers of a
> modpack, and the authors of other mods or projects. A reader rebuilds a structure, changes a
> config, rules on a balance question, or changes code. Say so when a reader doesn't need to act.
> Ping the author of each project that must change. `Players with a built greenhouse: break and
> replace one glass block, and the greenhouse forms again.`

**Suggested.** A new rule in place of `R13-pr-readers`:

> **Give the impact of the PR in one statement.** (R13-pr-impact) The impact is what changes for a
> built structure, a world, a config or code of another project.
> `After this PR, built greenhouses won't form until one glass block is replaced.`

Three other places in `pr.md` change with the rule:
- step 2 of **Steps for a PR**, in the form of `P9`
- the item `what the player must do` of `Break of a structure or a world` → `impact statement`
- the end of `P13`, in the form above

## P4: cause of a bug

**Fault.** The race of #1928 needed two sentences. One sentence is on the shared field, and one is
on the threads. In #6153, the cause is a typo in the layout of the structure, and the whole typo is
in the diff.

**Today.** `R13-pr-diff`, and the `Bug fix` item of **Kinds of change**:

> **Leave out the internals, because the reviewer has the diff.** (R13-pr-diff) This is
> `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
> the diff. Give the cause of a bug in ~~one sentence~~. When code of another project must change,
> give that code before and after the PR:

> - Bug fix
>   - symptom
>   - cause in ~~one sentence~~
>   - steps to reproduce, or a before and an after

**Suggested.**

> **Leave out the internals, because the reviewer has the diff.** (R13-pr-diff) This is
> `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
> the diff. Give the cause of a bug in *at most two sentences*. *When the whole cause is
> in the diff, such as a typo in the layout of a structure, leave the cause out.* When code of
> another project must change, give that code before and after the PR:

> - Bug fix
>   - symptom
>   - cause in *at most two sentences, unless the whole cause is in the diff*
>   - steps to reproduce, or a before and an after

## P5: side effects

**Fault.** In #3312, a change to the height of a cleanroom slows the climb to full efficiency from
90 to 135 ticks for each 1%. The agent found the side effect without a rule. When a body leaves the
side effect out, the players and the reviewer don't learn of the side effect.

**Today.** `pr.md` doesn't have a rule on side effects.

**Suggested.** A new rule after `R13-pr-unchanged`:

> **List each change in the diff that a player or another project sees, and give each change in the
> body.** (R13-pr-side-effects) A refactor can change what a player sees, such as a new recipe order
> in a crafting menu after a change to the recipe registry. When the commits and the issue don't
> mention a change, ask the user whether the author meant the change.

## P6: missing facts

**Fault.** Some rows of **Kinds of change** list facts that aren't in the diff, such as a screenshot
of the fix or the first version with the bug. The trial agents wrote placeholders, because the
prompt of the trials had an instruction for placeholders[^1]. An agent in Claude Code can make most
such items, or link to them.

**Today.** `pr.md` doesn't have a rule on a missing fact.

**Suggested.** A new rule after the list of **Kinds of change**:

> **Make or find each piece of evidence of the list below yourself, and ask the user only for
> evidence that you can't make or find.** (R13-pr-ask-facts)
> - a screenshot: start the game or the program from the build, and take a screenshot of the
>   change. A screenshot in the issue can be the image before the PR.
> - a measurement: run the benchmark or the profiler on the build before and after the PR.
> - the first version with a bug: run `git tag --contains` on the commit that added the bug.
> - a fact from an issue or a PR: link the issue or the PR, and give the fact in the body
>   (`R13-pr-links`).
>
> Don't open a PR with a placeholder. When neither you nor the user can make or find a piece of
> evidence, leave the evidence out.

## P7: template comments and checklist

**Fault.** `R13-pr-template` doesn't have a step for the HTML comments of a template, such as the
prompt under a heading. `R13-pr-checklist` doesn't cover a statement about the PR that is false,
such as `This PR requires another PR in order to merge` on a PR without such a PR.

**Today.** The end of `R13-pr-template`, and `R13-pr-checklist`:

> The body under the `Summary` heading of a template is the whole body, so `R13-summary` doesn't
> limit that section to three lines.

> **~~Leave each~~ checklist item of a template ~~unticked, unless you did the step~~ in this
> session.** (R13-pr-checklist) The author ~~ticks~~ each statement about the author, such as the AI
> policy item of the GTNH template. Tell the user which items the author has to tick.

**Suggested.**

> The body under the `Summary` heading of a template is the whole body, so `R13-summary` doesn't
> limit that section to three lines. *Delete the HTML comments of the template, and keep each
> heading and each checklist item.*

> ***Tick a* checklist item of a template *only for a step you took* in this
> session, *or for a statement about the PR that is true*.** (R13-pr-checklist) The author
> *must tick* each statement about the author, such as the AI policy item of the GTNH
> template. Tell the user which items the author has to tick.

## P8: option range and machine names

**Fault.** The row for a new option has `the range`, and the range of an on/off option is on and
off. In #6153, the in-game name of the machine is `Industrial Apicultural Acclimatiser and
Drone Domestication Station`, and the players and the commit say `Mega Apiary`. `R13-real-name`
asks for the real name, and `R13-reader-terms` asks for the term of the reader.

**Today.** The `New option or changed default` item of **Kinds of change**. `pr.md` doesn't have a
rule on names.

> - New option or changed default
>   - default, and reason for the default
>   - range

**Suggested.**

> - New option or changed default
>   - default, and reason for the default
>   - range *of a number option*

A new rule in **PR rules**:

> **Name a machine or an item by the name that the players use, and give the in-game name once when
> the two names differ.** (R13-pr-names) `Mega Apiary (Industrial Apicultural Acclimatiser and
> Drone Domestication Station)`, then `Mega Apiary`.

## P9: announced inferences

**Fault.** The project owner on 2026-11-29 asked for each inference of an agent about the readers,
and each inference of the same kind, to be loud in the session transcript. Then the user sees the
intent and the decisions of the agent. The trial agents gave the readers and the kind of change of
each PR only in the report. Each agent wrote the report after the body. Before the report, the user
can't correct a wrong inference.

**Today.** `R13-name-reader` of `nar:page`:

> **Name the people of the target audience before you write.** (R13-name-reader) A job title is too
> broad. A finance director, a supplier's sales team and a bus mechanic each need a different page.
> When you don't know who reads the page, ask the user.

**Suggested.** A new rule goes after `R13-name-reader` in **Reader** of `nar:page`. In `nar:page`,
the rule covers each kind of page:

> **Announce each inference about the page in the session, before you write the page.**
> (R14-announce-inference) An inference is a choice that the user didn't state in the request,
> such as the readers, the question of the page, or the kind of page. Put the inferences in a list
> under a bold heading at the start of a message. Give the evidence for each inference. The user can
> then correct an inference before the page exists. Then write the page. When an inference is a
> guess without evidence, ask the user. For a request to look into the Monday delays of routes 12
> and 40:
>
> ```
> **Inferences for the page**
> - Readers: the depot managers of routes 12 and 40. The user sent the last two delay reports to
>   the two depot managers.
> - Question: which stops cause the Monday delays. The user asked about the Monday delays, and the
>   GPS logs have the delay at each stop.
> - Kind of page: a findings brief. The cause of the delays isn't known yet, and the user asked for
>   a page to keep up to date.
> ```

Step 2 of **Steps for a PR** in `pr.md`:

> 2. Pick the kind of change of the PR. Announce these inferences by `R14-announce-inference`:
>    - the impact of the PR
>    - the kind of change of the PR
>    - the template, and the path of the template
>    - the break, when the PR has a break
>    - the reason for the change

## P10: walls of text

**Fault.** The #3312 trial body has 863 words under one heading, the `## Summary` of the template.
The human body of #3312 has 896 words, and doesn't have a heading. The whole body goes under the
`Summary` heading of the template by today's `R13-pr-template`, and the three-line limit of
`R13-summary` doesn't apply there. The project owner ruled on 2026-11-30 that a wall of text is a
fault in each PR body.

**Today.** The end of `R13-pr-template`:

> ~~The body under the `Summary` heading of a template is the whole body, so `R13-summary` doesn't
> limit that section to three lines.~~

**Suggested.**

> *Keep the text under the `Summary` heading of a template to the summary of `R13-pr-summary`.
> Put the rest of the body after the summary, and give the rest headings by `R13-pr-no-wall`.*

A new rule after `R13-pr-template`:

> **Don't write a wall of text.** (R13-pr-no-wall) A reviewer can't find a topic in a wall of text,
> and a wall is a common sign of a body that an AI wrote. After the summary, give each topic that a
> reader looks for a separate heading. Write each heading by **Titles and headings** of `nar:page`.
> Keep each section to a few short paragraphs, a table or a list. Split a paragraph with more than
> one fact for the reader.

## P11: code evidence

**Fault.** In the trial bodies, the cause of a bug is in prose, and the trial bodies don't have a
link to the code of the cause. In the #1928 trial, the cause is a paragraph of four sentences on a
static field and the threads of the chunk builder. An agent leaves out the internals by today's
`R13-pr-diff`, so `pr.md` doesn't have a place for the lines of code behind the cause. In
Realistic-World-Gen-2 #12[^4], the author links the faulty lines at a pinned commit, quotes the
three lines, and gives the output of a test.

**Today.** The start of `R13-pr-diff`:

> **Leave out ~~the internals~~, because the reviewer has the diff.** (R13-pr-diff) This is
> `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
> the diff.

**Suggested.**

> **Leave out *a tour of the diff*, because the reviewer has the diff.** (R13-pr-diff) This
> is `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour
> of the diff.

A new rule after `R13-pr-diff`:

> **When the reviewer has to check the cause of a bug or a behaviour, link the lines of code at a
> pinned commit.** (R13-pr-code-evidence) Link the lines at the commit of the base branch, such as
> `https://github.com/<owner>/<repo>/blob/<commit>/src/oven/Oven.java#L40-L42`, and quote the lines
> in a code block when the lines are five or fewer. Give a reproduction as the command and the
> output, each in a code block.

## P12: related defects

**Fault.** `pr.md` doesn't have a place for a defect that the PR leaves alone. In
Realistic-World-Gen-2 #12[^4], the author lists three related defects in a separate section, each
with a link and a fact, so a reviewer doesn't ask for the three fixes in the same change.

**Today.** `pr.md` doesn't have a rule on related defects.

**Suggested.** A new rule after `R13-pr-unchanged`:

> **List each related defect that the PR leaves alone in a section of the body, and give a link and
> one fact for each defect.** (R13-pr-scope) A reviewer then doesn't ask for the fix of the defect
> in the same PR. A fault that the PR adds isn't a related defect. Fix the fault in the PR, or ask
> the user.
>
> ```
> - #57: the oven timer resets on a server restart. The fault is in the save code.
> ```

## P13: summary

**Fault.** The summary of the round 3 trial body of #3312 opens with the state after the PR, then
the limits before the PR, then the bugs, then a pointer to the steps of the players. The project
owner on 2026-11-30: "You should lead with why the current state sucks instead of trying to sell the
PR first with no context. You are speaking backwards." Today's `R13-pr-break-first` puts the break
in the first sentence, `P3` puts the reason after the break, and the first draft of `P10` added the
next action to the summary. The good summary of the project owner has three sentences: the problem
before the PR with a count, the change of the PR, and the other change. The project owner then asked
for the same content as a list: "It might be even better to lead with an executive summary bullet
point list, like before: - (before stuff) after: (after stuff)". Then, for a table: "It's a bit
awkward to read before and after between newlines". The round 4 trial body of #3312 has a row in the
summary table for each change, so the table has 12 rows, and the first row doesn't have a count. The
project owner then asked for three rows at most, and for a group of changes in one row with a clear
summary of the group. In the round 5 trial body, the first row is on the block limits and has a bug
of formation, and the second row has a default of the config. The project owner on 2026-11-30: "This
is a formation related change, it doesn't make sense in a limit row. This makes sense to go with the
odd/even change".

**Today.** `R13-pr-break-first` in `pr.md`:

> ~~**State a break or a changed default, and the reason, in the first sentence of the body.**
> (R13-pr-break-first) This is `R13-order` for a PR. In a modpack, a break is a structure to
> rebuild, a change to a world, a removed item, or a config to change. In a library, a break is code
> of another project that must change. Put `[Breaking]` before the title of a PR with a break.~~

**Suggested.** `R13-pr-summary` in place of `R13-pr-break-first`. The example table is in a code
block, so the table doesn't have a mark:

> ***Open the summary with a before-and-after table of three rows or fewer.** (R13-pr-summary) A
> reviewer needs the problem before the change. Put the main change in the first row. The left
> column has the problem before the PR and one count of the problem, such as the number of separate
> rules. The right column has the state after the PR. When the PR has more than three changes, group
> the changes by topic, such as the cost of an item, or the items that a player can build. Give each
> topic one row, and name in the row what the changes of the topic have in common. A cell has only
> what the changes of the topic have in common. Put a change only in the row of the topic of the
> change, and a bug fix in the row of the topic that the bug is about. Put the detail of each change
> in the sections after the summary.*
>
> *When the diff, the commits and the issue don't show the problem, ask the user. Leave the value
> of each item and the history of each bug for the sections after the summary. Put `[Breaking]`
> before the title of a PR with a break, and give the impact by `R13-pr-impact`.*
>
> *A summary with a row for each of 6 bugs of a settings screen and a row for each of 2 new
> sliders → one row for the bugs, and one row for the sliders. The fix to the default of the effects
> volume goes in the row of the sliders:*
>
> ```
> | Before | After |
> |---|---|
> | A setting on the settings screen is lost or wrong in 6 cases. | The game saves each setting, and the settings screen has the saved value of each setting. |
> | Music and effects share one volume slider, and effects start at full volume. | Music and effects have a slider each, and effects start at half volume. |
> ```

## P14: new things

**Fault.** The summary of the round 6 trial body of #3312 has `The cleanroom section of
config/GregTech/MachineStats.cfg` for a section that the PR adds. The project owner on 2026-11-30:
"\"the\" is very unnatural for newly added sections". `pr.md` doesn't have a rule on things that the
PR adds.

**Today.** `pr.md` doesn't have a rule on things that the PR adds.

**Suggested.** A new rule in **PR rules**:

> **When the name of a thing that the PR adds first appears in the body, write `new` before the
> name.** (R13-pr-new) A reader takes `the` before a name for a thing that exists before the PR.
> `the config "oven" section` → `new config "oven" section`.

## P15: short phrases

**Fault.** The trial bodies of #3312 in rounds 5 to 7 have `block in place of Plascrete`, `blocks
other than plascrete`, `blocks that replace plascrete` and `the other replacement blocks`.
`non-Plascrete blocks` says the same in two words. The round 7 skill had a draft of this rule on the
short term of the readers, and the round 7 body still has `blocks other than plascrete` five times.
The project owner on 2026-11-30: "this ridiculous over-embellishment is a major AI tell and will
turn off the maintainers from merging these PRs". An agent can take a term such as `non-Plascrete`
for a coined term under `R13-no-coined`.

**Today.** `nar:page` doesn't have a rule on the length of a phrase. `R13-no-coined` puts a plain
description in place of a coined term.

**Suggested.** A new rule goes after `R13-no-coined` in **Terms** of `nar:page`. In `nar:page`, the
rule covers each kind of page:

> **Of two phrases with one meaning, write the shorter phrase.** (R14-short-phrase) A long
> description in place of a short phrase adds words to each sentence, and is a common sign of a page
> that an AI wrote. A prefix such as `non-`, or a noun before a noun, often gives the short phrase.
> A short phrase of plain words isn't a coined term (`R13-no-coined`). Keep the long phrase when the
> short phrase stands for a procedure (`R13-packed-modifier`).
> - `buses other than electric buses` → `non-electric buses`
> - `loaves that aren't sourdough` → `non-sourdough loaves`
> - `timetable for the weekend` → `weekend timetable`

## P16: issue links

**Fault.** The example of `R13-pr-links` in `pr.md` joins the issue and the fact with `, where`.
`nar:core` bans a clause joined by `, where`, because a reader can attach the clause to the wrong
noun, and `NAR021` flags the form in a comment. In rounds 3 to 6, each trial agent wrote `Closes
#..., where ...` after the example, or named the conflict in the report. `verify.py --pr-body`
didn't flag the form in the trial bodies.

**Today.** The first example of `R13-pr-links`:

> - ~~`Closes #412, where the harvester loses durability in creative mode.`~~

**Suggested.**

> - *`Closes #412. The harvester loses durability in creative mode.`*

## P17: impact statement removed

**Fault.** `R13-pr-impact` of `P1` is in `pr.md`. In round 8 of #3312, the impact statement has the
facts of the rows of the summary table. The project owner on 2026-11-30: "This just restates the
change and is therefore pointless", and "There is little change for existing users unless they built
their entire cleanroom out of borosilicate glass".

**Today.** `R13-pr-impact`, the end of `R13-pr-summary` of `P13`, and the `Break of a structure or
a world` item of **Kinds of change**:

> ~~**Give the impact of the PR in one statement.** (R13-pr-impact) The impact is what changes for a
> built structure, a world, a config or code of another project.
> `After this PR, built greenhouses won't form until one glass block is replaced.`~~

> When the diff, the commits and the issue don't show the problem, ask the user. Leave the value of
> each item and the history of each bug for the sections after the summary. Put `[Breaking]` before
> the title of a PR with a break~~, and give the impact by `R13-pr-impact`~~.

> - Break of a structure or a world
>   - `[Breaking]` before the title
>   - ~~impact statement~~

**Suggested.** `R13-pr-impact` is gone. A break stays in the title as `[Breaking]`, and in the
right column of the summary table.

> When the diff, the commits and the issue don't show the problem, ask the user. Leave the value of
> each item and the history of each bug for the sections after the summary. Put `[Breaking]` before
> the title of a PR with a break.

> - Break of a structure or a world
>   - `[Breaking]` before the title

## P18: reproduction in the issue

**Fault.** The round 8 body of #3312 gives the steps to reproduce a bug of a linked issue. The
project owner on 2026-11-30: "Reproduction should be part of the original issue, there is no reason
to restate it in the PR". Two places in `pr.md` ask for the steps: the item `steps to reproduce, or
a before and an after` of `Bug fix`, and the last sentence of `R13-pr-code-evidence`.

**Today.** The `Bug fix` item of **Kinds of change**, the `a bug` item of `R13-pr-evidence`, and
the end of `R13-pr-code-evidence` of `P11`:

> - Bug fix
>   - symptom
>   - cause in one sentence
>   - steps to reproduce~~, or a before and an after~~

> - a bug: ~~the steps to reproduce, or~~ a before and an after

> Give a reproduction as the command and the output, each in a code block.

**Suggested.**

> - Bug fix
>   - symptom
>   - cause in one sentence
>   - steps to reproduce, *only for a bug without an issue*

> - a bug: a before and an after, *or the steps to reproduce of a bug without an issue*

> *For a bug without an issue, give* a reproduction as the command and the output, each in
> a code block.

The first word of the sentence of `R13-pr-code-evidence` is `Give` today, and `give` after the
change. `R13-pr-evidence` is in `pr.md` today, and `P18` adds the item `a bug` to the faults of
`R13-pr-evidence`.

## P19: each fact once

**Fault.** The round 8 body of #3312 has 1,073 words, and the human body has 921. The sections after
the summary have the facts of the rows of the summary table again, such as the blocks under the
shared limit. The summary table and a section give values that the PR doesn't change, such as the
range of sizes of a cleanroom. The project owner on 2026-11-30: "Writing must also follow DRY unless
there is an extraordinarily good reason not to", and "This PR should be like half the length it
currently is". `R13-once` of `nar:page` is the rule of one fact in one place, and `R13-pr-summary`
puts the detail of each change in the sections after the summary.

**Today.** The end of the first paragraph of `R13-pr-summary` of `P13`, and `R13-pr-unchanged`:

> Put a change only in the row of the topic of the change, and a bug fix in the row of the topic that
> the bug is about. ~~Put the detail of each change in the sections after the summary.~~

> ~~**State what stays the same after the PR.** (R13-pr-unchanged) `Saves and the recipes of other
> machines stay the same.`~~

**Suggested.** `R13-pr-unchanged` is gone. `R13-pr-unchanged` asks for facts that the PR doesn't
change, and the project owner ruled out such facts on 2026-11-30.

> Put a change only in the row of the topic of the change, and a bug fix in the row of the topic that
> the bug is about. *Give in a section after the summary only a fact that the summary doesn't
> have, such as a table of values. Leave out each value that the PR doesn't change. After the body is
> written, check each sentence of each section against the rows of the summary table, and cut a
> sentence with the fact of a row:*
> - *a summary row `The oven timer resets on a restart` and a section sentence `Before this PR,
>   the oven timer resets on a restart` → cut the section sentence*
> - *`Loaves of 400 g to 1 kg can now have a sesame crust` → `Loaves can now have a sesame
>   crust`, when the PR doesn't change the weights*

## P20: `the` in a list

**Fault.** `R14-needless-the` of `nar:core` moved the trial bodies of #3312 from 11.7 to 9.0 `the`
per 100 words, against 5.8 in the human body. That closes 46% of the gap, and the standard of the
project owner is 75%, so the target of round 9 is 7.3 or fewer. Most of the `the` left in round 8 is
a `the` before each item of a list, such as `the walls, the floor, and the top edges` four times.
The rule covers a `the` before a plural or a mass noun, and the nouns of such a list are singular.

**Today.** `R14-needless-the` in `nar:core`:

> **Leave out `the` when the sentence means the same without `the`.** (R14-needless-the) Check
> each `the` before a plural or a mass noun, and each `the` in a title, a heading, an example, a list
> item, or a table cell. Keep `the` when the sentence without `the` isn't correct English, such as
> `Route 12 starts at the depot`.
> - `Leave the timetables and the fares out of the email` → `Leave timetables and fares out of the
>   email`
> - `the fare, the route, and the stop from each trip` → `fare, route, and stop from each trip`

**Suggested.** The change goes through the steps of the skill `new-narrative-rule`:

> **Leave out `the` when the sentence means the same without `the`.** (R14-needless-the) Check
> each `the` before a plural or a mass noun, and each `the` in a title, a heading, an example, a list
> item, or a table cell. Keep `the` when the sentence without `the` isn't correct English, such as
> `Route 12 starts at the depot`. *Write `the` once before a list of nouns.*
> - `Leave the timetables and the fares out of the email` → `Leave timetables and fares out of the
>   email`
> - `the fare, the route, and the stop from each trip` → `fare, route, and stop from each trip`
> - *`Mix the flour, the salt, and the water` → `Mix the flour, salt, and water`*

A check in `verify.py`, in place of a fix by hand: a finding on `the` before each of three or more
nouns of one list.

## P27: requests to the reviewer

**Fault.** The round 9 body of #3312 has `Please rule on the 30% default.` above the table of the
limits before the PR. The project owner on 2026-11-30: "This is a random call to action in
documentation of the old code state. Also please don't include calls to action like this in
general, the maintainers know they are supposed to review the PR already". The request comes from the item `a request for a balance ruling` of `Balance`.

**Today.** The intro of `pr.md`, and the `Balance` item of **Kinds of change**:

> A pull request (PR) has a title and a body. The reviewer has the diff.

> - Balance
>   - old and new values in a table
>   - ~~a request for a balance ruling, when one is needed~~

**Suggested.**

> A pull request (PR) has a title and a body. The reviewer has the diff, *and reviews each part
> of the PR. Leave out a request to the reviewer, such as a request to rule on a value*.

> - Balance
>   - old and new values in a table

## P29: before and after in one section

**Fault.** The round 9 body of #3312 has a section on the structures that stop forming, and a
separate section with a table of the limits before the PR. The first section ends with a step for
the state after the PR. The project owner on 2026-11-30: "\"Structure breaks\" and \"Old limits\"
should be combined", "Either decide whether you want to show before/after in this old section or
not. Don't fence sit like this", and "In general before and after should follow locality of
behavior".

**Today.** `R13-pr-no-wall` of `P10`:

> **Don't write a wall of text.** (R13-pr-no-wall) A reviewer can't find a topic in a wall of text,
> and a wall is a common sign of a body that an AI wrote. After the summary, give each topic that a
> reader looks for a separate heading. Write each heading by **Titles and headings** of `nar:page`.
> Keep each section to a few short paragraphs, a table or a list. Split a paragraph with more than
> one fact for the reader.

**Suggested.**

> **Don't write a wall of text.** (R13-pr-no-wall) A reviewer can't find a topic in a wall of text,
> and a wall is a common sign of a body that an AI wrote. After the summary, give each topic that a
> reader looks for a separate heading. *Put the state before the PR and the state after the PR
> of one topic in the section of the topic, such as old and new baking times in one table.*
> Write each heading by **Titles and headings** of `nar:page`. Keep each section to a few short
> paragraphs, a table or a list. Split a paragraph with more than one fact for the reader.

In round 10, the limits table has the limit of each block before and after the PR, and the new limit is
`30% shared` in each row. The project owner on 2026-11-30: "I think it's fine, even if repetitive. I
retract my earlier ruling about this. The alternatives are worse".

## P30: tense

**Fault.** The round 9 body of #3312 has the state before the PR in the present tense in the
summary table, such as `The cleanroom has 10 separate limits`, and in the past tense in a section,
such as `Before this PR, the minimum of 20 plascrete was fixed in the code`. The project owner on
2026-11-30: "the tenses are wildly inconsistent. Please decide a consistent tense".

**Today.** `R13-pr-changelog`:

> **Changelog wording is allowed in a PR body.** (R13-pr-changelog) The content of a PR is a change,
> so `R11-page-changelog` of `nar:core` doesn't cover a PR body, and `verify.py --pr-body` doesn't run
> `NAR015`. `Raise the fuel value of seed oil from 120 to 160 per bucket` is fine.

**Suggested.** The past tense for the state before the PR, and the present tense for the state
after the PR:

> **Changelog wording is allowed in a PR body.** (R13-pr-changelog) The content of a PR is a change,
> so `R11-page-changelog` of `nar:core` doesn't cover a PR body, and `verify.py --pr-body` doesn't run
> `NAR015`. `Raise the fuel value of seed oil from 120 to 160 per bucket` is fine. *Write the
> state before the PR in the past tense, and the state after the PR in the present tense, in the
> summary table too: `Seed oil gave 120 per bucket` in the `Before` column, and `Seed oil gives 160
> per bucket` in the `After` column.*

## P31: positive form

**Fault.** The round 9 body of #3312 has `Glass of EV tier or higher doesn't need an entry in
allowedBlocks`. The project owner on 2026-11-30: "What does this mean? Explaining things in a
negative form is much more confusing. Would be clearer as \"Glass of EV tier of higher is
automatically allowed\"". `R12-negate-verb` of `nar:core` moves `no` onto the verb, so
`R12-negate-verb` gives `doesn't need` in place of `needs no`, and doesn't ask for the positive
form.

**Suggested.** A new rule of `nar:core`, next to `R12-negate-verb`, through the steps of the skill
`new-narrative-rule`:

> **State a fact in the positive form when a positive form exists.** (R14-positive-form)
> `Staff tickets don't need a seat number` → `Staff tickets are valid on any seat`.

## P32: rows of one property

**Fault.** A summary row of the round 10 body of #3312 has the structure check of the doors before
the PR, and the efficiency after the PR. The project owner on 2026-11-30: "This is a very confusing
before and after, the before is about the structure checks and the after is about the efficiency".

**Today.** The middle of `R13-pr-summary` of `P13` and `P21`:

> Give each topic one row, and name in the row what the changes of the topic have in common. A cell
> has only what the changes of the topic have in common.

**Suggested.**

> Give each topic one row, and name in the row what the changes of the topic have in common. A cell
> has only what the changes of the topic have in common. *The two cells of a row are about one
> property, such as the volume of the music before and after the PR.*

## P33: cases in place of a condition

**Fault.** The round 10 body of #3312 has `Blocks other than plascrete are more than 30% of the
walls, floor and top edges` as a case of a cleanroom that stops forming. Only walls of glass go over
the limit. The project owner on 2026-11-30: "good practice to be explicit here", with the rewrite
`glass walls`, and "A non-specific claim like this implies maybe there are other ones".

**Suggested.** A new rule of `nar:page`, next to `R13-ask-about` in **Terms**, as a trial for round
11:

> **When a condition is true of only a few things, name the things in place of the condition.**
> (R14-name-cases) A reader takes a condition for a sign of more cases than the few that exist. `Routes with more than 30% late trips` → `Routes 12 and 40`.

## P34: facts that each reader knows

**Fault.** The round 10 body of #3312 has `A change to an option takes effect after a restart.` The
project owner on 2026-11-30: "You really, really, really don't need to explain this".

**Today.** The start of `R13-pr-diff`:

> **Leave out a tour of the diff, because the reviewer has the diff.** (R13-pr-diff) This is
> `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
> the diff.

**Suggested.**

> **Leave out a tour of the diff, because the reviewer has the diff.** (R13-pr-diff) This is
> `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
> the diff. *Leave out a fact that each player of the modpack knows, such as a restart of the server
> after an update of a mod.*

## P35: range of a number option only

**Fault.** The options table of the round 10 body of #3312 has `<block name>` or `<block
name>:<meta>` in the `Range` column of a list option. The project owner on 2026-11-30: "This is not
a range, this is pathological behavior".

**Today.** The `New option or changed default` item of **Kinds of change**:

> - New option or changed default
>   - default, and reason for the default
>   - range of a number option

**Suggested.**

> - New option or changed default
>   - default, and reason for the default
>   - range of a number option, *and an empty cell in place of a range for an option of another
>     kind*

## P36: `new` and the present tense in each section

**Fault.** The round 10 body of #3312 has `## Closed issues` as the heading of the issues that the PR
closes, and `The allowedBlocks list has the Rotating Elevator` in a section after the summary. The
summary has `new allowedBlocks list` at the first use. The project owner on 2026-11-30: "Should be
\"Closes issues\" because it is talking about the current change, which is present tense", and "The
new `allowedBlocks` list you mean?".

**Today.** `R13-pr-new` of `P14`, and the end of `R13-pr-changelog` of `P30`:

> **When the name of a thing that the PR adds first appears ~~in the body~~, write `new` before the
> name.** (R13-pr-new) A reader takes `the` before a name for a thing that exists before the PR.
> `the config "oven" section` → `new config "oven" section`.

> Write the state before the PR in the past tense, and the state after the PR in the present tense,
> in the summary table ~~too~~:

**Suggested.**

> **When the name of a thing that the PR adds first appears *in a section*, write `new` before the
> name.** (R13-pr-new) A reader takes `the` before a name for a thing that exists before the PR.
> `the config "oven" section` → `new config "oven" section`.

> Write the state before the PR in the past tense, and the state after the PR in the present tense,
> in the summary table *and in each heading, such as `Closes issues`*:

## P37: lists in a table cell

**Fault.** A summary cell of the round 11 body of #3312 has three bugs in one sentence. The project
owner on 2026-11-30: "This should be a bullet point list. This is fine and encouraged inside
tables".

**Today.** The middle of `R13-pr-summary`, with `P21` and `P32`:

> A cell has only what the changes of the topic have in common. The two cells of a row are about one
> property, such as the volume of the music before and after the PR.

**Suggested.**

> A cell has only what the changes of the topic have in common. The two cells of a row are about one
> property, such as the volume of the music before and after the PR. *Give two or more facts of a
> cell as a list in the cell: `- fact<br>- fact`.*

## P38: order of the rows of a table

**Fault.** The table of the limits before the PR in the round 11 body of #3312 mixes percentages,
counts, `not allowed` and `not counted` in the order of the code. The project owner on 2026-11-30:
"I would pick something like percentages sorted -> number counts sorted -> not allowed -> not
counted".

**Suggested.** A new rule of `nar:page`, after `R13-header-align` in **Tables**, as a trial for round
12:

> **Group the rows of a table by the kind of value, and sort the rows of each group by the value.**
> (R14-row-order) Put the groups of numbers first, and the rows without a number last. A table of
> fares has the fares in pounds from low to high, then the fares in tokens from low to high, then
> `free`, then `not sold`.

## P39: each fact in one form

**Fault.** The round 11 body of #3312 has the time to full efficiency three times: a formula and the
change of a field in prose, a table of times, and two code blocks. A table of the default entries of
the new option has the blocks of the table of limits again. The project owner on 2026-11-30: "This is
more or less 3 different ways of presenting the data, which is a DRY violation", and "This table
seems pretty much pointless". `R13-one-view` of `nar:page` covers two charts or two tables, and the
check of `P19` covers a section against the summary.

**Today.** `R13-one-view` of `nar:page`, and the check of `P19` in `R13-pr-summary`:

> **Show the data on one question once.** (R13-one-view) When the data on one question is in two
> charts or tables, merge the two into one.

> After the body is written, check each sentence of each section against the rows of the summary
> table, and cut a sentence with the fact of a row:

**Suggested.**

> **Show the data on one question once.** (R13-one-view) When the data on one question is in two
> charts~~ or tables~~*, tables, paragraphs or code blocks*, merge the two into one.

> After the body is written, check each sentence *and each table* of each section against the rows of
> the summary table *and against the other sections*, and cut a sentence *or a table* with the fact of
> a row *or of another section*:

## P40: summary out of the repeat check

**Fault.** The round 12 body of #3312 doesn't have a table of the limits before the PR. The summary
has the range of the limits, and the repeat check of `P19` and `P39` cut the table as a repeat of
the row. The project owner on 2026-11-30: "It seems the DRY rule was pathologically followed here",
and "the summary is completely exempt from any kind of DRY check. It's a summary, it's supposed to
repeat the rest of the body".

**Today.** The repeat check in `R13-pr-summary`, with `P19` and `P39`:

> Give in a section after the summary only a fact that the summary doesn't have, such as a table of
> values. Leave out each value that the PR doesn't change. After the body is written, check each
> sentence and each table of each section against the rows of the summary table and against the
> other sections, and cut a sentence or a table with the fact of a row or of another section:
> - a summary row `The oven timer resets on a restart` and a section sentence `Before this PR, the
>   oven timer resets on a restart` → cut the section sentence
> - `Loaves of 400 g to 1 kg can now have a sesame crust` → `Loaves can now have a sesame crust`,
>   when the PR doesn't change the weights

**Suggested.**

> ~~Give in a section after the summary only a fact that the summary doesn't have, such as a table of
> values.~~ Leave out each value that the PR doesn't change. After the body is written, check each
> sentence and each table of each section against ~~the rows of the summary table and against~~ the
> other sections, and cut a sentence or a table with the fact of ~~a row or of~~ another section.
> *Leave the summary out of the check, because a summary has the facts of the sections again.*
> - ~~a summary row `The oven timer resets on a restart` and a section sentence `Before this PR, the
>   oven timer resets on a restart` → cut the section sentence~~
> - `Loaves of 400 g to 1 kg can now have a sesame crust` → `Loaves can now have a sesame crust`,
>   when the PR doesn't change the weights

## P41 to P47: flags that recur in round 14

Round 14 ran the skill three times on #3312. Seven flags of the project owner came back in two or
three of the three bodies[^5]. `P41` to `P47` fix each of the seven.

### P41: one property per list item

**Fault.** Each of the three bodies has a summary row with two properties, such as the doors and the
time to full efficiency. The trial agents name the cause: a PR with more than three topics, and a
summary of three rows or fewer.

**Today.**

> The two cells of a row are about one property, such as the volume of the music before and after
> the PR. Give two or more facts of a cell as a list in the cell: `- fact<br>- fact`.

**Suggested.**

> The two cells of a row are about one ~~property~~*topic*, such as the volume of the music before
> and after the PR. Give two or more facts of a cell as a list in the cell: `- fact<br>- fact`. *Item
> 1 of the left cell and item 1 of the right cell are about one property, and so on for each item.*

### P42: two or more facts in a list

**Fault.** Two of the three bodies join two facts of a cell with `and`, without a list.

**Today.** The same sentence as `P41`.

**Suggested.**

> Give two or more facts of a cell as a list in the cell: `- fact<br>- fact`. *Two clauses joined
> by `and` are two facts: `The oven ran hot, and the timer reset.` → `- The oven ran hot.<br>- The
> timer reset.`*

### P43: the issues heading

**Fault.** Two of the three bodies have `Closed issues` or `Fixed issues` as the heading. Each trial
agent says that `Closes issues` of `R13-pr-changelog` breaks `R13-heading-noun` of `nar:page`.

**Today.** The end of `R13-pr-links`:

> - `Merge #388 first. #388 moves the harvester recipes, and this PR changes two of those recipes.`

**Suggested.**

> - `Merge #388 first. #388 moves the harvester recipes, and this PR changes two of those recipes.`
>
> *Put the issues that the PR closes under the heading `Closes issues`. The heading is in the present
> tense, in place of a noun phrase of `R13-heading-noun`.*

### P44: the default of a list option

**Fault.** Two of the three bodies have the internal names of the default entries of a list option,
such as `tile.openblocks.elevator`. The project owner flagged a table of these entries in round 11
as "pretty much pointless". The default comes from the item `default` of **Kinds of change**.

**Today.**

> - New option or changed default
>   - default, and reason for the default

**Suggested.**

> - New option or changed default
>   - default, and reason for the default*. For a list option, the default is the names of the
>     things on the list, without the internal names of the entries*

### P45: builds that break

**Fault.** Two of the three bodies have a condition, such as a share of blocks over the limit, as a case of a build that stops working. The project owner asked for the builds by name in round 10,
with the rewrite `glass walls`. `R14-name-cases` of `P33` is in the body of `nar:page`, and the
example of `R14-name-cases` is about routes of a bus company.

**Today.**

> - Break of a structure or a world
>   - `[Breaking]` before the title

**Suggested.**

> - Break of a structure or a world
>   - `[Breaking]` before the title
>   - *each build that stops working, named by what a player built, such as `a greenhouse with a
>     glass roof`, in place of a condition on the share of each block*

### P46: code quotes

**Fault.** Two of the three bodies have the time to full efficiency as a sentence, a formula and a
quote of the code. `R13-pr-code-evidence` asks for a quote of the lines, and `R13-one-view` asks
for the data on one question once.

**Today.**

> Link the lines at the commit of the base branch, such as
> `https://github.com/<owner>/<repo>/blob/<commit>/src/oven/Oven.java#L40-L42`, and quote the lines
> in a code block when the lines are five or fewer.

**Suggested.**

> Link the lines at the commit of the base branch, such as
> `https://github.com/<owner>/<repo>/blob/<commit>/src/oven/Oven.java#L40-L42`~~, and quote the lines
> in a code block when the lines are five or fewer~~. *Quote the lines in a code block only when a
> sentence or a table of the body doesn't have the fact of the lines.*

### P47: unchanged facts as a reason

**Fault.** Two of the three bodies have an unchanged fact as the reason for a change, such as a
minimum height in the tooltip that was the same before the PR.

**Today.**

> Leave out each value that the PR doesn't change.

**Suggested.**

> Leave out each value that the PR doesn't change*, also as the reason for a change, such as `The
> menu had 12 loaves before this PR too`. The default of a new option may be a value before the PR,
> with that value as the reason for the default: `The default of 20 is the minimum before this PR`*.

The round 15 smoke run of #3312 showed a clash with the item `default, and reason for the default`:
the default of a new option was the fixed minimum before the PR. The project owner approved the
exception on 2026-11-30.

### P48: a label at each switch of state

**Fault.** A section of the round 15 smoke run of #3312 has the limits before the PR, and opens with
two sentences on the state after the PR in the present tense, without a label. The project owner on
2026-11-30: "Either label explicitly when you are switching from pre to post, or move them to
separate sections and put it in the section title".

**Today.** The end of `R13-pr-changelog`, with `P30` and `P36`:

> Write the state before the PR in the past tense, and the state after the PR in the present tense,
> in the summary table and in each heading, such as `Closes issues`.

**Suggested.**

> Write the state before the PR in the past tense, and the state after the PR in the present tense,
> in the summary table and in each heading, such as `Closes issues`. *In a section with both states,
> open each switch of state with `Before this PR,` or `After this PR,`. Otherwise give each state a separate
> section, with the state in the heading, such as `Limits before this PR`.*

## Weaknesses

The project owner can compare the changes with two other options:

| Option | Gain | Cost |
|---|---|---|
| The changes | each fault of the trials has a rule | six new rules, six longer rules and a longer step 2 in `pr.md`, and one new rule in `nar:page`. An agent with a longer skill can skip a rule |
| `pr.md` today | a shorter skill | in the faults of `P1` and of the balance table of #3312, the trial agents broke `R13-section-use` of `nar:page`, so the base rule alone isn't enough |
| A check in `verify.py --pr-body` for a paragraph over a word limit, in place of `R13-pr-no-wall` | runs on each body, and doesn't depend on the agent | doesn't catch a body of short paragraphs without a heading |
| A check in `verify.py` for a reader line without an action | runs on each body, and doesn't depend on the agent | catches `don't need to act` and similar wording, and doesn't catch a made-up task |

`P5`, `P9` and `P13` ask the user. `P6` leaves to the user only the items that the agent can't make
or find. In a run without the user, such as an eval, the agent lists the
questions in place of the answers, and the body has a gap. `P8` and the examples of `P1` are about
a modpack. In a library PR, the readers are the authors of the calling code, and `P8` doesn't apply.

The evidence is three bodies on three PRs. A fault in one body can be a fault of that agent run.
`P10` and `P11` rest on the ruling of the project owner and on one issue, and the silver set
doesn't separate the good bodies by layout. Of
the silver bodies of 250 words or more, 5 of the 8 good bodies and 5 of the 9 bad bodies have two
headings or more. Each set has one body with a link to code at a pinned commit.

---

## Trials

| PR | Fault of the human body | Words in the trial body |
|---|---|---|
| GT5-Unofficial #3312 | the break is the ninth item of a list | 842 |
| GT5-Unofficial #6153 | one link to an issue, and no step for the player | 290 |
| Angelica #1928 | slop, as the maintainer said | 433 |

In each trial, an agent got the diff and the commit messages of the PR, and wrote the title and the
body with `nar:core`, `nar:page` and `nar:pr`. The agent didn't read the human body.

## Test after the rulings

The three trial bodies of 2026-11-23 are the baseline. After the rulings, an agent writes a new body
for each of the three PRs with the new `pr.md`. The new body and the baseline body of each PR get a
pass or a fail on each change that passed. For `P6`, the prompt of the new trials doesn't
have the instruction for placeholders. The agent lists each item that the agent can't make or find
in the report. For `P9`, the transcript of each agent gets a score too, because the announcement is
in the transcript and not in the body. The trial on #3312 is the test of `P10`, and the trial on #1928
is the test of `P11`. The three PRs don't have a related defect, so `P12` gets a test on a fourth PR.

The three PRs are contrast units of the silver set, so the trials tune `pr.md` on those units. A
later score of `nar:pr` uses the other units only.

The working tree of this work is on master at `abe9de6`, and the work isn't in a commit. Master has one later
commit, `8183b89`.

## ~~P28: obvious ranges~~ (withdrawn)

~~**Fault.** The round 9 body of #3312 gives the range `0 to 100` for a percentage option. The project~~
~~owner on 2026-11-30: "that seems a bit stupid, like explaining to the user that percentages go from~~
~~0 to 100".~~

~~**Today.** The `New option or changed default` item of **Kinds of change**, with `P8`:~~

> - New option or changed default
>   - default, and reason for the default
>   - range of a number option

~~**Suggested.**~~

> - New option or changed default
>   - default, and reason for the default
>   - range of a number option, *unless the option is a percentage or another unit with a fixed
>     range*

The project owner withdrew `P28` on 2026-11-30: "I meant P28 was fine before". A range of a percentage
in the options table stays.

## ~~P2: a table with one new value~~ (withdrawn)

**Withdrawn on 2026-11-29. Don't rule on `P2`.** The layout of `P2` fits #3312 only. When ten
recipes get one new time in a balance PR, the reviewer checks each pair of an old and a new value.
The layout of `P2` drops the column of new values. `R13-section-use` of `nar:page` covers the table
of #3312, so the text of `pr.md` stays the same. The new trial on #3312 after the rulings is a test
of the base rule alone.

`P2` was for #3312, where one 30% limit replaces 12 separate limits. Each of the 12 rows of the
table in the trial body had `in the shared 30%` in the column for the new value. The withdrawn
suggestion, for the record:

> ~~a balance change: old and new values in one table. When one new value replaces several old
> values, give the new value in a sentence, and the values before the PR in a table without a
> column for the new value.~~

## ~~P3: the break and the reason~~ (withdrawn)

**Withdrawn on 2026-11-30. Don't rule on `P3`.** `P13` replaces `P3`. The project owner ruled that the
summary opens with the problem before the PR, and `P3` opens the summary with the break.

The withdrawn text, for the record:

> ~~State a break or a changed default in the first sentence of the body, and the reason in the next
> sentence. (R13-pr-break-first) This is `R13-order` for a PR. In a modpack, a break is a structure
> to rebuild, a change to a world, a removed item, or a config to change. In a library, a break is
> code of another project that must change. The reason is the author's reason for the change, such
> as a bug report, a balance ruling or a request of a pack maintainer. When the diff, the commits
> and the issue don't give the reason, ask the user. A description of how the code works isn't a
> reason. Put `[Breaking]` at the start of the title of a PR with a break.~~

[^1]: The trial bodies are in `~/.local/share/narrative/eval-private/pr/trials/`. The prompt of the
    trials asked for a placeholder such as `[screenshot: …]` for each fact outside the diff, the
    commits and the repository.
[^3]: `P2`, `P3` and `P28` are withdrawn. The text of each is at the end of the page.
[^4]: https://github.com/GTNewHorizons/Realistic-World-Gen-2/issues/12 is an issue on the height of
    `DecoBigTree` from 2026-10-31. An AI wrote the issue, so the issue is a reference for the
    layout only, and isn't a silver or a gold unit.
[^5]: The scores of round 14 are in `~/.local/share/narrative/eval-private/pr/trials/round14/SCORES.md`.
