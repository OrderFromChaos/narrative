# Refactor-first rule wordings

I recommend the eleven wordings below as one batch. Together they make a cleanup of comments change the code first,
then judge each comment, then fix the wording, and they settle the scope of a refactor by the intent of the PR and the
kind of codebase. Each change has the current text and the new text. The examples are from a billing program, so an
agent can't copy a loom answer. Your decision is to approve, change or drop each wording. The test is
the loom trial of `checklist.md`. The baseline arm of the trial runs on the current skills.

## New procedure

### 1. Cleaning up comments

`core/rules/writing-a-comment.md`, after **Writing a comment**. The new decision is `R15-refactor-first`.

> ### Cleaning up comments
>
> **To clean up comments, make each code change first, then judge each comment that is left, then fix the
> wording.** (R15-refactor-first) A cleanup is a pass over the comments and docstrings that exist, such as a request
> to clean up the comments of a module. Take these steps in order for each comment and docstring in the scope of
> the change. The scope is under **Scope of a change** in `nar:repo`.
>
> 1. **Change the code.** Read the comment beside the code below the comment, and name the code change that makes the
>    comment unnecessary: a rename, a type or an enum, a class, a shared function, an exception class, a parse at the
>    boundary, or a fix of the defect named in the comment. Write each name in a notes file outside the
>    repository, make the changes, and run the tests.
>    - A docstring of three sentences on the two rhythms of a billing clock → a `BillingClock` class with a `Rhythm`
>      enum, and no docstring
>    - `credit_for: InvoiceId  # the invoice that this credit note was issued for` → `credits_invoice: InvoiceId`
>
>    When the fix of a defect changes what the program does, ask the user in the report, and make the fix only after
>    the user approves the fix.
> 2. **Judge.** Read each comment that is left beside the code again. Keep a fact only when you can't state the fact in
>    code, and the fact passes a kind of **Comment kinds**. A true fact can still go.
> 3. **Reword.** Rewrite each comment that stays from the facts that passed step 2, by **Writing a comment**. A wording
>    fix doesn't bring in a new fact or a qualifier.
> 4. **Measure.** Run `verify.py --cleanup`. `verify.py` prints the code lines, the comment words and the docstring
>    words of the change against the base, and marks each total that grew.
> 5. **Report.** In the report, put the line of `--cleanup`, each code change, and each fix that waits for the
>    user's approval. When you left a code change out because of the scope, write one sentence with the scope and the
>    reason, and a bullet for each change left out: `This PR fixes only the late-fee bug, because the maintainers
>    asked for small PRs, and these changes would make the billing module simpler:`
>
> **A total that grew is a strong sign of a wrong change.** Look at the change again. When you keep the growth, give
> the reason in the report. The author of Narrative wrote: `in 95% of cases, if a major refactor leads to more LOC,
> something is seriously wrong`. The goal of a cleanup is code whose reviewers say `wow` for elegance and ease of
> understanding. In the cleanup of an AI-written task planner, agents that kept each true fact grew the comment words
> 40% and the docstring words 22%. In the cleanup that changed the code, the comment words fell 55%, the docstring
> words 66% and the code lines 0.3%.

## Changes to existing rules

### 2. Step 3 of the rewrite procedure

`core/rules/comments.md:35`. The new decision is `R15-drop-fact`. `R11-rewrite-from-code` stays.

- Now: `3. Drop a fact only when you find the fact false. When you find the fact false, and at the same source you
  find the correct answer to the same question, keep the correct answer in place of the false fact.`
- New: `3. Drop a fact when you find the fact false, when a code change can state the fact, or when the fact fails
  the comment kinds. When you find the fact false, and at the same source you find the correct answer to the same
  question, keep the correct answer in place of the false fact.`

### 3. The keep test

`core/rules/comments.md:3`. Cites `R10-Q25` and `R15-refactor-first`.

- Now: `Before you keep a comment, ask what information is in the comment and not in the code.`
- New: `Before you keep a comment, ask what information is in the comment and not in the code, and which code change
  could put the information in the code.`

### 4. A finding is information

`core/rules/comments.md:410`. The new decision is `R15-finding-fix`.

- Now: `A finding is information. Read the sentence again, then rewrite or delete the sentence, except in three
  cases:`
- New: `A finding is information. Read the sentence again, and the code below the sentence. When a code change makes
  the sentence unnecessary, make the change and delete the sentence. Otherwise rewrite or delete the sentence, except
  in three cases:`

After the three cases, a new sentence: `A rewrite for a finding doesn't bring in a new fact or a qualifier.`

### 5. Prose review

`core/rules/prose-review.md:38`. Cites `R11-review-question` and `R15-refactor-first`.

- Now: `Rewrite a sentence from a review list only when the sentence fails a step of Prose review.`
- New: `Change a sentence from a review list only when the sentence fails a step of Prose review, or when a code
  change makes the comment unnecessary.`

### 6. The question of the NAR116 list

`lang/python/rules/docstring-rules.md:49`, the second question. Cites `R12-python-review-list` and
`R15-refactor-first`.

- Now: `a docstring or a comment on a class, a function, a module constant, or a class field: what does a reader
  learn from the docstring or the comment, and not from the name and the code? If the reader doesn't learn more, cut
  the docstring or the comment.`
- New: `a docstring or a comment on a class, a function, a module constant, or a class field: what does a reader
  learn from the docstring or the comment, and not from the name and the code? When a rename or a type can say the
  same, make the change and cut the docstring or the comment. If the reader doesn't learn more, cut the docstring or
  the comment.`

### 7. The summary line

`lang/python/rules/docstring-rules.md:3`. The new decision is `R15-raises-only`. The decision comes from your
ruling of 2026-11-29.

- Now: `The summary line is mandatory. A body is not, and usually does not earn its place.`
- New: `A docstring has a summary line, unless the docstring is only a Raises: section. A body usually doesn't earn
  its place. Cut a summary line whose words are all in the name of the function, the parameters or the first line of
  the body: Read the rate table. above return self._loadJson(RATE_TABLE_PATH) goes.`

A docstring of a `Raises:` section alone has the opening `"""` on a separate line. Then `ruff format` leaves the
indent of each entry as written:

```python
def readRateTable(self) -> RateTable:
    """
    Raises:
        StoreError: rates.json is malformed.
    """
```

The bullet at `docstring-rules.md:54` changes the same way: `The docstring has a summary, and a Raises: section when
the function raises.` → `The docstring has a Raises: section when the function raises, and a summary unless the
Raises: section is all that a reader needs.`

### 8. Scope of a change

`repo/rules/intro.md`, the section **Scope of a change**. The new decisions are `R15-scope-intent` and
`R15-codebase-kind`.
The page sentences of `R13-repo-scope` stay.

- Now: `In a code repository, the rules cover the lines you changed. When you rewrite part of a page, the rules cover
  the section you changed. If the rest of the page is clearly written by an LLM, suggest cleaning the rest, and do
  not change the rest unasked. A page that a person wrote and you did not change is left as written, unless the user
  asks for the page to be checked. Run verify.py with --since, …`
- New:

> **Fit a change in one PR, and give the PR one intent.** (R15-scope-intent) Judge each code change by the intent of
> the PR. The size of the change isn't the test. A PR that reworks the billing clock gets the
> `BillingClock` class. A PR that fixes one late-fee bug in the same code doesn't. When the codebase is large, run
> `verify.py` with `--since`, as under **Verify** in `nar:<language>`, so the checks and the lists cover only the lines
> you changed. For a language without a Narrative skill, run the `verify.py` of `nar:core`.
>
> **Take the kind of codebase from the first signal on this list:** (R15-codebase-kind)
> 1. the user's words, such as `the codebase is AI-written`
> 2. `codebase = "generated"` or `codebase = "human"` under `[tool.narrative]` in the project's `pyproject.toml`
> 3. a PR to another project, which is a human codebase
> 4. one question to the user
>
> In a generated codebase, make each code change that a reviewer would ask for, in the scope the user
> asked for. In a human codebase, keep to the intent of the PR, and list in the report each code change that you left
> out.
>
> When you rewrite part of a page, the rules cover the section you changed. (R10-published-prose, R13-repo-scope) If
> the rest of the page is clearly written by an LLM, suggest cleaning the rest, and do not change the rest unasked. A
> page that a person wrote and you did not change is left as written, unless the user asks for the page to be
> checked.

### 9. Verify for a cleanup

The new sentence goes after the paragraph on `--since` in `lang/python/rules/verify.md`, and in `core/rules/intro.md`
for the languages of nar:core. Cites `R15-refactor-first`.

- New: `For a cleanup of comments, pass --cleanup. verify.py prints the code lines, the comment words and the
  docstring words of each changed file and of the change against HEAD, or against merge-base(HEAD, REF) with --since
  REF, and marks each total that grew. Put the line of the totals in the report.`

The list of review lists gets a sixth item: `each docstring summary line whose words are all in the name of the
function, the parameters or the first line of the body`.

### 10. The weaknesses of a proposal

The rule `R13-weaknesses` in `page/categories/proposal.md`. The new decision is `R15-weakness-reader`. The decision
comes from your correction of 2026-11-29 on the plan of this round. This rule goes through the steps of the
`new-narrative-rule` skill: a baseline of three fresh agents on the plan draft with the flagged entry, then a test run
with the new wording.

- Now: `Add a weaknesses section. Compare the approach with the alternatives the reader is looking at, such as the
  refund features of the shop's payment provider, so the reader sees the trade-offs.`
- New: `Add a weaknesses section for the decision-maker. Compare the approach with the alternatives the reader is
  looking at, such as the refund features of the shop's payment provider, so the reader sees the trade-offs. Write
  each weakness as a risk to the decision, with the evidence that the reader can check. Put a description of the
  design, such as the input of a tool or the steps of a person, in the section on the design: The refund form has a
  field for the order number goes in the section on the form, and A customer without the order number can't ask for
  a refund is a weakness.`

### 11. The new review list

The rule of the sixth review list of `verify.py` is in wordings 7 and 9. Wording 7 has the cut, and wording 9 names
the list.
This entry is here so that the count of review lists in **Prose review** of `nar:core` changes from five to six in
the same batch.

## Action orientation

You suggested one principle on what the reader does with the text. One candidate: **write each comment for the next
act of the reader of the comment, and cut a comment that doesn't change that act.** The reader of a comment is a
developer about to change the code below the comment, and the reader of a page is a decision-maker or an operator.

That principle covers these current rules, which an agent applies today as separate tests:
- the comment kinds: a Source fact and a Fence change what a developer does to the code, and a Decoding aid changes
  how the developer reads the code
- the restatement gate, `R11-callers`, the changelog item, and the constant-value item: each fact fails, because the
  fact doesn't change what the developer does next
- **Reader**, **Scope** and the section labels of `nar:page`: each rule is about the reader's action

The principle doesn't cover the sentence-form rules, such as the agent verbs, the free modifiers and the negation on
the verb. Those rules are about how a sentence parses.

I recommend that the skills stay as they are in this round. The loom trial is a test of the refactor step, and a
change of the comment kinds at the same time would mix two effects in one trial. In a follow-up round, I could put the
principle above the comment kinds as their reason, and measure the cut rate on the round10 corpus before and after.

## Weaknesses

- **Fit to loom.** The cleanup rules come from one AI-written codebase, so the loom trial is evidence for that
  codebase. A trial on a second codebase is a test on new
  code, when I label the codebase before the trial.
- **The examples are invented.** The billing examples aren't from a real cleanup. An agent can read the examples as
  the only kinds of code change.
- **The kind of codebase can be wrong.** A user who calls a mixed codebase AI-written gets refactors in the parts
  that a person wrote. The agent lists each code change in the report, so the user can review the parts.
- **Wording 10 was tested on one page only.** The baseline and the test run use the plan of this round.
