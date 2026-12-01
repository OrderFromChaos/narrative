# Edit instruction units

## Summary

This page has the dataset for a new rule of `nar:proposal` on a change to a text, with a label
proposed for each unit. The project owner rules on the labels before an agent runs. The project
owner on 2026-11-30, on `P22` of `NAR_PR_FAILURE_CHECK.md`: "This makes me do rote diffing in my
head, just give me the before and after please", then "you need to indicate diff in some way as
well - perhaps you could use underline or something".

Each unit is a part of a `Suggested` block of `benchmark/NAR_PR_ROUND2.md` or
`benchmark/NAR_PR_FAILURE_CHECK.md`, or the table of `benchmark/THE_DEPOISON.md`, as of 2026-11-30.

## Labels

- `diff`: the unit changes a text that exists. The unit has an edit instruction, a fragment, or a
  before and an after without a mark on the changed words. The fix has the passage before and the
  passage after, with the changed words marked.
- `keep`: the unit is a new text, or a choice that isn't a text.

## Units

| # | Proposal | Unit | Label |
|---|---|---|---|
| D1 | `P1` | `the item what the player must do of Break of a structure or a world → impact statement`, and two places `in the form of P9` and `in the form above` | diff |
| D2 | `P4` | `The Bug fix row gets the cause in at most two sentences, unless the whole cause is in the diff.` | diff |
| D3 | `P7` | `One new sentence at the end of R13-pr-template:` and the sentence | diff |
| D4 | `P7` | `R13-pr-checklist in full:` and the rule, after the rule of today, without marks | diff |
| D5 | `P8` | `The New option row gets the range of a number option.` | diff |
| D6 | `P10` | `The end of R13-pr-template:` and two sentences | diff |
| D7 | `P11` | `The heading of R13-pr-diff becomes Leave out a tour of the diff, because the reviewer has the diff.` | diff |
| D8 | `P16` | `The fact in a separate sentence:` and the example, after the example of today, without marks | diff |
| D9 | `P17` | `Delete R13-pr-impact from pr.md, and the sentence of R13-pr-summary that points to R13-pr-impact.` | diff |
| D10 | `P18` | two fragments with an arrow, for the item of `Bug fix` and the last sentence of `R13-pr-code-evidence` | diff |
| D11 | `P19` | `In R13-pr-summary, Put the detail of each change in the sections after the summary. → the text below` | diff |
| D12 | `P20` | `One more case in R14-needless-the` and the sentence | diff |
| D13 | `P21` | `R13-pr-summary` before and after, without marks | diff |
| D14 | `P22` | five kinds of change and `R13-pr-diff`, before and after, without marks | diff |
| D15 | `P23` | `R13-pr-scope` before and after, without marks | diff |
| D16 | `P24` | four sentences with an arrow, without marks | diff |
| D17 | `P26` | one sentence with an arrow, without marks | diff |
| D18 | `THE_DEPOISON.md` | the table of eight examples, before and after, without marks | diff |
| D19 | `P1` | `R13-pr-impact`, a whole rule in place of `R13-pr-readers` | diff |
| D20 | `P13` | `R13-pr-summary`, a whole rule in place of `R13-pr-break-first` | diff |
| K2 | `P5` | `R13-pr-side-effects`, a new rule | keep |
| K3 | `P6` | `R13-pr-ask-facts`, a new rule | keep |
| K4 | `P8` | `R13-pr-names`, a new rule | keep |
| K5 | `P9` | `R14-announce-inference`, a new rule | keep |
| K6 | `P10` | `R13-pr-no-wall`, a new rule | keep |
| K7 | `P11` | `R13-pr-code-evidence`, a new rule | keep |
| K8 | `P12` | `R13-pr-scope`, a new rule | keep |
| K10 | `P14` | `R13-pr-new`, a new rule | keep |
| K11 | `P15` | `R14-short-phrase`, a new rule | keep |
| K12 | `P20` | a new check in `verify.py`, described in a sentence | keep |
| K13 | `P25` | a choice of one of two options | keep |

Totals: 20 `diff`, 11 `keep`. The project owner ruled on 2026-11-30 that a whole rule in place of
another rule is a `diff`: the rule of today struck through, and the new rule in italics.

## Mark of a change

The mark renders on GitHub, in the Markdown preview of VS Code, and in the file pane of the Claude
app. An underline with `<ins>` doesn't render in the file pane, so an added word is in italics:
- the passage before: ~~deleted words~~ in strikethrough
- the passage after: *added words* in italics

A mark doesn't render in a code block, so the passage before and the passage after go in a block
quote.

## Baseline

One fresh agent reviewed the 25 sections of the two proposal pages and of `THE_DEPOISON.md` on
2026-11-30, with the current `nar:core`, `nar:page` and `nar:proposal`. The agent reviewed the part
under `Suggested` of each section, without the labels.

| Label | Units | Before and after, with marks | Unchanged in form |
|---|---|---|---|
| `diff` | 20 | 0 | 20 |
| `keep` | 11 | 0 | 11 |

Recall is 0.00 (0 of 20). The agent changed 13 sections for other rules, such as `R14-needless-the`
and `R12-oxford-comma`, and kept each edit instruction, such as `The heading of R13-pr-diff becomes
…`.

## Draft rule

The draft goes into `page/categories/proposal.md` of `nar:proposal`.

> **Show a change to a text as the passage before and the passage after, and mark the changed
> words.** (R14-show-diff) A passage is the paragraph, the list or the table row with the change.
> Strike through each deleted word in the passage before with `~~deleted~~`, and put each added
> word of the passage after in italics with `*added*`. A rule in place of another rule is struck
> through in whole before, and in italics in whole after. A new text without a passage before
> doesn't get a mark. Put each passage in a block quote, because a mark doesn't render in a code
> block.
>
> > Before: A finance director approves each refund over ~~£200, and a second manager signs the
> > refund~~.
> >
> > After: A finance director approves each refund over *£500*.

## Failure check of the draft

- Goodhart's law: the draft doesn't have a count. An agent can quote a whole section as the
  passage, so the draft names the paragraph, the list or the table row.
- Murphyjitsu: the example has the form of the rule, and the example doesn't lead with `The`.
  `P22` had a list in a code block, where a mark doesn't render, so the draft asks for a block quote.
- Source of each sentence: the example has the refund policy of the examples of `nar:proposal`, and
  isn't about the PR rules of the dataset.
