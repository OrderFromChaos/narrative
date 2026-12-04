### Writing a comment

Take these steps in order before writing or rewording a comment. **Comment kinds**, **Never**,
**Depth**, and **Sentence form** are in **Comments**.

1. **Rename first.** If the information of the comment fits in a name or a type, rename, and don't write a
   comment (R10-Q25, R10-Q27, R10-Q16):
   - `distance: float  # in meters` → `distance: Meters`
   - `total  # in cents` → `totalCents`
   - `delay  # seconds between retries` → `retryDelaySeconds`
2. **Guarantee the precondition in code.** Establish a cheap precondition, such as sorted input,
   upstream in the call flow. Don't establish the precondition in the function that depends on the
   precondition. Don't write a comment. For example, sort the input of a binary search before the
   call. If a code change removes a trap, such as a call in the wrong order, make the change, and
   don't write a comment. When explaining how a step of the code works takes more than one plain
   clause, extract the step into a function with a name, or use the standard construct of the
   language, and don't write the comment: a loop that adds 1 to `counts.get(word, 0)` for each word
   becomes `Counter(words)`. (R10-Q19, R10-footgun, R10-hard-comment)
3. **Match a kind.** Write a comment only if it is one of the four **Comment kinds**, passes that
   kind's test, and is not under **Never**. Deleting is a valid outcome of a rewrite when the content
   fails the test. When only the wording breaks a rule, rewrite the wording and keep the content:
   `without the lock, two writers interleave their lines` → `two writers can interleave lines in
   the log`. (R10-keep-content)
4. **Set depth and sentence form** by **Depth** and **Sentence form**.


### Cleaning up comments

**To clean up comments, make each code change first, then judge each comment that is left, then fix the wording.**
(R15-refactor-first) A cleanup is a pass over the comments and docstrings that exist, such as a request to clean up the
comments of a module. Take these steps in order for each comment and docstring in the scope of the change. The scope is
under **Scope of a change** in `nar:repo`.

1. **Change the code.** For each comment, name the code change that makes the comment unnecessary, when one exists:
   - a rename
   - a type or an enum
   - a class
   - a shared function
   - an exception class
   - a parse of the input where the input enters the program
   - a fix of the defect that the comment names

   List each code change, with the file and the line of the comment, in a notes file outside the repository, for the
   report of step 5. Make the changes, and run the tests.
   - A docstring of three sentences on the two rhythms of a billing clock → a `BillingClock` class with a `Rhythm`
     enum, and no docstring
   - `credit_for: InvoiceId  # the invoice that this credit note was issued for` → `credits_invoice: InvoiceId`

   When you can't tell from the code, the documentation, or the tests which behaviour is right, ask the user in the
   report, and leave the change out until the user decides. (R15-clear-behaviour) Make the remaining changes, and list
   each change of behaviour in the report.
2. **Judge each fact in a triage file.** Before you change the wording of a comment, write one line for each fact of
   each comment and docstring that is left. Write the lines in a file outside the repository. Write the fields of a
   line in this order, with a tab between two fields:
   - the file and the line
   - `cut` or `keep`
   - the reason
   - the fact

   Pass each triage file to `verify.py --cleanup` with `--triage`. (R15-triage-file, R15-triage-form)
   - For a cut, name the place where a reader of the code gets the fact: the name of a function, a class or a field in
     backticks, `the name`, `the type`, `the next lines`, a comment or a docstring at another place that you keep, or
     `the language`. Or name the item of **Never** that the fact falls under. (R15-fact-elsewhere)
     `amount_cents: int  # never negative`, where `parseCreditNote()` rejects a negative amount → the reason
     `` `parseCreditNote()` rejects a negative amount ``.
   - For a keep, start the reason with the name of the test that the fact passes:
     - a kind of **Comment kinds**: `Source`, `Fence`, `Decoding aid`, or `Marker`
     - a fact for a docstring body, from the docstring rules of `nar:<language>`: `ordering`, `unit`,
       `nullability`, `provenance`, `failure case`, `sample`, `outside constraint`, or `caller guarantee`
     - `Raises`, for an entry of a `Raises:` section
     - a part of a module docstring that `NAR009` requires: `module summary` or `usage example`

   Keep a fact only when you can't state the fact in code, and the fact passes one of the tests of the list for a
   keep. A true fact can still go.
3. **Reword.** Rewrite each comment that stays from the facts that passed step 2, by **Writing a comment**. Don't add
   a fact or a qualifier when you fix the wording.
4. **Measure.** Run `verify.py --cleanup`.
5. **Report.** In the report, put the line of `--cleanup`, each code change, and each fix that the user has to
   approve. When you left a code change out because of the scope, write one sentence with the scope and the reason,
   and a bullet for each change left out: `I fixed only the late-fee bug, because the maintainers asked for small PRs.
   These changes would make the billing module simpler:`

**In a cleanup, check each name in the files that you clean up against Naming of the language skill, such as
`nar:python` or `nar:gtnh`, against the two term tests of Comments, and against `R15-guard-names`.** (R15-cleanup-names)
For a language without a skill, such as C, check against the two term tests and `R15-guard-names`. In a cleanup of more
than one file, the renames that the hunt of `R15-codebase-cleanup` lists replace the check of each name. In a generated
codebase, rename each name that fails a rule, except the name of a saved value, a config key, or a name that the program
looks up at run time (`R15-name-reader`). Make the renames in the step **Change the code**. In a human codebase, keep
the name (R15-codebase-kind). In both kinds of codebase, list each name that fails a rule in the report, and name the
rule.

- `stamp` on `Invoice` for the time the invoice was sent → `sentAt`
- `cachedConversionRates`, where `priceOrder()` loads fresh conversion rates for each order → `conversionRates`

**Read the net LOC as a question about the design of the change.** (R15-refactor-first, R15-net-loc) The author of
Narrative wrote: `in 95% of cases, if a major refactor leads to more LOC, something is seriously wrong`, and `a
professional programmer often is responsible for negative lines of code (when they clean up ridiculous and inelegant
code that previous teams added)`. The goal of a cleanup is code whose reviewers say `wow` for elegance and ease of
understanding. When the net LOC or the net word count is above zero, judge whether a reviewer would call the code
simpler than at the base, and whether a larger change, such as a shared function or a type, would make the code
simpler still. Make that change when you find one inside the scope of the cleanup, and list a change outside the scope
in the report. When the net LOC or the net word count stays above zero, give the reason for the positive number in the
report.

**NEVER change code, or cut a fact with `keep` in the triage file, only to lower the net LOC or the net word count.**
(R15-net-loc) A change for the number alone is REWARD HACKING. The number goes down, and the code is harder to read,
for example when a named helper function is inlined, a loop is packed into a comprehension, or a fact with `keep` is
cut.

**Make the code changes of step 1 over the whole scope before you split the work.** (R15-refactor-before-split) A code
change, such as a rename, a new type or a shared function, often changes several files:
- `credit_for` → `credits_invoice` changes `invoices.py`, `credit_notes.py` and `export.py`
- a `RefundError` split from `BillingError` changes the module of the errors and each `except BillingError`

Take step 1 with one agent, over each file in the scope, and run the tests. Then you may split steps 2 to 5 across
subagents. A subagent with a list of files can't make a change outside the list.

**Clean up each file in the scope, even a file that the user reviewed or committed.** (R15-reviewed-files) A reviewer of
a diff checks the changed lines, and the other lines of the file can still fail a rule.

### Cleaning up a codebase

**To clean up the comments of more than one file, such as a package, a folder, or a codebase, hunt for refactors and
renames, and build a check of behaviour before you change a comment.** (R15-codebase-cleanup)

1. **Hunt.** Give two subagents with a fresh context the files of the scope and these questions:
   - `[are there] situations where comments are used as a mitigation measure to avoid doing a code refactor?`
   - Which names would be clearer with a plainer or a fuller word? A short name may stay on a field of a domain
     object, such as `period` in `bill = Billing(...); bill.period`. Cases:
     - `ts` for the time an invoice was sent → `sentAt`
     - `cnt` for the number of lines of an order → `lineCount`
     - a local `period` for a billing period → `billingPeriod`
   - Which guards would be clearer with the domain's word for the condition, or with a name for the step or for
     the defect that the code would have without the step? Cases:
     - `invoice.check()` before `chargeLateFee(invoice)` → `invoice.isPastDue()`
     - `user.isNew()` before `loadOnboardingAssets(user)` → `user.needsOnboardingAssets()`

   Each subagent opens each file of the scope, and returns two lists:
   - refactors, ranked, each with the files, the comments that the refactor makes unnecessary, and the net LOC
   - renames, each with the name in the code, the new name, and the question behind the rename

   Merge the lists of the two subagents. Before the hunt, run `verify.py --cleanup` on
   the base, and give each subagent the list of refactor candidates of the run, even when a check of the run fails.
2. **Build a check of behaviour.** Before the first refactor, run each entry point of the program on a copy of real
   data, at the base and after each batch of changes, and compare the outputs. In a billing program, run each report
   command and each export on a copy of the invoice data. Each difference is a change you meant, or a defect.
3. **Make the refactors of the list in one tree.** Write the merged list in the report, with each refactor made or left
   out. Leave out a refactor only when you find a reason against the refactor during the work, and give the reason in
   the report. A change of an output, such as an error message or a status code, isn't a reason. Make the refactor,
   and list the change of behaviour. (R15-clear-behaviour)
4. **Take the steps of Cleaning up comments**, with the split of R15-refactor-before-split.
5. **Judge again each change that a subagent left out.** Read each review list of the last `verify.py` run, and
   measure with `--cleanup`.

**Leave a change out for compatibility only when you can name the client or the stored data that the change breaks.**
(R15-name-reader) Change a client in the same repository, such as a page script or a data file, in the same diff. For
a client or data outside the repository, such as stored data that only a fresh download can rebuild, or a client in
another repository, keep the name and the format of the base:
- `amt` → `amount_cents` in invoice.json changes the report page and the sample invoices of the repository too
- `amt` in the invoice archives on each customer's disk stays `amt`, because the program reads the archives back

**In a cleanup, cut dead code, and list each cut in the report.** (R15-dead-code) Dead code is a function, a class, a
route, a field, or a config key without a use in the repository. Code has a use in each of these cases:
- code of the repository calls the code
- a page or a script of the repository posts to the route
- a framework calls the code by name
- the program looks up the name at run time
- the code is an entry point

A call from a test isn't a use. Cut the test with the dead code. Keep dead code that a client or stored data outside
the repository uses only when you can name the client or the data (R15-name-reader). When a config file outside the
repository can have a key that you cut, make the code that reads the config file accept the key. Dead code that an
open issue or a plan in the repository names is a question for the user. A cut of other dead code isn't a question
(R15-clear-behaviour).
- `refundLegacyInvoice()`, the `/refunds/legacy` route of the function, and `test_refund_legacy.py`, where a page or a
  script of the repository doesn't post to the route → cut the three
- `do_GET()` on a subclass of `BaseHTTPRequestHandler`, without a call in the repository → keep: a call by name from
  `http.server` is a use
