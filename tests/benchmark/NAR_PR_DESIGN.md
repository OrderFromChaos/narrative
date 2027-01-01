# `nar:pr` design

## Summary

`nar:pr` is a category skill of `nar:page`, as `nar:proposal`, `nar:brief` and `nar:runbook`
are, with four exceptions to the base rules. The project owner accepted the ten rules on 2026-11-23,
as a first pass to change after the first PR bodies. The rules are in `page/categories/pr.md`, with
these ids, and in `benchmark/decisions.jsonl`:

| Design id | Rule id |
|---|---|
| `PR1` | `R13-pr-title` |
| `PR2` | `R13-pr-break-first` |
| `PR3` | `R13-pr-readers` |
| `PR4` | `R13-pr-evidence` |
| `PR5` | `R13-pr-unchanged` |
| `PR6` | `R13-pr-diff` |
| `PR7` | `R13-pr-template` |
| `PR8` | `R13-pr-changelog` |
| `PR9` | `R13-pr-checklist` |
| `PR10` | `R13-pr-links` |

The examples in `pr.md` are made up. A silver unit in the skill is a tuned unit, so `pr.md` doesn't
quote a silver unit.

## Rules

`nar:pr` covers the title and the body of a pull request (PR). Each PR named here is a silver unit of
`eval/import_pr.py`. The list of the units is `benchmark/PR_GOLD_CANDIDATES.md`. A good example is a silver
`keep` unit with no flaw in the note. The contrast set is the 28 silver `rewrite` units: PR bodies
picked as bad examples, each with a category in the note.

### Page rules as written

A PR body falls under these rules of `nar:page` as written. Each row has one silver example, checked against the stored body.

| Page rule | Good | Contrast |
|---|---|---|
| `R13-reader-knows` | Hodgepodge #60: the symptom, one sentence of cause, and a link to the faulty code | GT5-Unofficial #4072: 7 bullets of class changes, such as `ISerializableObject` and `CoverBehaviorBase`, and no change for a player |
| `R13-order` | GT5-Unofficial #8322: deprecation in 2.9 and removal in 2.10, in the first lines | GT5-Unofficial #3312: the door rule, which can cost a built cleanroom efficiency, is the ninth item of a list of rules. Most items of the list are unchanged rules |
| `R13-section-use`, `R13-one-view` | Godot #122849: one table of screenshots for 3 physics engines | GT5-Unofficial #6740: seven screenshots, and no sentence |
| `R13-tables` | CropsNH #284: the stat variations by fertilizer amount, in one table | GT5-Unofficial #878: four old → new fuel values in bullets. The pick is good otherwise |
| `R13-summary` | GT5-Unofficial #7996: three sentences and a request for a balance ruling | NotEnoughItems #485: a user manual of the search syntax |
| `R13-heading-noun` | none | NotEnoughItems #240: `### 2. Hide Bookmarks if doesn't have place for items` |

The register rules, such as `R13-promo-words` and `R13-importance`, are not tested on this set. A
regex over most of their words[^1] matched 6 good bodies and 3 contrast bodies. In the good bodies,
`significant` and `unlocked` are in the domain's sense.

### Exceptions to `nar:page`

When an exception is left out, a good PR breaks a base rule.

| Id | Rule | Base rule | Good | Contrast |
|---|---|---|---|---|
| `PR1` | The title is an imperative clause of the change that the reader sees. Any length is fine for the title. Leave the class and the code out of the title. | `R13-title-name`, `R13-heading-noun`, checklist item 1 of `page/rules/verify.md` | Hodgepodge #60: `Fix hotbar turning dark in third-person when Project Red is installed` (12 words) | GT5-Unofficial #4072: `Complete the Cover refactor` |
| `PR7` | Use the headings of the PR template of the repository, or else of the owner, as written. The body under a template's `Summary` heading is the whole body. When the repository and the owner don't have a template, don't use fixed headings such as `## Changes` and `## Testing`. | `R13-heading-noun`, `R13-heading-question`, `R13-summary` | CropsNH #284: the whole body under the `## Summary` of the GTNH template | AE2-Unofficial #1210: `# Summary`, `# What The Feature Does`, `# Stats Captured` and `# Behavior`, with no template |
| `PR8` | Changelog wording, such as `old → new` and `no longer`, is allowed in a PR body, because the content of a PR is a change. `NAR015` doesn't run on a PR body. | `R11-page-changelog` in `nar:core` | GT5-Unofficial #878: `Changed Biodiesel fuel value from 256k to 320k EU` | none |
| `PR10` | Link the diff, the issue that the PR closes, each PR to merge first, and each person to ping. Give in the body the fact that the reader needs from each link. | `R13-standalone`, checklist item 5 of `page/rules/verify.md` | GT5-Unofficial #8322: names GT5-Unofficial #8296 as a PR to merge first. #8296 changes the only other recipes that use the part | GT5-Unofficial #6153: one link to an issue, and no fact from the issue |

`PR8` follows from the baseline: `NAR015` has a finding on 7 of the 33 good PRs.

Five repositories of the silver set have a PR template, and so do all GTNH repositories since
2026-07-01. The GTNH template is in `GTNewHorizons/.github`. The template has a `## Summary` heading and a
`## Checklist` of four items. The headings of Bevy, ruff, Path of Building, Godot and Angelica
bodies come from the template of each repository.

### PR rules

Each rule is a page rule applied to a PR.

| Id | Rule | Page rule | Good | Contrast |
|---|---|---|---|---|
| `PR2` | State a break or a changed default in the first sentence of the body, and give the reason. A break in a modpack is a structure to rebuild, a world change, a removed item, or a config to change. | `R13-order` | GT5-Unofficial #8322 | GT5-Unofficial #3312 |
| `PR3` | Name each reader of the PR and what each one must do: the reviewer, the players, the pack maintainers, the authors of other mods. Rebuild, re-click, change a config, rule on a balance question, or nothing. | `R13-name-reader` | NotEnoughItems #154: one addon must change, and the addon's author is pinged | GT5-Unofficial #6153: `[Breaking]` in the title, and no step for a player with a built Mega Apiary |
| `PR4` | Give the evidence for the kind of change: a screenshot for a visual change, numbers for a performance or balance change, a repro for a bug. | `R13-section-use`, `R13-check-claims` | Botania #49: ~100µs → ~20µs at 100k items | NotEnoughItems #240: a screenshot for each of 6 changes |
| `PR5` | State what stays the same after the PR. | none | Botania #49: `From the player's point of view, nothing is changed.` | GT5-Unofficial #6740 |
| `PR6` | The reviewer has the diff, so leave out the internals, unless code in another project must change. Then give that code before and after. | `R13-reader-knows` | Bevy #12218: the deprecated bundles, the reason, and a 2-line migration | GT5-Unofficial #2345: a commit list |
| `PR9` | Leave each checklist item of a template unticked, unless the agent did the step in the session. The author ticks each attestation of the author, such as the GTNH AI Policy item. | none | none | none |

## Place in the family

`nar:pr` is a category skill of `nar:page`. A PR body falls under most rules of `nar:page`, and the
contrast set breaks them: class inventories (`R13-reader-knows`), buried breaks (`R13-order`) and
screenshot walls (`R13-one-view`). The wording checks alone have a specificity of 0.27 on the silver
set (**Baseline**).

Four parts of `nar:page` are for a page that stands alone, and fail a good PR. The exceptions are
`PR1` (the title), `PR7` (template headings and the template's `Summary`), `PR8` (changelog wording)
and `PR10` (links). The four exceptions go in the first lines of `page/categories/pr.md`. In `nar:proposal`,
`nar:brief` and `nar:runbook`, each base rule stays in force.

`nar:repo` doesn't fit. The one rule of `nar:repo` limits the checks to the changed lines of a file through
`--since`. A PR body is new text, checked whole by `R13-whole-page`.

Commit messages are out of scope. The project owner writes each commit message.

## Silver units

| Set | Units | Dev | Test | Label |
|---|---|---|---|---|
| Picks of the 12 types, and 2 more PRs by the project owner | 33 | 21 | 12 | silver `keep`, a flaw in the note |
| Contrast set | 28 | 15 | 13 | silver `rewrite`, with no rewrite text, a category in the note |
| PlanNH #61 and #29 | 2 | 1 | 1 | none, in the queue of `label.py` |

The units are in `~/.local/share/narrative/eval-private/pr/pr_bodies.jsonl`. The text of a unit is
the title, a blank line, then the body. To upgrade a unit to gold:

```bash
uv run eval/label.py --source pr-candidates
```

## Baseline

The wording checks of `verify.py` have a finding on 73% of the good PRs and 75% of the contrast
set[^2]:

| | No finding | A finding |
|---|---|---|
| silver `keep` (33) | 9 | 24 |
| silver `rewrite` (28) | 7 | 21 |

The sensitivity is 21 of 28 (0.75), and the specificity is 9 of 33 (0.27). PRs by code:

| Code | keep | rewrite |
|---|---|---|
| `NAR013` dash or semicolon | 3 | 6 |
| `NAR014` reassurance | 0 | 1 |
| `NAR015` changelog wording | 7 | 10 |
| `NAR016` container verb | 4 | 3 |
| `NAR017` agent verb | 18 | 15 |
| `NAR018` `its own` | 3 | 1 |
| `NAR022` unclear `it` | 21 | 17 |
| `NAR024` `, not` contrast | 1 | 2 |

## Procedure

These are the steps of `page/rules/intro.md`, plus the diff and the template.

1. Load `nar:core`, `nar:page` and `nar:pr`.
2. Read the diff: `git diff $(git merge-base HEAD <base>)`. Read the PR template, if one exists:
   `.github/pull_request_template.md` or `.github/PULL_REQUEST_TEMPLATE/` in the repository, or else
   the same paths in the `.github` repository of the owner, such as `GTNewHorizons/.github`.
3. Name the readers by `PR3`, and pick the type of the PR from **Type checklist**. A PR can be of two
   types.
4. Write the title by `PR1`. Write the body into `.narrative_cache/pr-body.md`, and give the items
   of each type. Fill the template by `PR7` and `PR9`.
5. Run `verify.py --pr-body .narrative_cache/pr-body.md --no-fix`. Take **Prose review** of
   `nar:core`, then the checklist of `nar:page`. `PR1`, `PR7` and `PR10` replace items 1,
   4 and 5.
6. `gh pr create --title "<title>" --body-file .narrative_cache/pr-body.md`.

## Type checklist

| Type | The body has | Good example |
|---|---|---|
| T1 New visual feature | who the feature is for, one screenshot, each dependency | none without a flaw. GT5-Unofficial #2593 has an open task list |
| T2 New option or changed default | the default and the reason for the default, the range, who changes the option | NotEnoughItems #196 |
| T3 UI rework | before and after for each screen, each gameplay change in a separate paragraph | Godot #122849 |
| T4 Balance | old → new values in a table, who gains or loses, a request for a balance ruling when one is needed | CropsNH #284 |
| T5 Break of a structure or a world | `[Breaking]` in the title, what the player must do | none without a flaw. GT5-Unofficial #7725 has the marker, and doesn't give the step |
| T6 Removal, deprecation or move | when the thing goes, the replacement, the cost | GT5-Unofficial #8322 |
| T7 Bug fix | the symptom, the cause in one sentence, the repro or before and after | Hodgepodge #60 |
| T8 Visual bug fix | images of the bug and of the fix, the versions affected | none without a flaw. Sodium #2477 has a title typo |
| T9 Performance | numbers before and after at a stated load, the unchanged behaviour | Botania #49 |
| T10 Change for other mods | the mods affected, the change each needs, backward compatibility | NotEnoughItems #154 |
| T11 Library break | one before → after of the calling code | Bevy #11741 |
| T12 Diagnostics or an error message | the message before and after, the exact trigger | Hodgepodge #351 |

## Packaging

The `[pr]` table of `skills.toml` has the form of the other categories.

```toml
[pr]
description = "Write or review the title and body of a pull request in the Narrative house style ... Loads nar:page and nar:core."
modules = [
    "page/categories/load-page.md",
    "page/categories/pr.md",
]
requires = ["page"]
```

`nar:pr` uses the `verify.py` of `nar:page`, as each category does. For `PR8`, `verify.py` and
`checks.py` have a `--pr-body` flag that skips `NAR015` on the named pages. Each run on a PR body
has the flag, so `pr.md` has a verify section of the PR, in place of `page/categories/verify.md`.

## Checks

Proposed deterministic checks for the faults of the contrast set:

- **Template headings**: a heading from a fixed list, such as `Summary`, `Changes`, `Testing`,
  `Test plan` or `Motivation`, when the PR template of the repository and of the owner doesn't have
  the heading. For
  `PR7`. The check reads the template, so the check runs on a PR in a checkout.
- **Identifier inventory**: the share of list items that are only a backticked identifier or a
  commit hash, and at most four words after the identifier. For `PR6`.
- **Images per change**: more images than paragraphs. For `PR4`.

A check is adopted only when the check's matrix on the silver units is better than **Baseline**. Each check
is scored again on the gold units after the upgrade.

## Hooks

`hooks/narrative_hooks.py` gets `pr` in `NARRATIVE_SKILL`, so the page hooks cover `nar:pr`. After
`nar:pr` loads, these calls also get a refusal:

- `gh pr create` or `gh pr edit` with `--body` and inline text. `verify.py` reads a file, and an
  inline body isn't in a file.
- `gh pr create` or `gh pr edit` with a `--body-file`, unless a `verify.py` run after the last edit
  of the file had the file as an argument. The refusal comes before the call, so GitHub doesn't get
  an unchecked body.

`hooks/tests/run_hooks.py` has 10 cases of the two refusals.

## Eval

**Review.** The matrix of `eval/run.py` on the `pr-body` units. `--mode review` works with no change.
`--mode edit` needs one change in `eval/edits.py`. `notesOf()` wraps a unit with no context with
`textwrap`, and the wrap breaks the lists, tables and images of a Markdown body. A `pr-body` unit
gets a separate file with the text as stored, and the verdict is keep when the edited text has a
`difflib` ratio of 0.9 or more to the stored text.

**Arms.** Run `--mode review` on silver dev twice: once with `nar:page` alone, and once with `nar:pr`.
The difference between the two runs is the effect of `pr.md`.

**Write.** The agent gets the repository at the PR's base commit, with the PR's diff applied and not
committed, and writes the title and body. The project owner compares the result blind with the human
body. The comparison is on gold test units only. `label.py` needs a pairwise mode for the comparison.

**Examples in the rules.** 11 good picks have a flaw in the note. `pr.md` doesn't quote any of the 11 as
a good example. A flawed pick can be a contrast, and the contrast then has a rewrite.

## De-poisoning

Agents copy the wording of the skill, so `nar:pr` has to follow the rules of `nar:pr`. These places
in the skill conflict with a proposed rule, or leave `nar:pr` out. The table is a list for the last
pass, after the rules and the checks land.

| Place | Text | Conflict |
|---|---|---|
| `core/rules/published-prose.md:10` | `R11-page-changelog`, with `now`, `no longer` and `was changed to` | `PR8`. The rule covers each page, and a PR body is a page under `nar:page` |
| `core/tools/wording.py:37` | the `NAR015` message, `changelog wording in a comment or docstring` | `PR8`. `verify.py` gives the same message for a page |
| `page/rules/intro.md:3` | the list of the kinds of page | `nar:pr` isn't in the list, and the list of category skills on line 12 leaves out `nar:pr` |
| `page/rules/titles.md:3`, `:7` | `R13-title-name`, `R13-heading-noun` | `PR1`, `PR7` |
| `page/rules/scope.md:3` | `R13-standalone` | `PR10` |
| `page/rules/structure.md:36` | `R13-summary` | `PR7`, under a template's `Summary` |
| `page/rules/verify.md:22`, `:32` | checklist items 1 and 5 | `PR1`, `PR10` |
| `.claude/skills/self-consistency-narrative/SKILL.md:3` | the scope of a pass | `core/` and `lang/`, without `page/`, `repo/` or the hook messages |
| `lang/java/rules/testing.md:20` | `say which in the PR`, for a disabled test | none. The text fits `PR3` and `PR5`. Check the wording after `PR3` lands |

The pass after the rules land:

1. Run `self-consistency-narrative` over `page/categories/pr.md`, the hook messages and the places
   in the table.
2. Add `PR1` to `PR10` to the checklist of `self-consistency-narrative`.

## Open questions

1. PlanNH #61 has an 11-row test matrix. Gold, or too much detail?
2. PlanNH #29 has a 30-line change list. Gold, or too much detail?
3. Botania #49 has two paragraphs on the recipe logic before and after the PR, and `PR6` allows
   one sentence. To judge a performance change, a reviewer reads the mechanism. Does `PR6` allow the
   mechanism in a T9 PR, or is the second paragraph a flaw?

## Work order

1. Done: `page/categories/pr.md`, the `[pr]` table, and `build_skills.py`.
2. Done: the `--pr-body` flag of `verify.py` and `checks.py`.
3. The `edits.py` change, then the two arms in `--mode review` on silver dev.
4. Done: the hooks.
5. The checks, each against **Baseline**.
6. The de-poisoning pass, last.

[^1]: `seamless`, `robust`, `powerful`, `leverage`, `unlock`, `empower`, `ensure`, `effortless`,
    `critical`, `crucial`, `key`, `significant`, `extremely`, `truly`, `highly`, `Here's`,
    `Importantly`, `not just` and `In short`. The match is case-insensitive. The run was over the 61 labelled
    units on 2026-11-22.
[^2]: The run used `DeterministicChecks` of `eval/predictors.py` with the page checks of master at
    `bfa754e`. The run was over the 61 labelled silver units on 2026-11-22. A unit with any finding counts as a
    finding.
