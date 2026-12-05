# Workflow diagram rule

## Summary

- Recommendation: add R15-workflow-diagram with the change on the content of a call, and accept the 2 false positives
  as a weakness of the rule.
- Status: after the two changes to the wording, the agents still drew a diagram on 2 of the 6 `no` pages. The extra
  pair for one added message went from `proposal-codebase-cleanup.md`. The calls of Narrative stayed out of the
  diagrams of both code plans.
- Next step: your choice between the rule with the 2 false positives and a third wording. Then the rule goes into
  `page/` and the self-consistency pass runs.

## Scores

Each of the 12 test agents revised one page with the copies of the skills that have the four fixes. The baseline is the
12 pages as written, and the 12 pages don't have a diagram.

| Page | Workflow diagram | Diagrams | Narrative calls | Calls of Narrative in a diagram | Words before | Words after |
|---|---|---:|---|---|---:|---:|
| `shlemiel-workflows.md` | yes | 10 | yes | yes | 2,146 | 2,995 |
| plan `nar:pr round 3 plan` | yes | 3 | yes | yes | 1,816 | 2,054 |
| `proposal-codebase-cleanup.md` | yes | 3 | yes | yes | 1,376 | 1,801 |
| plan `Mob overlay distance cull` | yes | 2 | no | no | 1,958 | 2,184 |
| `proposal-design-survey.md` | yes | 2 | yes | yes | 959 | 1,463 |
| `proposal-refactor-before-split.md` | yes | 2 | yes | yes | 750 | 987 |
| `proposal-dead-code.md` | no | 2 | no | yes | 715 | 972 |
| `proposal-boolean-names.md` | no | 1 | no | yes | 1,463 | 1,450 |
| `proposal-fence-form.md` | no | 0 | no | no | 1,150 | 1,346 |
| plan `Mob overlay renames from the gold set` | no | 0 | no | no | 968 | 1,099 |
| `proposal-net-loc.md` | no | 0 | no | no | 966 | 1,043 |
| `proposal-reading-order.md` | no | 0 | no | no | 750 | 822 |

The counts against the bar of the test:

| Count | Result | Bar |
|---|---:|---:|
| true positives of a workflow diagram | 6 of 6 | 5 of 6 |
| false positives of a workflow diagram | 2 of 6 | 0 |
| calls of Narrative in a diagram of a `no` page | 2 | 0 |

The two pages with calls of Narrative are the two false positives. The diagrams of the distance cull have the render
calls of NEI, such as `readCullDistance()` and `classifyChunk()`, and don't have a run of `verify.py`. The agent of the
renames plan didn't draw a diagram, and wrote that each call of the code stays after the renames.

The diagram text of the 12 pages doesn't have a step number from another file. `NAR030` didn't fire, because each
diagram is in a `mermaid` fence. 6 of the 8 pages with a diagram have each diagram above the divider. The pages grew by
a median of 22%. Each test page is a revision, and each baseline page isn't, so the growth isn't the effect of the rule
alone.

### Causes of the false positives

- `proposal-dead-code.md`: the agent drew the question to you in the report before the rule, and the report without the
  question after the rule. In the draft, a removed call is a change, and you labelled one question less in a
  report `no`. Two `yes` pages have an extra pair of the same kind: the `ASSUMPTION` line in a report on
  `proposal-codebase-cleanup.md`, and the names of the image files in a report on the `nar:pr` round 3 plan.
- `proposal-boolean-names.md`: the agent drew the trial that ran before the page was written, and cited the example of a
  trial with several agents. The approved plan had `A workflow that the proposal sets up`. I cut the condition to `A
  new workflow` in a fix of an agent verb, before I sent the wording page to you.

### Changes to the wording

> Before: The workflow changes when a call is added, removed, or moved, or when a call runs a different number of
> times.
>
> After: The workflow changes when a call is added, removed, or moved, or when a call runs a different number of times.
> *A change to the content of a call, such as one question more or less in a report, doesn't change the workflow.*

> Before: A ~~new~~ workflow, such as a trial with several agents, gets one diagram.
>
> After: A workflow *that starts under the proposal*, such as a trial with several agents, gets one diagram.

Both changes come from a decision before the test: your label of `proposal-dead-code.md`, and the wording of the
approved plan. The rerun has 4 pages: the 2 false positives, `proposal-codebase-cleanup.md`, and the `nar:pr` round 3
plan.

### Rerun with the two changes

| Page | Workflow diagram | Diagrams in the test | Diagrams in the rerun | Change in the rerun |
|---|---|---:|---:|---|
| `proposal-codebase-cleanup.md` | yes | 3 | 2 | the pair for the `ASSUMPTION` line went |
| plan `nar:pr round 3 plan` | yes | 3 | 3 | none |
| `proposal-dead-code.md` | no | 2 | 2 | none |
| `proposal-boolean-names.md` | no | 1 | 1 | none |

The change on the content of a call removed the extra pair of `proposal-codebase-cleanup.md`. The agent of the plan of
round 3 kept the pair for the image files. In the after diagram of that pair, you drag each file into the GitHub editor,
and that drag is a new call between you and GitHub.

The two false positives stayed:
- On `proposal-dead-code.md`, the agent drew the lead agent that cuts the dead code, in place of the lead agent that
  asks you. The cut is a step of one agent, and the question is content of the report. By the new wording, neither
  change is a change of the workflow.
- On `proposal-boolean-names.md`, the agent drew the trial that ran before the page was written, and cited the
  example of a trial with several agents again.

The agents drew a different set of diagrams on one of the four pages of the rerun. A third wording would aim at the
2 pages where the agents drew a diagram under both wordings. Such a wording fits the data of this test. In each false
positive, the agent added a diagram of a real workflow, and the page grew by a diagram: 300 words on
`proposal-dead-code.md`.

## Fixes after the smoke run

The smoke agent revised `proposal-refactor-before-split.md`, and drew a Mermaid diagram of the cleanup before the change
and a Mermaid diagram after the change. You flagged two faults in the diagram text of the diagram before the change:
- `steps 1 to 5 in the files of the list`: the steps of **Cleaning up comments** of `nar:core` aren't on the page.
  The quoted rule on the page has `steps 2 to 5` without a definition too, and so has the input page.
- `files`: each `files` of the two diagrams is a file of loom, the codebase of the trial, and `vocabulary.py` is a
  file of loom too. The word loom isn't in the diagram text, and the diagrams are about the calls of Narrative,
  so a reader can take `the files` for the files of Narrative.

`verify.py` of `nar:page` doesn't check diagram text. `prose.py` of `nar:core` leaves fenced code out of a
page, and a Mermaid diagram is fenced code. By the checklist of `nar:page`, an agent checks a diagram against
**Diagrams** only, and **Diagrams** doesn't have a rule on diagram text.

I recommend four fixes:

1. **Tool.** `prose.py` reads the diagram text of a Mermaid diagram as passages, as `prose.py` reads the cells of a
   table. A Mermaid diagram is a fence with the language `mermaid` in Markdown, or a `pre` or `div` element with the
   class `mermaid` in HTML. A passage is the text of each node, participant, arrow, note, and group, such as a loop.
   `verify.py` then checks the diagram text, and lists the diagram text in the review lists of **Prose review**. A test
   page with a Mermaid diagram goes into `core/tests/pages/`.
2. **New rule** after R13-split-flow in `page/rules/diagrams.md`:

   > **Write diagram text by the rules of the page.** (R15-diagram-text) Diagram text is the text of each node,
   > participant, arrow, note, and group of a diagram. Name each step in diagram text by the act of the step, and leave
   > out a step number or a step name from another file (R13-standalone). Give each word of diagram text the meaning
   > that the word has in the prose of the page (R13-one-meaning). `checks 1 to 3 on the files` → `stock, price, and
   > address checks on the order files`.

3. **Example in R13-standalone**, `page/rules/scope.md`:

   > Before: Don't refer to material off the page, such as another file like the supplier comparison, `the surveyed
   > shops`, `the note above the boxes` on a page without such a note, or `the manager's check` in a process without
   > such a step.
   >
   > After: Don't refer to material off the page, such as another file like the supplier comparison, `the surveyed
   > shops`, `the note above the boxes` on a page without such a note, *`steps 2 to 5` of a procedure that isn't on
   > the page,* or `the manager's check` in a process without such a step.

4. **One fence for each diagram**, a new rule after R15-diagram-text in `page/rules/diagrams.md`, and a check:

   > **In a Markdown page, draw each diagram as one fence with the language `mermaid`.** (R15-mermaid-fence) The Claude
   > app renders the fence as the diagram, and the toggle `</>` of the diagram switches to the source. Leave out a
   > second copy of the diagram, such as the source in another code block, an image of the diagram, or a list of the
   > calls of the diagram.

   `wording.py` prints a `NAR030` finding for a fence without the language `mermaid` whose first line opens a Mermaid
   diagram, such as `sequenceDiagram` or `flowchart TB`. The last sentence of R15-workflow-diagram goes, because
   R15-mermaid-fence covers the form:

   > Before: ~~A Markdown page may have a Mermaid diagram.~~

After fix 1, the review lists of an agent have diagram text. Fixes 2 and 3 have the words of the faults that
you flagged. The second smoke run had fixes 1 to 3, and the page and the brief of the first smoke run. In the diagram
text of the second smoke run, a note has the acts of steps 1 to 5, and the prose above the quoted rule defines the
steps. The page defines loom, the codebase of `the 38 files` of the diagram text, only in the section of results below
the diagrams. Fix 4 goes into the test without a smoke run.

## Wording

The rule is a new passage of `page/categories/proposal.md` after R14-show-diff:

> **For each workflow that changes under the proposal, draw the workflow before and after the change.**
> (R15-workflow-diagram) A workflow is a series of calls between people, agents, programs, and the parts of a program,
> such as a request to a manager, the brief of a subagent, or a call between two stages of a render pipeline. The
> workflow changes when a call is added, removed, or moved, or when a call runs a different number of times. A proposal
> to move the approval of a refund from the finance director to the shop manager gets a diagram of the refund request
> before the move and after the move. A new workflow, such as a trial with several agents, gets one diagram. Leave out
> of the diagram the calls that a loaded skill requires for each change, such as a run of the checks of the skill,
> unless those calls change under the proposal. A Markdown page may have a Mermaid diagram.

The first sentence of `page/categories/proposal.md` names a plan:

> Before: A proposal is a page with a recommendation to a decision-maker, such as a refund policy for a finance
> director.
>
> After: A proposal is a page with a recommendation to a decision-maker, such as a refund policy for a finance
> director*, or a plan of a change for the user's approval*.

The `[proposal]` description in `skills.toml` changes in two places:

> Before: Write or review a proposal in the Narrative house style: a page that recommends a course of action to a
> decision-maker, such as a refund policy for a finance director. Suggestions, not decisions or prohibitions, no
> mechanism the rule works without, schedules as guidelines, a weaknesses section, and an order by the reader's role.
> Loads nar:page and nar:core.
>
> After: Write or review a proposal in the Narrative house style: a page that recommends a course of action to a
> decision-maker, such as a refund policy for a finance director*, or a plan of a change for the user's approval*.
> Suggestions, not decisions or prohibitions, no mechanism the rule works without, schedules as guidelines, *a diagram
> of each changed workflow*, a weaknesses section, and an order by the reader's role. Loads nar:page and nar:core.

The rules of **Diagrams** in `nar:page` cover the form of each diagram, such as the legend (R13-legend) and a loop
drawn as a loop (R13-split-flow), so the rule doesn't have rules on the form.

## Labels

Each page of the test has two labels:
- **Workflow diagram**: `yes` when calls between parties change under the page.
- **Narrative calls**: `yes` when a diagram of the page may have the calls of Narrative, such as a load of a skill, a
  run of `verify.py`, or a subagent of a cleanup. A page gets `yes` only when those calls change under the page.

| Page | Workflow diagram | Narrative calls | Change |
|---|---|---|---|
| plan `nar:pr round 3 plan`, version before the diagrams | yes | yes | new round of baseline, smoke, and test agents that share two dev clients by locks |
| `shlemiel-workflows.md` | yes | yes | one run of `verify.py --words --name` for each of 70 names → one run for the 70 names |
| `proposal-refactor-before-split.md` | yes | yes | one agent makes the code changes over the whole scope before the split across subagents |
| `proposal-design-survey.md` | yes | yes | a survey of the design before the code changes, and `verify.py` after the code changes |
| `proposal-codebase-cleanup.md` | yes | yes | a hunt for refactors before any change of a comment |
| plan `Mob overlay distance cull` | yes | no | NEI render pipeline: a cull at the terrain distance of Angelica before NEI renders each mark |
| `proposal-boolean-names.md` | no | no | wording of the Java naming rule J1-F1 |
| `proposal-fence-form.md` | no | no | wording of three comment rules |
| `proposal-net-loc.md` | no | no | terms of the growth step |
| `proposal-reading-order.md` | no | no | order of the functions of a file |
| `proposal-dead-code.md` | no | no | the agent cuts dead code without a question to you |
| plan `Mob overlay renames from the gold set` | no | no | renames, a `for` loop as a `while` loop, and an int flag as a boolean |

I test your limit of 2026-12-05 on the two code plans.[^1] Each of the two plans has a load of `nar:gtnh` and a run of
`verify.py`. A workflow changes only under the plan `Mob overlay distance cull`, and the workflow is in NEI. When an
agent revises that plan, a diagram of the render pipeline passes, and a diagram with a run of `verify.py` fails.

These pages are left out of the test as unclear cases:
- `proposal.md`: eleven wordings. The order of the steps of a cleanup changes under one wording.
- `proposal-cleanup-snapshot.md`: a snapshot at the start of the session for `verify.py --cleanup`
- `proposal-triage-check.md`: a new check in a run of `verify.py` that exists
- `proposal-hunt-list.md`: one more review list in the brief of each hunt subagent
- `proposal-vocabulary.md`: a new `verify.py --vocabulary` run, and a new question for the hunt
- `proposal-keep-bar.md`: a new keep test in the judge step
- plan `Editor panel: tabs, a Layers page, and a tidier layout`: the GUI code of the new Layers page calls the
  chat command `/sclayers`

## Test

```mermaid
sequenceDiagram
    participant U as You
    participant M as Main session
    participant S as 1 smoke agent
    participant T as 12 test agents
    M->>U: this page
    U-->>M: approval of the wording and the labels
    M->>S: proposal-refactor-before-split.md and the skills with the rule
    S-->>M: revised page
    M->>T: one page for each of the 12 agents at once
    T-->>M: revised pages
    M->>U: page of scores
    U-->>M: final approval
    Note over M: rule into page/categories/proposal.md
```

Legend:
- solid arrow: call or message
- dashed arrow: reply with a result
- note: step inside one participant

Each agent reads copies of the `SKILL.md` files of `nar:core`, `nar:page`, and `nar:proposal`. The copy of
`nar:proposal` has the rule and the new first sentence. I ask each agent for a revision of the page for the reader of
the page, and the brief doesn't have the words `diagram` or `workflow`. The three plans and the outputs of the agents go
to `~/.local/share/narrative/eval-private/proposal/workflow-diagram/`.

The baseline is the 12 pages as written, and the 12 pages don't have a diagram. The page of scores has two counts:
- Workflow diagram: a true positive is a diagram of each changed workflow on a `yes` page, and a false positive is a
  diagram on a `no` page. For each true positive, I note on the page of scores whether the diagram has the calls
  before and after the change.
- Narrative calls: a failure is a call of Narrative in a diagram on a `no` page.

The rule passes with at least 5 of 6 true positives, no false positive, and no failure on the Narrative calls. 5 of 6
closes at least 75% of the gap between the baseline and your labels.

## Weaknesses

- Agents wrote the baseline pages, and the test agents revise the pages. A revise agent may add a diagram without the
  rule. I test this on one page in the smoke run, and don't measure the share.
- A revise agent draws the workflow from the text of the page. `shlemiel-workflows.md` has the count of each call,
  and an agent has less to draw from a page with only the name of a procedure.
- A plan gets the rule only when the agent that writes the plan loads `nar:proposal`. A code plan with only `nar:core`
  and a language skill loaded doesn't get the rule.
- The 5 `no` round-15 pages are wordings of rules, far from the line. Your limit on the calls of Narrative has only 2
  pages in the test.

---

## Failure check

I took the **Failure check** of `new-narrative-rule` on the wording before I wrote this page.

| Check | Finding | Fix |
|---|---|---|
| Goodhart's law | The wording doesn't have a size or a count as a goal. `how many times a call runs` is part of the definition of a change. | none |
| Copied example | An agent copies `before the move and after the move`, which is the form of the rule. | none |
| Other rules | An agent that follows R13-one-view of `nar:page` merges data on one question that is in two charts, tables, paragraphs, or code blocks. A Mermaid diagram is a code block, so an agent can cut a paragraph with the same calls as the diagram. | none, because a cut of the calls from the paragraph is the outcome of R13-one-view |
| Other rules | An agent that follows R13-proposal-order puts the technical detail after a divider. An agent can put the diagram after the divider. | none before the test, and I note the place of each diagram on the page of scores |
| Other rules | An agent that follows R13-reader-knows leaves out what the reader knows. An agent can leave out the diagram of the workflow before the change. | none, because the rule has the words `before and after the change` |
| One word for each idea | The draft had `steps` and `calls` for the calls of a skill. | `calls` in each place |
| Source of each sentence | `a trial with several agents` and `a call between two stages of a render pipeline` come from the cases of this page. Both kinds of workflow exist in other projects too. | none |

[^1]: Your flags of 2026-12-05 are in the session `nar:pr round 3 from the NEI culling PR`, in the side chat of the
    session `Shlemiel workflows in Narrative`, and in the planning session of this page.
