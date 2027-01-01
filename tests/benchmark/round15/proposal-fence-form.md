# Fence form

I recommend three changes to the comment rules. In the comment of a Fence, the agent writes what an obvious change of
the code breaks. The form is free, and the agent doesn't restate the code below in the comment. The item of **Never** on
far risks covers a value that only a hand edit or another program puts in the data. A ranking of groups in a docstring
becomes a list of bullets. In the loom run `triage-form`, 19 of 54 comments ended in a step after a fact, such as `bool
is a subclass of int. Reject bool too` above the check of `bool`. You flagged such comments as `<problem>. <Snippet
fix>`, a form that `could apply to basically everything in code`.

## Wordings

**What a change breaks** (`R15-fence-breaks`). To test a Fence, you name the change that a developer would make and what
the change breaks. The comment has the result of that test. In **Comment kinds** of `core/rules/comments.md`, the
sentence `Name the step the code takes because of the fact` and the examples of the Fence become:

> Write what the change breaks, and name the code that the change touches. Don't restate the code below the comment, and
> vary the form: a fixed form reads as a template on each Fence. (R10-fence-consequence, R15-fence-breaks)
> - `code can overflow` → `summing a year of invoice cents in int32 overflows`
> - `migrate before load. load reads the account_id column` → `load() fails on a database written before 2025-04-03
>   unless migrate() runs first`
> - `the API returns 200 with an error body for a bad key. Check the body too` → `a check of the status alone passes a
>   bad key, because the API returns 200 with an error body`

In **Sentence form** of `core/rules/comments.md`, the Fence item loses the step. The sentence `a Fence is the fact the
code depends on, then the step the code takes because of that fact` goes, and so does the example `the vendor rounds tax
per line. Round each line before the sum`. The rest of the item stays, and the example of `R10-fence-fact` loses the
step: `the endpoint drops the first request after idle time. Retry once` → `the endpoint drops the first request after
idle time`. The retry is the code below the comment.

In **Depth**, `When the reader needs the consequence or the action as well as the fact, write a second sentence` becomes
`When the reader needs a second fact, such as the consequence of the first fact, write a second sentence`. The example
of **Depth** in `lang/python/rules/comments-python.md` and `lang/java/rules/comments-java.md` loses the step:

> `The vendor API returns at most 100 rows per page, and doesn't return a total count. Keep requesting until a page
> comes back short.` → `The vendor API returns at most 100 rows per page, and doesn't return a total count. After a
> full last page, the next request returns an empty page.`

The Fence examples of the two language files lose the step: `bool subclasses Python int. Reject it too` →
`isinstance(value, int) accepts True and False`, and `isdigit() admits non-ASCII digits such as '²'. Check isascii()
too` → `isdigit() alone admits non-ASCII digits such as '²'`. The Java example of `Character.isDigit()` changes the
same way. The full example of the `X would` form opens with a restatement: `Here read_bytes() is used. The alternative,
read_text(), would turn \r\n and \r into \n, even inside a quoted CSV field.` The example becomes `read_text() would
turn \r\n and \r into \n, even inside a quoted CSV field`. The comment stays above `csv_bytes = csv_path.read_bytes()`,
and the Java example changes the same way. In **Sentence form**, the example of `R10-nominal-chain` has the sentence
that this proposal retires: `Name the step the code takes because of the fact`. The example becomes `Say what the fact
requires of the code` → `Write what the change breaks`.

**A value from outside the program** (`R15-outside-value`). The item of **Never** on far risks becomes:

> - risks far outside the task's scale, and decisions too inconsequential for a later reader to reconsider. A value that
>   only a hand edit or another program puts in the data, and that isn't in the documentation, is such a risk, as is a
>   defect without a cost to the user: `a hand-edited invoices.csv can have a negative amount` above the check of the
>   amount, when the program writes invoices.csv (R10-Q13, R10-rating, R15-outside-value)

The code that checks the value stays. The rule covers the comment only.

**A ranking as bullets** (`R15-ranking-bullets`). After `State an ordering as its sort key` in
`lang/python/rules/docstring-rules.md` and `lang/java/rules/javadoc-rules.md`:

> - **List a ranking of three or more groups as bullets.** The bullets are in rank order. A sort by the fields of a
>   record stays a sort key. `Rank the open invoices, then the disputed invoices, then the paid invoices` → three
>   bullets. (R15-ranking-bullets)

## Test

I recommend one loom run, scored against `triage-form`: the share of comments that end in a step after a fact, the
comment words, and the refactors of the blind grade.

## Weaknesses

- **A free form is harder to check.** I find a step after a fact with a list of verbs, and a comment without the change
  and the defect doesn't have a word to search for. A reader of the comment judges each Fence.
- **A value is rare by the documentation.** When an edit of the data files by hand is in the documentation of a program,
  a Fence for a hand-edited value stays. When the edit isn't in the documentation, the same Fence goes.
- **Your end state has the form too.** 9 of the 25 comments of the end state end in a step, so the comment words of the
  end state are a weaker mark for this test.

---

## Evidence

I counted the comments of `loom/` whose last sentence is a short command after a fact, such as `Reject bool too`. The
count matches a list of verbs, so the count is rough.

| Tree | Comments | With a step after a fact |
|---|---:|---:|
| base of loom | 109 | 8 |
| end state | 25 | 9 |
| `keep-bar` | 41 | 15 |
| `dead-code` | 55 | 11 |
| `triage-form` | 54 | 19 |

Each fixed form of a Fence turned into a template. In round 10, 61% of the comments that the cleanups added or changed
opened with `without` or had `would`, and `R10-fence-fact` limited the form. The step of `R10-fence-consequence` came
next, and about a third of the comments of the last loom runs end in a step. The rules ask for the step in three places:
the Fence of **Comment kinds**, the Fence of **Sentence form** (`R10-fence-form`), and **Depth**.
