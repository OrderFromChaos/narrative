## Comments

**Before you keep a comment, name the information that is in the comment and not in the code, and the code change that
could put the information in the code.** (R10-Q25, R15-refactor-first)

The rules of **Comments** cover docstrings, error messages, and `--help` text too. `verify.py` lists comments and
docstrings only, so check error messages and `--help` text by hand. Text for players in a localisation file, such as a
tooltip, is outside these rules. (R10-docstrings, R10-message-scope)

**Comments are not thinking traces.** The edge cases, alternatives, and spec gaps that you weigh while you write are a
thinking trace. Put the thinking trace in your report to the user, and leave the thinking trace out of the code.
(R10-stance)

**Cut a comment whose content a smart reader would get from the code below the comment (including
variable names), no matter how the comment is phrased or which comment kind the comment seems to
fit.** (R10-restatement-gate)

Before writing or rewording a comment, follow **Writing a comment** in this skill.

**When you replace an existing comment, rewrite it from the code.** (R11-rewrite-from-code)

1. List the facts in the existing comment.
2. Check each fact against its source where you can: the code for a fact about the code, and the
   documentation of the language or library, a spec, or a vendor's documentation for a fact from
   outside the code. You can't check the source of some facts, such as a business decision. Keep
   those facts.
3. Drop a fact when you find the fact false, when you can put the fact in the code, or when the fact fails the comment
   kinds. (R15-drop-fact) When you find the fact false, and at the same source you find the correct answer to the same
   question, keep the correct answer in place of the false fact. When the code reads the config on each request,
   replace `the config is read once, at startup` with `the config is read on each request`. (J1-F11)
4. Write a new comment from the facts you kept, by the steps of **Writing a comment**.

Reordering or trimming the existing comment's sentences is not a rewrite. The existing comment's
terms, framing and sentence order are not reference material. (R10-cleanup-rewrite)

**Use a term that passes one of two tests:**

1. **The domain's word:** the word a practitioner of the domain uses for the thing. In a billing
   tool, use the word an accountant uses, such as `invoice` or `refund`.
2. **An identifier, in backticks:** the name in the code that the reader can jump to, used as a
   pointer, such as `QuotaLedger` or `readManifest()`. Name an identifier in backticks even when its
   name is unclear. The reader can search for the name and read the code.

A term that passes neither test gets a plainer word or a definition at the term's first use.
(R11-rewrite-from-code, R11-pointer-wording)

**Name a guard for the step that runs or is skipped on the value of the guard, or for the defect that the code would
have without the step.** (R15-guard-names) When the step is a step of the domain and the domain has a word for the
condition, use that word. A step of the domain is a step in the world that the code models, such as charging a late fee
or stopping an order. A step of the program is work that the code does for the code, such as loading data or recompiling
a shader. A guard is a method or a boolean local in an `if`, a loop, a filter, or an early `return`. When the new name
is the opposite of an existing condition of two or more comparisons, write the negation of the whole condition, and keep
each comparison and each operator that joins the comparisons.

- `invoice.isOlderThan(PAYMENT_DAYS)` before `chargeLateFee(invoice)` → `invoice.isPastDue()`
- `invoice.isPastDue()` before `chargeLateFee(invoice)` → keep `invoice.isPastDue()`
- `if (plan.hasTiers()) loadUsageHistory(account);` → `if (plan.needsUsageHistory()) loadUsageHistory(account);`
- `if (!order.isWithin(creditLimit)) holdOrder(order);` → `if (order.exceeds(creditLimit)) holdOrder(order);`
- `if (!(hasConversionRates && currency == loadedCurrency && ageSeconds < RATE_TTL_SECONDS)) reload(currency);` in
  `ConversionRateCache.ratesFor()` → `final boolean isReloadDue = !(hasConversionRates && currency == loadedCurrency
  && ageSeconds < RATE_TTL_SECONDS);` and `if (isReloadDue) reload(currency);`

**Use each word in one sense in the names and the comments of a package.** (R15-one-word) When one word stands for
two things in a package, give each thing a word that passes the two term tests.

- `period` is the billing period in `Invoice` and the wait between two retries in `RetryPolicy` → `retryInterval` in
  `RetryPolicy`
- `count` is the retry limit in `RetryPolicy` and the byte length in `Buffer` → `maxRetries` in `RetryPolicy` and
  `byteLength` in `Buffer`

**A descriptive word in a term is a claim.** (R11-modifier-claim)

An adjective is a descriptive word, such as `parsed` in `the parsed config`. A noun for a kind of
thing is a descriptive word too, such as `helpers` in `the read helpers`. Each descriptive word is a
claim. `parsed` is a claim that the config is parsed, and `helpers` with `read` is a claim that the
helpers only read. Check each descriptive word against its source by step 2 of the rewrite. Keep
the word only when the word is true of everything the term names. `parsed` is false for the
defaults. `loadConfig()` returns the defaults without parsing. When a word is false, use the domain's word
or an identifier instead. Don't add words to cover other cases. `parsed or default config` is
neither the domain's word nor an identifier.

When the reader needs a fact about a library, and you can't open the library's source or find the
fact in the library's documentation, write what your code does at the call: `the SDK retries on
timeout` → `fetchInvoice() calls the SDK once and catches a timeout`. Don't add `with no
retry` or a similar phrase at the end. `with no retry` makes the same claim about the SDK.

**Don't describe what a function's callers do.** (R11-callers)

A developer who changes a caller doesn't have a reason to read this comment, so a sentence about what callers do is
false once the callers change. When the reader needs the reason for a requirement, state a fact about what the function
returns or changes: `Return a frozen mapping. The pricing functions call this on each request` → `Return a frozen
mapping. The rates don't change while the process runs.` That docstring is on a method that subclasses override, and the
developer of each override reads the docstring to learn what to return. A requirement on callers is part of the
function's contract, such as `Call only from the main thread`. A fact about a function that this function calls is
allowed. That call should be in the code below the comment.

**Don't describe what a function's callers do** is about the code of the callers. A fact about a value from outside the
code is a **Source** fact, even when a caller passes the value to the function. A value from outside the code comes from
one of these:
- a library
- a framework
- another program
- data that an earlier version of the program saved

Write such a fact only above the code for the value. Examples are under **Source facts** in **Comments in <language>**,
in the skill `nar:<language>`. (J1-F12)

**In a PR to another project, leave the comments that exist on the project's base branch as they
are**, even comments on moved lines. `verify.py --since` reports only added and changed lines.
(J1-pr-base-comments)

**Comment kinds:** (R10-topic-lists, R10-fp-fn, R10-kinds)

- **Source** is a fact or a requirement from outside the code. A Source comment passes when the
  three are true:
  - the fact would still be true if the code were deleted
  - a smart reader wouldn't already know the fact
  - the code below the comment depends on the fact

  (R10-Q10, R10-Q14, R10-Q23, R10-Q34, R10-Q43, R10-Q48, R10-Q51,
  R10-business-case, R10-audience, J1-F12)
  - `vendor closes idle sockets at 60 s`
  - `finance signs off each team's bill separately, so export() writes one file per team`
  - `databases written before 2025-04-03 lack the account_id column`
  - `calibration spec CAL-7, section 3`, on a threshold constant
  - `input files have millions of rows`, at the top of the function
- **Fence** is code that looks unusual. The obvious simplification of the code silently breaks the
  code. To test a Fence, name the simplification that a smart, experienced developer would make, and
  the defect that the simplification causes, such as a wrong result, a crash, a security hole, or a
  performance collapse. A
  cosmetic difference doesn't count, and neither does adding a feature. Write what the simplification breaks, and name
  the code that the simplification touches. Don't restate the code below the comment. Vary the form, so that the
  Fences of a file don't follow one template. (R10-Q20, R10-Q42, R10-Q44, R10-Q45, R10-Q50, R10-Q53, R10-Q55,
  R10-fence-consequence, R15-fence-breaks)
  - `code can overflow` → `summing a year of invoice cents in int32 overflows`
  - `migrate before load. load reads the account_id column` → `load() fails on a database written before 2025-04-03
    unless migrate() runs first`
  - `API returns 200 with an error body for a bad key. Check the body too` → `a check of the status alone passes a bad
    key, because API returns 200 with an error body`
  - `constant-time comparison to avoid timing attacks`
  - `file can change between calls, so not cached` isn't a Fence. A cache is a feature, and the
    test of a Fence is about a simplification
- **Decoding aid** is a line that a developer needs docs or a worked example to read. State the intent,
  and leave out the mechanism. A decoding aid is about a construct of the code, so examples are
  under **Decoding aids** in **Comments in <language>**, in the skill `nar:<language>`. (R10-Q42,
  R10-Q46)
  - above a regex, write a string that the regex matches. When the match boundary is unclear, add a string that the
    regex rejects. Put each literal in backticks, one per line, so the match boundary is visible and a
    developer can paste the literal into regex101. A description such as `any single character`
    stays plain. (R10-regex-sample, R10-regex-literals)
- A **Marker** is exempt from the tests. (R10-candor, R10-Q03, R10-Q05, R10-Q36, R10-Q38, R6-12, R8-block-comments)
  - `FIXME:` incorrect behaviour, or behaviour that breaks soon after deploy. The finding of
    `verify.py` for a `FIXME:` is under **FIXME** in **Comments in <language>**, in the skill
    `nar:<language>`.
  - `TODO:` tech debt, future improvement
  - a stated assumption: `vendor doesn't document an encoding, UTF-8 assumed`
  - a label on a block of at least 4 lines, ideally 6 or more: `parse data` (R10-block-label-size)
  - a rule a developer must enforce, with capitals scaled to the cost of breaking the rule:
    `NEVER write to audited readings`

**Never, even when a kind's test passes:**
- what the next line or a single call does (R10-Q01, R10-Q06, R10-Q39, R10-Q47, R10-Q54)
- standard library or language behaviour the reader knows (R10-Q19, R10-Q21, R10-Q26, R10-Q49), such as:
  - `<=`
  - case sensitivity
  - the null value
- why the file follows or departs from this style guide: `so this is a class and not a module` (R9-02, R10-Q01)
- decision ids such as `(Q08)` (R7-D04-comments, `NAR012`)
- changelog: an earlier state of the code, the story of a bug, or a report from a user. Cut the
  sentence:
  - `a cache of 64 entries once evicted the hot keys under load` → no comment
  A story of a bug in the present tense is still a changelog. Search for the past tense and for
  `once` in a sentence about the code or users. When the code depends on a fact behind the bug,
  write the fact as a Fence. The form of a Fence is in **Sentence form**. (R10-Q04,
  R10-Q08, R10-Q52, R12-no-changelog, `NAR015`)
- the value of a constant. The value is in the declaration of the constant, and a comment with the
  value is wrong once the constant changes. Write what the value means, or nothing:
  - `# retry every 30 s` above `RETRY_DELAY_SECONDS = 30` → no comment
  - `# the vendor accepts 1 to 100` beside `MIN_PAGE_SIZE` and `MAX_PAGE_SIZE` → `# page sizes the
    vendor API accepts`
  The item is about config comments too, because a config comment is code text. `NAR027` flags a
  number in a comment that is the value of a constant named in the comment, or of a constant just below
  (R12-no-constant-values)
- alternatives never in the code (`rather than`, `instead of`), except in architecture discussion (R10-Q07, R10-rather-than)
- risks far outside the task's scale, and decisions too inconsequential for a later reader to reconsider. These are
  such risks:
  - a value that isn't in the documentation, and that only a hand edit or another program writes to the data
  - a defect without a cost to the user

  Cut `a hand-edited invoices.csv can have a negative amount` above the check of the amount, when the program writes
  invoices.csv. Keep the code that checks the value (R10-Q13, R10-rating, R15-outside-value)
- a future need that isn't in a document or a plan (R10-Q15)
- reassurance that a weakness is fine, such as `deliberately` or `on purpose` (R10-candor, R10-Q20, `NAR014`)
- guarantees about other modules or functions. Put a module's guarantee in the project's
  architecture document. Where the code depends on another function's guarantee and the check is
  cheap, check the guarantee in the code: `store() rejects an oversized item, so the cache is never empty` →
  test for an empty cache in the loop condition (R10-Q24, R10-Q11, R10-other-modules,
  R10-check-invariant)
- how one function uses a type, written on the type: `member order is the order plan.json lists a
  snapshot's rules` belongs with the function that writes plan.json, or nowhere if the order is
  already plain in that function (R10-usage-placement)
- a fact of another comment in the file. Keep the fact only in the comment at the code that the fact is about: the
  rounding rule in a comment above the call of `roundTotal()` in `exportInvoice()` and in the docstring of
  `roundTotal()` → the docstring of `roundTotal()` only. You may repeat a guarantee to the callers of a method in the
  docstring of the class (R15-one-place)
- illustrations of a decision just discussed in the session (R10-Q21)
- a docstring on a function of one line. `NAR023` flags a docstring or a javadoc on a function of one line
  (R12-one-line-function)
- a function's return contract. State it in the docstring, and only if the return type doesn't make
  the contract obvious. (R10-return-contract, `NAR019`)

**Depth:** in proportion to the idea's difficulty for the reader. Write `signed error` on a rolling mean, and more
sentences on a novel method. When the reader needs a second fact, such as the consequence of the first fact, write
a second sentence, as a block of full sentences. The example is under **Depth** in **Comments in <language>**, in the
skill `nar:<language>`. A one-line comment stays one clause, or two short sentences. (R10-Q16, R10-seed-2,
R10-depth-sentences, R10-depth-example, R10-period-join)

**Sentence form:**
- a one-line comment has a lowercase start, and doesn't end with a period. Several lines, and each docstring, are sentences. (R10-Q26, R10-Q35, R10-docstrings)
- two sentences over a connective such as `which`, `since`, `as`, or `, where`. A reader can attach the clause after a
  connective to the wrong noun. `the export waits for midnight UTC, since the bank closes the day then` → `export waits
  for midnight UTC. The bank closes the day at midnight UTC`. Write the fact in place of a comparison with `as` to other
  code: `totals are floats, as in the parser` → `parser computes in float too`. `NAR021` flags `as in`, a sentence that
  opens with `As` and doesn't have a verb, `as the X verbs it`, and `, where` (R10-period-join, R11-connective-as-where)
- no free modifier. A free modifier is a phrase without a verb that follows a comma. Each of these
  is a free modifier:
  - `, in one list for each tenant`
  - `, measured,`
  - `, with the row number in the error`

  The reader can attach a free modifier to the wrong noun. Write the phrase as a clause with a
  subject and a verb, or as a separate sentence, or cut the phrase:
  - `The retry jobs, in one list for each tenant of the scheduler` → `` `RetryQueue` has one list
    of jobs per tenant ``
  - `export() stops at the first bad row, with the row number in the error` → `export() stops at
    the first bad row. The row number is in the error message`
  `verify.py` lists sentences with a free modifier for review (R12-no-free-modifier)
- terse. Drop an article when the meaning stays the same. Keep the subject and verb (R10-seed-10,
  R10-terse-narrow)
- each clause has a subject and a verb. A label for the thing is fine: `least recently used
  first`, `Exact, case-sensitive comparison.` A predicate with the subject cut is not:
  `Bound to one machine` → `` `LicenseKey` is bound to one machine ``, and
  `named, so a recreated container gets it back` → `named volumes persist when a container is
  recreated (e.g. docker compose down && docker compose up)`. (R10-subject-verb, `NAR020`)
- each noun phrase refers to one real thing, at the moment the sentence is about. Name the object in
  the program each noun phrase refers to, and rewrite when:
  - the thing does not exist yet, or does not have its property yet: `openLog() creates a missing
    log file` → `openLog() creates the log file if the file doesn't exist`
  - the property belongs to another object: `in the snapshot's timezone` → `in the policy's
    timezone`. A snapshot name is in UTC, and the timezone comes from the policy
  - the referent is gone or ambiguous: `the parser leaves TOML local times without one` → `without a
    UTC offset`. A pronoun at the start of a sentence can refer to the subject of either sentence
    before the pronoun, so repeat the noun
  - a stand-in such as `the one`, `it`, or `that` takes the place of a noun that fits: `follow the
    one under which the reader diffs less` → `follow the rule under which the reader diffs less`.
    Repeat the noun (R10-stand-in)
  - `it` or `its` after two or more singular nouns in one sentence. A reader can take the pronoun
    for either noun, even when only one of the nouns makes sense. Repeat the noun the pronoun stands
    for, or split the sentence: `QuotaLedger extends Store, and it caches every read` → `QuotaLedger extends Store, and Store caches reads`. `NAR022` flags this form (R11-pronoun-grammar)
  (R10-referent)
- the concrete thing. A phrase such as `what the X does to the Y` is abstract: `Say what the fact requires of the code` →
  `Write what the change breaks` (R10-nominal-chain)
- check each claim of a comment on each path through the code below the comment. Cut a claim that is true on some
  paths and false on others, and don't name the paths in the comment. Correct a claim that is false on each path, such
  as a count of the wrong unit: `Returns the number of files.` → `Returns the number of lines.` (R10-case-coverage)
- when the program has an alternative route for the step that failed, such as a flag or another command, recommend the
  route in the error message: `no photos in ~/Pictures/import. Check the import folder` → `no photos in
  ~/Pictures/import. Pass --folder to import another folder`. Don't add a flag or a command only so that the message
  has a route to recommend (R15-error-route)
- when a comment moves from one approach to another, mark the switch with `Alternatively,`:
  `opening the file for writing would empty the file before the write. Alternatively, write a
  temporary file and rename the temporary file over the original`. When the marker is missing,
  the second sentence reads as more about the first approach (R10-alternative-marker)
- possessives and noun compounds over relative clauses: `archive's collections`, `in read order` (R10-seed-1, R10-seed-9, R10-Q32)
- trade terms over paraphrase: `doesn't have side effects`. Modifiers before the noun: `JSONL logs`. (R10-seed-3, R10-seed-4)
- the conclusion. State what the code means, and leave out how the code gets there: `empty when a
  malformed line has a customer field that isn't a string` → `` `parseCustomer()` returns an empty record for a
  malformed line ``. Cut a
  clause about an internal check, structure, or attribute unless the reader needs the clause to act.
  (R10-conclusion)
- no intensifiers. Drop a word that adds stress and doesn't add a fact, such as `exactly`,
  `always`, `every`, `only`, `precisely`, or `simply`. Keep it when the sentence means something else without the word: `exactly two decimal
  places`. `every` is a guarantee that the claim is true in all cases with no exception, often in
  the code of other functions. `every` is also a word of marketing copy and of reassurance. Write
  `every` only when you are sure of the claim on all paths. When you are even a little unsure, cut
  `every`: `rebuild the index on every save` → `rebuild the index on save` (R10-intensifiers,
  R12-every, R12-only)
- the full term when a short form is ambiguous: `zone` → `timezone` (R10-clipped-terms)
- contractions and the imperative: `Sorting is not done here` → `Don't sort here` (R10-Q28, R10-Q29, R10-we)
- a negation is on the verb, such as `doesn't`, `isn't`, or `can't`. Don't put `no`, `nothing`, or
  `none` on the subject or object of a verb, or after `is`:
  - `exportMonth() writes nothing for an empty month` → `exportMonth() doesn't write a file for an
    empty month`
  - `a draft invoice is no proof of payment` → `a draft invoice isn't proof of payment`
  - `no invoice is sent twice` → `an invoice isn't sent twice`
  - `fields that no parser reads` → `fields that parseInvoice() doesn't read`
  `NAR025` flags this form (R12-negate-verb)
- a condition as a clause after `when` or `if`. The clause has a subject and a verb. Don't write
  the condition as a phrase after `at`, `with`, `beside`, `against`, `on`, or `for` at the start of
  a sentence:
  - `with a full disk, export() deletes the partial file` → `when the disk is full, export()
    deletes the partial file`
  - `with an expired token, the retry fails` → `when the token has expired, the retry fails`
  Keep an opener with a platform or a version, such as `On Windows,` or `In Python 3.11,`. `NAR026` flags an opener
  after any of these words but `for`, because an opener with `for` is usually a purpose (R12-no-prep-opener)
- no contrast with `X, not Y` or `not merely`. State X. When the reader needs a fact about Y, write
  the fact in a separate sentence:
  - `amounts are in cents, not dollars` → `amounts are in cents`
  - `Inclusive, not exclusive: the end date is billed` → `end date is billed`
  - `retry on a timeout, not on a refusal` → `retry on a timeout. Raise ConnectionError when the
    server refuses the connection`
  `NAR024` flags `, not` and `not merely` (R12-not-contrast)
- write each sentence with a verb. Rewrite a noun phrase for the identifier, or a fragment such as
  `In sort order.`, as a sentence with a verb about what the reader can't get from the name, or
  cut the fragment:
  - `The size of this batch (number of rows)` on the field `size` → no docstring, and the name
    `rowCount`
  - `A pool of connections to the report database.` on the class `ReportConnectionPool` →
    `` `ReportConnectionPool` opens one connection for each worker thread, and closes the connection when the thread
    ends. ``
  A label is fine on a constant, an enum constant, or a field when the label has a fact that isn't
  in the name, such as the look of a style. The text of a `@param`, `@return`, or `Args:` entry may be
  a label too:
  - `` `render()` fills the row with a background color `` on the enum constant `HIGHLIGHT` →
    `A yellow background behind the whole row.`
  When the fact fits in the name, rename the field. `NAR029` flags a sentence without a verb in
  other places. (R12-no-name-phrase, R12-label-constant, R14-verbless)
- callables as `name()`, and no article before an identifier (R10-Q30, R10-Q35)
- `parses` for code that parses text: `a date without a zone is read as local time` →
  `parseDate() parses a date without a timezone as local time` (R14-parse-not-read)
- only names the reader can resolve from the comment's position (R10-Q22, R10-Q21)
- only verbs for what code literally does, when the subject is code or an abstract noun. These verbs
  are fine:
  - `returns`
  - `raises`
  - `reads`
  - `writes`
  - `calls`
  - `skips`

  A verb of agency or containment isn't fine:
  - `finds`
  - `knows`
  - `holds`
  - `carries`
  - `keeps its`
  - `costs`

  `a module holding one function` →
  `a module has one function`. These words are examples. The test is whether the subject can
  perform the verb. (R10-Q31, R10-Q39, R10-seed-1, R10-seed-6, R10-seed-15, R10-skill-gaps)
- no `is what`, no `its own` (R10-Q40, R10-Q41, `NAR018`)
- Write the behaviour for any input, and leave out a scenario and a sample count: `records two
  and three are separated by a blank line` → `records are separated by blank lines`, and `A file
  with 10,000 bad rows emits one record at the default level` → `emit one status record per file`
  (R10-Q40, R12-no-scenario)
- a worked example matches what the code does for every case in the example: not `with a->b and
  b->c, a and c compare unequal` when a and b also compare unequal (R10-worked-example)
- no semicolon and no dash. Write two sentences (R10-no-semicolon, `NAR013`)
- Write two sentences in place of a clause joined by a colon, or of an `X: Y` opening. When the
  half after the colon is a definition of the word before the colon, cut the definition:
  `# idempotent: a second run leaves the table unchanged` → `# idempotent`. A colon is fine before a code
  example or a bulleted list (R12-colon)
- a list of more than two items after a colon in bullets. Put a sentence about the list above
  the bullets. A list of two items may be inline.
  `Retried errors: a timeout, a refused connection, a reset connection, and an HTTP 503.` →
  ```
  Retry on these errors:
  - a timeout
  - a refused connection
  - a reset connection
  - an HTTP 503
  ```
  (R12-bulleted-list)
- use the Oxford comma (R12-oxford-comma)
- a comment line over the line limit is wrapped onto the next line. Never change the wording to fit (R11-wrap-not-reword)
- **re-wrap with `verify.py`.** Before the checks, `verify.py` fills each paragraph of a
  comment or doc comment up to column 120, in each language, and under `--since` only a paragraph
  with a changed line. Line breaks of a blank comment line, a list item, a block tag, a sample, and
  strings under `matches:` stay as written. When `--no-fix` is given, `NAR125` flags each paragraph
  that the re-wrap would change. The re-wrap moves line breaks only, never words (R11-rewrap-fill)
- write `X would` in a Fence only when X is an alternative the code does not use, such as a read of the whole file into
  memory, when the code below the comment streams the file line by line. When the code under the
  comment does X, state the problem X is there for: `without the retry, the first request after
  idle time fails` → `endpoint drops the first request after idle time`. The retry is the code below
  the comment. The
  `X would` form in full is under **Fence** in **Comments in <language>**, in the skill
  `nar:<language>`. (R10-fence-form, R10-fence-fact, R10-fence-alternative)
- a comment on one branch of a `match`, `switch`, or `if` chain is about what only that branch does. A reason
  that covers each branch goes above the branches once. Cut it when a name such as `local` already makes
  the reason obvious (R10-branch-comment)
- directly above the statement it concerns. Above the enclosing block is too far. Put a comment
  inside a try block above the call the comment concerns, and keep the comment off the `try` line.
  Put a comment on an argument above the call that passes the argument. End-of-line for a short note. (R10-Q34, R10-locality, R10-fence-form,
  R10-argument-placement)
- in a comment or a docstring, make the subject of each sentence after the first a noun from the sentence before. A
  tag line, such as `@param` or `Returns:`, may have another subject. When a noun of the sentence before can't be the
  subject of a fact, reorder the sentences for a fact that a caller needs, cut a fact that the code states, and move
  any other fact to a comment at the code that the fact is about. When a comment or a docstring is
  about a problem and about what the code does about the problem, write the problem first (R15-topic-link)
  - `Billing charges a late invoice a fee. The grace period comes from the contract.` → `Billing charges a late
    invoice a fee. An invoice is late after the grace period in the contract.`
  - `` `ConversionRateCache` drops each conversion rate older than `RATE_TTL_SECONDS`. An order at an old conversion
    rate would have a wrong price. `` → `` An order at an old conversion rate would have a wrong price, so
    `ConversionRateCache` drops each conversion rate older than `RATE_TTL_SECONDS`. ``

`NAR012` to `NAR016` and `NAR018` check part of these lists. Check each comment and docstring you write or change
against all of the lists. A dash after a list-item term is allowed. `NAR015` also flags `no longer` about
data. Such a sentence usually has data as the subject of an agent verb, so reword the sentence.
(R10-lint, R10-skill-gaps, R10-list-dash, R10-nar015-scope,
R10-nar016, R10-nar018)

`NAR017` flags an agent verb on a subject that can't act. Such a subject is a noun for something other than a
person. An agent verb is a verb for something only a person does:
- thought or speech, such as `a period ranks`, `the report names it`, or `a policy can judge`
- a deliberate act with an object, such as `the default config sends the job to a queue` or `the fallback places the
  file`

The rule covers documents too: `the report names it` → `named in the report`. A table, figure, or example on the page
can show what is in the table, figure, or example: `the table below shows the totals`. A program or an element of a
screen doesn't show anything: `the summary shows the totals` → `the summary has the totals`. A machine may feed or
receive in the sense of the domain: `a pump feeding a boiler` is fine. A verb of code is a finding too when the act
behind the verb is vague. Name the change: `Enumerator.resolve() applies it` → `resolve() sets the tier of each
recipe`. (R12-agentverb-rulings)
`agentverbs.py` reports `NAR017`. `verify.py` runs `agentverbs.py`. `agentverbs.py` parses each sentence, and flags
some noun compounds and participles by mistake. (R10-agentverb-check, R10-agentverb-agency)

To fix a `NAR017` finding, make the subject the person or program that does the act, and keep the
verb: `the invoice tells the customer the due date` → `billing service prints the due date on
the invoice`. Don't turn the verb into a noun, such as `the payment's arrival` or `first
receipt`. Don't swap in a verb of little content, such as `gets`, `is`, `becomes`, `stays`, or
`fills`, and don't give a time as `X is the moment of Y` or `X is when Y`:
- `the due date is the moment of the invoice's issue` → `issueInvoice() sets the due date to the
  issue date`
- `the late fee stays on the invoice` → `applyLateFee() adds the late fee to the invoice`
(R12-name-the-actor)

`NAR020`, from the same check, is a clause with no subject before `, so`: `Named, so a recreated
container gets it back`, or a subordinate clause before `, so`: `Whether some terms differ by
mode, so…`. Only that form is flagged. Check the other clauses against the subject and
verb rule in **Sentence form** by hand. (R10-subject-verb, R10-nar020, R11-nar020-subordinate)

`NAR021`, from the same check, is a clause that `as` or `, where` joins to a sentence. The
connective rule is in **Sentence form**. (R11-connective-as-where)

`NAR022`, from the same check, is `it` or `its` after two or more singular nouns in one sentence.
The referent rule is in **Sentence form**. (R11-pronoun-grammar)

**A finding is information.** (R15-finding-fix) Check the sentence of a finding against the rule of the finding and
against the code below the sentence. When a code change makes the sentence unnecessary, make the change and delete the
sentence. Otherwise rewrite or delete the sentence, except in three cases. In each of the three cases, leave the
sentence:

1. **A misparse.** The flagged words are not the subject and verb, or not one clause, in what you wrote.
2. **A quoted example.** The flagged text is an example of the fault, such as a banned word in the rule that bans the
   word.
3. **The code's name for the thing.** The flagged words come from an identifier, such as `the worker owns the lock` from
   `ownsLock()`. List the sentence in your report.

Don't add a new fact or a qualifier in the rewrite for a finding.

Do not drop a finding from the output, with `grep -v` or otherwise. A finding that you take for a
tool error goes in your report with the file and line. When the user decides to keep a finding, keep
only that finding, and only in that pass. (R11-no-filter)

**Never add a `noqa` yourself.** Exceptions are under **noqa** in **Comments in <language>**, in
the skill `nar:<language>`. For a sentence left under case 1, 2 or 3, don't add a `noqa`: leave the
sentence and finding, and list the sentence in your report. Rewrite a sentence from a review list
only when the sentence fails a step of **Prose review**. (R11-findings, R11-noqa-leave)

