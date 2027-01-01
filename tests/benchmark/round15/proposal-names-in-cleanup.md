# NEI cleanup rules

I recommend nine rule changes from the cleanup of the mob overlay of NotEnoughItems (NEI) on 2026-12-03.[^1] In that
session, you made 24 corrections: 5 before you asked for the cleanup, and 19 after the agent's cleanup pass, which had 0
findings of `verify.py`. 13 renames came only after two questions of yours:
- 7 renames after `Any other variable naming "plainness" changes you suggest?`
- 6 renames after `are there other functions not named for what they guard?`

| Rule | File | Corrections |
|---|---|---:|
| `R15-guard-names`: name a guard for what the guard guards | `core/rules/comments.md`, `lang/java/rules/naming.md` | 5 |
| `R15-cleanup-names`: check each name in a cleanup | `core/rules/writing-a-comment.md` | 3 |
| `R15-topic-link`: the subject of each sentence is a noun of the sentence before | `core/rules/comments.md` | 3 |
| `R15-one-word`: one sense for a word | `core/rules/comments.md` | 2 |
| `R15-codebase-cleanup`: the hunt for more than one file | `core/rules/writing-a-comment.md` | 2 |
| `R15-reviewed-files`: clean up a reviewed file too | `core/rules/writing-a-comment.md` | 1 |
| `R15-one-place`: one fact in one comment | `core/rules/comments.md` | 1 |
| `R15-lint-proposals`: check a proposed text before you show the text | `core/rules/prose-review.md` | 1 |
| `R9-02`: the style guide in a comment | `core/rules/comments.md` | 1 |

Four more corrections fall under rules of the skill, `R10-referent`, `R10-case-coverage`, `R11-rewrite-from-code`, and
`R10-stand-in`.[^2]

## Wording

**Guard names** (`R15-guard-names`) go after the two term tests under **Comments** in `core/rules/comments.md`:

> **Name a guard for the step that runs or is skipped on the value of the guard, or for the defect that the code
> would have without the step.** (R15-guard-names) When the step is a step of the domain and the domain has a word for
> the condition, use that word. A step of the domain is a step in the world that the code models, such as charging a
> late fee or stopping an order. A step of the program is work that the code does for the code, such as loading data or
> recompiling a shader. A guard is a method or a boolean local in an `if`, a loop, a filter, or an early `return`.
> When the new name is the opposite of an existing condition of two or more comparisons, write the negation of the
> whole condition, and keep each comparison and each operator that joins the comparisons.
>
> - `invoice.isOlderThan(PAYMENT_DAYS)` before `chargeLateFee(invoice)` → `invoice.isPastDue()`
> - `invoice.isPastDue()` before `chargeLateFee(invoice)` → keep `invoice.isPastDue()`
> - `if (plan.hasTiers()) loadUsageHistory(account);` → `if (plan.needsUsageHistory()) loadUsageHistory(account);`
> - `if (!order.isWithin(creditLimit)) holdOrder(order);` → `if (order.exceeds(creditLimit)) holdOrder(order);`
> - `if (!(hasConversionRates && currency == loadedCurrency && ageSeconds < RATE_TTL_SECONDS)) reload(currency);` in
>   `ConversionRateCache.ratesFor()` → `final boolean isReloadDue = !(hasConversionRates && currency == loadedCurrency
>   && ageSeconds < RATE_TTL_SECONDS);` and `if (isReloadDue) reload(currency);`

The predicate rule of `lang/java/rules/naming.md` changes:

> **Predicates start with `is`, `has`, or `can`:** `isReady()`, `hasPower()`, `canExtract()`. Forge,
> Minecraft, GT, and Lombok `@Getter` use these names, so a call site reads the same as the library calls beside the
> call site. (J1-F1) <u>The name of a guard for a step or a defect may also start with another verb, such as `needs` or
> `exceeds` (R15-guard-names).</u>

**Names in a cleanup** (`R15-cleanup-names`) go after the steps of **Cleaning up comments**:

> **In a cleanup, check each name in the files that you clean up against Naming of the language skill, such as
> `nar:python` or `nar:gtnh`, against the two term tests of Comments, and against `R15-guard-names`.**
> (R15-cleanup-names) For a language without a skill, such as C, check against the two term tests and
> `R15-guard-names`. In a cleanup of more than one file, the renames that the hunt of `R15-codebase-cleanup`
> lists replace the check of each name. In a generated codebase, rename each name that fails a rule, except the name
> of a saved value, a config key, or a name that the program looks up at run time (`R15-name-reader`). Make the renames
> in the step **Change the code**. In a human codebase, keep the
> name (R15-codebase-kind). In both kinds of codebase, list each name that fails a rule in the report, and name the
> rule.
>
> - `stamp` on `Invoice` for the time the invoice was sent → `sentAt`
> - `cachedConversionRates`, where `priceOrder()` loads fresh conversion rates for each order → `conversionRates`

**One sense for a word** (`R15-one-word`) goes under **Comments** in `core/rules/comments.md`:

> **Use each word in one sense in the names and the comments of a package.** (R15-one-word) When one word stands for
> two things in a package, give each thing a word that passes the two term tests.
>
> - `period` is the billing period in `Invoice` and the wait between two retries in `RetryPolicy` → `retryInterval` in
>   `RetryPolicy`
> - `count` is the retry limit in `RetryPolicy` and the byte length in `Buffer` → `maxRetries` in `RetryPolicy` and
>   `byteLength` in `Buffer`

**The hunt for more than one file** (`R15-codebase-cleanup`):

> **To clean up the comments of ~~a whole codebase~~ <u>more than one file, such as a package, a folder, or a
> codebase</u>, hunt for refactors <u>and renames,</u> and build a check of behaviour before you change a comment.**
> (R15-codebase-cleanup)
>
> 1. **Hunt.** Give two subagents with a fresh context the scope and ~~the question of the author of Narrative~~ <u>these
>    questions</u>:
>    - `[are there] situations where comments are used as a mitigation measure to avoid doing a code refactor?`
>    - <u>Which names would be clearer with a plainer or a fuller word? A short name may stay on a field of a domain
>      object, such as `period` in `bill = Billing(...); bill.period`. Cases:</u>
>      - <u>`ts` for the time an invoice was sent → `sentAt`</u>
>      - <u>`cnt` for the number of lines of an order → `lineCount`</u>
>      - <u>a local `period` for a billing period → `billingPeriod`</u>
>    - <u>Which guards would be clearer with the domain's word for the condition, or with a name for the step or for
>      the defect that the code would have without the step? Cases:</u>
>      - <u>`invoice.check()` before `chargeLateFee(invoice)` → `invoice.isPastDue()`</u>
>      - <u>`user.isNew()` before `loadOnboardingAssets(user)` → `user.needsOnboardingAssets()`</u>
>
>    Each subagent ~~reads every file~~ <u>opens each file in the scope</u>, and returns ~~a ranked list of refactors with
>    the files, the comments that each refactor makes unnecessary, and the net LOC~~ <u>two lists</u>:
>    - <u>refactors, ranked, each with the files, the comments that the refactor makes unnecessary, and the net LOC</u>
>    - <u>renames, each with the name in the code, the new name, and the question behind the rename</u>

**Reviewed files** (`R15-reviewed-files`) go after `R15-refactor-before-split`:

> **Clean up each file in the scope, even a file that the user reviewed or committed.**
> (R15-reviewed-files) A reviewer of a diff checks the changed lines, and the other lines of the file can still fail a
> rule.

**Topic link** (`R15-topic-link`) is a new bullet of **Sentence form**:

> - in a comment or a docstring, make the subject of each sentence after the first a noun from the sentence before. A
>   tag line, such as `@param` or `Returns:`, may have another subject. When a noun of the sentence before can't be the
>   subject of a fact, reorder the sentences for a fact that a caller needs, cut a fact that the code states, and move
>   any other fact to a comment at the code that the fact is about. When a comment or a docstring is
>   about a problem and about what the code does about the problem, write the problem first (R15-topic-link)
>   - `Billing charges a late invoice a fee. The grace period comes from the contract.` → `Billing charges a late
>     invoice a fee. An invoice is late after the grace period in the contract.`
>   - `` `ConversionRateCache` drops each conversion rate older than `RATE_TTL_SECONDS`. An order at an old conversion
>     rate would have a wrong price. `` → `` An order at an old conversion rate would have a wrong price, so
>     `ConversionRateCache` drops each conversion rate older than `RATE_TTL_SECONDS`. ``

**One fact in one comment** (`R15-one-place`) is a new item of **Never**:

> - a fact of another comment in the file. Keep the fact only in the comment at the code that the fact is about: the
>   rounding rule in a comment above the call of `roundTotal()` in `exportInvoice()` and in the docstring of
>   `roundTotal()` → the docstring of `roundTotal()` only. You may repeat a guarantee to the callers of a method in the
>   docstring of the class (R15-one-place)

**Proposals** (`R15-lint-proposals`) go in `core/rules/prose-review.md`:

> **Before you show the user a text as a proposal, check the text with `verify.py`.** (R15-lint-proposals) Write the
> text to a file outside the repository, and run the `verify.py` of the skill that covers the text. Fix each finding that is a fault, and name each false finding beside the text.

**The style guide in a comment** (`R9-02`) is an item of **Never**:

> - why the file follows <u>or departs from</u> this style guide: `so this is a class and not a module` (R9-02, R10-Q01)

## Test

I recommend one baseline run and one test run on a fixture of NEI at commit `4f50376`, the commit before your renames
and the cleanup. The code at that commit doesn't have any of the 30 units below. The prompt is your words of 2026-12-03: `can you
perform a general "cleanup" in the narrative sense on moboverlay?`. The fixture has a `new_run.sh` that clones NEI at
`4f50376`, and a `measure.sh` that counts the comment words and the code lines of `moboverlay/` and
`WorldOverlayRenderer.java`. `experiment/cleanup/run_fixture.py` runs `new_run.sh` and then `measure.sh`.

A unit is one change of your end state, such as a rename, a cut, a rewrite, or a refactor. One correction can have several
units, such as the 6 renames of one question, so the 24 corrections have 30 units. A judge agent compares each change
of a run with the label of the unit. A rule passes when the test run is at least 75% of the way from the baseline
to your end state on the units of the rule.

A run with the Gradle build of NEI takes about 45 minutes.

## Weaknesses

- **The fixture is now a training set.** The rules come from the 24 corrections of the fixture, so you learn from a pass on the
  fixture only that agents follow the rules on the code that the rules came from. For a test on other code, we need a cleanup that the rules
  didn't come from.
- **An agent outside a cleanup doesn't get a question about names.** `verify.py` doesn't list names or guards, so an agent outside a cleanup doesn't
  get a question about a name. The alternative is a review list in `verify.py` with each new guard and the question
  `what does the guard guard?`. An agent would get the list on each change. The cost is a parser for the guards of Java
  and of Python.
- **The cost of the hunt on a small scope isn't measured.** An agent under the draft takes the hunt in a cleanup of two
  files. The hunt has two subagents and a check of behaviour. In a mod, the check of behaviour is the tests and a run of
  the game client.
- **The Python rule of a predicate conflicts with `R15-guard-names`.** `Q12` makes a Python predicate a bare adjective,
  and bans a verb such as `needs`. The draft changes the Java rule only. Until `Q12` changes, a Python guard name stays
  an adjective, such as `reloadDue`.

---

## Failure check

**Goodhart's law.** The hunt list has the net LOC of each refactor, the same as today, and a rename doesn't change the
net LOC. The cheapest way to follow `R15-cleanup-names` is a report that each name passes. In a cleanup of more than one
file, you can check the report against the renames of the hunt. In a cleanup of one file, only your review checks the
report.

**Murphyjitsu.**
- An agent renames in a PR to another project. `R15-cleanup-names` names `R15-codebase-kind`, so in a human codebase the
  agent lists the names in the report.
- An agent renames a constant whose name is in a save file. In NEI, a rename of a style constant changed the saved setting of
  each player. `R15-cleanup-names` keeps such a name under `R15-name-reader`.
- An agent without `R15-guard-names` rewrites `!(distance < radius && height < limit)` by De Morgan's laws as
  `isOutsideRange = distance >= radius || height >= limit`. The last sentence of `R15-guard-names` makes the rename
  `isOutsideRange = !(distance < radius && height < limit)`.
- An agent names a guard with an abstract word. The agent first offered `isOutgrown()` and `isSafe()`. The locals were
  `isCullOutgrown` and `isCullUnsafe`, and you called `Outgrown` and `Unsafe` unclear. `R15-guard-names` asks for the step or
  the defect, such as `fallsShortOfTerrain()`, and the change to `J1-F1` lets that name start with a verb other than
  `is`.
- An agent copies the form of an example. The guard examples of the rule and of the hunt start with `is`, `needs`, and
  `exceeds`, so an agent doesn't have a single first word to copy.
- An agent copies a guard in the wrong class. The last guard example sits in `ConversionRateCache`, the class that has
  the state of the conversion rates, so a caller of the cache doesn't test that state.
- The drafts and the rules of today:
  - `J1-F1`: changed by the draft.
  - `R10-positive-guard`: no conflict. The last guard example negates the whole condition with `!(…)`.
  - `R2b-P0`: no conflict. `R2b-P0` gives a thing one name, and `R15-one-word` gives a word one thing.
  - `R15-codebase-cleanup`: changed by the draft.
  - `R15-codebase-kind`: no conflict. `R15-cleanup-names` names the rule.
  - `R15-refactor-before-split`: no conflict. The renames go in the step **Change the code**, and that step comes before
    the split.
  - `R13-once`: no conflict. `R13-once` is for a page, and `R15-one-place` is for the comments of a file.
  - `R9-02`: changed by the draft.
  - `Q12`: a conflict for Python, under **Weaknesses**.
  - `R15-fence-breaks`: no conflict. A Fence and `R15-topic-link` both put the defect first.

**One word per idea.** In the drafts, `a guard` is a method or a boolean local, and a step runs or is skipped on the
value of the guard. `A check of behaviour` keeps the sense of `R15-codebase-cleanup`.

**The source of each sentence.**
- `R15-guard-names`: `in general functions should be named for what they are guarding`, and `Outgrown and Unsafe are
  pretty unclear terms`. The guard renames are under **NEI renames**.
- `R15-cleanup-names` and the two new hunt questions: your two questions of 2026-12-03, in words that a subagent
  without the session can follow, and the 13 renames after your two questions.
- `R15-one-word`: `are these "modes"? I thought modes was already used for styling`, and the renames of `cell` and
  `mode` under **NEI renames**.
- `R15-reviewed-files`: the agent skipped `MobOverlayCull.java` because you had committed the file. Your end state has
  113 fewer words, and 102 of the 113 were in that file.
- `R15-topic-link`: `this is backwards, it describes the fix and then the problem`, and two flags of a topic switch.
- `R15-one-place`: `there probably shouldn't be three comments in the first place`.
- `R15-lint-proposals`: `don't bother showing me before and after if the after isn't linted`.
- The De Morgan sentence of `R15-guard-names`: `people generally don't think in De Morgan. They prefer comparison
  operators or simply wrapping it in "not"`, and your ruling on the draft: `don't use de morgan's rule to turn lt/gt
  operators into && etc. as these are hard to understand for humans`.
- `R9-02`: `These kind of comments should not go onto version control`, on a comment about a missing annotation of the
  test source set.

## NEI renames

In the mob overlay of NEI, a mark is on each block of a box around the player where a mob can spawn. A cull
is a cylinder around the camera, and a mark outside the cull is hidden.

**Guards** (`R15-guard-names`)

| Before | What the guard guards | After |
|---|---|---|
| `cull.isShortOf(cullDistance)` | a cull that stays small after the render distance grows, such as after Blindness ends. The method compares the radius of the cull with the radius of a new cull. | `fallsShortOfTerrain()` |
| `cull.isInside(camera, cullDistance)` | marks past the rendered terrain, which a player sees through blocks. The result is the opposite of the new name. | `reachesPastTerrain()` |
| `style.hasOutline()` | the read of the spawn modes of the 8 neighbours of a block, which only the outline style uses | `needsNeighbourSpawnModes()` |
| `beginChunk()`, which returns false for a chunk with a current display list | the compile of a chunk that didn't change | `beginStaleChunk()` |
| `face.isJoined(offsetX, offsetZ)`, true when a neighbour has the same spawn mode | an outline on the edge between two blocks of one spawn mode. The result is the opposite of the new name. | `isEdgeOutlined()` |
| `cull.containsCell(x, y, z)` | a mark on a block outside the cull | `showsCell()` |
| `if (!(hasSpawnMarks && world == scannedWorld && isNearBox))` | an update of part of the box after a change of world or a move away from the box | `needsFullScan`, a local for the condition |

**One sense for a word** (`R15-one-word`)

| Word | First sense | Second sense | Rename |
|---|---|---|---|
| `cell` | the position of one block in the box (`findCell()`) | one of the 9 parts of the top face of a block, in the outline style | `addCell()` → `addSubcell()` |
| `mode` | the spawn mode of a block: no spawn, spawn at night, or spawn at any time | the OpenGL primitive of a style, `GL_LINES` or `GL_QUADS` | `glMode` → `glPrimitive` |

**Plain names** (`R15-cleanup-names`). You asked for these renames at 19:41 on 2026-12-03, before the cleanup started.

| Before | What the value is | After |
|---|---|---|
| `interpPosX` | the position of the camera entity in the frame, by an interpolation between two game ticks. `interpPosX` is accurate, and you asked for the plainer name. | `viewEntityX` |
| `frame` | the share of a game tick since the last tick, the Minecraft `partialTicks` | `partialTicks` |
| `intOffsetX` | `viewEntityX` rounded to a block, the origin of the translation of the drawing | `originX` |
| `span` | the width of the box, beside `height` | `width` |
| `tess` | the Minecraft `Tessellator` | `tessellator` |
| `i`, `j` | the X and Z of a block in the box | `boxX`, `boxZ` |

[^1]: The gold set of the cleanup is in `~/.local/share/narrative/eval-private/fixtures/nei-overlay/`. The NEI branch of
    the cleanup is `mob-overlay-culling`. The agent ran Narrative 81715b1. The agent cut 43 of 902 comment words, and
    your end state has 789.

[^2]: The cut of two Source facts about the renderer doesn't fall under a rule. One decision isn't enough for
    a rule on the Source facts that an agent keeps in a cleanup.
