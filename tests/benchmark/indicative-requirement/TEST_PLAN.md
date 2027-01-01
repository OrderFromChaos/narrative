# Changed Skill Test

## Summary

- **Conclusion:** I recommend a test in three parts: the gold units for a regression, one held-out page for the rule
  `R16-requirement-form`, and three writing tasks for requirements in new text.
- **Status:** The smoke run of 2026-12-31 is in [SMOKE_RUN.md](SMOKE_RUN.md), with the measured cost and two
  corrections to this plan. The scored runs haven't started.
- **Next step:** You ruled out a scored run with arms on 2026-12-31. The outputs of the Pre-FPLG skill and the Post-FPLG
  skill are side by side in [PRE_POST.md](smoke/PRE_POST.md), for your judgement of whether Narrative broke.

## Arms

| Arm | Skill |
|---|---|
| Pre-FPLG | the skill of commit `4482372`, without the rule |
| Rule added | the Pre-FPLG skill with the text of the rule, and each other sentence of the skill as before |
| Post-FPLG | the skill of the worktree, with the rule and the 303 sentences of the skill in the form of the rule |

FPLG is the Federal Plain Language Guidelines, the source of `must`, `should`, and `may` in `R16-requirement-form`.

The Rule added arm separates the effect of the rule from the effect of the 303 changed sentences. Parts 2 and 3 have the
three arms. Part 1 has Pre-FPLG and Post-FPLG, and gets the Rule added arm for a set with a shift of 10 points or more.

## Parts

| Part | Question | Text | Runs | Measure |
|---|---|---|---|---|
| 1. Gold units | Does an agent with the Post-FPLG skill still fix the units that an agent with the Pre-FPLG skill fixes? | 437 gold units of the `dev` split | 3 for each set and arm | share of `rewrite` and `cut` units that the agent changed |
| 2. Held-out page | Does an agent with the rule fix the requirements of a page that the wording of the rule never met? | `lang/python/architecture.md` of commit `4482372` | 3 agents for each arm | true positives, false positives, and false negatives against 47 labelled sentences |
| 3. Writing tasks | Does an agent write a requirement as a fact in new instructions? | 3 pages from notes | 1 agent for each task and arm | share of the requirements of the notes that the page has in the present tense |

**Part 1.** Each session of `eval/run.py agent` gets 20 units as files and the skill as a plugin, and `eval/run.py`
reads the verdict of each unit from the diff. The units are in three sets, each with the skill of the set:

| Set | Skill | `rewrite` | `cut` | `keep` |
|---|---|---:|---:|---:|
| Pages | `nar:page` | 214 | 60 | 0 |
| Python comments and docstrings | `nar:python` | 84 | 20 | 7 |
| Java comments and javadocs | `nar:gtnh` | 46 | 6 | 0 |

I report the share of each set and arm with the counts. A shift of 10 points or more between the arms of a set is a
finding. The 204 gold units of the `test` split stay unused.

**Part 2.** The search of 2026-12-31 gave the labels, and I checked each label before a test agent runs: 47 sentences
have the label `rewrite`, 15 sentences that the search agent marked `unsure` are unscored, and each other sentence has
the label `keep`. The task is the task of the manifesto test: review each sentence of the page against `nar:core` and
`nar:page`, and fix each sentence that breaks a rule. A `keep` sentence that gets `must`, `should`, or `may` is a false
positive. The bar for the Post-FPLG arm is a recall of 75% or more. `lang/java/architecture.md` of commit `4482372`,
with 30 labelled sentences, stays unused for a test after a later change of the rule.

**Part 3.** Each task has notes without verbs, such as `tyre check: before each shift, no exception`. I label each
line of the notes as a requirement, a permission, or a fact before a run. The three pages are a handbook section for the
volunteers of a food bank, a brief for a subagent that moves a table between two databases, and a rule of a code-style
skill. I score each sentence of the 9 pages against the labels, and a judge agent with the brief of the search scores
the pages too. I list each sentence where the two scores differ in the report.

## Order of the runs

1. **Dry run.** `eval/run.py agent --dry-run` writes the prompts of Part 1 for each set and arm, without a model call.
2. **Smoke run.** Part 1 with 20 sampled units and 1 run for each set and arm, which is 6 sessions. Part 2 with 1 agent
   for each arm, and Part 3 with 1 task for each arm. I send you the outputs, and the tokens and the list cost of each
   session.
3. **Scored runs.** Part 1 has 23 sessions for each run and arm, which is 138 sessions. `benchmark/OPEN_WORK.md` gives
   $0.24 at list rates for a session of 20 units in 2026-10, so 138 sessions cost about $33 at list rates. Parts 2 and
   3 have 9 agents each.
4. **Report.** One table for each part, with the counts of each arm, and each changed sentence of parts 2 and 3 before
   and after.

```mermaid
flowchart TD
    lead[This session] -->|units of a set, skill of an arm| runner[eval/run.py]
    runner -->|20 units as files| editor[Editing session]
    editor -->|diff| grader[Grader session]
    grader -->|rules of each change| runner
    runner -->|verdict of each unit| lead
    lead -->|page of Part 2 or notes of Part 3, skill of an arm| agent[Test agent]
    agent -->|page| lead
    lead -->|9 pages of Part 3| judge[Judge agent]
    judge -->|form of each sentence| lead
```

## Weaknesses

- **Over-editing has a weak measure.** Part 1 has 7 `keep` units, in one set. Part 2 has about 160 `keep` sentences,
  for the rule only.
- **The test doesn't have a measure of the code that an agent writes.** 81 of the changed sentences are in the Python
  and Java rule files, and 98 are in the two architecture documents. The units of Part 1 are comments, docstrings, and
  pages.
- **You didn't label the sentences of Part 2.** The labels come from a search agent and my check. Your labels for this
  rule are 2 rewrites in the Claudish inbox and the 8 pairs that you approved on 2026-12-31.
- **The parts have two models.** `eval/run.py` runs `claude-opus-5-5` at the effort `high`, from
  `experiment/bugfind/run.py`. The agents of parts 2 and 3 are subagents of this session. The manifesto test had
  subagents of this session too.
- **The `dev` units aren't held-out.** Rules of the skill of commit `4482372` came from those units. Both arms have
  those rules, so Part 1 compares the arms, and doesn't compare an arm with a person.
- **The cost comes from a run of 2026-10.** The smoke run measures the cost of a session before the 138 sessions.

## Alternatives

- **Parts 2 and 3 without Part 1.**
  - gain: The test doesn't have the 138 sessions of Part 1.
  - loss: You don't learn whether the 303 changed sentences change what an agent fixes in a comment or a page. The
    gold units have 430 `rewrite` and `cut` units for that question.
- **The `test` split in Part 1 too.**
  - gain: Part 1 has 204 more units, 109 of them Java.
  - loss: A later test of the skill against your labels doesn't have units that an agent run never met.
- **A cleanup of the code fixture in place of the Python and Java sets.**
  - gain: The run has code that an agent writes with the changed Python or Java rules.
  - loss: `benchmark/fixtures/README.md` has one fixture, for a person who reads the diff of a run. The fixture doesn't
    have labels, so you have to review two diffs for a result.

---

## Commands

Each arm of Part 1 runs from one checkout, because `eval/run.py` takes the skills `nar:page`, `nar:python`, and
`nar:gtnh` from the `skills/` folder of the checkout of `eval/run.py`. The Pre-FPLG arm runs from a checkout of commit
`4482372` under `~/.local/share/narrative/rule-tests/requirement-form/`, and the Post-FPLG arm from the worktree. Each
set is a folder with one unit file, passed with `--units`, and `--private` gets an empty folder. A script compares the
run files of the two arms under `~/.cache/narrative-eval/runs/`.

```bash
uv run eval/run.py --tier gold --units SET_FOLDER --private EMPTY_FOLDER agent --skill nar:page --split dev
```

The skill copies of parts 2 and 3 have only `skills/core` and `skills/page`, so a test agent can't open the changed
`architecture.md`. `score.py` of the manifesto test, with the labels of Part 2, counts the sentences of each label that
an agent changed.
