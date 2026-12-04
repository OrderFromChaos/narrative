# Names in a cleanup

I recommend nine rule changes from the cleanup of the mob overlay of a Java mod on 2026-12-03.[^1] In that cleanup,
`verify.py` found 0 faults on each run, and you made 24 corrections. The agent found 13 more renames only when you asked
for them. You asked `Any other variable naming "plainness" changes you suggest?` and `are there other functions not
named for what they guard?`.

| Rule | File | Corrections |
|---|---|---:|
| `R15-guard-names`: name a check for the case | `lang/java/rules/naming.md` | 5 |
| `R15-cleanup-names`: rename in a cleanup | `core/rules/writing-a-comment.md` | 3 |
| `R15-topic-link`: each sentence starts from the sentence before | `core/rules/comments.md` | 3 |
| `R15-one-word`: one meaning for a word | `lang/java/rules/naming.md`, `lang/python/rules/naming.md` | 2 |
| `R15-codebase-cleanup`: the hunt for more than one file | `core/rules/writing-a-comment.md` | 2 |
| `R15-reviewed-files`: a reviewed file stays in the scope | `core/rules/writing-a-comment.md` | 1 |
| `R15-one-place`: one fact in one comment | `core/rules/comments.md` | 1 |
| `R15-lint-proposals`: check a proposed text before you show the text | `core/rules/prose-review.md` | 1 |
| `R9-02`: the style guide in a comment | `core/rules/comments.md` | 1 |
| rules of today: a referent, a unit, the words of the code, a packed noun phrase | | 4 |
| no rule: the cut of two Source facts about the renderer | | 1 |

The cut of the two Source facts is one decision, and one decision isn't enough for a rule on the Source facts that an
agent keeps in a cleanup.

## Wording

**Names in a cleanup** (`R15-cleanup-names`), after the steps of **Cleaning up comments**:

> **In a cleanup, rename each name in the scope that a reader would ask about, even where the name doesn't have a
> comment.** (R15-cleanup-names) Read the name of each class, method, field, local and parameter of the scope against
> **Naming** of `nar:<language>`, and ask the question of a reader who sees the name at a call site, such as `short of
> what?` or `which period?`. Make each rename in step 1, and list each rename in the report. In a human codebase, list
> the renames in the report, and leave the names as they are (R15-codebase-kind).
>
> - `span` beside `height` in one class → `width`
> - `cachedRates`, where the code loads the rates for each order and doesn't reuse the rates → `loadedRates`

**Guard names** (`R15-guard-names`), in place of the predicate rule of `lang/java/rules/naming.md`:

> ~~**Predicates take `is`, `has`, or `can`:** `isReady()`, `hasPower()`, `canExtract()`.~~ *A predicate starts with
> `is`, `has` or `can`, or with a verb of the case that the predicate guards, such as `needs` or `reaches`.* Forge,
> Minecraft, GT, and Lombok `@Getter` use these names, so a call site reads the same as the library calls beside the
> call site. (J1-F1)
>
> *__Name a check for the case that the check guards.__ (R15-guard-names) A check is a predicate or a boolean local in
> the condition of an `if`. Ask what goes wrong without the check, and name that case. When the case is the opposite of
> the condition, put `!` before the condition, and keep the comparisons of the condition.*
>
> *- `if (plan.hasTiers()) loadUsageHistory(account);` → `if (plan.needsUsageHistory()) loadUsageHistory(account);`*
> *- `if (!(hasRates && currency == loadedCurrency && isFresh))` → `final boolean needsRateReload = !(hasRates &&
>   currency == loadedCurrency && isFresh);` and `if (needsRateReload)`*
> *- `if (!exportInvoice(invoice)) continue;`, where `exportInvoice()` returns false for an invoice that was sent
>   before → `if (!exportUnsentInvoice(invoice)) continue;`*

**One meaning for a word** (`R15-one-word`), in the naming rules of Java and of Python:

> **Give each word one meaning in the names and the comments of a package, and the meaning of the word in the field.**
> (R15-one-word) When one word has two meanings in a package, rename the less common thing.
>
> - `period` for the billing period and for the time between two retries → `retryInterval` for the second
> - `interpolatedTotal` for a total that the code adds up and doesn't interpolate → `runningTotal`

**The hunt for more than one file** (`R15-codebase-cleanup`):

> **To clean up the comments of ~~a whole codebase~~ *more than one file, such as a package, a folder or a
> codebase*, hunt for refactors and build a check of behaviour before you change a comment.** (R15-codebase-cleanup)
>
> 1. **Hunt.** Give two subagents with a fresh context the scope and the ~~question~~ *three questions* of the author
>    of Narrative: `[are there] situations where comments are used as a mitigation measure to avoid doing a code
>    refactor?`*, `Any other variable naming "plainness" changes you suggest?` and `are there other functions not named
>    for what they guard?`* Each subagent reads every file, and returns a ranked list of refactors *and renames* with
>    the files, the comments that each refactor makes unnecessary, and the net LOC.

**Reviewed files** (`R15-reviewed-files`), after `R15-refactor-before-split`:

> **Take each file of the scope through the cleanup, even a file that the user reviewed or committed.**
> (R15-reviewed-files) A cleanup is a second read. A reviewer of a diff reads the change, and a cleanup is a read of the
> code as the code is today.

**Topic link** (`R15-topic-link`), a bullet of **Sentence form**:

> - each sentence after the first starts from a thing of the sentence before. When a comment is about a problem and
>   about the code for the problem, write the problem first (R15-topic-link)
>   - `A late invoice gets a fee of 2%. The grace period is 5 days.` → `A late invoice gets a fee of 2%. An invoice is
>     late 5 days after the due date.`
>   - `` `RateCache` drops a rate after an hour. A stale rate prices an order wrong. `` → `A stale rate prices an order
>     wrong, so `RateCache` drops a rate after an hour.`

**One fact in one comment** (`R15-one-place`), an item of **Never**:

> - a fact of another comment in the file. Keep the comment beside the code that depends on the fact: the rounding
>   rule in the docstring of `InvoiceTotals` and in the docstring of `roundTotal()` → the docstring of `roundTotal()`
>   only (R15-one-place)

**Proposals** (`R15-lint-proposals`), in `core/rules/prose-review.md`:

> **Run `verify.py` on each text that you show the user as a proposal, and fix each finding before you show the
> text.** (R15-lint-proposals) Write the text to a file outside the repository, and run the `verify.py` of `nar:page`
> on the file.

**The style guide in a comment** (`R9-02`), the item of **Never**:

> - why the file follows this style guide*, or doesn't follow the style guide*: `so this is a class and not a module`*,
>   `the test source set doesn't have Lombok, so this class has a getter`* (R9-02, R10-Q01)

## Test

I recommend one baseline run and one test run on a private fixture of the mod at the commit before the cleanup, and a
score for each rule. The prompt is your words of 2026-12-03: `can you perform a general "cleanup" in the narrative sense
on moboverlay?`. The fixture has a `new_run.sh` that clones the mod at that commit, and a `measure.sh` that counts the
comment words and the code lines of the six files. `experiment/cleanup/run_fixture.py` runs both. The fixture has the
labels of the 30 units in `units.tsv`. For each rule, a unit counts when the agent of the run makes the change of the
label, or a change that you accept as equal.

A run with the Gradle build of the mod takes about 30 to 60 minutes.

## Weaknesses

- **The fixture is now a training set.** The rules come from the 24 corrections of the fixture, so with a pass on the
  fixture you learn only that the rules work as written. For a test on other code, we need a cleanup that the rules
  didn't come from.
- **The renames depend on the agent's question.** `verify.py` doesn't list names, and in the cleanup of the mod the
  agent found the 13 renames only after your questions. The alternative is a review list in `verify.py` with each check
  of the change and the question `what case does the check guard?`. An agent reads a review list on each change with a
  check, and the drafts are for a cleanup only.
- **The hunt costs more on a small scope.** The hunt now runs for a cleanup of two files. The hunt has two subagents and
  a check of behaviour. In a mod, the entry point for the check of behaviour is the game client, so the tests and a run
  of the client stand in.
- **The Python rule of a predicate conflicts with `R15-guard-names`.** `Q12` makes a Python predicate a bare adjective,
  and bans a verb such as `needs`. The draft is for Java only, so a guard name has one form in Java and another in
  Python, such as `reloadDue`.

---

## Failure check

**Goodhart's law.** The drafts don't have a size or a count. `R15-cleanup-names` has a list of renames in the report,
and the cheapest way to follow the rule is a rename of each name. The agent renames a name only when a reader would
ask about the name.

**Murphyjitsu.**
- An agent renames in a PR to another project. `R15-cleanup-names` names `R15-codebase-kind`, and a human codebase gets
  a list in the report.
- An agent writes a guard by De Morgan's laws: `isNearBox` with `<` and `&&` becomes `isFarMove` with `>=` and `||`. The
  guard rule asks for `!` before the condition, and the comparisons of the base stay. You wrote on 2026-12-03: `people
  generally don't think in De Morgan. They prefer comparison operators or simply wrapping it in "not"`.
- An agent names a guard with an abstract word. The agent first offered `isOutgrown` and `isSafe` on 2026-12-03, and
  you called both unclear. Both names follow the Java predicate rule today, so the draft changes that rule too. In the
  examples, the name has the step that the check guards: `loadUsageHistory`, a reload of the rates.
- An agent copies the form of an example. The two guard examples have a verb of the step (`needs`), and an agent can
  write `needs…` for each guard. The third guard example is a skip, and the name has the item that the call takes.
- These rules are near the drafts: `J1-F1`, `R10-positive-guard`, `R2b-P0`, `R15-codebase-cleanup`, `R15-codebase-kind`,
  `R15-refactor-before-split`, `R13-once` and `R9-02`. In the second guard example, the condition has the form of
  `R10-positive-guard`: the case is the negation of what a valid state is.
- The topic link and `R15-fence-breaks` can conflict. A Fence is about the defect of a change, and the defect comes
  first in a Fence too, so the order is the same under the two rules.

**One word per idea.** In the drafts, a predicate or a boolean local of a condition is `a check`. The thing that goes
wrong without the check is `the case`, and the files of a cleanup are `the scope`.

**The source of each sentence.**
- `R15-cleanup-names` and the hunt questions: your two questions of 2026-12-03 in the first paragraph, and the 9
  renames.
- `R15-guard-names`: `in general functions should be named for what they are guarding`, and `Outgrown and Unsafe are
  pretty unclear terms`.
- `R15-one-word`: `are these "modes"? I thought modes was already used for styling`, and the subcells rename.
- `R15-reviewed-files`: the agent skipped the file with the largest cut because you had committed the file. The cut of
  that file was 102 of the 113 words of the cleanup.
- `R15-topic-link`: `this is backwards, it describes the fix and then the problem`, and two flags of a topic switch.
- `R15-one-place`: `there probably shouldn't be three comments in the first place`.
- `R15-lint-proposals`: `don't bother showing me before and after if the after isn't linted`.
- `R9-02`: `These kind of comments should not go onto version control`, on a comment about a missing annotation of the
  test source set.

[^1]: The gold set of the cleanup is private, because the fix is for a confidential exploit report. The agent ran
    Narrative 81715b1. The agent cut 43 of 902 comment words, and your end state has 789.
