---
name: hunt-gtnh
description: "Internal role for a delegated Narrative cleanup. The Narrative rules that the hunt for refactors and renames of a cleanup of Java in a GTNH mod uses: comments that a code change can make unnecessary, names and the words of names, and the code rules of $nar:gtnh. A hunt subagent loads this skill in place of $nar:core and $nar:gtnh."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" hunt-gtnh --codex
```

# Narrative: hunt for refactors and renames

These rules are the Narrative rules for a Hunt in a cleanup of Java in a GTNH mod. The rules cover comments that a code
change can make unnecessary, names and the words of names, and the rules of the Java code.

Run this skill's `verify.py` for the words of a new name:

```bash
python3 "<skill-dir>/verify.py" PACKAGE --words --name NAME... --proposed FILE
```
## Comments

**Before you keep a comment, name the information that is in the comment and not in the code, and the code change that
could put the information in the code.** (R10-Q25, R15-refactor-first)

**Cut a comment whose content a smart reader would get from the code below the comment (including
variable names), no matter how the comment is phrased or which comment kind the comment seems to
fit.** (R10-restatement-gate)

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
  and leave out the mechanism. (R10-Q42,
  R10-Q46)
  - above a regex, write a string that the regex matches. When the match boundary is unclear, add a string that the
    regex rejects. Put each literal in backticks, one per line, so the match boundary is visible and a
    developer can paste the literal into regex101. A description such as `any single character`
    stays plain. (R10-regex-sample, R10-regex-literals)
- A **Marker** is exempt from the tests. (R10-candor, R10-Q03, R10-Q05, R10-Q36, R10-Q38, R6-12, R8-block-comments)
  - `FIXME:` incorrect behaviour, or behaviour that breaks soon after deploy.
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
  write the fact as a Fence. (R10-Q04,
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

### Writing a comment

Take these steps in order before writing or rewording a comment.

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

A call from a test isn't a use. Cut the test with the dead code. Keep dead code that a client or stored data outside
the repository uses only when you can name the client or the data (R15-name-reader). When a config file outside the
repository can have a key that you cut, make the code that reads the config file accept the key. Dead code that an
open issue or a plan in the repository names is a question for the user. A cut of other dead code isn't a question
(R15-clear-behaviour).
- `refundLegacyInvoice()`, the `/refunds/legacy` route of the function, and `test_refund_legacy.py`, where a page or a
  script of the repository doesn't post to the route → cut the three
- `do_GET()` on a subclass of `BaseHTTPRequestHandler`, without a call in the repository → keep: a call by name from
  `http.server` is a use

# Narrative Java

**Write code so that a reader spends effort on the design and none on comparing near-identical lines.** (R2b-P0)

Four near-identical lines that differ in one token make the reader compare them token by token, and a reader can
miss the difference in any comparison. When the code makes one parameterised call in place of the four lines, the
reader doesn't need to compare them.

These rules follow from the principle:
- DRY
- one name for each thing
- a consistent order
- no gratuitous variation

When two rules conflict, follow the rule that leaves fewer near-identical lines to compare.

**Prefer a form that javac and the IDE can follow, such as a type in place of a string key, even when a looser form is
more flexible.** (R3-P2-rank)

`architecture.md` has the rules between packages:
- which package may use which
- where a shared type belongs
- when to split a class
- how a mod contains an optional mod

Open `architecture.md` when the change spans more than one package or touches another mod. `tooling.md` has the job
of each tool, and each tool default that conflicts with a rule of this skill. Open `tooling.md` before you change a
config.

The reason for each rule is in the text of the rule, so follow the text and not the id after the rule. Each id is the
key of an entry in `benchmark/decisions.jsonl` in `github.com/OrderFromChaos/narrative`. That repository doesn't ship
with the skill. **Each rule of this skill has an id or a check behind the rule.**
## Scope

narrative-gtnh checks GTNHGradle projects at three Java levels. `verify.py` reads the level from
`enableModernJavaSyntax` in `gradle.properties`, accepts the values that GTNHGradle accepts, and prints the level
on the `level` line of each run. (J1-levels)

| level | `enableModernJavaSyntax` | toolchain | syntax | library |
|---|---|---|---|---|
| Java 25 | `jvmDowngrader`, `modern` | 25 | Java 25 | Java 25, where the GTNHLib stubs of jvmDowngrader cover the API |
| jabel | `jabel`, `true` | 17 | Java 17, with `@Desugar` on a record, and no sealed types | Java 8, with `--release 8` |
| Java 8 | `false`, or no value | 8 | Java 8 | Java 8 |

`true` and `false` are case-insensitive. `verify.py` exits 2 on any other value, and on a
`forceToolchainVersion` other than `-1` or the toolchain of the level. javac runs on the toolchain of the level, so
a call to a method outside the class library of the level is a compile error. Checkstyle and PMD run on a JDK 25 at
every level.

- Don't use preview features.
- Name the Java version in the comment on a guard for a runtime newer than the runtime of the level:
  `// Thread.ofVirtual() needs Java 21`. (R10-version-guard)

### Rules by level

Each rule and check applies at each level, except the rules in this list. When an example of another rule is a
record, a `List.copyOf` call, or a `switch` expression, write the version of the code for the level from this
list.

- In a Java 25 build, write a record. In a jabel build, write a record with `@Desugar`
  (`com.github.bsideup.jabel.Desugar`). GTNH's fork of Jabel compiles a record for Java 8 only with `@Desugar`. In a
  Java 8 build, write a final class with:
  - private final fields
  - one constructor
  - a getter for each field, such as `getName()`
  - `equals()` and `hashCode()`, when code compares two instances

  `NAR108`, the check for an array component in a record, fires only on a record, so `NAR108` doesn't check the final
  class of a Java 8 build. (J1-P21-levels)
- In a jabel or Java 8 build, write Guava `ImmutableList.copyOf`, `ImmutableSet.copyOf`, or `ImmutableMap.copyOf` in
  place of `List.copyOf`, `Set.copyOf`, or `Map.copyOf`. (J1-P21-levels)
- For a `switch` over an enum in a Java 25 or jabel build, write a `switch` expression without a `default` arm. javac
  rejects a `switch` expression without a case for each constant at both levels. Java 8 doesn't have a `switch`
  expression. In a Java 8 build, write a mapping that is a property of the constant on the constant, as an abstract
  method or a constructor argument, which javac requires of each constant. When only one caller needs the mapping,
  write a `switch` statement with:
  - a case for each constant
  - no `default` arm
  - a throw after the switch

  `NAR107` flags a `default` arm at each level. (J1-P19-java8)
- Write a sealed type only in a Java 25 build, so the `sealed abstract class` exception of `NAR106` and the `NAR107`
  check of a `switch` over a sealed type apply only there. (J1-levels)
- Write a pattern in a `switch` or a record pattern only in a Java 25 build. In a jabel build, write an `instanceof`
  pattern in an `if` chain. In a Java 8 build, write `instanceof` and a cast. (J1-levels)
- Write `var`, a text block, and an `instanceof` pattern only in a Java 25 or jabel build. (J1-levels)
## Class layout

```java
package com.example.planner.data;

import java.nio.file.Path;                           // import order and groups are a spotless setting
import java.util.List;

/** Each plan is a file in {@code config/planner/}. */
public final class PlanFiles {

    public static final String PLAN_SUFFIX = ".plan";   // constants first, grouped BY CONCERN
    public static final int MAX_PLANS = 64;

    private final Path planDir;                       // fields, then constructors

    public PlanFiles(Path planDir) {
        this.planDir = planDir;
    }

    public List<Plan> readAll() throws PlanException {  // public methods next
        ...                                           // callees in first-call order
    }

    private Plan readOne(Path planPath) throws PlanException { ... }

    public record Plan(String name, int machineCount) {}  // nested types LAST
}
```

- **Write a new class in first-call order:** (J1-P02, Q10, R2-10, R15-order-scope)
  - the public methods or the lifecycle handler right after the constructors
  - each other method below the first method that calls the method
  - nested types last

  When a change replaces most methods of a class, put the whole class in this order. When a change adds a method to an
  existing class, put the method below the first caller of the method. Don't move a method only to change the order.
  `NAR101` flags a method above the first caller of the method in the class.

- Group the constants by concern: put together the constants that a developer would look for at the same moment.
  Don't put a blank line between the groups or inside a group. (R3a-16, R3a-15)

- Spotless breaks lines at 120 columns and puts each call of a chain after the first on a separate line. Keep the line
  breaks that spotless makes. (J1-D01)

- **Re-wrap with `verify.py`.** Spotless splits a comment line over 120 columns and doesn't join short lines, so a
  comment can have short lines after an edit: `The product is` / `a` / `float, …`. Before Gradle runs, `verify.py`
  re-wraps each javadoc paragraph and each whole-line `//` comment to 120 columns, so spotless doesn't split a line.
  With `verify.py --no-fix`, `NAR125` flags each paragraph that `javachecks.py --rewrap` would change.
  `javachecks.py --rewrap FILE` re-wraps the paragraphs of FILE. (R11-rewrap-fill)

- Separate logically self-contained blocks inside a method with **one blank line**. Short guards written as a group stay
  grouped. (R3a-01)

  No check of `verify.py` tests blank lines. Place a blank line by these rules: (`R8-NAR008`, `R8-NAR008-rule`)

  - Don't put a blank line in a body of **8 lines or fewer**.
  - In a longer body, put a blank line only where one step ends and the next step starts.
  - Apply these rules inside a nested block too.
  - Don't put a blank line between **a multi-line statement and the statement that uses the result**, such as a
    builder chain and the `return` of the chain.
  - Put a blank line before a `return` that doesn't return the value of the step above the `return`.

- When a guard logs before it throws, move the log call into a `reject*()` helper that logs and returns the exception.
  Each guard is then two lines: `throw rejectLine(rawLine, "no machine count");` (R4-05)

- **More than 3 parameters is a question for review.** `verify.py` lists each method and constructor with more than 3
  parameters (`NAR131`). For each entry, decide whether some of the parameters are a group of values that callers
  always pass together, or whether all of them are the real inputs of the method. Make such a group a parameter record,
  or a builder where Lombok is present (`@Builder(toBuilder = true)`). Keep real inputs as parameters, and don't move
  them into a factory that returns a lambda. `NAR102` flags a call with two or more `null` arguments. Replace a `null`
  for a skipped argument with a builder or a parameter record. (J1-P03-revised, R2b-B1, R5-06)

- **Don't join user-facing text with `+`.** In other code, join a long one-line string with `+`, and use a text block
  for multi-line data only. (J1-P04, Q03)
## Structure inside a method

- Return early from a method when a guard fails, and leave the rest of the method unnested. (Q06)

- **Write a skip guard as the negation of what a valid item is.**
  `if (!matchesName || Files.isSymbolicLink(path) || !Files.isRegularFile(path)) continue;` →
  `if (!(matchesName && Files.isRegularFile(path) && !Files.isSymbolicLink(path))) continue;`
  (R10-positive-guard)

- **When a stream lambda would have another stream inside the lambda, write a loop.** Write a loop in place of a
  stream in a per-frame or draw method too. `NAR103` flags a stream inside a stream lambda. (J1-P06, Q07)

- **Extract a block when you can foresee a second caller of the block, or a separate test of the block.** A name for
  the block isn't a reason to extract the block. Inline a one-line helper that has one caller. (R2-09, R2b-E1, R2b-E2)

- When an extracted method would have 5 or more parameters, the values lack an owner. Move the values to an owner, and
  don't leave the code inline. Use a **class** when the program can have two sets of the values at once, and a final
  utility class with a private constructor and static methods otherwise. Use a record only for a group of values without
  methods. When you can't find a general name for all the values, the values aren't a real group. Keep the values as
  separate parameters. (R7-C05-resolved, R7-C05-naming)

- **Merge copies of code that have drifted apart into one method, even when the merged method takes an extra parameter
  for the difference.** One method puts the difference in one place. (R2b-E4)

- In an expression with both `&&` and `||`, put each `&&` group in parentheses: `(a && b) || (c && d)` in place of
  `a && b || c && d`. `NAR123` flags the form without parentheses. (R2b-B4)
## Naming

- Use the standard Java case:
  - camelCase for methods, fields, locals, and parameters
  - PascalCase for types
  - UPPER_SNAKE for constants

  A local compile-time constant may be UPPER_SNAKE too (under **Constants**). `NAR130` checks the case with
  Checkstyle, and allows SRG and MCP names (`func_…`, `field_…`, `p_…`) in an override of a Minecraft method.
  (J1-P01)

- Spell names out. No `cfg`, `idx`, `tmp`. (Q11)

- **A method name starts with a verb. For a method that returns a value other than a boolean, the object of the
  verb names the returned value:** `parsePlan`, `readManifest`, `computeDeletionCutoff`. `planFrom` and `cutoffFor`
  break the rule. Record accessors and `@Override` methods of the platform are exempt. (R9-03)

- **Write in the name of a static method what the method does, without help from the class name:**
  `Plans.parse` → `parsePlan`. Overload a method only for one operation over different argument types. Interface
  implementations are exempt. (J1-P07, R9-03, R7-B06)

  Where the clear name is longer, write the longer name.

- **Start the name of a boolean method, field, or local with a verb in the third person, so that the name reads as a
  claim that is true or false:** `isReady()`, `hasPower()`, `canExtract()`, `startsWith(prefix)`. (J1-F1) A name that
  starts with a verb passes this rule, such as `matches(pattern)`. When a field has an earlier state for a comparison
  with the state now, write the verb in the past tense.

  - `ready()` → `isReady()`
  - `isOpen`, set on the last tick and compared with `door.isOpen()` → `wasOpen`

- **Do not restate a domain type in a parameter name:** `RebinConfig rebinConfig` →
  `RebinConfig config`. (Q11)

- **When the type of a parameter is `Path`, `String`, `int`, `Object`, or another type that constrains only the
  shape of a value, name the thing in the parameter name:** `Path path` → `Path policyJsonPath`, and
  `String text` → `String manifestText`.

- **Raw and parsed forms get different names.** Prefix the raw form with `raw`: `String rawAt` from
  the file, `Instant at` once parsed. Don't name the raw value `at` beside the parsed value `parsed.at()`.
  (R10-raw-names)

- **No fully-qualified name in code.** Import the type. Call a static method through its class
  when the class name is part of the meaning: `Math.max`, `Objects.requireNonNull`.
  Static-import test assertions, and members used on most lines of a file. `NAR104` flags a
  qualified name outside the imports. Where two types with one simple name are used in one file,
  import the more frequent type, and write the full name of the other type. `NAR104` skips a qualified name that
  clashes with an import or with a type declared in the file. (J1-P08, R3a-08, J1-no-noqa)
## Constants

Name every magic number. (Q09) Then place it by this test:

> Could someone change this value safely knowing only what the program **does**, or would they need
> to understand how the method **works**?

- **An implementation detail is inside the method.** A primitive or `String` constant is a local
  `final`, in UPPER_SNAKE. It is a compile-time constant, so javac inlines the value at each use. An object
  constant, such as a `Pattern`, is `private static final`, directly above the constant's only
  method. (J1-P09, R3a-12)
- **A value that players or pack makers tune is a field of the Config class** (under
  **Configuration**). (J1-P09)
- Constants that a developer changes, and that are not implementation details, stay at the top of
  the class.

*The place of a constant is a review judgement, with no check in `verify.py`.*
## Types

- **No raw types.** Write `Object` for "any type", so that you can search for each use. `var` only where the type is
  written in the right-hand side: `var plans = new ArrayList<Plan>()`. `NAR121` reports the raw-type and unchecked
  warnings of javac. (J1-P10, R2-11)

- **Annotate the true requirement.** Declare each parameter with the narrowest interface that the method uses:
  - `Iterable`
  - `Collection`
  - `List`
  - `Map`

  Never `ArrayList` or `HashMap` in a signature. `SortedMap`
  where the order matters (under **GTNH**). `NAR140` flags a concrete collection type in a signature,
  a field, or a local. `EnumMap` and `EnumSet` keep their types: `new EnumMap<>(map)` and
  `EnumSet.copyOf(set)` throw on an empty argument of another type. (J1-P11, Q13, J1-F03)

- **Domain primitives.** A one-component record, `record ScanId(int value)`, at boundaries and in
  code that runs rarely, so a bare `int` is a type error. In per-frame code each wrapper is an
  allocation, so there the name of the primitive is the type: `int scanId`. (J1-P12, Q15)

- **Mark a nullable value with `@Nullable`** from the annotation package of the project, such as `javax.annotation`
  (JSR-305), with `@ParametersAreNonnullByDefault` in each `package-info.java`. `Optional` only as a return type.
  (J1-P13, R9-01)

- **A path is a `java.nio.file.Path` object**, never a `String` built with `+` or `/`. Forge returns
  `java.io.File`, as from `FMLPreInitializationEvent.getModConfigurationDirectory()`, so call
  `toPath()` on the `File` as soon as Forge returns the `File`. Use `Files` methods for file
  operations. `File.delete()`, `renameTo()`, and `mkdirs()` return `false` on
  failure, and `File.listFiles()` returns `null`. `Files.delete()`, `Files.move()`, and
  `Files.createDirectories()` throw an `IOException` with the cause. `NAR115` flags a `File`
  operation. (J1-P14, R3a-10)

- **Amounts are exact.** `long` for item, fluid, and EU counts. `Math.addExact` and `Math.multiplyExact` where
  overflow is reachable. A rate may be a `double`. (J1-P15)

- **Use `java.time` for time.** Game time is a `long` named `…Ticks`, at 20 ticks per second. (J1-P16)

- **`enum` for closed sets.** Never write `ordinal()` to NBT, a packet, or JSON. After a reorder of the constants, a
  saved world or a client of another version reads the wrong constant. Serialise `name()`, or an explicit code
  field. `NAR105` flags `ordinal()` in NBT, packet, or JSON code. (J1-P17, R2-08)

- **Composition over inheritance.** An `interface` for a seam with two real implementations. Don't write an `abstract
  class` in project code, except a `sealed abstract class` whose permitted subclasses share fields, so the fields are
  declared once, in the class. Write a sealed type only at the Java 25 level of **Scope**. `NAR106` flags every other
  abstract class. `extends` only for a class the platform requires:
  - Forge `Block`, `Item`, and `TileEntity`
  - MUI2 widgets
  - GT bases

  (J1-P18, R2-01, J1-F05, J1-levels)

- **Give a name to a type with more than four names below the outermost one**: a record, or a functional interface
  for a callable. `Map<String, List<Pair<Float, Float>>>` has five names below the outermost one. `NAR122` counts
  the names. (NAR005, R8-D27-resolved)

### Exhaustive dispatch with no default arm

```java
private static Level levelOf(Outcome outcome) {
    return switch (outcome) {
        case INGESTED -> Level.INFO;
        case REJECTED -> Level.WARN;
    };
}
```

For an `enum` or `sealed` type, write a `switch` expression without a `default` arm. javac then rejects a missing
constant. **A `default ->` arm compiles clean and accepts the missing case.** `NAR107` flags a `default` arm in a
switch over an enum or a sealed type of the project. (J1-P19, Q18, R3a-07) For Java 8, which doesn't have a `switch`
expression, follow the `switch` bullet of **Rules by level** in **Scope**. (J1-P19-java8)

- javac doesn't check that a `switch` **statement** over an enum covers every constant. Rewrite it as a `switch`
  expression that returns a value.
- **Keep the `switch` even where an `EnumMap` looks natural.** `EnumMap.get()` returns `null` for a
  missing key, at run time.
- In a jvmDowngrader build, the synthetic default of an exhaustive `switch` throws a stub
  `MatchException`, and in a jabel build an `IncompatibleClassChangeError`. The synthetic default is reachable only
  when a newer enum class is loaded than the one compiled against.
- **Where the behaviour is a property of the constant**, such as the amount format of a resource, write the
  behaviour on the constant, as an abstract method or a constructor argument. javac then requires it of every
  constant, and call sites don't branch on the constant. **Where only one caller needs a mapping**, such as a log
  level for each outcome, put the `switch` in that caller. (J1-P19)
- A type-pattern switch over a type that is not sealed, such as an NEI handler object, needs a
  `default` arm.
## Data at boundaries

- **Parse untrusted input into a record in the method that reads the input**, and don't validate the fields of the
  record again. A GTNH mod reads untrusted input in these places: (J1-P20, Q02, Q14)
  - `readFromNBT`
  - a packet decode
  - a Gson load
  - a config load

- **A parsed record contains only what its input contains.** Where one input format has a field and another
  doesn't, make the component `@Nullable` on the shared record, and skip a null value in the code that uses the
  component. **Leave an absent field null, and don't fill in a default.** When code fills in a default, the output
  has a fact that the input doesn't have. (R9-01)

- **A record is the default for data.** Don't wrap a nested record in a class. In a jabel or Java 8 build, write the
  record in the form of the build, under **Rules by level** in **Scope** (J1-P21-levels). In other classes, make each
  field `final` unless code reassigns the field. `NAR141` flags a field that could be final. (J1-P21,
  R8-D11-resolved)

- **A record is shallowly immutable.** Copy each collection component in the compact constructor with `List.copyOf`
  or Guava `ImmutableList.copyOf`. In a jabel or Java 8 build, use Guava `ImmutableList.copyOf`. **Don't give a record
  an array component.** `equals()` and `hashCode()` of a record compare arrays by identity, so two records with equal
  arrays compare unequal. `NAR108` flags an array component. (J1-P22)

- For input without a schema, promote the fields that the program computes on to typed components, and put the
  remainder in one `JsonObject` or `Map<String, JsonElement>` component. Nest the remainder in one field of the output
  too. An untrusted key with the name of an output field would replace that field when code merges the remainder into
  the output object. (R4-04)
## Errors

- **Throw a checked exception for a boundary or I/O failure, and an unchecked exception for every other failure.** The
  exception class for a parse error of a file, a packet, or NBT extends `Exception`, so a call site without a `try` or a
  `throws` clause doesn't compile. The exception class for a broken invariant extends `RuntimeException`. (J1-F2, Q20)

  A checked exception cannot leave a lambda for a JDK functional interface, or an override of a
  Minecraft or Forge method. Catch it there:

  ```java
  @Override
  public void readFromNBT(NBTTagCompound compound) {
      super.readFromNBT(compound);
      try {
          plan = parsePlan(compound.getString("plan"));
      } catch (PlanException exception) {
          LOG.warn("plan.unreadable x={} y={} z={}", xCoord, yCoord, zCoord, exception);
          plan = null;
      }
  }
  ```

  An exception that leaves `readFromNBT()` is caught by Forge, which logs "its state cannot be
  restored" and drops the tile entity. A `@Mod.EventHandler` or `@SubscribeEvent` method is not an
  override, so a `throws` clause on the method compiles.

- **End the name of an exception class with `Exception`:** `PlanError` or `PlanFailure` → `PlanException`. Don't
  extend `Error`. The JDK reserves `Error` for a serious problem, such as `OutOfMemoryError`. `NAR109` flags an
  exception class whose name doesn't end in `Exception`, and a class that extends `Error`. (J1-P23)

- **Catch only the exception types that the code handles, each by name.** Don't catch these types:
  - `Exception`
  - `RuntimeException`
  - `NullPointerException`
  - `Throwable`
  - `Error`

  `NAR142` flags each of these catches. Two broad catches are allowed:
  - `catch (NoClassDefFoundError)` at the boundary to an optional mod, described in `architecture.md`
  - `catch (RuntimeException)` in a loop that checks each item, records a failure, and goes on to the next item, over
    code from another mod whose exceptions you can't list

  In the second case, write the reason in a comment in the catch block, and ask the user whether to keep the `NAR142`
  finding:

  ```java
  for (MTEMultiBlockBase machine : machines) {
      try {
          checkConformance(machine);
      } catch (RuntimeException exception) {
          // GT machines throw undeclared unchecked exceptions
          failures.add(machine.getLocalName() + ": " + exception);
      }
  }
  ```

  (J1-P24, Q19, J1-F04, J1-no-noqa)

- **Catch two exception types in one multi-catch, `catch (A | B exception)`, when you handle the two failures the same
  way.** A shared base class doesn't make the handling the same. Before you merge two catches, check whether the
  handling should differ: a timeout and an unreachable host are different facts, so give them separate catches, each
  with a separate log message. (R8-D24-resolved)

- **Pass the cause to a new exception, and log what failed once, where the exception is thrown:**
  `throw new XException(message, cause)`. `NAR144` flags a rethrow that drops the cause. Route several throw sites
  through a `reject*()` helper that logs and returns the exception. (Q21, Q23, R4-02)

- **Put the expected form in an error message for malformed input:** `bad count 'twelve' in plan.txt (expected a
  whole number such as 12)`. (R10-expected-form)

- **Where code catches a failure, log what the failure means there.** (R4-02)

- **Choose the log level by what an operator can act on.** A pack maker can't act on recipe 4,812, and can act on
  "4,812 of 10,000 recipes rejected". (R4-02)

- **Check a precondition before a call in place of catching an exception from the call.** You know the invariants of
  your code, and you can't list each exception that an implementation can throw. (Q22)

- **Degrade and report.** Process each item, and catch the exception of a bad item in the loop, so the game doesn't
  crash. Log each failed item at DEBUG, and the count of failures at WARN. (J1-P25, Q24, R4-02)

- **Reject a hand-written config at the first bad entry**, in place of **Degrade and report**. When a config is only
  partly valid, the correct behaviour of the mod is unknown. Leave the reset and the log line of the GTNHLib or Forge
  config loader for an out-of-range value as they are. (J1-P26, R8-D25-resolved)
## Static state

- **Give a mutable static field a comment with the reason that the field is static**, above the field or at the end of
  the line of the field, **or make the field an instance field of the object that lives as long as the data in the
  field**, such as the world, the player, or the GUI. A comment without that reason doesn't satisfy the rule. (J1-P27,
  R2b-G1)

  A mutable static field is a non-`final` static field, or a `static final` field that is set to a mutable collection
  or map. These fields are exempt:
  - an `@Mod.Instance` field
  - a `@SidedProxy` field
  - a field of a class with `@Config`, or of a class with a name that ends in `Config` or `Configuration`
  - a logger

  `NAR110` flags a non-`final` static field, and a `static final` field set to a new collection or map, when the field
  isn't exempt and doesn't have a comment above the field or at the end of the line of the field.
## Logging

- **Write a log message as a constant event name with `{}` parameters.** In
  `LOG.warn("merge.rejected rejected={} total={}", rejected, total)`, the event name is `merge.rejected`. Search the
  log for the event name to get each such event. `+` and `String.format` build the message even when the log level of
  the call is disabled. `NAR111` flags a log call with `+` or `String.format` in the message. (J1-P28, Q08)

- **Get the logger of the mod once, with `LogManager.getLogger(MODID)`.** In GTNH, the logger name is the `MODID` of
  the mod, and Minecraft prints the logger name on each `latest.log` line. (J1-P29)
## Configuration

- **A value that players or pack makers tune is a field of the mod's Config class**, from Forge
  `Configuration` or GTNHLib `@Config`. Don't write the value as a literal, or as a field of another class. (J1-P30)
- **When several implementations of a feature trade time for quality, make all of them read one setting.** For
  example, multiply each solver's budget by one `solverEffort` setting. The setting has the levels High, Medium,
  and Low. (J1-P30)
- Third-party log noise is off globally, with a debug setting to turn the noise on. Don't save and
  restore the log level around each call. (J1-P30)
- Don't read an environment variable or a system property for behaviour. (J1-P30, R3a-02)
## Concurrency

**Run file I/O, a solve, or other work that takes a noticeable time on a worker thread, and pass the
result back to the client thread. The client thread never waits for that work.** World and GUI state
change only on the thread that uses them. (J1-P31b)

```java
CompletableFuture.supplyAsync(() -> loadSchematic(path))
    .thenAccept(schematic -> Minecraft.getMinecraft().func_152344_a(() -> showPreview(schematic)));
```

`func_152344_a` is the SRG name of the 1.7.10 method that queues a task for the client thread.
## Testing

- **Use a real temp directory with `@TempDir` and a real file.** Don't use Mockito. A test double is a last resort
  for something you cannot run. In the report or the PR body, list each test double and the dependency that the test
  double stands in for. Write the code under test against plain Java types, so the tests run headless without
  Minecraft. (R2-02, Q16)

- **Write a property-based test for each invariant of the code under change**, such as a round-trip, an ordering, a
  conservation, or a numeric range.

  Use jqwik when the project has jqwik. Otherwise use JUnit 5 `@ParameterizedTest` with cases from
  `java.util.Random` and a constant seed, so a failing case is the same on the next run. **Assert a property.**
  `assertEquals("3.12", format(3.12))` repeats the output of the implementation. Don't copy production math into a
  test. (J1-P32, R2-12)
  Give such a test both kinds of case: generated cases, and the boundary values of the invariant, so
  the boundary values are in every run. (J1-P36)

- **Write the property in the test method name.** Leave the `test` prefix off a test name, such as
  `refundedOrderRestoresStock()`, because JUnit 5 uses the `@Test` annotation. (J1-P33)

- **Don't merge a test that fails.** For a test of behaviour that the code doesn't have yet, raise the limit in the
  assert of the test, such as a time limit or a tick limit, or disable the test with `@Disabled`, and say which in
  the PR. (J1-S12)

- **Put each entry point, such as a bootstrap or a loader, in the main source set**, so any source set can import
  the entry point. (J1-S13)

- **No production change for a test.** Read private state from a test through reflection. Add an accessor only when
  other code uses the accessor too. (J1-S14)

- **No test only because a bug was fixed.** Write a regression test when the code under test is likely to break the same
  way again, or when the test checks an invariant of the program. Write the case and the expected result in the test
  name. Use the present tense. (R12-no-changelog-tests)
## GTNH

- **Put each user-facing string in the lang file** (`assets/<modid>/lang/en_US.lang`), and read the string through a
  localization call:
  - `StatCollector.translateToLocal(key)`
  - `StatCollector.translateToLocalFormatted(key, values)`
  - `ChatComponentTranslation`
  - MUI2 `IKey.lang(key)`
  - a wrapper of the mod around one of these calls, such as `NEIClientUtils.translate`

  `NAR113-gtnh` flags literal text in each of these calls:
  - `IKey.str`
  - `new ChatComponentText`
  - `drawString`
  - `add` of a tooltip line in `addInformation`

  Each of these calls puts its string argument on the screen as written, without a lookup in the lang file.
  (J1-S15, J1-P04-keys)

- **Don't join user-facing text with `+`.** Put `%s` placeholders in the lang entry, `%s%s` where two values are
  joined, and pass the values to the localization call. `NAR112-gtnh` flags a `+` in each of these places:
  - the arguments of `IKey.str`, `new ChatComponentText`, `drawString`, or a chat message call
  - the arguments of a localization call
  - after a localization call

  `NAR112-gtnh` checks a method with one of these names as a localization call:
  - `translate*`
  - `localize*`
  - `trans`
  - `tr`
  - `i18n`

  (J1-P04, J1-P04-keys)

  ```
  plan.machines=%s machines at %s
  ```

  ```java
  StatCollector.translateToLocalFormatted("plan.machines", count, tierName)
  ```

- **Start a computed lang key with a literal prefix**, such as `translate("chat.mode." + mode)`. `NAR112-gtnh` allows
  a `+` in the key argument of a localization call when the key starts with a literal that ends in a dot, and a
  literal of the key doesn't have a space. `NAR112-gtnh` flags `translate(name + ".enable")`. (J1-P04-keys)

- **Deterministic order is a property of the field.** Declare `SortedMap`, build a `TreeMap`, and don't sort where
  the map is read. Gson rebuilds a `SortedMap` field as a `TreeMap` on load, and a plain `Map` with keys that are not
  `String` as an insertion-ordered `LinkedTreeMap`. A `TreeMap` may take a comparator that defines a canonical key.
  (J1-S01)

- **Don't write serialized state in a draw or render method.** (J1-S02)

- **Don't allocate in a per-frame or draw method.** Reuse buffers and primitive containers. Cache the result of text
  wrapping or measuring by the identity of the source string, and compute the result again only when a dirty flag on
  the source is set:

  ```java
  if (source == wrappedFor) return;
  ```

  `NAR114-gtnh` flags `new` and `.stream()` in a `draw*` or `render*` method. (J1-S03)

- **Call optional instrumentation through an interface.** When the instrumentation is off, use a no-op
  implementation that doesn't allocate. (J1-S04)

- **Answer a lookup of one element without a scan of the whole collection.** When you can keep an invariant in the code
  that makes the lookup unnecessary, keep the invariant. Otherwise add an index. (J1-S05)

- **Write a simple behaviour plus an invariant, in place of a clever prioritisation policy.** (J1-S06)

- **For a value that a type of the codebase already models, reuse that type.** (J1-S07)

- **Don't hardcode a fix in your mod for a bug in another mod.** Name the bug in the report to the user, so the user can
  report the bug to that mod. (J1-S08)

- **Make each keybind configurable.** Register keybinds through NEI where NEI has a keybind API. (J1-S09)

- **Give NEI lookup and hover only to sprite-like surfaces, such as item stacks and pins, and never to text rows.**
  Players expect them on NEI sprites. (J1-S10)

- **Make colours with the colour API of the GUI library, such as MUI2 `Color`, and not with bit arithmetic or hex
  literals.** (J1-S11)
