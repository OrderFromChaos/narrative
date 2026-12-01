# Cleanup keep test

I recommend a change to the judge step of **Cleaning up comments**, a `Raises:` section on each function that raises
with a wider `NAR004`, and one loom run to test the batch. You guided the cleanup of loom with the triage brief, and the
result is the end state. In the loom run `hunt-list` of 2026-11-30, the agent left 1,252 more comment and docstring
words than the end state. Most of the extra words pass a keep test of the current rules, and fail the test of the triage
brief. Since 2026-11-30, the branch has a third change that you asked for: code in the review lists.

## Wordings

**A triage file with the place of each fact** (`R15-fact-elsewhere`, `R15-triage-file`). Step 2 of **Cleaning up
comments** in `core/rules/writing-a-comment.md` becomes:

> **Judge each fact in a triage file.** Before you change the wording of a comment, write one line for each fact of each
> comment and docstring that is left. Write the lines in a file outside the repository. Each line has the file and the
> line, `cut` or `keep`, and the reason. (R15-triage-file)
>
> For a cut, name the place where a reader of the code gets the fact: the name of a function, a class or a field, a
> type, the code on the next lines, a comment or a docstring at another place that you keep, or the language. Or name
> the item of **Never** that the fact falls under. (R15-fact-elsewhere) `amount_cents: int  # never negative`, where
> `parseCreditNote()` rejects a negative amount → `cut: parseCreditNote() rejects a negative amount`.
>
> For a keep, name the kind of **Comment kinds** or the item of the docstring rules that the fact passes, and state the
> fact in a few words.
>
> Keep a fact only when you can't state the fact in code, and the fact passes a kind of **Comment kinds**. A true fact
> can still go.

**`Raises:` on each function that raises** (`R15-raises-always`, reversed by the user after the run `keep-bar`). You decided on 2026-11-30 that a function that raises
always has a `Raises:` section, because the exception is part of the contract for each caller. The `Raises:` item of
`lang/python/rules/docstring-rules.md` becomes:

> **Each function that raises has a docstring with a `Raises:` section, private or public, and a summary unless the
> `Raises:` section is all that a reader needs.** An exception is the one part of a contract absent from every
> annotation. A function of one statement doesn't have a docstring (NAR023). (R8-D28-resolved, R15-raises-always)

Today, a docstring without a `Raises:` section on a function that raises is a `NAR004` finding, and a function without a
docstring isn't. In the wider `NAR004`, a function without a docstring is a finding too, unless the body of the function
is one statement. `NAR023` flags a docstring on a function of one statement.

## Code in the review lists

In the list of declarations and in the list of refactor candidates, each entry has up to five lines of code below the
entry. Below a function, the lines are the body under the docstring. Below a class, the lines are the places with the
name of the class, such as a `raise`. Below a field, the calls of the class with the field come first, then the `match`
patterns of the class, then the reads of the attribute. In the heading of each list, the question is where a reader of
the code gets the fact, and the agent opens the file when the lines don't settle the question. On the copy of
`hunt-list`:

```
loom/vocabulary.py:134: days: frozenset[Weekday]  # never empty (with a comment)
    store.py:463: return WeekdayCadence(days=days)
    recurring_routes.py:99: return IntervalCadence(every_days=every_days) if every_days is not None else WeekdayCadence(days=days)
    cadence.py:27: case WeekdayCadence(days=days):
```

The check of an empty set is on the lines above `store.py:463`, so the agent has to open `store.py` to find the check.

## Decisions

**The wider `NAR004`.** I recommend the wider check. The end state has 54 functions that raise without a docstring. 28
of the functions are private, and `hunt-list` has 41 such functions. At about 10 words for each `Raises:` section, the
rule adds about 500 words to the end state, so the 2,895 words of the end state stop being the mark of a loom run.
`NAR004` sees a `raise` statement in the function, and doesn't see an exception from a function that the function
calls.

**The test.** I recommend one loom run with the batch. I score the run against `hunt-list` for each kind of
comment:

| Change | Kinds of comment | Words over the end state |
|---|---|---:|
| a triage file with the place of each fact | function docstrings, field comments, exception docstrings, tests | 1,147 |
| `Raises:` on each function that raises | `Raises:` sections | 288 |

The kinds overlap, so the rows don't add up to 1,252. The agent of `hunt-list` also added or lengthened comments and
docstrings by 802 words. Step 3 of **Cleaning up comments** already rules out a new fact in a rewrite, and I count the
802 words again in the test. I check with a blind grade of the refactors whether a stricter
judge step costs refactors. `hunt-list` made 5 of the 11 refactors of the end state.

## Weaknesses

- **A pass on loom is evidence for loom only.** The triage brief was written for loom. A loom run is a test of
  whether the rules match the brief, and a run on a third codebase is a test of the rules.
- **A cut fact can depend on another docstring.** A fact in another docstring is a reason to cut. When a later change
  cuts the other docstring, a reader loses the fact.
- **The fact can be outside the five lines.** A comment can be about code 30 lines away, or about a check above the
  line of a call. The check of `store.py` is above line 463. The agent then opens the file. A better search than five
  lines is a later change to `checks.py`.
- **The lists get longer.** The list of declarations of `hunt-list` has 122 entries, and the code below the entries
  is 413 lines.
- **A separate skill for the triage brief is the alternative.** When the brief is a separate skill, the current rules
  stay for a new comment, and an agent loads the brief only for a cleanup. Two skills for one kind of comment can drift
  apart.

---

## Evidence

**Words over the end state by kind.** I paired each comment and docstring of `hunt-list` with the same place in the end
state. The triage files of the end state have one row for each fact, and the reason for each cut is from the files:

| Kind | Words | Reason for the cut in the triage |
|---|---:|---|
| function docstrings | 613 | the code of the function, or a docstring at another place |
| module docstrings | 459 | each fact of the body has a separate verdict, and the summary stays for NAR009 |
| inline comments | 405 | different for each comment |
| test docstrings and comments | 300 | the name of the test and the asserts |
| `Raises:` sections | 288 | `private, parseConfig() Raises:` |
| field comments | 140 | `guarantee of another module`, `the name ChildIndex, the type` |
| exception docstrings | 94 | `the name`, `the raise sites`, `Body becomes pass` |

The words add up to more than 1,252, because the end state has words at places that `hunt-list` cut or renamed. The
agent of `hunt-list` added a third of the extra words: 34 comments and docstrings at places without one in the base
have 503 words, and 40 others grew by 299 words.

**The review lists.** In `hunt-list`, an entry of a review list didn't have code. The list of declarations had
`loom/vocabulary.py:134: days: frozenset[Weekday]  # never empty (with a comment)`, and neither list had the check in
`store._readCadence()`. Four of the five subagents for the comments read the lists last, and didn't read code after the
first read of the lists. In the end state, the triage agent named the other function in the reason for the cut: `the
set isn't empty: store._readCadence() (guarantee of another module)`.
