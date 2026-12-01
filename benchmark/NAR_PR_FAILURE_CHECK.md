# `nar:pr` failure check

## Summary

The skill `new-narrative-rule` of master `100a7dc` has a **Failure check** for each draft of a rule:
Goodhart's law, Murphyjitsu, and the source of each sentence[^1]. This page has the result of the
check on each rule of the round 8 copy of `pr.md`, and on `P17` to `P20` of `NAR_PR_ROUND2.md`[^2].
The project owner approved `P21` to `P26` on 2026-11-30. `P22` and `P26` are in `pr.md`, and `P21` to `P24` are in the drafts of `NAR_PR_ROUND2.md`. For `P25`, the project owner chose the first option, and the description of `nar:pr` names GTNH. `P21` to
`P24` fix a fault of the round 8 body of #3312. `P25` and `P26` fix the skill text.

| # | Check | Rule | Fault in round 8 |
|---|---|---|---|
| `P21` | Goodhart | `R13-pr-summary` | long cells, and unchanged values such as `3 to 15` |
| `P22` | Murphyjitsu: a sentence breaks a ruling | items of **Kinds of change**, `R13-pr-diff` | a paragraph on who gains and who loses, a line for pack maintainers |
| `P23` | Murphyjitsu: a reading that defeats the rule | `R13-pr-scope` | loose ends of the PR under `Related defects` |
| `P24` | Murphyjitsu: an example with a fault | `R13-pr-summary`, `R13-pr-names`, `R13-pr-side-effects` | `the walls, the floor, and the top edges`, a section on the time to full efficiency |
| `P25` | source of each sentence | the whole skill | none, outside a GTNH repository |
| `P26` | branch that can't happen | intro of `pr.md` | none |

`P17` to `P20` pass the check. `P19` and `P20` don't give an agent a target count: `P19` cuts a
sentence with the fact of a summary row, and the check of `P20` flags one form of list.

## P21: summary cells

**Fault.** `R13-pr-summary` limits the table to three rows. An agent meets the limit with long
cells: the first row of round 8 has three sentences in each cell. The left cell has the bug of an
Elevator. `R13-pr-summary` has `a count or a value of the problem`, and the summary of round 8 has
the range of each limit and the sizes `3 to 15`. The PR doesn't change the sizes. The project owner
on 2026-11-30: "Naming 3 to 15 is pointless, it's not part of the change so it's irrelevant".

**Today.** The first paragraph of `R13-pr-summary`:

> **Open the summary with a before-and-after table of three rows or fewer.** (R13-pr-summary) A
> reviewer needs the problem before the change. Put the main change in the first row. The left column
> has the problem before the PR and a count or a value of the problem. The right column has the state
> after the PR. When the PR has more than three changes, group the changes by topic, such as the cost
> of an item, or the items that a player can build. Give each topic one row, and name in the row what
> the changes of the topic have in common. Put a change only in the row of the topic of the change,
> and a bug fix in the row of the topic that the bug is about.

**Suggested.**

> **Open the summary with a before-and-after table of three rows or fewer.** (R13-pr-summary) A
> reviewer needs the problem before the change. Put the main change in the first row. The left column
> has the problem before the PR and one count of the problem, such as the number of separate rules.
> The right column has the state after the PR. When the PR has more than three changes, group the
> changes by topic, such as the cost of an item, or the items that a player can build. Give each
> topic one row, and name in the row what the changes of the topic have in common. A cell has only
> what the changes of the topic have in common. Put a change only in the row of the topic of the
> change, and a bug fix in the row of the topic that the bug is about.

The first change is the second open addition of `P13`.

## P22: reader splits in the kinds of change

**Fault.** The project owner ruled out a line for each kind of reader on 2026-11-30. **Kinds of
change** still has four items about a reader: `who the feature is for`, `who changes the option`,
`who gains or loses`, and `cost to the reader`. Round 8 has a paragraph on what a player gains and
what a player loses, and a sentence for a pack maintainer or a server admin. `R13-pr-diff` has `Use
the terms of the reader`. The project owner flagged a rule on the terms of the readers in `P15` on
2026-11-30. The item `behaviour that stays the same` of `Performance` is a fact that the PR doesn't
change.

**Today.** Five kinds of change, and `R13-pr-diff`:

```
- New visual feature
  - who the feature is for
  - one screenshot
  - each dependency
- New option or changed default
  - default, and reason for the default
  - range of a number option
  - who changes the option
- Balance
  - old and new values in a table
  - who gains or loses
  - a request for a balance ruling, when one is needed
- Removal, deprecation or move
  - version that removes the thing
  - replacement
  - cost to the reader
- Performance
  - numbers before and after, at a stated load
  - behaviour that stays the same
```

> **Leave out a tour of the diff, because the reviewer has the diff.** (R13-pr-diff) This is
> `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
> the diff. Give the cause of a bug in at most two sentences. Use the terms of the reader, such as
> `two threads write one shared field`. When the whole cause is in the diff, such as a typo in the
> layout of a structure, leave the cause out. When code of another project must change, give that
> code before and after the PR:

**Suggested.**

```
- New visual feature
  - one screenshot
  - each dependency
- New option or changed default
  - default, and reason for the default
  - range of a number option
- Balance
  - old and new values in a table
  - a request for a balance ruling, when one is needed
- Removal, deprecation or move
  - version that removes the thing
  - replacement
- Performance
  - numbers before and after, at a stated load
```

> **Leave out a tour of the diff, because the reviewer has the diff.** (R13-pr-diff) This is
> `R13-reader-knows` for a PR. Leave out a list of changed classes, a list of commits, and a tour of
> the diff. Give the cause of a bug in at most two sentences. When the whole cause is in the diff,
> such as a typo in the layout of a structure, leave the cause out. When code of another project
> must change, give that code before and after the PR:

## P23: defects that the PR adds

**Fault.** `R13-pr-scope` asks for each related defect that the PR leaves alone. Round 8 lists two
loose ends of the PR itself as related defects: a config file that the game still creates and the
code doesn't read, and a config option that the code doesn't read after the PR. A reviewer asks for
the fix of such a loose end in the same PR, which is the opposite of the aim of `R13-pr-scope`.

**Today.**

> **List each related defect that the PR leaves alone in a section of the body, and give a link and
> one fact for each defect.** (R13-pr-scope) A reviewer then doesn't ask for the fix of the defect
> in the same PR.

**Suggested.**

> **List each related defect that the PR leaves alone in a section of the body, and give a link and
> one fact for each defect.** (R13-pr-scope) A reviewer then doesn't ask for the fix of the defect
> in the same PR. A fault that the PR adds isn't a related defect. Fix the fault in the PR, or ask
> the user.

## P24: faults in the examples

**Fault.** An agent copies the example of a rule. Three examples of `pr.md` have a fault of another
rule: - The summary table of `R13-pr-summary` has `The music and the effects share one volume
slider` and `The music and the effects have a slider each`. Both sentences have `the` before each
item of a list (`P20`). Round 8 has `the walls, the floor, and the top edges` four times. -
`R13-pr-names` has `the Mega Apiary (…)`, then `the Mega Apiary`. Both have a needless `the` before
a name (`R14-needless-the`). - `R13-pr-side-effects` has `a slower start of a machine after a change
to the size of the machine`, a fact of #3312, the trial PR. Round 8 has a section on the time to
full efficiency.

**Suggested.**
- `The music and the effects share one volume slider, and the effects start at full volume.` →
  `Music and effects share one volume slider, and effects start at full volume.`
- `The music and the effects have a slider each, and the effects start at half volume.` → `Music
  and effects have a slider each, and effects start at half volume.`
- `the Mega Apiary (Industrial Apicultural Acclimatiser and Drone Domestication Station)`, then
  `the Mega Apiary` → `Mega Apiary (Industrial Apicultural Acclimatiser and Drone Domestication
  Station)`, then `Mega Apiary`
- `a slower start of a machine after a change to the size of the machine` → `a new recipe order in
  a crafting menu after a change to the recipe registry`

## P25: scope of the skill

**Fault.** The description of `nar:pr` covers each pull request. The rules are about players, built
structures, worlds, modpacks, and in-game names. Each of these comes from the GTNH trial PRs. For a
PR to a library or a web service, `R13-pr-names`, the item `Break of a structure or a world`, and
the examples of `R13-pr-title` don't apply.

**Suggested.** One of two:
- Name GTNH mods in the description of `nar:pr`, as the description of `nar:gtnh` does.
- Move each GTNH rule and item under a heading `GTNH mods`, and keep the rest for each PR.

## P26: count of the exceptions

**Fault.** The intro of `pr.md` has the sentence `**Exceptions to nar:page** has the four
exceptions`. The round 8 copy has five rules under the heading. The fifth rule is `R13-pr-no-wall`
of `P10`. Each new exception makes the count wrong.

**Suggested.** `**Exceptions to nar:page** has the four exceptions` → `**Exceptions to nar:page**
has the exceptions`.

## Weaknesses

| Option | Gain | Cost |
|---|---|---|
| `P21` to `P26` | each fault of round 8 that the check found has a fix | four more sentences in `pr.md`, and a ruling on `P25` |
| Delete **Kinds of change** | a shorter skill, and none of the reader items of `P22` | the list has items that the round 8 body uses, such as old and new values in a table |
| No change before round 9 | round 9 tests `P17` to `P20` alone | round 9 repeats the faults of `P21` to `P24` |

---

[^1]: `git show master:.claude/skills/new-narrative-rule/SKILL.md`. This worktree is at `abe9de6`,
    and master has two newer commits, `8183b89` and `100a7dc`. The worktree doesn't have master's
    other changes.
[^2]: The round 8 copy is `pr.md` with the proposals of `NAR_PR_ROUND2.md` that the project owner
    approved for a trial. The copy is in the scratchpad of the session, and a restart deletes the
    copy.
