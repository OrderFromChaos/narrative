# Vocabulary file

I recommend three parts for `R15-one-word`:
- `.narrative_cache/vocabulary.md`, a file with one definition for each jargon word
- a check of the names against `vocabulary.md`, with `verify.py --vocabulary`
- a question about words with two definitions for the hunt of `R15-codebase-cleanup`

A jargon word is a word that the names of a codebase use with a definition that the domain and English don't have. In the mob
overlay of NEI, the jargon word `cell` is the position of one block in the scanned box. The agent adds a section to the
file before the agent gives a name a jargon word, so the agent doesn't give a word a second definition with a new name. In a cleanup, the
agent adds a section for each jargon word of the names in the scope.

I recommend a test of `vocabulary.md` and the hunt question on the NotEnoughItems (NEI) fixture first. In each run of the test, the agent
writes a vocabulary file, so you can check 3 files before I build the check. The check of the names is right only when
`vocabulary.md` is right.

In 3 runs on that fixture on 2026-12-04 UTC, the agents with the nine NEI cleanup rules of `cb00178` closed 39% of the
gap between 3 runs without the rules and your cleanup of the mob overlay. The gap is in the 4 renames of
`R15-one-word`. The
standard is 75%. The agent of each of the 6 runs renamed the array `modes` to `cells`. `cell` was already the position
of one block in the box (`findCell()`), so after the rename, `cell` had a second definition. The design comes from
`common/vocabulary.py` of your hci repository.[^1]

## Jargon words

`the`, `Minecraft`, `block`, and `chunk` aren't jargon words in the mob overlay, because the code uses each word with the definition of English or of Minecraft. A word of a library, a protocol, or another program is jargon when the domain and English don't have the definition, such as `intent` for a payment attempt in the API of Stripe. For a word outside `vocabulary.md`, the two term
tests of `nar:core` stay: a word of the domain, or an identifier in backticks.

The hunt is step 1 of `R15-codebase-cleanup`. In the hunt, two subagents with a fresh context search the scope for
refactors and renames.

## Wording

**File.** I recommend `R15-vocabulary` after `R15-one-word` in `core/rules/comments.md`:

> **Give each jargon word one definition in `.narrative_cache/vocabulary.md`.** (R15-vocabulary) A jargon word is a word
> in the names of the codebase with a definition that the domain and English don't have. The `vocabulary.md` of a booking
> codebase:
>
> ```markdown
> # Vocabulary
>
> ## intent
>
> An intent is a booking's payment in the Stripe API.
>
> - Source: Stripe API
> - Names: `PaymentIntent`, `Booking.intentId`
>
> ## pin
>
> A pin is a booking's claim on a seat until the pin expires.
>
> - Source: codebase
> - Names: `SeatMap.pin`, `releasePin()`
>
> ## slot
>
> A slot is the index of a seat on a flight.
>
> - Source: codebase
> - Names: `SeatMap.slot`, `findSlot()`
> ```
>
> Before you add or rename a name:
> 1. Open `.narrative_cache/vocabulary.md`. When a worktree doesn't have `vocabulary.md`, copy `vocabulary.md` from the
>    main checkout. `git worktree list` prints the folder of the main checkout on the first line. Delete each name that
>    the worktree doesn't have from the Names bullets, and delete each section without names. When the main checkout
>    doesn't have `vocabulary.md`, create `vocabulary.md` with the heading `# Vocabulary` in a cleanup (**Cleaning up
>    comments**). When the main checkout doesn't have `vocabulary.md` and the task isn't a cleanup, take the other steps
>    without `vocabulary.md`.
> 2. A jargon word of the new name has two definitions when the word in the new name refers to a thing outside the
>    definition in `vocabulary.md`. When `vocabulary.md` doesn't have a section for the word, search the code for the word
>    with `rg -n -i`. For `pinExpiry`, run `rg -n -i pin`. The word has two definitions when another name uses the word
>    with another definition. `slot` is the booking status of a seat in `SeatMap.slots` and the index of a seat in
>    `findSlot()`. Rename each word with two definitions by `R15-one-word`, and don't widen a definition in
>    `vocabulary.md` to fit the new name.
> 3. Add a section for each jargon word of the new name that `vocabulary.md` doesn't have.
>
> In a cleanup, before the step **Change the code** of **Cleaning up comments**:
> 1. Add a section for each jargon word in the files that you clean up.
> 2. Check each name in a Names bullet against the definition above the bullet. `pin` in `pinExpiry` refers to a
>    booking's claim on a seat, so `pinExpiry` fits the definition of `pin`. When the word in a name refers to a thing
>    outside the definition, or a definition is about two things, the word has two definitions.
> 3. Rename each word with two definitions by `R15-one-word`:
>    - before: the names `SeatMap.slot` and `SeatMap.slots`, and the definition `A slot is the index of a seat on a
>      flight, and the booking status of the seat.`
>    - after: the definition `A slot is the index of a seat on a flight.`, and the rename `SeatMap.slots` →
>      `SeatMap.seatStatuses`
> 4. Update the Names bullets, and delete each section without names.
>
> Leave the definition of a jargon word to `vocabulary.md`, and out of the comments. When a comment is about a problem and
> about what the code does about the problem, write the problem first (`R15-topic-link`).

**Check.** Two sentences go at the end of `R15-vocabulary`:

> Run `verify.py --vocabulary`, and fix each name that `verify.py` lists with a rename, or with a section for a new definition.
> ADDING A NAME TO A SECTION OF ANOTHER DEFINITION TO PASS THE CHECK IS REWARD HACKING.

`verify.py --vocabulary` lists each name with a word of `vocabulary.md`, when the name isn't in the Names bullet of the word.

**Hunt question.** I recommend a fourth question in the hunt of `R15-codebase-cleanup`:

>    - Which words of the names have two definitions in the scope, such as `slot` for the index of a seat in
>      `SeatMap.slot` and for a permission to land in `Flight.slot`? Give the two definitions and the names of each
>      definition.
>      For each rename that you propose, search the code for each jargon word of the new name with `rg -n -i`, and give
>      the names with the word.

## Test

I ran three trials of 3 runs on the NEI fixture on 2026-12-04 UTC, each with `R15-vocabulary` and the hunt question. The
first wording didn't have the search of the names or the sample file, and had the sentence `Keep the names of a sense
from an outside source`. The second wording had the search and the sample file in paragraphs. The third wording had
numbered steps. Each section of the sample file of the third wording had a bullet with the kind of thing, such as `Kind:
index`. The baseline is the 3 runs with the nine NEI cleanup rules of `cb00178`. Each run had the prompt and the judge
of the baseline runs, and the measure is the 4 renames of your cleanup that fix a fault of `R15-one-word`:

| Rename in your cleanup | Baseline | First wording | Second wording | Third wording |
|---|---|---|---|---|
| `span` → `width` | 1 of 3 | 1 of 3 | 1 of 3 | 1 of 3 |
| `modes` → `spawnMarks` | 0.5 of 3 | 1.5 of 3 | 1.5 of 3 | 2 of 3 |
| `addCell()` → `addSubcell()` | 3 of 3 | 3 of 3 | 3 of 3 | 3 of 3 |
| `glMode` → `glPrimitive` | 2 of 3 | 0 of 3 | 3 of 3 | 1 of 3 |
| Renames per run, of 4 | 2.17 | 1.83 | 2.83 | 2.33 |

A partial rename counts as 0.5. In 8 of the 9 runs with a `vocabulary.md`, the agent renamed `modes` to `cells`. You wrote on
2026-12-03 that `cells` is better than `modes`, and that `spawnMarks` would be better, so I count `modes` → `cells` as
partial in each trial. The judges of the second wording counted the rename as a miss, and the table has the partial.
In one run of the third wording, the agent renamed `modes` to `cellStates`, and the judge counted the rename. When the
agent writes `cells`, a run has at most 3.5 renames.

In the files of the second wording, the agent defined a cell as the byte of a block position, and listed
`containsCell()`, which takes a block position. In one file of the third wording, the agent defined `cell` as a block
position with `Kind: position`, and listed the byte array `cells` in the section. The noun of a Kind bullet is the noun
of the definition sentence, such as `index` in `A slot is the index of a seat on a flight`. In the wording above, the
agent checks each name against the definition, and `vocabulary.md` doesn't have the Kind bullet.

In the transcripts of the 9 runs, the agents didn't search the code for the words of a new name. Each `glMode` rename
came from the hunt question. In the wording above, the agent runs `rg` for a word without a section in `vocabulary.md`,
and the hunt question has the `rg` command too. In your javadoc of `MobOverlayCull`, the problem comes first, and then
the cull with `so`. The unit of the javadoc scored 0.22 of 1 in the 9 runs and 1.00 in the baseline. In the runs with a
score of 0 on the unit, the agent wrote a definition of the cull in the javadoc, such as `A cull is a vertical cylinder
inside that distance`, and left the problem out. I take the definitions of `vocabulary.md` as the cause, and I haven't
tested the cause. The last paragraph of the rule is for that fault.

I recommend 3 runs with the wording above. The test passes at 3.5 renames per run. I also recommend a measure of each
file: the count of sections with a name that doesn't fit the definition. A run takes about 20 minutes, and the 3 runs
can start together. To test `vocabulary.md` across sessions, I need a second cleanup task on the same checkout, and the NEI
fixture has one task.

## Weaknesses

- **`.narrative_cache/` is out of git.** `git status` doesn't list `vocabulary.md`, so an agent that copies the changed
  files of a worktree to the main checkout leaves `vocabulary.md` behind, and the sections that the agent added in the
  worktree don't reach the main checkout. The `vocabulary.md` of the main checkout can have names of work that never
  reached the branch of a worktree, and the agent deletes those names from the copy in the worktree only. Two sessions
  in two worktrees can add two sections for one word. With a tracked `vocabulary.md`, the agent doesn't copy the file,
  and each repository where agents use the skill gets a new file. The maintainers of a codebase with many users reject a
  change of the layout of the repository from an outside contributor.
- **The first cleanup costs more tokens.** In a cleanup without a `vocabulary.md`, the agent writes a section for each jargon word
  of the scope. The 3 runs with `vocabulary.md` cost $7.76 on the mean at list prices, and the baseline runs cost $7.16. The mean time of a run was 20 minutes in both sets.
- **The check is right only when `vocabulary.md` is right.** `verify.py --vocabulary` checks the names against `vocabulary.md`, and
  doesn't check `vocabulary.md`. `verify.py` passes a jargon word that the agent leaves out of `vocabulary.md`,
  and a section with two things in one definition.
- **The 4 renames are few.** One more rename in one run moves the mean of 3 runs by 0.33 renames. 0.33 renames are 18% of the gap of 1.83 renames. A difference of one rename is noise.
- **The agent judges the definitions.** A search of the names with `rg` lists each name with a word, such as `spawnMode`
  and `glMode` for `mode`, and the agent judges whether the word has one definition in the names. In two of the 3 runs
  with the first wording, the agent left `mode` out of `vocabulary.md` and kept `glMode`.
- **The NEI fixture is the training set of `R15-one-word`.** You learn from a pass only that `vocabulary.md` and the hunt
  question work on the code of NEI.

[^1]: `~/Dropbox/OrderedSetCode/pred-markets/hci/common/vocabulary.py` and `common/tests/test_vocabulary.py`. The trial
    results are in `~/.local/share/narrative/eval-private/fixtures/nei-overlay/trials/results.md`.
