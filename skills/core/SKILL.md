---
name: core
description: The Narrative rules for comments, docstrings, javadoc, error messages, help text and published pages such as a README, in every language. Load with nar:repo and a language skill whenever code is written or reviewed, and with nar:page to write or review a page.
---

# Narrative comments and prose

These rules cover these texts in each language, with or without a Narrative skill:
- comments
- docstrings
- error messages
- `--help` text
- published pages

In these rules, a docstring is the doc comment of the language, such as a javadoc in Java, and a
function is a function or a method. `nar:<language>` names the language skill of the file, such as
`nar:python` for Python and `nar:gtnh` for Java in a GTNH mod.

Load this skill together with the other skills for the text, and run the `verify.py` of one skill:
- For code in a language with a Narrative skill, load `nar:repo` and `nar:<language>`, and run the
  `verify.py` of `nar:<language>`.
- For code in a language without a Narrative skill, such as C, C++, JavaScript, or Verilog, load
  `nar:repo`, and run the `verify.py` of this skill.
- For a page outside a code repository, load `nar:page`, and run the `verify.py` of `nar:page`.

Run the `verify.py` of this skill with this command:

```bash
python3 "${CLAUDE_SKILL_DIR}/verify.py" . --since origin/main
```

**For a cleanup of comments, pass `--cleanup` to the `verify.py` that you run.** (R15-refactor-first, R15-cleanup-start)
`verify.py` prints the code lines, the comment words, and the docstring words of each changed file, at the base and now.
Then `verify.py` prints the net LOC (the change of the lines of code) and the net word count (the change of the comment
words and the docstring words) of the change. The base is the files at the start of the turn of the first `verify.py
--cleanup` run of the cleanup. A cleanup that `/nar:cleanup` starts ends with the lead subagent. A cleanup in the user's
session ends with the turn. A move of `HEAD` ends a cleanup too, and the next `--cleanup` run starts a new cleanup. To
measure a later turn or session of a cleanup from the same base, pass the `--cleanup-base` that the first run printed,
or the commit at the cleanup's start. When the run has `--since REF`, `verify.py` prints the net LOC and the net word
count since merge-base(HEAD, REF) on a second line, such as for a PR. Put both lines in the report. Pass each triage
file with `--triage`. A triage file must have a line with `cut` or `keep` and a reason for each fact of the comments, by
step 2 of **Cleaning up comments** in this skill. (R15-triage-form)

**Take these steps in order.** (R11-steps-summary) Details are in **Procedures**, the last section
of `nar:<language>`.
1. Load this skill and the other skills for the text before you plan a change.
2. Make a batch of edits, then run `verify.py` once for the batch.
3. Open the output and review lists of that run in full. Do not filter the output with `grep`, `head`, or `tail`. When
   the output is too long for the run's result, `verify.py` prints the path of `verify-output.txt`. Open the whole file.
   (R15-verify-output)
4. Fix each finding, and judge each entry of the review lists of that run. Then run `verify.py` once
   more.
5. In the report, say how many entries of each list you judged, such as `judged 212 of 212 entries`.

**Before you follow a limit of a brief, state in capitals who you take the limit to come from.** (R15-brief-limits) A
limit is a rule of the brief against part of the work, such as a ban on renames. Write the assumption in chat when you
decide, and again in the report:
- `ASSUMPTION: THE BAN ON RENAMES IS THE USER'S, SO I LEAVE THE RENAMES OUT`
- `ASSUMPTION: AN AGENT WROTE THE BAN ON RENAMES, SO I MAKE THE RENAMES`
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

Don't reorder or trim the existing comment's sentences in place of a rewrite. Don't use the existing comment's terms,
framing and sentence order as reference material. (R10-cleanup-rewrite)

**Use a term that passes one of two tests:**

1. **The domain's word:** the word a practitioner of the domain uses for the thing. In a billing
   tool, use the word an accountant uses, such as `invoice` or `refund`.
2. **An identifier, in backticks:** the name in the code that the reader can jump to, used as a
   pointer, such as `QuotaLedger` or `readManifest()`. Name an identifier in backticks even when its
   name is unclear. The reader can search for the name and read the code.

Give a term that passes neither test a plainer word or a definition at the term's first use.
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

**Give each word one definition in the names and the comments of a package.** (R15-one-word) When one word has multiple
definitions in a package, give each definition a word that passes the two term tests.

- `period` is the billing period in `Invoice` and the wait between two retries in `RetryPolicy` → `retryInterval` in
  `RetryPolicy`
- `count` is the retry limit in `RetryPolicy` and the byte length in `Buffer` → `maxRetries` in `RetryPolicy` and
  `byteLength` in `Buffer`

**Before you add or rename a field, a method, a class, or a parameter, check each word of the new name for a second
definition.** (R15-referents) For each word of a name, write the row of the value that the word stands for in the name.
For the last noun of a name, write the row of the value of the name:

- in a field or a variable, the value
- in a collection, one element
- in a class, one instance

For a noun before the last noun, write the row of the thing that the noun names. For `seat` in `seatPrice`, the row must
have one seat, and not a price. For a noun in the name of a function, write the row of the value that the function acts
on: the parameter with the word, or else the value that the function reads or changes, or else the return value. For a
word for an act, write the row of the value that the act makes or changes, such as the new `Refund` for `refund` in
`startRefund()`. For an adjective, write the row of the test that the adjective names, such as `seat.holder != null` for
`taken` in `isSeatTaken()`.

1. **Describe the value.** Write the row of the new name in `.narrative_cache/words.md`. When the brief names a file
   of proposed rows, such as `.narrative_cache/proposed-a.md`, write the row in that file, and pass the file with
   `--proposed FILE` on each run. (R15-proposed-rows)
2. **Write the rows.** Run `verify.py PACKAGE --words --name NAME...` once, and pass each new name of the change as a
   `NAME`. `PACKAGE` is the folder of the package of the new name, and each file outside the folder that uses the
   package, such as `src/main/java/com/example/billing` and `src/main/java/com/example/Checkout.java`. `verify.py
   --words` prints each name of `PACKAGE` with a word of a `NAME`, and the declared type of each name. For a word with a
   verdict that counts in `.narrative_cache/judged-words.md`, the run prints the rows of the word in place of the names.
   Write a row for each printed declaration with a word of the new name. Put the class or the method before a name with
   two or more declarations. When the last line names the next page, run the command with that page.
3. **Judge each word.** Judge a word with a verdict from the rows of the output of **Write the rows**. Run the command
   of **Write the rows** again with `--open`. The review list of the run has the rows of each word without a verdict
   side by side. For each word, judge whether the rows have one definition or multiple definitions.
4. **Pick another word.** When a word of the new name has multiple definitions, pick another word, and write the rows
   again.
5. **Rename a name that exists.** When a word of names that exist has multiple definitions, rename by `R15-one-word`.

A row must have the type of the value, the quantity, and one example value or the code that computes the value. The
quantity of a number is a measure, such as a duration, a point in time, a length, or a position from a named origin, or
the class of the constants that the value is one of, such as `SeatStatus`. Leave the quantity empty for a value that
isn't a number. Write the example from the code at the name. Put the rows of two spellings of a word under one word, and
the rows of a plural under the singular:

```markdown
| Word | Name | Type | Quantity | Example |
|---|---|---|---|---|
| slot | `findSlot()` | `int` | | `14`, the index of a seat on a flight |
| slot | `SeatMap.slots` | `byte` | `SeatStatus` | `SeatStatus.HELD` |
| width | `Seat.width` | `int` | length | `18`, in inches |
| width | `SeatMap.width` | `int` | count of seats | `6`, the seats in one row |
```

Two rows have two definitions when the rows differ in type or in quantity, or when the examples are two kinds of thing,
such as the index of a seat and the count of seats. Two rows have one definition when the rows differ only in one of
these:
- the thing that the value belongs to, such as `fareId` and `crewId`
- a subtype, or the width of an integer type, such as a `byte` and an `int` with one `SeatStatus` value
- the unit, such as a time in milliseconds and a time in seconds

For the rows of the table, rename `SeatMap.slots` → `SeatMap.seatStatuses` and `SeatMap.width` → `SeatMap.rowLength`.
For a new field with the `SeatStatus` of the selected seat, `selectedSlot` has a second definition of `slot`, because
the row of `findSlot()` has the index of a seat → `selectedSeatStatus`. In the report, give the rows of each definition
of each word with multiple definitions, and say how many words of the review list you judged, such as `judged 41 of 41
words`. In a cleanup, give the last line of the last run of `verify.py --words`, and list each word with the verdict
`skip` and the reason.

Keep the rows of `words.md` from one change to the next. When you rename or remove a name, change or delete the row of
the name. When an agent gives you a task, such as a hunt, use the rows that the agent wrote in `words.md`. `verify.py
--words --name` prints the rows of each word of the names. Don't open `words.md` to judge a word. In a cleanup, run
`verify.py --words --files FILES` with the files that you clean up. `verify.py` compares the words of the files with
each other. Each run prints the next 40 words without a verdict in `.narrative_cache/judged-words.md`, and a row of the
ledger for each word. For each word of the batch, take the steps **Write the rows** and **Rename a name that exists**,
judge the word from the rows that you wrote, and copy the row to `judged-words.md` with the verdict `one` or `multiple`.
Write the rows and the verdicts of a batch in one batch of edits, and then run the command again. A verdict counts only
for a word with a row for each name, so the run with `--open` of **Judge each word** isn't needed in a batch.
(R15-batch-judge) Write `skip` for a word whose names in the scope are all outside the code of the task, with a reason
that starts with `outside`. `verify.py` takes `one` or `multiple` only for a word with a row in `words.md` for each name
of the word. Run the command again until the last line is `judged M of M words`. Keep each name with the mark
`override`, because the name comes from the supertype, and give a new name a word that isn't in the name of an override.
In a cleanup, a subagent must take these steps in the step **Word judge** of `nar:cleanup-lead`,
and each Hunt must take the steps from **Describe the value** to **Pick another word** for each new name that the Hunt
proposes.

**A descriptive word in a term is a claim.** (R11-modifier-claim)

An adjective is a descriptive word, such as `parsed` in `the parsed config`. A noun for a kind of thing is a descriptive
word too, such as `helpers` in `the read helpers`. Each descriptive word is a claim. `parsed` is a claim that the config
is parsed, and `helpers` with `read` is a claim that the helpers only read. Check each descriptive word against the
code, or against the documentation of the language or the library. Keep the word only when the word is true of
everything the term names. `parsed` is false for the defaults. `loadConfig()` returns the defaults without parsing. When
a word is false, use the domain's word or an identifier instead. Don't add words to cover other cases. `parsed or
default config` is neither the domain's word nor an identifier.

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
function's contract, such as `Call only from the main thread`. You may write a fact about a function that this function
calls. That call should be in the code below the comment.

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
    regex rejects. Put each literal in backticks, one per line, so the match boundary is visible and a developer can
    paste the literal into regex101. A description such as `any single character` must stay plain. (R10-regex-sample,
    R10-regex-literals)
- A **Marker** doesn't have to pass the tests. (R10-candor, R10-Q03, R10-Q05, R10-Q36, R10-Q38, R6-12,
  R8-block-comments)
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
- how one function uses a type, written on the type: `member order is the order plan.json lists a snapshot's rules` must
  go with the function that writes plan.json, or nowhere if the order is already plain in that function
  (R10-usage-placement)
- a fact of another comment in the file. Keep the fact only in the comment at the code that the fact is about: the
  rounding rule in a comment above the call of `roundTotal()` in `exportInvoice()` and in the docstring of
  `roundTotal()` → the docstring of `roundTotal()` only. You may repeat a guarantee to the callers of a method in the
  docstring of the class (R15-one-place)
- illustrations of a decision just discussed in the session (R10-Q21)
- a docstring on a function of one line. `NAR023` flags a docstring or a javadoc on a function of one line
  (R12-one-line-function)
- a function's return contract. State it in the docstring, and only if the return type doesn't make
  the contract obvious. (R10-return-contract, `NAR019`)

**Depth:** in proportion to the idea's difficulty for the reader. Write `signed error` on a rolling
mean, and more sentences on a novel method. When the reader needs a second fact, such as the consequence of the first
fact, write a second sentence, as a block of full sentences. The example is under **Depth** in **Comments in
<language>**, in the skill `nar:<language>`. A one-line comment must stay one clause, or two short sentences. (R10-Q16,
R10-seed-2, R10-depth-sentences, R10-depth-example, R10-period-join)

**Sentence form:**
- a one-line comment must have a lowercase start, and must not end with a period. Several lines, and each docstring,
  must be sentences. (R10-Q26, R10-Q35, R10-docstrings)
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
- each clause must have a subject and a verb. You may write a label for the thing: `least recently used first`, `Exact,
  case-sensitive comparison.` Don't write a predicate with the subject cut: `Bound to one machine` → `` `LicenseKey` is
  bound to one machine ``, and `named, so a recreated container gets it back` → `named volumes persist when a container
  is recreated (e.g. docker compose down && docker compose up)`. (R10-subject-verb, `NAR020`)
- each noun phrase must refer to one real thing, at the moment the sentence is about. Name the
  object in the program each noun phrase refers to, and rewrite when:
  - the thing does not exist yet, or does not have the property yet: `openLog() creates a missing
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
    for, or split the sentence: `QuotaLedger extends Store, and it caches every read` → `QuotaLedger extends Store, and Store caches reads`. For `its`, take R16-pronoun-cut first. `NAR022` flags this form (R11-pronoun-grammar)
  (R10-referent)
- cut a possessive pronoun, such as `its` or `their`, when the sentence means the same without the pronoun. Write `a`
  or `the` in place of the pronoun when the sentence is wrong English without an article:
  - `the bank sends payments sorted by their value date` → `the bank sends payments sorted by value date`
  - `the vendor sends each route file with its header in Latin-1` → `the vendor sends each route file with a header in
    Latin-1`

  When the sentence means the same without the pronoun, don't write the noun a second time in place of the pronoun.
  `payments sorted by the value date of the payments` has the same facts as `payments sorted by value date`.

  When the sentence means another thing without the pronoun, keep the pronoun. `the bank export has accounts with
  closed sub-accounts` is about only the accounts with a closed sub-account, and `the bank export has accounts with
  their closed sub-accounts` is about each account. When the sentence means another thing without the pronoun, and the
  pronoun could stand for more than one noun of the sentence, write the possessive of the noun in place of the pronoun:
  `the scheduler moves a job from the worker to the queue after its timeout` → `the scheduler moves a job from the
  worker to the queue after the worker's timeout`.
  (R16-pronoun-cut)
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
- put a negation on the verb, such as `doesn't`, `isn't`, or `can't`. Don't put `no`, `nothing`, or
  `none` on the subject or object of a verb, or after `is`:
  - `exportMonth() writes nothing for an empty month` → `exportMonth() doesn't write a file for an
    empty month`
  - `a draft invoice is no proof of payment` → `a draft invoice isn't proof of payment`
  - `no invoice is sent twice` → `an invoice isn't sent twice`
  - `fields that no parser reads` → `fields that parseInvoice() doesn't read`
  `NAR025` flags this form (R12-negate-verb)
- a condition as a clause after `when` or `if`. The clause must have a subject and a verb. Don't
  write the condition as a phrase after `at`, `with`, `beside`, `against`, `on`, or `for` at the
  start of a sentence:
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
  - `A pool of connections to the report database.` on the class `ReportConnectionPool` → `` `ReportConnectionPool`
    opens one connection for each worker thread, and closes the connection when the thread ends. `` You may write a
    label on a constant, an enum constant, or a field when the label has a fact that isn't in the name, such as the look
    of a style. The text of a `@param`, `@return`, or `Args:` entry may be a label too:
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
- a worked example must match what the code does for every case in the example: not `with a->b and b->c, a and c compare
  unequal` when a and b also compare unequal (R10-worked-example)
- no semicolon and no dash. Write two sentences (R10-no-semicolon, `NAR013`)
- Write two sentences in place of a clause joined by a colon, or of an `X: Y` opening. When the half
  after the colon is a definition of the word before the colon, cut the definition: `# idempotent: a
  second run leaves the table unchanged` → `# idempotent`. You may write a colon before a code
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
- wrap a comment line over the line limit onto the next line. Never change the wording to fit (R11-wrap-not-reword)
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
- a comment on one branch of a `match`, `switch`, or `if` chain must be about what only that branch
  does. Put a reason that covers each branch above the branches once. Cut it when a name such as
  `local` already makes the reason obvious (R10-branch-comment)
- directly above the statement it concerns. Don't put the comment above the enclosing block. Put a comment inside a try
  block above the call the comment concerns, and keep the comment off the `try` line. Put a comment on an argument above
  the call that passes the argument. End-of-line for a short note. (R10-Q34, R10-locality, R10-fence-form,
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
against all of the lists. You may write a dash after a list-item term. `NAR015` also flags `no longer` about data. Such
a sentence usually has data as the subject of an agent verb, so reword the sentence. (R10-lint, R10-skill-gaps,
R10-list-dash, R10-nar015-scope, R10-nar016, R10-nar018)

`NAR017` flags an agent verb on a subject that can't act. Such a subject is a noun for something other than a
person. An agent verb is a verb for something only a person does:
- thought or speech, such as `a period ranks`, `the report names it`, or `a policy can judge`
- a deliberate act with an object, such as `the default config sends the job to a queue` or `the fallback places the
  file`

The rule covers documents too: `the report names it` → `named in the report`. A table, figure, or example on the page
may show what is in the table, figure, or example: `the table below shows the totals`. Don't write that a program or an
element of a screen shows something: `the summary shows the totals` → `the summary has the totals`. A machine may feed
or receive in the sense of the domain: `a pump feeding a boiler` is fine. A verb of code is a finding too when the act
behind the verb is vague. Name the change: `Enumerator.resolve() applies it` → `resolve() sets the tier of each recipe`.
(R12-agentverb-rulings) `agentverbs.py` reports `NAR017`. `verify.py` runs `agentverbs.py`. `agentverbs.py` parses each
sentence, and flags some noun compounds and participles by mistake. (R10-agentverb-check, R10-agentverb-agency)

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

**Treat a finding as information.** (R15-finding-fix) Check the sentence of a finding against the rule of the finding
and against the code below the sentence. When a code change makes the sentence unnecessary, make the change and delete
the sentence. Otherwise rewrite or delete the sentence, except in three cases. In each of the three cases, leave the
sentence:

1. **A misparse.** The flagged words are not the subject and verb, or not one clause, in what you wrote.
2. **A quoted example.** The flagged text is an example of the fault, such as a banned word in the rule that bans the
   word.
3. **The code's name for the thing.** The flagged words come from an identifier, such as `the worker owns the lock` from
   `ownsLock()`. List the sentence in your report.

Don't add a new fact or a qualifier in the rewrite for a finding.

Do not drop a finding from the output, with `grep -v` or otherwise. Put a finding that you take for
a tool error in your report with the file and line. When the user decides to keep a finding, keep
only that finding, and only in that pass. (R11-no-filter)

**Never add a `noqa` yourself.** Exceptions are under **noqa** in **Comments in <language>**, in
the skill `nar:<language>`. For a sentence left under case 1, 2 or 3, don't add a `noqa`: leave the
sentence and finding, and list the sentence in your report. Rewrite a sentence from a review list
only when the sentence fails a step of **Prose review**. (R11-findings, R11-noqa-leave)

### Writing a comment

Take these steps in order before writing or rewording a comment. **Comment kinds**, **Never**,
**Depth**, and **Sentence form** are in **Comments**.

1. **Rename first.** If the information of the comment fits in a name or a type, rename, and don't write a
   comment (R10-Q25, R10-Q27, R10-Q16):
   - `distance: float  # in meters` → `distance: Meters`
   - `total  # in cents` → `totalCents`
   - `delay  # seconds between retries` → `retryDelaySeconds`
2. **Guarantee the precondition in code.** Establish a cheap precondition, such as sorted input, upstream in the call
   flow. Don't establish the precondition in the function that depends on the precondition. Don't write a comment. For
   example, sort the input of a binary search before the call. If a code change removes a trap, such as a call in the
   wrong order, make the change, and don't write a comment. When explaining how a step of the code works takes more than
   one plain clause, extract the step into a function with a name, or use the standard construct of the language, and
   don't write the comment: a loop that adds 1 to `counts.get(word, 0)` for each word becomes `Counter(words)`.
   (R10-Q19, R10-footgun, R10-hard-comment) 3. **Match a kind.** Write a comment only if it is one of
   the four **Comment kinds**, passes that kind's test, and is not under **Never**. You may delete the comment in a
   rewrite when the content fails the test. When only the wording breaks a rule, rewrite the wording and keep the
   content: `without the lock, two writers interleave their lines` → `two writers can interleave lines in the log`.
   (R10-keep-content)
4. **Set depth and sentence form** by **Depth** and **Sentence form**.


### Cleaning up comments

**To clean up comments, make each code change first, then judge each comment that is left, then fix the wording.**
(R15-refactor-first) A cleanup is a pass over the comments and docstrings that exist, such as a request to clean up the
comments of a module. Take these steps in order for each comment and docstring in the scope of the change. The scope is
under **Scope of a change** in `nar:repo`.

1. **Change the code.** Before you name a code change, take the steps of R15-referents for a cleanup of the scope files,
   until the last line of `verify.py --words --files` is `judged M of M words`. For each comment, name the code change
   that makes the comment unnecessary, when one exists:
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

   Keep a fact only when you can't state the fact in code, and the fact passes one of the tests of the list for a keep.
   A true fact may still go.
3. **Reword.** Rewrite each comment that stays from the facts that passed step 2, by **Writing a comment**. Don't add
   a fact or a qualifier when you fix the wording.
4. **Measure.** Run `verify.py --cleanup`.
5. **Report.** In the report, put the line of `--cleanup`, each code change, and each fix that the user has to
   approve. When you left a code change out because of the scope, write one sentence with the scope and the reason,
   and a bullet for each change left out: `I fixed only the late-fee bug, because the maintainers asked for small PRs.
   These changes would make the billing module simpler:`

**In a cleanup, check each name in the files that you clean up against Naming of the language skill, such as
`nar:python` or `nar:gtnh`, against the two term tests of Comments, and against `R15-guard-names`.** (R15-cleanup-names)
For a language without a skill, such as C, check against the two term tests and `R15-guard-names`. In a cleanup that
`nar:cleanup-lead` runs, you may leave out the check of each name, because the Hunts' renames replace the check. In a
generated codebase, rename each name that fails a rule, except the name of a saved value, a config key, or a name that
the program looks up at run time (`R15-name-reader`). Make the renames in the step **Change the code**. In a human
codebase, keep the name (R15-codebase-kind). In both kinds of codebase, list each name that fails a rule in the report,
and name the rule.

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
subagents. A subagent with a list of files must not make a change outside the list.

**Clean up each file in the scope, even a file that the user reviewed or committed.** (R15-reviewed-files) A reviewer of
a diff checks the changed lines, and the other lines of the file can still fail a rule.

### Clients and dead code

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

A call from a test isn't a use. Cut the test with the dead code. Keep dead code that a client or stored data outside the
repository uses only when you can name the client or the data (R15-name-reader). When a config file outside the
repository can have a key that you cut, make the code that reads the config file accept the key. Ask the user about dead
code that an open issue or a plan in the repository names. Don't ask the user about a cut of other dead code
(R15-clear-behaviour).
- `refundLegacyInvoice()`, the `/refunds/legacy` route of the function, and `test_refund_legacy.py`, where a page or a
  script of the repository doesn't post to the route → cut the three
- `do_GET()` on a subclass of `BaseHTTPRequestHandler`, without a call in the repository → keep: a call by name from
  `http.server` is a use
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
### Published prose

Apply the prose rules of this skill to a README, a doc page, or an HTML report that you write, as to
a comment. The scope of the rules and the `verify.py` of a page depend on where the page is:
- For a page in a code repository, the scope is under **Scope of a change** in `nar:repo`. Pass the
  path of the page to the `verify.py` of `nar:<language>`, by **Pages** in **Comments in
  <language>** of `nar:<language>`.
- For a page outside a code repository, the scope is under **Verify a page** in `nar:page`. Pass the
  path of the page to the `verify.py` of `nar:page`.

Write a page about current code and data, with no changelog wording such as `now`, `no longer`, or
`was changed to`. Put changelog wording only in a changelog file that already exists in the
repository, such as `CHANGELOG.md`. Create a changelog file only when the user asks for one.
(R11-page-changelog)

Load `nar:page` to clean up a page that exists, in a code repository or outside one. (R14-load-page)

State the current fact and the condition of the fact. Don't write the history of the page, such
as an earlier figure or a change of mind: `far smaller than it first looked` → `9% less code on a
spec with fixed outputs`. (R12-page-history)

Name the topic in a heading: `What goes in a body, and what does not` → `Docstring body`.
(R12-topic-heading)

Open a README with the benefit to the reader. Give a number for the benefit when you have one.
Then put a cost of adoption in a short caveat, and then an example. Put evidence and process in
other documents, and link to those documents from the README. (R12-readme-order)

**In instructions for an agent, name the act in place of a verb of perception.**
(R12-no-perception-verb) Instructions for an agent are a skill or a prompt. A verb of perception is
`read`, `see`, `look`, or `notice` with the agent as the subject. Write an act with a result, such
as `check`, `run`, `open`, `search`, or `follow`:
- `read the invoice against the order` → `check the invoice against the order`
- `read the oven log for each fault` → `search the oven log for each fault code`
- `look for the backup on the shared drive` → `search the shared drive for the backup`
- `read the price list before you quote` → `open the price list before you quote`

Give `check` the thing to check against: `check the delivery note` → `check the delivery note
against the order`.

Keep `read` when the subject is a person who reads a page, or code that reads a file, such as `a
driver can't read the timetable in the dark` and `loadRoutes() reads routes.csv`.

**Leave out `the` when the sentence means the same without `the`.** (R14-needless-the) Check each
`the`:
- before a plural or a mass noun
- in a title or a heading
- in an example, a list item, or a table cell

Keep `the` when the sentence is wrong English without `the`, such as `Route 12 starts at the depot`.
Write `the` once before a list of nouns.
- `Leave the timetables and the fares out of the email` → `Leave timetables and fares out of the
  email`
- `the fare, the route, and the stop from each trip` → `fare, route, and stop from each trip`
- `Lock the door, the gate, and the shed` → `Lock the door, gate, and shed`

**State a fact in the positive form when a positive form exists.** (R14-positive-form)
`Staff tickets don't need a seat number` → `Staff tickets are valid on any seat`.

**Write a requirement with `must` or `should`, and keep a fact as written.** (R16-requirement-form) A requirement in
the present tense has the form of a fact. To test a sentence of a page or of instructions for an agent, suppose one case
that doesn't match the sentence, such as a driver who skips the tyre check for `Each driver checks the tyres before a
shift`. When the right fix is a change of the sentence, the sentence is a fact. When the right fix is a change of what
the person, the program, or the text does, the sentence is a requirement:
- Write `must` when an exception isn't allowed: `Each driver checks the tyres before a shift` → `Each driver must
  check the tyres before a shift`
- Write `must not` for a ban: `A driver doesn't leave the depot with a warning light on` → `A driver must not leave the
  depot with a warning light on`
- Write `should` when a person may do otherwise for a good reason: `A timetable has one name for each stop` → `A
  timetable should have one name for each stop`

Write a permission with `may`: `A driver swaps a shift with another driver` → `A driver may swap a shift with another
driver`. When a requirement is on the reader, you may write an imperative in place of `must` or `must not`, such as
`Check the tyres before each shift` or `Don't leave the depot with a warning light on` in a handbook for drivers.

`Route 12 has 14 stops` and `Drivers skip the tyre check when a bus is late` are facts. Keep a sentence with `must`,
`should`, `may`, `has to`, or `needs to` as written.

`verify.py` runs only the checks of `wording.py` and `agentverbs.py` on a page. `verify.py` writes
the lists of **Prose review** for each named page too. When the run has `--since`, `verify.py`
checks and lists only the passages of a page that have a changed line. Take the steps of **Prose
review** for each sentence that you write, or keep in a cleanup, and handle each finding by
R15-finding-fix in **Comments**. (R10-published-prose, R11-page-inventory)
