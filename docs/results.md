# Results

## Comments

Values indicate rate per 100 comment blocks, with 95% CIs. The no-skill and `/narrative` columns pool 20 test tasks and
30 replayed prompts.

| | Opus 5.5, no skill | | Opus 5.5, /narrative | Human code |
|---|---|---|---|---|
| comment blocks (n=) | 360 |  | 160 | 21,977 |
| median words | 8 [6, 10] | → | 13 [11, 14] | 9 |
| comment blocks per 100 code lines, 20 specs | 2.91 [2.39, 3.47] | → | 1.24 [1.01, 1.50] | 7.02 |
| sentence without a verb | 23.6 [17.6, 30.9] | → | 1.9 [0.0, 5.4] | 11.5 |
| colon between clauses: `retries: three times` | 11.4 [6.8, 15.3] | → | 0.0 [0.0, 2.3] | 6.7 |
| semicolon | 11.4 [7.6, 16.4] | → | 1.2 [0.0, 4.4] | 2.3 |
| `every`, `never`, `whole`, `exactly` | 10.8 [7.6, 14.5] | → | 1.9 [0.0, 5.4] | 1.5 |
| agent verb: `the parser knows` | 7.8 [5.1, 11.0] | → | 1.2 [0.0, 4.4] | 5.6 |
| `it` after two nouns: `Store caches the key, and it expires` | 5.3 [1.9, 8.2] | → | 0.0 [0.0, 2.3] | 5.1 |
| `no` or `none` on a subject or an object | 5.3 [2.7, 9.6] | → | 0.0 [0.0, 2.3] | 2.6 |
| free modifier: `, with the row number in the error` | 3.9 [2.1, 6.4] | → | 0.0 [0.0, 2.3] | 1.6 |
| **at least one of the eight faults above** | **59.7** [54.2, 66.4] | → | **5.0** [1.6, 9.6] | **31.5** |
| `, so` between clauses | 5.3 [3.0, 8.1] | → | 9.4 [4.9, 14.9] | 2.9 |

- `human code` is the CPython stdlib and the mypy, pylint and astroid sources.
- `verify.py` flags five of the eight faults: sentence without a verb, semicolon, agent verb, `it` after two nouns, and
  `no` or `none`. The `/narrative` sessions fixed each flagged comment before the end of the session, so the low rates
  of those five rows are partly the effect of the linter.

The [benchmark page](../tests/benchmark/readme-tables-2026-12/README.md) has the method, and the rows for other faults.

## Code

The style has four goals. Three of them are measurable with an agent harness.

| goal | result |
|---|---|
| 1. shorter than unguided code | **on some specs.** 18% fewer code lines on the billing spec below, and the same length on the 20 test tasks (ratio 1.02 [0.95, 1.09]) |
| 2. more readable than unguided code | **cannot be agent measured.** (But definitely passes my human review...) |
| 3. doesn't create future tech debt | **fewer lines, more files.** A two-step change costs 329 lines against 365, over 14 files against 12. This is an acceptable null result - one of these files is `vocabulary.py` |
| 4. no worse against the spec | **yes, on twenty blind tests.** The sessions with the skill pass 99 of 100, and the sessions without the skill pass 100 of 100. The suite skipped the other test |

The test task is a billing reconciler, with two specs in the table below. In V5 the outputs are named but not specified
(a realistic spec). In V6 the report schema, the ordering, the exit codes and the join are fixed to the byte, so the
remaining difference is style. `base` is without the skill, and `full` is with the skill. A V5 row is the mean of five
sessions in December 2026. A V6 row is one session in August 2026.

| | modules | lines | code lines | ruff | format | pylint | mypy | checks |
|---|---|---|---|---|---|---|---|---|
| V5 `base` | 12.2 | 830 | 592 | 242 | FAIL | 21.4 | 8.2 | 25.6 |
| V5 **`full`** | 10.2 | **759** | **487** | **0** | **ok** | **0** | **0** | **0** |
| V6 `base` | 14 | 1380 | 831 | 93 | FAIL | 32 | 2 | 2 |
| V6 **`full`** | 14 | **1316** | **752** | **0** | **ok** | **0** | **0** | **0** |

Code written with the skill is **18% shorter** than unguided code on V5, and **9% shorter** on V6. Part of the gap between the
two comes from a narrower report in V5. The report of `full` has 3.4 top-level keys on average, the report of `base` has 5.6, and
both are correct readings of the spec. (I would count this as a YAGNI win - not pre-emptively designing unasked features.)

A V5 session takes 10.4 minutes with the skill, and 3.7 minutes without the skill.

**Tech debt.** Five change requests, each at a different seam, were applied to
each arm of August 2026 by an agent that saw only that arm and that change.

| | `base` files / lines | `full` files / lines |
|---|---|---|
| C1: a 3rd cost format | **5 / 137** | 7 / 234 |
| C5: a 4th cost format | 7 / 228 | **7 / 95** |
| **the cycle** | **12** / 365 | 14 / **329** |
| C2: a fourth finding kind, across every layer | 6 / 115 | **5 / 106** |
| C3: a new rules field | **2 / 48** | 4 / 59 |
| C4: a new column in three outputs | **5 / 90** | 6 / 92 |

At C1 the guided agent extracted a shared parser, which cost more lines at the time. At C5 the
unguided agent reached the same design, because the spec requires identical rejection messages
across formats. Both pay about 95 lines for a fifth format. The guided arm touches more files in
three of the five changes, the same number in one, and fewer in one. In C1, C3 and C5, some of the
guided arm's files changed only to re-paste a stale docstring sample (required by rule `R9-08`).

## Agreement with human labels

![Confusion matrix of /nar:python on the gold dev units](../tests/eval/reports/confusion-matrix-gold-dev-edit-2026-10-24.png)
