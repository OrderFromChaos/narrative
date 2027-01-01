# Pronoun Cut Rule

- **Conclusion:** I recommend the rule `R16-pronoun-cut`. An agent cuts `its` or `their` when the sentence means the
  same without the pronoun, and doesn't write the noun a second time. A session without the rule wrote three sentences
  with the noun twice. A session with the rule wrote two of the three with the noun once, and one with the noun twice.
- **Status:** The draft is in a test copy of the skill, and the skill of the worktree doesn't have the draft. The draft
  doesn't have a new lint finding, and has the fixes for 14 of the 16 findings of two critic passes.
- **Next step:** Approve the wording, or name the part to change. After approval I write the rule into the worktree.

## Fault

You flagged `grid has the changes unpacked into the bounding box of the changes`, and wrote: "their" is pretty
unnecessary here, so disambiguating it produces pathological behavior as shown.

The six smoke sessions of 2026-12-31 rewrote an input sentence with `its` or `their` six times[^count]. Five of the six
rewrites have the noun twice in one sentence, and one rewrite has the pronoun.

| Input | Session with the Pre-FPLG skill | Session with the Post-FPLG skill |
|---|---|---|
| the changes unpacked into their bounding box | `grid` has the changes unpacked into their bounding box | `grid` has the changes unpacked into the bounding box of the changes |
| A worktree then gets the file from its base commit | A new worktree then has the vocabulary file of the worktree's base commit | A worktree then gets the file from the base commit of the worktree |
| An ignored team runs its own billing, so its billing lines leave the report too | An ignored team runs a separate billing, so the billing lines of an ignored team are left out of the report too | An ignored team pays for its resources separately, so the billing lines of the team are dropped too |

Pre-FPLG is the skill of commit `4482372`, and Post-FPLG is the skill of the worktree with `R16-requirement-form`. Both
skills have the same pronoun rules.

In three passages of the skill, the fix for a pronoun is a repeat of the noun, and a cut of the pronoun isn't in the
three passages:

- the `NAR022` bullet of **Sentence form** in `core/rules/comment-kinds.md`
- step 2 of **Prose review** in `core/rules/prose-review.md`
- the message of the `NAR022` finding in `core/tools/agentverbs.py`

## Rule

The rule is a new bullet of **Sentence form**, after the bullet with the id `R10-referent`:

> - cut a possessive pronoun, such as `its` or `their`, when the sentence means the same without the pronoun. Write `a`
>   or `the` in place of the pronoun when the sentence is wrong English without an article:
>   - `the bank sends payments sorted by their value date` → `the bank sends payments sorted by value date`
>   - `the vendor sends each route file with its header in Latin-1` → `the vendor sends each route file with a header in
>     Latin-1`
>
>   When the sentence means the same without the pronoun, don't write the noun a second time in place of the pronoun.
>   `payments sorted by the value date of the payments` has the same facts as `payments sorted by value date`.
>
>   When the sentence means another thing without the pronoun, keep the pronoun. `the bank export has accounts with
>   closed sub-accounts` is about only the accounts with a closed sub-account, and `the bank export has accounts with
>   their closed sub-accounts` is about each account. When the sentence means another thing without the pronoun, and the
>   pronoun could stand for more than one noun of the sentence, write the possessive of the noun in place of the pronoun:
>   `the scheduler moves a job from the worker to the queue after its timeout` → `the scheduler moves a job from the
>   worker to the queue after the worker's timeout`.
>   (R16-pronoun-cut)

## Changed passages

The repeat of the noun stays in each of the three passages. The two passages of the rule files have one sentence more
for `its` and `their`, and the message of the `NAR022` finding has the cut before the repeat. A cut of a subject such
as `it` would change the subject of the clause, so the cut is for a possessive pronoun only.

The `NAR022` bullet of **Sentence form**:

> Before: Repeat the noun the pronoun stands for, or split the sentence: `QuotaLedger extends Store, and it caches every
> read` → `QuotaLedger extends Store, and Store caches reads`. `NAR022` flags this form (R11-pronoun-grammar)
>
> After: Repeat the noun the pronoun stands for, or split the sentence: `QuotaLedger extends Store, and it caches every
> read` → `QuotaLedger extends Store, and Store caches reads`. *For `its`, take R16-pronoun-cut first.* `NAR022` flags
> this form (R11-pronoun-grammar)

Step 2 of **Prose review**:

> Before: For each pronoun, name the noun the pronoun stands for. If that noun is in another sentence, repeat the noun.
> (R10-stand-in)
>
> After: For each pronoun, name the noun the pronoun stands for. If that noun is in another sentence, repeat the noun.
> *For `its` or `their`, take R16-pronoun-cut of **Sentence form** first.* (R10-stand-in)

The message of the `NAR022` finding:

> Before: pronoun after two or more singular nouns. ~~Repeat~~ the noun, or split the sentence
>
> After: pronoun after two or more singular nouns. *Cut `its` when the sentence means the same without `its`.
> Otherwise repeat* the noun, *as a possessive such as `the worker's` for `its`,* or split the sentence

The docstring of `agentverbs.py` has the same change.

## Test sessions

I ran one session for each file set on the files of the smoke run, with the Post-FPLG skill and the draft[^runs]. The
table has each input sentence with `its` or `their` that a session without the rule wrote with the noun twice.

| Input | No rule | Rule, repeat first in the `NAR022` message | Rule |
|---|---|---|---|
| the changes unpacked into their bounding box | `grid` has the changes unpacked into the bounding box of the changes | the changes in the bounding box | `grid` is null when the bounding box of the changes has more than `MAX_GRID_CELLS` cells |
| A worktree then gets the file from its base commit | from the base commit of the worktree | from the base commit of the worktree | from the base commit |
| so its billing lines leave the report too | so the billing lines of the team are dropped too | so the billing lines of an ignored team are dropped too | so the billing lines of an ignored team leave the report too |

The draft of the middle column had the repeat of the noun in paragraph 3 of the rule too, in place of the possessive.

The session with the rule rewrote 7 input sentences with `its` or `their`. Two of the 7 have a cut of the pronoun,
`from the base commit` and `a constant moved into a function`. Four have other words in place of the phrase with the
pronoun, and the sentence of the billing lines has the noun twice.

A session with a draft without paragraph 2 of the rule cut `their` from `over their bounding box`, and added `of the
changes` in the next edit.

## Weaknesses

- **Two of three sentences, in one run.** Your standard for a rule fix is 75% of the gap. Each column of the table is
  one session for each file set, so a sentence can differ from run to run.
- **The possessive wasn't written.** The sentence of the billing lines has `the billing lines of an ignored
  team`, where paragraph 3 of the rule and the `NAR022` message have the possessive, `an ignored team's billing lines`.
- **A cut where the owner is a fact.** An agent can write `the` in place of `its` where the reader needs the owner,
  such as `each worker closes its connection` → `each worker closes the connection` in a class with a shared
  connection too. The rule leaves the judgement to the agent, and the lint doesn't have a check for the cut. After each
  of the two cuts of the session with the rule, the sentence means the same.
- **A noun twice without a pronoun in the input.** The rule covers a noun that a session writes in place of `its` or
  `their`. A session writes a noun twice in other rewrites too. Each session, with the rule and without the rule, added
  `The snapshot of` to this sentence, so `snapshot` is in the sentence twice:
  - input: `A large repository can take longer than the limit of 8 seconds of the snapshot.`
  - with the rule: `The snapshot of a large repository can take longer than the 8-second limit of the snapshot.`

## Alternatives

- **A cut before each reword of a finding.** The rule goes on `R15-finding-fix`, in place of the pronoun passages: cut
  the flagged words first, and reword only when the sentence loses a fact.
  - Gain: The rule covers your words "problem with the idea and fixing only the language" for each finding, such as an
    agent verb or a free modifier.
  - Loss: The pronoun review list doesn't have findings, so `R15-finding-fix` doesn't cover the step of the session
    with the fault. `their bounding box` isn't a `NAR022` finding, because `NAR022` flags `it` and `its` only.
- **A ban on a noun twice in one clause.** The rule is about the output of the fault, in place of the step before the
  output.
  - Gain: `verify.py` can flag the form.
  - Loss: An agent can pass the check with another long form, such as `the bounding box that has each change`, and
    `their` was still unneeded. A sentence in one of the three cases of `R10-referent` has the noun twice too, such as
    `QuotaLedger extends Store, and Store caches reads`.
- **The rule without the possessive.** Paragraph 3 of the rule and the `NAR022` message have the repeat of the noun,
  as the skill of the worktree has.
  - Gain: The rule is one sentence shorter, and the sessions of the test didn't write a possessive.
  - Loss: A session hasn't run with this wording and the cut first in the `NAR022` message. The repeat has the form
    `the billing lines of an ignored team`.

[^count]: I counted each hunk of the six session diffs with `its` or `their` in a removed line and a rewrite of the
    sentence in the added lines. `its own` is left out, because `NAR018` covers `its own`. Hunks that a session cut
    are left out too.
[^runs]: The three runs with a draft cost $29.27 at list rates, and the two critic calls cost $1.91. Each session took
    5 to 8 minutes. I stopped one more run after 2 minutes, because the critic had findings on the wording of that run.
