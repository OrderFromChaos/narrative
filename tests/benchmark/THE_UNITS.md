# `the` units

## Summary

This page has the public units for a new rule on `the`, with a label proposed for each unit. The
project owner rules on the labels before an agent runs. The units from the trial bodies of
GT5-Unofficial #3312 are in `~/.local/share/narrative/eval-private/the_units_private.md`, because
the trial bodies are private.

## Rate of `the`

`the` per 100 words, with code blocks and inline code left out:

| Text | Words | `the` per 100 words |
|---|---|---|
| Human PR bodies of the silver set, over 150 words (42 bodies) | | median 3.8, 90th percentile 6.2 |
| Human body of #3312 | 921 | 5.8 |
| Trial bodies of #3312, rounds 1 to 7 | 703 to 1,240 | 8.8 to 11.8 |
| `core/rules/*.md` | 5,197 | 9.6 |
| `page/rules/*.md` | 4,141 | 10.5 |
| `page/categories/*.md` | 2,159 | 10.9 |
| `README.md`, half written by the project owner | 1,493 | 5.6 |

The trial bodies have about twice the rate of the human bodies, and the rule files of the skill have
the rate of the trial bodies.

## Labels

- `cut`: the unit drops one `the` or more, and nothing else changes.
- `new`: the unit is about a thing that the change adds, and `the` becomes `new` or `a`.
- `keep`: each `the` of the unit stays.

The fix after the arrow changes only the articles. The fix of a unit with another fault has the other fault too.

## Units from the Claudish inbox

Each unit is a flag of the project owner. The fix is the rewrite of the project owner, or the fix
that the flag names.

| # | Unit | Label | Fix |
|---|---|---|---|
| I1 | `the invoices that no customer has paid` → `the unpaid invoices` | cut | `→ unpaid invoices` (rewrite of the owner) |
| I2 | `the accounts that don't have an owner` → `the unowned accounts` | cut | `→ unowned accounts` (rewrite of the owner) |
| I3 | `# the page sizes the vendor API accepts` | cut | `# page sizes the vendor API accepts` (rewrite of the owner) |
| I4 | `--since REF limits the check to the Python files that the diff against merge-base(HEAD, REF) adds or changes` | cut | `--since REF limits checks to Python files that the diff against merge-base(HEAD, REF) adds or changes` |
| I5 | `the buses other than the electric buses` → `the non-electric buses` | cut | `buses other than electric buses` → `non-electric buses` |

## Units from `page/categories/pr.md`

| # | Unit | Label | Fix |
|---|---|---|---|
| S1 | The reviewer has the diff. | keep | |
| S2 | The other readers get the change without the diff: the players, the maintainers of a modpack, and the authors of other mods or projects that call the changed code. | cut | `…: players, maintainers of a modpack, and authors of other mods or projects that call the changed code.` |
| S3 | Leave the class names and the code out of the title. | cut | `Leave class names and code out of the title.` |
| S4 | The content of a PR is a change. | keep | |
| S5 | The readers are the reviewer, the players, the maintainers of a modpack, and the authors of other mods or projects. | cut | `The readers are the reviewer, players, maintainers of a modpack, and authors of other mods or projects.` |
| S6 | Leave out the internals, because the reviewer has the diff. | cut | `Leave out internals, because the reviewer has the diff.` |
| S7 | Give the cause of a bug in one sentence. | keep | |
| S8 | the symptom, the cause in one sentence, the steps to reproduce or a before and an after | cut | `symptom, cause in one sentence, steps to reproduce or a before and an after`. The owner also wants the items as bullets |
| S9 | the default and the reason for the default, the range, who changes the option | cut | `default and reason for the default, range, who changes the option` |
| S10 | Put `[Breaking]` at the start of the title of a PR with a break. | keep | The owner keeps `the`, and writes `before the title` in place of `at the start of the title` |
| S11 | Tell the user which items wait for the author. | keep | The owner flagged `items wait`, a verb of an agent on a thing |
| S12 | Then search the `.github` repository of the owner for the same files, such as the repository `GTNewHorizons/.github`. | cut | `Then search .github for the repo maintainer (e.g. GTNewHorizons/.github)` (rewrite of the owner) |

The project owner ruled on the labels on 2026-11-30, with the changes to S8, S10, S11 and S12,
to T7 of the private file after the baseline, and to T3, T5, T6 and T12 of the private file after the test.
The other labels are as proposed.

## Rationale of the labels

- `cut` is for `the` before a kind of thing in general, such as `the players` or `the internals`,
  and for each `the` of a phrase that stands alone, such as an example, a list item or a table cell.
- `keep` is for a thing that the reader can pick out: a thing named earlier, the one thing of the
  kind in the context, such as `the reviewer` of one PR, or a thing that a phrase after the noun
  picks out, such as `the start of the title`.
- `new` has one unit, in the private file.

## Baseline

One fresh agent reviewed the 30 units with the current `nar:core`, `nar:page` and `pr.md`, on
2026-11-30, with new ids for the units and without the labels.

| Label | Units | Agent dropped `the` | Agent kept `the` |
|---|---|---|---|
| `cut` | 20 | 1 (I3, by `R10-seed-10` of the comment rules) | 19 |
| `keep` | 9 | 0 | 9 |

Precision is 1.00 (1 of 1), and recall is 0.05 (1 of 20). The agent changed five `cut` units for
another rule and kept each `the`:
- S2 became a list of `the players`, `the maintainers of a modpack` and `the authors of other mods`.
- S8 and S9 got a serial comma.
- T4 and T11 got a short term in place of a long description, and each kept `the`.

The agent left the `new` unit P1 unchanged. `R13-pr-new` of proposal P14 covers P1, and the draft
rule on `the` doesn't. The private file has the text of each T unit and P unit.

## Draft rule

The draft goes into `core/rules/published-prose.md` of `nar:core`, so the draft covers each page,
help text and the text of a skill. `R10-terse-narrow` covers the comments already.

> **Leave out `the` when the sentence means the same without `the`.** (R14-needless-the) Check
> each `the` before a plural or a mass noun, and each `the` in a title, a heading, an example, a list
> item, or a table cell. Keep `the` when the sentence without `the` isn't correct English, such as
> `Route 12 starts at the depot`.
> - `Leave the timetables and the fares out of the email` → `Leave timetables and fares out of the
>   email`
> - `the fare, the route, and the stop from each trip` → `fare, route, and stop from each trip`

The fix of each unit after the draft is in the `Fix` column of each table.

## Test

One fresh agent reviewed the 30 units on 2026-11-30, with the draft in a full copy of `nar:core`
after `R12-no-perception-verb`, with `nar:page` and with `pr.md`. The prompt was the prompt of the
baseline, and didn't name the rule.

| Units | Label | Baseline: `the` dropped | Test: `the` dropped |
|---|---|---|---|
| Public (I, S) | `cut`, 12 | 1 | 11 |
| Public (I, S) | `keep`, 5 | 0 | 0 |
| Private (T) | `cut`, 8 | 0 | 7 |
| Private (T) | `keep`, 4 | 0 | 0 |
| All | `cut`, 20 | 1 | 18 |
| All | `keep`, 9 | 0 | 0 |

| Score | Baseline | Test |
|---|---|---|
| Precision | 1.00 (1 of 1) | 1.00 (18 of 18) |
| Recall | 0.05 (1 of 20) | 0.90 (18 of 20) |

Differences from the fix of the owner in the public units:
- I4: the agent dropped `the` before `Python files`, and kept `the check`. The fix has `checks`.
- S2: the agent gave a list without `the`, and dropped `The` of `The other readers`. The baseline
  agent gave a list too.
- S12: a miss. The agent wrote `the owner's .github repository`, and didn't take the wording of the
  owner.
- S4: the agent rewrote the sentence for two other rules. The rewrite doesn't drop an article.

The test agent left the private unit T12 unchanged, a second miss. The `new` unit P1 stayed
unchanged.
