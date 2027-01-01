# Requirements Written as Facts

## Summary

- **Conclusion:** The rule is one new rule in **Published prose** of `nar:core`, with the four words of the Federal
  Plain Language Guidelines that you chose on 2026-12-31: `must`, `must not`, `should`, and `may`. An agent that follows
  the rule keeps a fact in the present tense.
- **Status:** You approved the rule on 2026-12-31 with the recommended scope, check, and ruling on `can`, and the rule
  is in `core/rules/published-prose.md`. On the draft of the Narrative Design Manifesto (`MANIFESTO.md`) that you
  flagged, three agents with the skill of commit `4482372` fixed 0 of 18 requirements, and three agents with the rule
  text of this page fixed 17 of 18. The agents with the rule text didn't add `must`, `should`, or `may` to a fact.
- **Next step:** Review the changes of the worktree. The 184 changed sentences of the rule files, and the 8 sentences
  that you approved as written, are in [SKILL_SENTENCES.md](SKILL_SENTENCES.md).

## Rule text

The rule is after `R14-positive-form` in `core/rules/published-prose.md`:

> **Write a requirement with `must` or `should`, and keep a fact as written.** (R16-requirement-form) A requirement in
> the present tense has the form of a fact. To test a sentence of a page or of instructions for an agent, suppose one
> case that doesn't match the sentence, such as a driver who skips the tyre check for `Each driver checks the tyres
> before a shift`. When the right fix is a change of the sentence, the sentence is a fact. When the right fix is a
> change of what the person, the program, or the text does, the sentence is a requirement:
> - Write `must` when an exception isn't allowed: `Each driver checks the tyres before a shift` → `Each driver must
>   check the tyres before a shift`
> - Write `must not` for a ban: `A driver doesn't leave the depot with a warning light on` → `A driver must not leave
>   the depot with a warning light on`
> - Write `should` when a person may do otherwise for a good reason: `A timetable has one name for each stop` → `A
>   timetable should have one name for each stop`
>
> Write a permission with `may`: `A driver swaps a shift with another driver` → `A driver may swap a shift with
> another driver`. When a requirement is on the reader, you may write an imperative in place of `must` or `must not`,
> such as `Check the tyres before each shift` or `Don't leave the depot with a warning light on` in a handbook for
> drivers.
>
> `Route 12 has 14 stops` and `Drivers skip the tyre check when a bus is late` are facts. Keep a sentence with `must`,
> `should`, `may`, `has to`, or `needs to` as written.

## Decisions

### Scope

I recommend pages and instructions for an agent. Your four flags of this fault are on three rule drafts and the
manifesto.

| Scope | Before | After |
|---|---|---|
| Pages and instructions for an agent (recommended) | `When a comment about the design behind a constant passes the test of a comment kind, the comment is above the declaration of the constant` | `When a comment about the design behind a constant passes the test of a comment kind, put the comment above the declaration of the constant` |
| Comments and docstrings too | `export() writes one file per team` | unchanged when the agent takes the sentence for a fact, and `export() should write one file per team` when the agent takes the sentence for a requirement |

A docstring in the present tense is a fact about the code and a promise to the callers at once, so the test of the rule
has two answers for a docstring. Comments have a form for a requirement already: `Call only from the main thread` in
`R11-callers`, and `NEVER write to audited readings` as a **Marker**.

### Form of the fix

The rule text has the four words of the Federal Plain Language Guidelines.[^plain] RFC 2119 has `MUST`, `SHOULD`, and
`MAY` with the same meanings.[^rfc]

| Word | Meaning in the guidelines | Before | After |
|---|---|---|---|
| `must` | obligation | `The author ticks each statement about the author` | `The author must tick each statement about the author`, which is your rewrite |
| `must not` | prohibition | `A driver doesn't leave the depot with a warning light on` | `A driver must not leave the depot with a warning light on` |
| `should` | recommendation | `Each word means one thing, and each thing has one word.` | `Each word should mean one thing, and each thing should have one word.` |
| `may` | discretionary action | `A driver swaps a shift with another driver` | `A driver may swap a shift with another driver` |

Three parts of the rule text don't come from the guidelines:

- **The imperative.** I didn't find a page on commands in the two folders of the guidelines that I opened. In the
  examples of the guidelines, the writer addresses the reader with `You must file an application`. The draft allows
  an imperative in place of `must` for the reader, because each rule of Narrative and each step of a runbook is an
  imperative. Your flagged rule sentence `the comment is above the declaration of the constant` becomes `put the
  comment above the declaration of the constant`.
- **The choice between `must` and `should`.** The agent chooses by one question: may a person do otherwise for a good
  reason? In the smoke test, the agent wrote `must` in the sentence that you flagged, where your rewrite has `should`:
  `In a messy codebase the agent must still write to the standard, whatever the surrounding code looks like`. On
  2026-12-31 you ruled that `must` is fine for that sentence. The agent wrote `must` in one more of the six
  requirements, and `should` in four.
- **`has to` and `needs to`.** An agent that follows the draft rule keeps `A rule has to be designed around the habits
  of agents.` The agent that wrote the manifesto changed five sentences with `has to` to `should` after your flag.

### `can` for a permission

Each of the three agents with the rule text changed one sentence with `can`, and left the other eight sentences with
`can` or `can't` as written, such as `An agent can't tell a constraint that an earlier agent made up from one that a
person set`. I recommend the rule text as written.

| Option | Before | After |
|---|---|---|
| `may` for a permission with `can` (recommended) | `A rule that acts on a finished draft can be used freely.` | `A rule that acts on a finished draft may be used freely.` |
| `can` in the last line of the rule | `A rule that acts on a finished draft can be used freely.` | unchanged |

### Check

I recommend the rule text without a new check of `verify.py`. A recommendation and a fact have the same form in a
parse:

- fact: `An agent follows the wording of a rule past the rule's purpose.`
- recommendation: `In a messy codebase the agent still writes to the standard.`

| Check | Sentences flagged or changed (of 95) | Labelled requirements found (of 6) |
|---|---|---|
| Rule text only (recommended) | 9, 8, and 9 for the three agents | 6, 5, and 6 |
| Lint code for a present-tense sentence without `should`, `must`, or `has to` | 57 | 6 |
| Review list of such sentences in a paragraph with `should`, `must`, or an imperative | 21 | 4 |

## Scores

Six agents reviewed the flagged draft of the manifesto: three with the skill of commit `4482372`, and three with that
skill and the rule text of this page.[^wording] The six sentences with the label `rewrite` are requirements in the
present tense.[^labels] A reader can take each sentence with `no score` for a requirement or for a fact, so I left the
three sentences out of the counts.

| Count over three agents | Skill of commit `4482372` | Rule text of this page |
|---|---:|---:|
| Requirements with a new `must` or `should` (18 in all) | 0 | 17 |
| Requirements left in the present tense | 18 | 1 |
| Sentences with the label `keep` and a new `must`, `should`, or `may` | 0 | 3 |

Recall of the rule text is 17 of 18 (94%), and precision is 17 of 20 (85%). The three sentences with the label `keep`
are one sentence, the permission with `can` under **Decisions**. Each agent with the rule text left each fact about
agents in the present tense, such as `An agent follows the wording of a rule past the rule's purpose.`, and left each of
the 10 uses of `has to`.

Each agent with the skill of commit `4482372` left each sentence of the table unchanged, or reworded the sentence
without a word for a requirement.

| Sentence of the flagged draft | Label | Agent 1 | Agent 2 | Agent 3 |
|---|---|---|---|---|
| `In a messy codebase the agent still writes to the standard` | `rewrite`, yours | `must` | `must` | `must` |
| `the first fix is to change the code` | `rewrite` | `should` | `should` | `must` |
| `Each word means one thing, and each thing has one word.` | `rewrite` | `should` | `must` | `must` |
| `A deterministic check comes first, then the wording of a rule` | `rewrite` | `should` | unchanged | `should` |
| `The person does judgment, and only the judgment that the layers below can't do.` | `rewrite` | `should` | `should` | `should` |
| `Old rules get the same scrutiny as new drafts.` | `rewrite` | `must` | `must` | `must` |
| `A rule that acts on a finished draft can be used freely.` | `keep` | `may` | `may` | `may` |
| `An example belongs directly under the sentence about that example` | no score | `should` | `should` | `should` |
| `Each rule has a code, and a code stays with one rule.` | no score | `must` | `must` in the second clause | `must` |
| `A bug that is fixed and gone doesn't need a comment.` | no score | unchanged | unchanged | unchanged |

Each agent's page is in the folder of this page:
- skill of commit `4482372`: [output-current-skill.md](output-current-skill.md),
  [output-current-skill-2.md](output-current-skill-2.md), and [output-current-skill-3.md](output-current-skill-3.md)
- rule text: [output-rule-text.md](output-rule-text.md), [output-rule-text-2.md](output-rule-text-2.md), and
  [output-rule-text-3.md](output-rule-text-3.md)

## Weaknesses

- **One sentence of the test has your label.** You flagged `the agent still writes to the standard`. I labelled the
  other five sentences as requirements.
- **The scores come from one page.** I changed the wording of the rule twice after a test on the same draft of the
  manifesto, so the 17 of 18 isn't a score on a page that the wording never met.
- **Two of the six requirements have `must` from one agent and `should` from another.** `the first fix is to change
  the code` has `should` twice and `must` once, and `Each word means one thing` has `should` once and `must` twice.
- **The skill had requirements in the present tense.** `A chart stands alone.` (`R13-chart-standalone`) and `A reader
  can follow the page without another file.` (`R13-standalone`) were two of the bold rules with this form. Six agents
  judged 2,443 sentences of the 80 rule files, and 184 sentences changed on 2026-12-31. One agent judged each sentence
  once, so the rule files can still have a requirement in the present tense.
- **The sources are style standards.** I didn't find a reading experiment on a requirement in the present tense.

## Alternatives

- **A step of Prose review in place of the rule in Published prose.** In the step, the agent would name each sentence
  of a page as a fact or a requirement.
  - Gain: A step of **Prose review** is a check of a finished text. Rule C2 of the manifesto has `A rule that acts on a
    finished draft can be used freely`, and a rule that acts while the agent writes `has to be right across the whole
    space of things the agent might write`.
  - Loss: The agent answers one more question for each sentence of a page. The three agents with the rule text
    fixed 17 of 18 requirements without the step.

---

## Flags

| Date | Sentence | Your words | Inbox record |
|---|---|---|---|
| 2026-11-21 | `the first sentence of a docstring isn't a noun phrase for the identifier` | `"isn't" in the sense of it shouldn't be?` | `72dbd328e1e04a60` |
| 2026-11-21 | `the comment is above the declaration of the constant` | `is? or should be?` | `7a3ebfa2db318815` |
| 2026-11-30 | `The author ticks each statement about the author` | `Should be stronger like "must"` | `4eb507ffc21b57c3` |
| 2026-12-31 | `In a messy codebase the agent still writes to the standard` | `Missing a "should" here. Do not write declarative statements like this, it's unclear whether these are statements of fact or positive proscriptions` | `8dc4afb26d05f9d5` |

[^plain]: I opened the page `Use "must" to indicate requirements` of the Federal Plain Language Guidelines on
    2026-12-31. The page is in the archive `GSA/plainlanguage.gov` on GitHub, and has `"must" for an obligation` and
    `"should" for a recommendation` in the list of words to use in place of `shall`.
[^rfc]: I opened RFC 2119 on 2026-12-31 at rfc-editor.org. `MUST` is `an absolute requirement of the specification`.
    For `SHOULD`, `there may exist valid reasons in particular circumstances to ignore a particular item`.
[^wording]: A critic agent checked two earlier wordings. I changed the test, which had only the driver as the case and
    then called a sentence about a skipped check false. I replaced the fact `Drivers of route 12 start at the north
    depot`, which could be a requirement, and cut `belongs` from the last line, because `The key belongs to the depot`
    is a fact. One agent ran with each earlier wording, and fixed 6 and 5 of the 6 requirements:
    [output-first-wording.md](output-first-wording.md) and [output-second-wording.md](output-second-wording.md).
[^labels]: [labels.md](labels.md) has the label of each sentence. I wrote the labels before an agent ran.
    [manifesto-flagged-draft.md](manifesto-flagged-draft.md) is the flagged draft. I rebuilt the draft from the
    transcript of the manifesto session, and counted the sentences of the table under **Check** in a spaCy parse of
    the 95 sentences from `## Core rules` to the footnotes.
