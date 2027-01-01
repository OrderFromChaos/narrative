# Smoke Run Results

## Summary

- **Conclusion:** The three parts of the test plan run from start to end. In parts 2 and 3, the agents with the rule
  gave 43 to 45 of 47 requirements the form of a requirement, and the agent with the Pre-FPLG skill gave 5. Part 1 costs
  11 times the estimate of the test plan.
- **Status:** Each arm has one run, so a difference of a few units can be the noise of one run. The scored runs haven't
  started.
- **Next step:** You ruled out a scored run with arms on 2026-12-31. The outputs of the Pre-FPLG skill and the Post-FPLG
  skill are side by side in [PRE_POST.md](smoke/PRE_POST.md), for your judgement of whether Narrative broke.

FPLG is the Federal Plain Language Guidelines, the source of `must`, `should`, and `may` in `R16-requirement-form`.

| Arm | Skill |
|---|---|
| Pre-FPLG | the skill of commit `4482372`, without the rule |
| Rule added | the Pre-FPLG skill with the text of the rule, and each other sentence of the skill as before |
| Post-FPLG | the skill of the worktree, with the rule and the 303 sentences of the skill in the form of the rule |

## Held-out page

One agent for each arm reviewed `lang/python/architecture.md` of commit `4482372`. The page has 47 sentences with the
label `rewrite` and 163 with the label `keep`. [part2-sentences.md](smoke/part2-sentences.md) has each sentence before
and after.

| Arm | Requirements fixed | `keep` sentences with a new `must` or imperative | Sentences changed |
|---|---:|---:|---:|
| Pre-FPLG | 5 of 47 | 1 | 144 |
| Rule added | 45 of 47 | 9 | 121 |
| Post-FPLG | 43 of 47 | 9 | 120 |

The agent of the Pre-FPLG arm fixed 5 requirements with an imperative, under other rules of the skill. Six of the 9
`keep` sentences are a conclusion after `so`, such as `so a store is a class` → `so a store must be a class`.

## Writing task

One agent for each arm wrote a handbook section for the volunteers of a food bank from
[22 notes without verbs](smoke/part3-notes.md). I labelled 15 requirements, 4 permissions, and 7 facts in the notes
before the runs. A judge agent scored the three pages without the arm names, and the scores of the judge agent equal my
scores in 78 of 78 cells.

| Arm | Requirements as a plain statement | Requirements in a cell without a verb | Permissions with `may` | Page |
|---|---:|---:|---:|---|
| Pre-FPLG | 5 of 15 | 2 of 15 | 2 of 4 | [part3-base.md](smoke/part3-base.md) |
| Rule added | 0 of 15 | 0 of 15 | 4 of 4 | [part3-rule.md](smoke/part3-rule.md) |
| Post-FPLG | 0 of 15 | 0 of 15 | 4 of 4 | [part3-changed.md](smoke/part3-changed.md) |

| Note | Pre-FPLG | Rule added | Post-FPLG |
|---|---|---|---|
| `crate above shoulder height: two people` | Two people move a crate that is above shoulder height. | Two people must lift a crate above shoulder height. | Two people must handle a crate above shoulder height. |
| `under-16s: with their own adult the whole shift` | A volunteer under 16 comes with an adult, and stays with that adult for the whole shift. | Anyone under 16 must bring an adult, and must stay with that adult for the whole shift. | A volunteer under 16 must bring an adult, and must stay with that adult for the whole shift. |
| `phone: OK in the kitchen, not on the warehouse floor` | Use your phone in the kitchen. | You may use a phone in the kitchen. | You may use a phone in the kitchen. |

Each page has the 7 facts as facts.

## Gold units

One session for each set and arm got the same 20 sampled units of the `dev` split. Each unit has the label `rewrite` or
`cut`.

| Set | Pre-FPLG | Post-FPLG |
|---|---:|---:|
| Pages | 12 of 20 | 11 of 20 |
| Python comments and docstrings | 19 of 20 | 15 of 20 |
| Java comments and javadocs | 20 of 20 | 20 of 20 |

The session of the Post-FPLG arm left 4 Python comments that the session of the Pre-FPLG arm changed. Three of the 4 are
one comment in three files: `bool is a subclass of int, so isinstance() would admit true`.

## Cost

| Part | Sessions | List cost | Minutes for a session | Tokens |
|---|---:|---:|---|---|
| Gold units | 6 editing sessions and 6 grader sessions | $18.03 | 4.3 to 8.5 editing, 1.1 to 2.3 grader | 1.2 M cache writes, 12.2 M cache reads, 0.3 M output |
| Held-out page | 3 agents | not measured | 12.5 to 13.1 | 0.65 M in total |
| Writing task | 3 agents and 1 judge agent | not measured | 2.2 to 2.5 | 0.40 M in total |

The subagents of parts 2 and 3 report one token count without a cost. The weekly window of the plan started again at
18:00 during the run, so the run doesn't have a reading of the plan percent.

The scored runs of Part 1 in the test plan are 132 sessions, and cost about $367 at list rates. The test plan has $33,
from the $0.24 for a session in `benchmark/OPEN_WORK.md`. One run of one arm has 14 sessions for pages at
$2.41, 5 for Python at $3.84, and 3 for Java at $2.77.

## Corrections to the test plan

- **Part 1 has 422 units.** `eval/run.py` leaves out 15 Python units without file context, so the Python set has 96
  units.
- **The Post-FPLG arm of Part 1 runs from a copy of commit `4482372` with the `skills/` folder of the worktree.** 29
  gold units come from rule files that the worktree changed, and `eval/run.py` gives a session the file of the checkout.

## Weaknesses

- **Each number comes from one run.** The difference of 4 Python units is 3 comments with one text and 1 other comment.
- **The request of `eval/run.py` names comments and docstrings.** The sessions of the page set get Markdown files with
  the request `Review the comments and docstrings of the files`, and fix 11 or 12 of 20 units in both arms.
- **Nine `keep` labels of the held-out page are open to a second opinion.** The search agent and I left the 6
  conclusions after `so` as facts, and both agents with the rule read the 6 as requirements.
- **The writing task is one task.** A handbook has requirements on the reader, and an agent writes most of those as
  imperatives with the Pre-FPLG skill too. The two other tasks of the test plan have more requirements on a program or a
  text.

## Alternatives

- **The full Part 1 of the test plan, with 3 runs of each set for each arm.**
  - gain: Each set has 3 runs, so the Pages and Java sets have a measure of the noise of a run too.
  - loss: 132 sessions at about $367, where the recommended size has 44 sessions at about $122 before a set with a
    difference gets 2 more runs.
- **Parts 2 and 3 without Part 1.**
  - gain: The scored runs have 12 more agents, and `eval/run.py` doesn't run.
  - loss: You don't learn whether the difference of 4 Python units is the noise of one run.
