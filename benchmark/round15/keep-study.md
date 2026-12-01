# Keep bar

In the loom run `hunt-list`, the agent left 1,252 more comment and docstring words than the hand-guided end state. Most
of the extra words pass a keep test of the current rules, and fail the test of the triage brief that made the end
state. The brief is `procedures/2026-11-29-triage-brief.md` in the loom fixture. The triage files of the brief have
863 rows. Each row has one fact, the verdict and the reason.

## Extra words by kind

I paired each comment and docstring of the run with the same place in the end state, and looked up the reason for the
cut in the triage files.

| Kind | Places | Words over the end state | Reason for the cut in the triage | Kept by the run |
|---|---:|---:|---|---|
| function docstrings | 25 | 613 | the code of the function, or a docstring elsewhere | `List the unfinished goals that don't have an open task.` on `listStarvingGoals()` |
| module docstrings | 23 | 459 | the summary stays for NAR009, and each fact of the body gets a separate verdict | the summary of `deadlines_page.py` with the table and the banner of the page |
| inline comments | 24 | 405 | different for each comment | `json.JSONDecodeError is a ValueError` in `store.py` |
| test docstrings and comments | 23 | 300 | the name of the test and the asserts | the four asserts of `testPlacementInvariantsHold()` in words |
| `Raises:` sections | 17 | 288 | `private, parseConfig() Raises:` | `StoreError: the file is unreadable.` on `_loadJsonl()` |
| field comments | 12 | 140 | `guarantee of another module`, `the name ChildIndex, the type` | `days: frozenset[Weekday]  # never empty` |
| exception docstrings | 7 | 94 | `the name`, `the raise sites`, `Body becomes pass` | `A recurring template with the requested id doesn't exist.` on `TemplateNotFoundError` |

The words of the table add up to more than 1,252, because the end state has words at places that the run cut or
renamed. The pairing counts a renamed function as a new place.

The run added a third of the extra words. The run has 34 comments and docstrings at places without one in the base, and
these have 503 words over the end state. 40 others grew against the base by 299 words.

## Differences in the procedure

Four parts of the triage brief aren't in the rules of this round:

1. **The place where the reader gets the fact.** In the brief, the agent names the place in the reason for each cut: the
   name of the function, a type, the code on the next lines, a docstring elsewhere, or the language. By
   `R10-restatement-gate`, an agent cuts a comment that a reader gets from the code below the comment. A fact in another
   function or another module passes that test. `never empty` passes, and the triage cuts the comment as a guarantee of
   `store._readCadence()`. This difference covers the function docstrings, the field comments, the exception
   docstrings and the tests.
2. **A triage file before the first edit.** The brief has one line for each fact. The line has the verdict and the
   reason. For a keep, the agent names the kind and the fact. Step 2 of **Cleaning up comments** has a test like the
   brief, and doesn't have the written line.
3. **A change of wording only for a rule.** By the brief, a sentence that passes the rules stays word for word, the
   shorter fix wins, and the pass doesn't add a comment or a docstring, except a `Raises:` entry that NAR004 requires.
   By `R11-rewrite-from-code`, an agent rewrites each comment that stays, and by `R10-case-coverage`, an agent adds
   each missed case to a claim. The subagents of the run rewrote the module docstrings. They moved facts out of
   docstrings into new comments, and added `serveForever() replaces both placeholder values`.
4. **`Raises:` on a public function.** By the brief, the docstring of a public function that raises has a summary
   and a `Raises:` section. The triage cuts the section of a private function when the public caller has the entry.
   `nar:python` says `The docstring has a Raises: section when the function raises`, and the rule is for each
   function. The agent of the run kept the sections of private functions, and cut the sections of the 21 route
   handlers, which the end state keeps.

The brief also has `Expect most docstring bodies and many one-line comments to go`. I leave that sentence out of the
candidates, because an expected total can lead to a cut made only to move the count.

## Candidates

I recommend one batch with the four differences: you approve the four wordings, and I test them in one loom run
against `hunt-list`. Difference 1 covers the most words. Difference 3 changes `R11-rewrite-from-code` and `R10-case-coverage`.
Both rules are for each comment, so the wording of difference 3 limits the change to a cleanup.

## Weaknesses

- **One run.** The kinds and the counts come from `hunt-list` alone. The arms `codebase` and `full` have the same total
  within 700 words, and I didn't pair them.
- **Loom shaped the brief.** The brief was written for loom, so a loom run with the four differences tests the copy
  of the brief into the rules, and a third codebase tests the rules.
- **A docstring elsewhere can change.** By difference 1, a fact in another docstring is a reason to cut. When the
  other docstring goes, the fact goes with the docstring.
