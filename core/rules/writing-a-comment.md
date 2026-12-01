### Writing a comment

Take these steps in order before writing or rewording a comment. The kinds, **Never** list,
**Depth** and **Sentence form** are in **Comments**.

1. **Rename first.** If the information fits in a name or a type, rename, and don't write a comment:
   `ByteCount` as the type of `overQuota`, `totalCents`, `rollingMeanSignedError`. (R10-Q25,
   R10-Q27, R10-Q16)
2. **Guarantee it in code.** Establish a cheap precondition, such as sorted input, upstream in the
   call flow. Don't establish the precondition in the function that depends on the precondition.
   Don't write a comment. An index lookup doesn't sort its input. If a code change removes a trap,
   make the change, and don't write a comment. If explaining how the code works takes more than one
   plain clause, rewrite the code instead. Name the step, or use the obvious construct. A `dict`
   filled with `setdefault()` and sliced by insertion order becomes an explicit loop that counts
   periods. (R10-Q19, R10-footgun, R10-hard-comment)
3. **Match a kind.** Write a comment only if it is one of the four **Comment kinds**, passes that
   kind's test, and is not under **Never**. Deleting is a valid outcome of a rewrite when the content
   fails the test. When only the wording breaks a rule, rewrite the wording and keep the content:
   `without the lock, two writers interleave their lines` → `two writers can interleave lines in
   the log. The lock serializes them`. (R10-keep-content)
4. **Set depth and sentence form** by **Depth** and **Sentence form**.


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

   When you can't tell from the code, the documentation or the tests which behaviour is right, ask the user in the
   report, and leave the change out until the user decides. (R15-clear-behaviour) Make each other change, and list each
   change of behaviour in the report.
2. **Judge each fact in a triage file.** Before you change the wording of a comment, write one line for each fact of
   each comment and docstring that is left. Write the lines in a file outside the repository. Separate the fields of a
   line with a tab: the file and the line, `cut` or `keep`, the reason, and the fact. Pass each triage file to
   `verify.py --cleanup` with `--triage`. (R15-triage-file, R15-triage-form)
   - For a cut, name the place where a reader of the code gets the fact: the name of a function, a class or a field in
     backticks, `the name`, `the type`, `the next lines`, a comment or a docstring at another place that you keep, or
     `the language`. Or name the item of **Never** that the fact falls under. (R15-fact-elsewhere)
     `amount_cents: int  # never negative`, where `parseCreditNote()` rejects a negative amount → the reason
     `` `parseCreditNote()` rejects a negative amount ``.
   - For a keep, start the reason with the kind that the fact passes: `Source`, `Fence`, `Decoding aid` or `Marker`
     of **Comment kinds**, `ordering`, `unit`, `nullability`, `provenance`, `failure case`, `sample`, `outside
     constraint` or `caller guarantee` of the docstring rules, `Raises`, or the `module summary` or the `usage example`
     of NAR009.

   Keep a fact only when you can't state the fact in code, and the fact passes a kind of **Comment kinds**. A true fact
   can still go.
3. **Reword.** Rewrite each comment that stays from the facts that passed step 2, by **Writing a comment**. A wording
   fix doesn't bring in a new fact or a qualifier.
4. **Measure.** Run `verify.py --cleanup`. `verify.py` prints the code lines, the comment words and the docstring words
   of each changed file against the snapshot of the session, and the net LOC and the net word count of the change.
5. **Report.** In the report, put the line of `--cleanup`, each code change, and each fix that waits for the user's
   approval. When you left a code change out because of the scope, write one sentence with the scope and the reason,
   and a bullet for each change left out: `This PR fixes only the late-fee bug, because the maintainers asked for small
   PRs, and these changes would make the billing module simpler:`

**Read the net LOC as a question about the design of the change.** (R15-refactor-first, R15-net-loc) The net LOC is the
change of the code lines against the snapshot of the session, and the net word count is the change of the comment words and the docstring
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

### Cleaning up a codebase

**To clean up the comments of a whole codebase, hunt for refactors and build a check of behaviour before you change a
comment.** (R15-codebase-cleanup)

1. **Hunt.** Give two subagents with a fresh context the scope and the question of the author of Narrative: `[are
   there] situations where comments are used as a mitigation measure to avoid doing a code refactor?` Each subagent
   reads every file, and returns a ranked list of refactors with the files, the comments that each refactor makes
   unnecessary, and the net LOC. Merge the two lists. Before the hunt, run `verify.py --cleanup` on the base, and give
   each subagent review list 7 of the run, even when a check of the run fails.
2. **Build a check of behaviour.** Before the first refactor, run each entry point of the program on a copy of real
   data, at the base and after each batch of changes, and compare the outputs. In a billing program, run each report
   command and each export on a copy of the invoice data. Each difference is a change you meant, or a defect.
3. **Make the refactors of the list in one tree.** Write the merged list in the report, with each refactor made or left
   out. Leave out a refactor only when you find a reason against the refactor during the work, and give the reason in
   the report. A change of an output, such as an error message or a status code, isn't a reason. Make the refactor,
   and list the change of behaviour. (R15-clear-behaviour)
4. **Take step 1 of Cleaning up comments over the whole scope with one agent**, then split steps 2 to 5 across
   subagents by file.
5. **Judge each change that a subagent left out again.** Read each review list of the last `verify.py` run, and
   measure with `--cleanup`.

**Leave a change out for compatibility only when you can name the reader that the change breaks.**
(R15-name-reader) A reader in the same repository, such as the script of a page or a data file of the project, changes
in the same diff. A reader outside the change, such as stored data that only a fresh download can rebuild, or a client
in another repository, keeps the form of the base:
- `amt` → `amount_cents` in invoice.json changes the report page and the sample invoices of the repository too
- the same rename leaves the key of the invoice archives on each customer's disk, which the program reads back

**In a cleanup, cut dead code, and list each cut in the report.** (R15-dead-code) Dead code is a function, a class, a
route, a field or a config key that nothing in the repository uses. A use is a call, a post to a route from a page or a
script of the repository, an entry point, a call by name from a framework, or a lookup of a name at run time. A call
from a test isn't a use. Cut the test with the dead code. Keep dead code that a client or stored data outside the
repository uses only when you can name the client or the data (R15-name-reader). When a config file outside the
repository can have a key that you cut, make the loader accept the key. Dead code that an open issue or a plan in the
repository names is a question for the user. A cut of other dead code isn't a question (R15-clear-behaviour).
- `refundLegacyInvoice()`, the `/refunds/legacy` route of the function, and `test_refund_legacy.py`, where a page or a
  script of the repository doesn't post to the route → cut the three
- `do_GET()` on a subclass of `BaseHTTPRequestHandler`, without a call in the repository → keep: a call by name from
  `http.server` is a use
