# Summary rows of a large PR

## Summary

- Decision: option T. The summary gets a row for each topic of the change and a bullet for each case of the topic.
  You approved option T on 2026-12-05 after a screen of the summary.
- Status: the wording of option T below is in `page/categories/pr.md`.
- Screen: one agent for each PR wrote only the summary from a file of the facts of the PR. #3312 got 8 rows, and you
  named 5 topics. NotEnoughItems #1186 got one row with a bullet each for Blindness, the render distance and other fog.

## Fault

Before commit `cbc61e8`, `R13-pr-summary` had a cap of three rows, and grouped the changes of a PR by topic when the PR
had more than three changes. When the cap was in the rule, each agent on NotEnoughItems #1186 put several cases in one row, so you
approved the cut of the cap and of the grouping.

After the cut of the cap, the agent with `nar:pr` of `cbc61e8` wrote a summary of 11 rows and 372 words for #3312. The summary
is 41% of a body of 900 words. The agent with `nar:pr` of `17007f2`, the commit before, wrote 3 rows and 184 words.
These five rows of the 11 have a section after the summary too:
- an open door
- the time to full efficiency
- the config file
- the shared limit of 30% for blocks other than plascrete
- cleanroom builds that stop forming

You ruled that the summary is exempt from the check of repeated facts, so the rules allow the five rows. The cost is
the length. `R13-pr-summary` gives each case of the change a row, so each side effect of `R13-pr-side-effects` gets a
row too.

## Options

Each option is a change to `R13-pr-summary` in `page/categories/pr.md`[^2].

### T. A row for each topic

You gave the topics of #3312 on 2026-12-05: block limits, structure changes, penalty calculation, config change, and
tooltip change. You want Blindness and the Nether fog of NotEnoughItems #1186 in two rows, because each has separate
handling in the PR.

> Before:
>
> ~~**Open the summary with a before-and-after table, and give each case of the change a row.**~~
> ~~(R13-pr-summary) A case is a situation that a reader can set up to see the change, such as a setting~~
> ~~or an effect on the player. A reviewer reads the problem first, then the change. Put the main case in~~
> ~~the first row. The left column has the problem of the case before the PR. The right column has the~~
> ~~state of the case after the PR. Write the state in the terms of the case, such as a distance or a~~
> ~~count. Give two or more facts of one case as a list in the cell: `- fact<br>- fact`.~~
>
> ~~One row with `The departure board blanked in 2 cases` and `The board stays on while a bus is due` → a~~
> ~~row for each case:~~
>
> ```
> | Before | After |
> |---|---|
> | When the power saver is on, the departure board blanked after 30 s. | When the power saver is on, the departure board stays on while a bus is due within 10 minutes. |
> | When the departure board is at a depot, the board blanked at closing time. | When the departure board is at a depot, the board stays on until the last bus leaves. |
> ```
>
> After:
>
> ***Open the summary with a before-and-after table, and give each topic of the change a row.** (R13-pr-summary) A
> topic is one thing that the PR changes for a player or for the code of another project, such as ticket prices or the
> departure board in power-saver mode. A case is a setting or a condition, such as a group of 5 at a ticket machine.
> Put the main topic in the first row. Give the number of a case, such as a distance or a count, when the case has
> one. Give each case of a topic a bullet in both cells, and keep the order of the cases in both cells. A cell with
> two cases is `- case<br>- case`.*
>
> *Child fares and group fares are both ticket prices, so give them one row and a bullet each:*
>
> ```
> | Before | After |
> |---|---|
> | - A child ticket on a night bus cost the adult fare.<br>- A group of 5 paid 5 adult fares. | - A child ticket on a night bus costs half the adult fare.<br>- A group of 5 or more pays 20% less. |
> | When the power saver is on, the departure board blanked after 30 s. | When the power saver is on, the departure board stays on while a bus is due within 10 minutes. |
> ```

The example has a row of fares with two cases, and a row of the departure board with one case.

### A. A row for each case that the PR is for

> Before: **Open the summary with a before-and-after table, and give each case of the change a row.**
> (R13-pr-summary) A case is a situation that a reader can set up to see the change, such as a setting or an effect
> on the player.
>
> After: **Open the summary with a before-and-after table, and give each case *that the PR is for* a row.**
> (R13-pr-summary) A case is a situation that a reader can set up to see the change, such as a setting or an effect
> on the player. *The PR is for the cases of each issue that the PR closes, and for the cases of the change in the
> title of the PR. Put each other case in the section of the case by the rules after the summary, such as a section of
> `R13-pr-side-effects`.*

The agent wrote the elevators and the shared limit in the title of the #3312 body. Of the 11 rows, these 4 rows are cases that the
PR is for:
- a cleanroom with an Elevator and without glass (issue #17523)
- a cleanroom with a Rotating Elevator (issue #17341)
- a cleanroom with coloured Borosilicate Glass (issue #16809)
- the shared limit of 30% for blocks other than plascrete (the title)

In your summary of NotEnoughItems #1186, the Blindness row is a case of the issue. You wrote the fog and the
render distance in your title, so the render distance row and the shader pack row are cases of the change in the title. The
dependency row stays by `R13-pr-dependency`.

### C. No change

An agent can write a summary of 11 rows for a PR with many side effects. The summary of #3312 has 11 rows.

## Weaknesses

- I haven't tested an option. The 11 rows come from one run of one agent.
- In option T, the agent names each topic. The rows of #3312 then depend on the words of the agent. Your #1186 summary
  has a row for Blindness and a row for the Nether fog, and an agent can name the two as one topic of fog.
- In option A, the agent of #3312 wrote a title with two changes. When an agent writes more changes in the title, the summary has more rows.

---

[^1]: The trial bodies are in `~/.local/share/narrative/eval-private/pr/trials/round3-gt5u3312/runs/`, and the scores
    are in `round3-gt5u3312-labels/scores.md` beside that folder. Both folders are outside the repository. One agent
    wrote a body for each commit. I scored each body, and I knew the commit of each body.
[^2]: ~~Option B, a cap of three rows with a row for each of the three main cases.~~ You withdrew option B on 2026-12-05:
    the cap of three rows is the rule before `cbc61e8`.
