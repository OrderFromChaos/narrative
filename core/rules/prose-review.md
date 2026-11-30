### Prose review

**Fix every finding of `verify.py` first. Then read the review lists in the file named on the last
line of the output, plus every error message and `--help` string.** You rewrite sentences when you
fix findings, so read the lists from the run after the fixes. The first list has every sentence of every comment and
docstring in the code, and every sentence of each named page. The second has each subject that
cannot act, paired with the subject's verb, for every verb that is neither a `NAR017` finding nor
an operation of code. A verb such as `reads` or `runs` is an operation of code only with a direct
object and code as the verb's subject: `PlanLoader reads the plan file` is one, and `the spec reads` isn't. A name in
a javadoc `{@link}`, `{@linkplain}` or `{@code}` tag isn't code for this test, and the second list has the pair with the
bare name. Read the sentence with the bare name: `{@link #depot} and {@link #route} take the last part of a stop id`
reads as `depot and route take the last part of a stop id`. A reader of the bare sentence can't tell the argument or the
result of a call. Write the call and the result: `route("north.12")` returns `"12"`. (R14-bare-name) The
third has every sentence with `it`, `its`, or a standalone `that`, each after the sentence before. The fourth has every
sentence with a free modifier: write the phrase as a clause or a separate sentence, or cut the phrase
(R12-no-free-modifier). The fifth list has each docstring, javadoc, and member comment, and each function over 20 body lines (`NAR116`). In
Python, the sixth list has each docstring summary line whose words are all in the name of the function, the parameters
or the first line of the body, and the seventh list has each comment on a class field, each sentence at two or
more places, and each function body with the shape of another body. For each entry of the seventh list, name the code
change that makes the comment unnecessary or the code simpler, such as a name, a type, a shared function or a
constant. Take these steps for each
sentence. (R10-prose-inventory, R10-closing-review, R11-pronoun-list,
R11-literal-review)

1. Name the subject and the verb. Can that subject perform that verb? Most pairs are in the second
   list. A subject that is misread in the parse is not in the list. If the subject can't perform the verb, name the person or the program that does the act. The details are in the `NAR017` rule of **Comments**.
2. For each noun phrase, name the variable, function, file, or value that the phrase refers to. If
   you can't name one, or you can name two, rewrite. Check each descriptive word of the phrase by **A descriptive word
   in a term is a claim**. For each pronoun in the third list, name the noun the pronoun stands for.
   If that noun is in another sentence, repeat the noun. (R10-stand-in)
3. List the code paths that reach the line, such as each branch, each caller, and each failure. Check the claim
   on every path. A missing log entry is not proof that the event never happened. Before you write a
   claim such as `the log doesn't have a stop event, so the server didn't stop`, check that the code logs a
   stop event on every path where the server can stop. (R11-absence-proof)
4. Test the sentence against **Sentence form**, and the comment against the restatement gate.

For `an expired item is removed on lookup`:
- `an expired item` is an `Item` whose `deadline` has passed. `lookup` is `getItem()`.
- Two paths remove an expired item: `getItem()`, and `dropExpired()` before an eviction. The
  comment covers only `getItem()`.
- The rewrite: `an expired item is removed on lookup, or before any eviction`.

Change a sentence from a review list only when the sentence fails a step of **Prose review**, or when a code change
makes the comment unnecessary. (R15-refactor-first) When
the subject can do the verb in the domain's sense, such as a row that gets the default currency, leave the sentence unchanged.
(R11-review-question)

Fix every finding and answer every list entry from one run, then run `verify.py` once more. Do not
run `verify.py` after each single fix. (R11-batch-runs)

**When you ask the user to choose in a report, show the text of each option before and after the
change.** When the report has only an id such as `B3`, or a path to a file, the user can't compare the
options.
(R11-options-inline)

