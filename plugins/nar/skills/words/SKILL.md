---
name: words
description: "Internal role for a delegated Narrative cleanup. The Narrative rules of $nar:core for names and the words of names: the term tests, guard names, one sense for each word of a package, and the steps and the table of verify.py --words. The judge of the words of a cleanup loads this skill in place of $nar:core and the language skill."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" words --codex
```

# Narrative: names and words

These rules are the Narrative rules for names and for the words of names. The word judge of a cleanup loads this skill.

Run `verify.py --words` with the brief's command, such as `python3 /path/to/skills/gtnh/verify.py`. The `verify.py` of
each language skill has `--words`.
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

For a noun before the last noun, write the row of the thing that the noun names. For `seat` in `seatPrice`, the row has
one seat, and not a price. For a noun in the name of a function, write the row of the value that the function acts on:
the parameter with the word, or else the value that the function reads or changes, or else the return value. For a word
for an act, write the row of the value that the act makes or changes, such as the new `Refund` for `refund` in
`startRefund()`. For an adjective, write the row of the test that the adjective names, such as `seat.holder != null`
for `taken` in `isSeatTaken()`.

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

A row has the type of the value, the quantity, and one example value or the code that computes the value. The
quantity of a number is a measure, such as a duration, a point in time, a length, or a position from a named origin,
or the class of the constants that the value is one of, such as `SeatStatus`. Leave the quantity empty for a value
that isn't a number. Write the example from the code at the name. Put the rows of two spellings of a word under one
word, and the rows of a plural under the singular:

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
judge the word from the rows that you wrote, and copy the row to `judged-words.md` with the verdict `one` or
`multiple`. Write the rows and the verdicts of a batch in one batch of edits, and then run the command again. A verdict
counts only for a word with a row for each name, so the run with `--open` of **Judge each word** isn't needed in a
batch. (R15-batch-judge) Write `skip` for a word
whose names in the scope are all outside the code of the task, with a reason that starts with `outside`. `verify.py`
takes `one` or `multiple` only for a word with a row in `words.md` for each name of the word. Run the command again
until the last line is `judged M of M words`. Keep each name with the mark `override`, because the name comes from the
supertype, and give a new name a word that isn't in the name of an override.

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

