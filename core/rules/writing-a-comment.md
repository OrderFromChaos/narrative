### Writing a comment

Take these steps in order before writing or rewording a comment. The kinds, the **Never** list,
**Depth** and **Sentence form** are in **Comments**.

1. **Rename first.** If the information fits in a name or a type, rename, and don't write a comment:
   `ByteCount` as the type of `overQuota`, `totalCents`, `rollingMeanSignedError`. (R10-Q25, R10-Q27, R10-Q16)
2. **Guarantee it in code.** Establish a cheap precondition, such as sorted input, upstream in the
   call flow. Don't establish the precondition in the function that depends on the
   precondition. Don't
   write a comment. An index lookup doesn't sort its input. If a code change removes a trap, make the
   change, and don't write a comment. If explaining how the code works takes more than one plain clause, rewrite the code
   instead. Name the step, or use the obvious construct. A `dict` filled with `setdefault()` and
   sliced by insertion order becomes an explicit loop that counts periods. (R10-Q19, R10-footgun,
   R10-hard-comment)
3. **Match a kind.** Write a comment only if it is one of the four **Comment kinds**, passes that
   kind's test, and is not under **Never**. Deleting is a valid outcome of a rewrite when the content
   fails the test. When only the wording breaks a rule, rewrite the wording and keep the content:
   `without the lock, two writers interleave their lines` → `two writers can interleave lines in
   the log. The lock serializes them`. (R10-keep-content)
4. **Set the depth and sentence form** by **Depth** and **Sentence form**.


### Cleaning up comments

**To clean up comments, make each code change first, then judge each comment that is left, then fix the wording.**
(R15-refactor-first) A cleanup is a pass over the comments and docstrings that exist, such as a request to clean up the
comments of a module. Take these steps in order for each comment and docstring in the scope of the change. The scope is
under **Scope of a change** in `nar:repo`.

1. **Change the code.** Read the comment beside the code below the comment, and name the code change that makes the
   comment unnecessary: a rename, a type or an enum, a class, a shared function, an exception class, a parse at the
   boundary, or a fix of the defect named in the comment. Write each name in a notes file outside the repository, make
   the changes, and run the tests.
   - A docstring of three sentences on the two rhythms of a billing clock → a `BillingClock` class with a `Rhythm`
     enum, and no docstring
   - `credit_for: InvoiceId  # the invoice that this credit note was issued for` → `credits_invoice: InvoiceId`

   When the fix of a defect changes what the program does, ask the user in the report, and make the fix only after the
   user approves the fix.
2. **Judge.** Read each comment that is left beside the code again. Keep a fact only when you can't state the fact in
   code, and the fact passes a kind of **Comment kinds**. A true fact can still go.
3. **Reword.** Rewrite each comment that stays from the facts that passed step 2, by **Writing a comment**. A wording
   fix doesn't bring in a new fact or a qualifier.
4. **Measure.** Run `verify.py --cleanup`. `verify.py` prints the code lines, the comment words and the docstring words
   of each changed file against the base, and the net LOC and the net word count of the change.
5. **Report.** In the report, put the line of `--cleanup`, each code change, and each fix that waits for the user's
   approval. When you left a code change out because of the scope, write one sentence with the scope and the reason,
   and a bullet for each change left out: `This PR fixes only the late-fee bug, because the maintainers asked for small
   PRs, and these changes would make the billing module simpler:`

**Read the net LOC as a question about the design of the change.** (R15-refactor-first, R15-net-loc) The net LOC is the
change of the code lines against the base, and the net word count is the change of the comment words and the docstring
words. The author of Narrative wrote: `in 95% of cases, if a major refactor leads to more LOC, something is seriously
wrong`, and `a professional programmer often is responsible for negative lines of code (when they clean up ridiculous
and inelegant code that previous teams added)`. The goal of a cleanup is code whose reviewers say `wow` for elegance and
ease of understanding. When the net LOC or the net word count is above zero, ask whether a reviewer would call the code
simpler than at the base, and whether a larger change, such as a shared function or a type, would make the code simpler
still. Make that change when you find one. When the net LOC or the net word count stays above zero, give the reason for
the positive number in the report. In the cleanup of an AI-written task planner, agents that kept each true fact grew the comment
words 40% and the docstring words 22%. In the cleanup that changed the code, the comment words fell 55%, the docstring
words 66% and the code lines 0.3%.

**NEVER change code only to lower the net LOC.** (R15-net-loc) A change for the number alone is REWARD HACKING. The net
LOC goes down, and the code is harder to read, for example when a named helper function is inlined or a loop is packed
into a comprehension.

**Make the code changes of step 1 over the whole scope before you split the work.** (R15-refactor-before-split) A code
change, such as a rename, a new type or a shared function, often changes several files. Take step 1 with one agent,
over each file in the scope, and run the tests. Then you may split steps 2 to 5 across subagents. A subagent with a
list of files can't make a change outside the list:
- `credit_for` → `credits_invoice` changes `invoices.py`, `credit_notes.py` and `export.py`
- a `RefundError` split from `BillingError` changes the module of the errors and each `except BillingError`
