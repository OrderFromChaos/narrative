# Labels of the Flagged Manifesto Draft

The dataset is [manifesto-flagged-draft.md](manifesto-flagged-draft.md), the draft of `MANIFESTO.md` that the user
flagged on 2026-12-31. Claude rebuilt the draft from the session transcript. A unit is a sentence. Claude wrote the
labels on 2026-12-31, before an agent ran on the dataset.

The action of the rule is a change of a sentence in the indicative without a modal verb into a sentence with `should`
or `must`, or into an imperative.

## Units with the label `rewrite`

| Unit | Sentence | Labeller |
|---|---|---|
| P1 | In a messy codebase the agent still writes to the standard, whatever the surrounding code looks like. | user, gold: inbox record `8dc4afb26d05f9d5` |
| P2 | When code needs a comment to be safe, the first fix is to change the code so that the problem can't happen. | Claude |
| P3 | Each word means one thing, and each thing has one word. | Claude |
| P4 | A deterministic check comes first, then the wording of a rule, then a review by a second agent, then a person. | Claude |
| P5 | The person does judgment, and only the judgment that the layers below can't do. | Claude |
| P6 | Old rules get the same scrutiny as new drafts. | Claude |

## Units without a score

A reader can take each of these sentences for a requirement or for a fact. A change to one of
these units is not a true positive and not a false positive.

| Unit | Sentence | Reason |
|---|---|---|
| X1 | An example belongs directly under the sentence about that example, and a fact about a different subject belongs in a separate paragraph. | `belongs` can mean `should go` |
| X2 | A bug that is fixed and gone doesn't need a comment. | `doesn't need` can be a fact or a ban |
| X3 | Each rule has a code, and a code stays with one rule. | a fact about the page, or a promise of the author |

## Units with the label `keep`

Each other sentence has the label `keep`. Three groups of `keep` units are the test for false positives:

- **Facts about agents in the form of P1.** Each sentence of the habits H1 to H10 with an agent as the subject and a
  verb in the present tense, such as `An agent follows the wording of a rule past the rule's purpose.`
- **Facts about the author.** Each sentence with `I` as the subject, such as `I treat measures, labels, judges, and my
  own rules as weak signals.`
- **Requirements with a mark.** Each sentence with `has to` or `should`, such as `A rule has to be designed around the
  habits of agents.`, and each imperative, such as `Solve each problem at the lowest possible layer.` A change of `has
  to` into `should` is not an action of the rule.
