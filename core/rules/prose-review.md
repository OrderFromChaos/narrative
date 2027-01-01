### Prose review

**Fix each finding of `verify.py` first. Then open the file of review lists named on the last
line of the output.** Review each error message and each `--help` string of the change as a
sentence of the sentence list. Take this action on the entries of each list (R10-prose-inventory,
R10-closing-review, R11-pronoun-list, R11-literal-review):
- For each sentence of the sentence list, take the steps below.
- For each pair of a subject and a verb, take step 1.
- For each sentence with a pronoun, take step 2.
- For each sentence with a free modifier, write the phrase as a clause or a separate sentence, or
  cut the phrase (R12-no-free-modifier).
- For each entry of the `NAR116` list, name the place where a reader of the code gets the fact of
  the docstring or the comment, or the kind of **Comment kinds** that the fact passes. For a
  function without a docstring, check that a reader learns what the function does from the name
  and the comments of the body.
- In Python, for each docstring summary line of the summary list, name what a reader learns from
  the summary and not from the code. Cut a summary line without such a fact.
- For each entry of the list of refactor candidates, name the code change that makes the comment
  unnecessary or the code simpler, such as a name, a type, a shared function, or a constant.

  The list has these entries:
  - each comment on a field, with up to 5 lines of the code that use the field
  - each sentence of 5 or more words at two or more places in the comments and docstrings, except in a docstring
    section such as `Args:` or a block tag of a doc comment such as `@param`
  - each function body of 3 or more top-level statements that matches another body after `verify.py` blanks each
    literal and each name, except a name after `.`

  In Verilog and CSS, the list has only the sentences at two or more places.

Check a sentence with a javadoc `{@link}`, `{@linkplain}`, or `{@code}` tag with the bare name in place of each tag.
When a reader of the bare sentence can't tell the argument or the result of a call, write the call and the result:
`{@link #route} takes the last part of a stop id` becomes `route takes the last part of a stop id`, and the rewrite is
`` `route("north.12")` returns `"12"` ``. (R14-bare-name)

Take these steps for each sentence of the sentence list.

1. Name the subject and verb. Can that subject perform that verb? Most pairs are in the list of
   pairs. When `agentverbs.py` takes the wrong word for the subject, the list doesn't have the pair,
   so take this step on each sentence. If the subject can't perform the verb, name the
   person or program that does the act. Details are in the `NAR017` rule of **Comments**.
2. For each noun phrase, name the variable, function, file, or value that the phrase refers to. If
   you can't name one, or you can name two, rewrite. Check each descriptive word of the phrase by
   **A descriptive word in a term is a claim**. For each pronoun, name the noun the pronoun stands
   for. If that noun is in another sentence, repeat the noun. For `its` or `their`, take R16-pronoun-cut of
   **Sentence form** first. (R10-stand-in)
3. For a sentence of a comment or a docstring, list the code paths that reach the line, such as
   each branch, each caller, and each failure. Check the claim on each path. Cut a claim that is
   false on a path, and leave the paths to the code. For a sentence of a page, check the claim
   against the data, the run, or the document that the claim comes from. A missing log entry is not
   proof that the event never happened. Before you write a claim such as `the log doesn't have a
   stop event, so the server didn't stop`, check that the code logs a stop event on each path where
   the server can stop. (R11-absence-proof)
4. Test the sentence against **Sentence form**. Cut the comment when a smart reader gets the
   content of the comment from the code below the comment (R10-restatement-gate in **Comments**).

For `returns the cached copy` on `fetchReport()`:
- `the cached copy` is the value of `reportCache` for the report id.
- Two paths return a report: a hit in `reportCache`, and a download after a miss. The claim is
  false on the download path.
- Cut the sentence.

Change a sentence from a review list only when the sentence fails a step of **Prose review**, or
when a code change makes the comment unnecessary. (R15-refactor-first) When the subject can do the
verb in the domain's sense, such as a row that gets the default currency, leave the sentence
unchanged. (R11-review-question)

Fix each finding and judge each entry of the review lists of one run, then run `verify.py` once
more. (R11-batch-runs)

**When you ask the user to choose in a report, show the text of each option before and after the
change.** When the report has only an id such as `B3`, or a path to a file, the user can't compare
the options. (R11-options-inline)

**Before you show the user a text as a proposal, check the text with `verify.py`.** (R15-lint-proposals) Write the text
to a file outside the repository, and run the `verify.py` of the skill that covers the text. Fix each finding that is a
fault, and name each false finding beside the text.
