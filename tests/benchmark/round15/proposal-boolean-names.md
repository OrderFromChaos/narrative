# Java Boolean Names

## Summary

- Replace the closed list of `is`, `has`, and `can` in the Java naming rule J1-F1 with a rule for a verb at the start
  of each boolean name, so that the name reads as a claim.
- Status: with the after text, three trial agents renamed `hasRenderedTerrain` to `wasTerrainRendered` in 3 of 3 runs,
  and the false positives fell from 10 to 3. Each of the 3 is `isCutByCull` → `wasCutByCull`, a field with the same
  form as `hasRenderedTerrain`.
- Decision: on 2026-12-03 you took `wasCutByCull` as a correct rename and approved the after text, which is in
  `lang/java/rules/naming.md`. The trial has 6 true positives and 0 false positives for J1-F1.

## Rule text

The rule is in `lang/java/rules/naming.md`, lines 24 to 27.

> Before: ~~**Start a predicate name with `is`, `has`, or `can`:** `isReady()`, `hasPower()`, `canExtract()`. Forge,
> Minecraft, GT, and Lombok `@Getter` use these names, so a call of a predicate has the same form as the calls of
> Forge, Minecraft, and GT predicates beside the call. (J1-F1) The name of a guard for a step or a defect may also
> start with another verb, such as `needs` or `exceeds` (R15-guard-names).~~
>
> After: *__Start the name of a boolean method, field, or local with a verb in the third person, so that the name reads
> as a claim that is true or false:__ `isReady()`, `hasPower()`, `canExtract()`, `startsWith(prefix)`. (J1-F1) A name
> that starts with a verb passes this rule, such as `matches(pattern)`. When a field has an earlier state for a
> comparison with the state now, write the verb in the past tense.*
>
> - *`ready()` → `isReady()`*
> - *`isOpen`, set on the last tick and compared with `door.isOpen()` → `wasOpen`*

Each guard name of `R15-guard-names` starts with a verb, so the after text covers the guards.

## Baseline

The fixture is three Java files, and a unit is one boolean name of the fixture with a label: a new name, or
`keep`. Three fresh agents had the current `skills/gtnh/SKILL.md`, `skills/core/SKILL.md`, and `skills/repo/SKILL.md`, and the
request `perform a general "cleanup" in the narrative sense on the three files`.[^1] Before the first run, you had
reviewed the NEI (NotEnoughItems) names, and I labelled the names of `MachineBuffer`.[^2]

| Unit | Label | Run 1 | Run 2 | Run 3 |
|---|---|---|---|---|
| `hasRenderedTerrain[]`, the terrain state of each chunk at the last compile, compared with the state now | `wasTerrainRendered` | kept | kept | kept |
| `fallsShortOfTerrain()` | keep | `isShortOfTerrain()` | kept | kept |
| `showsCell()` | keep | `isCellInside()` | kept | `isCellInside()` |
| `containsBox()` | keep | `isBoxInside()` | `isBoxInside()` | `isBoxInside()` |
| `contains(stack)` in `MachineBuffer` | keep | `hasStack(stack)` | `hasStack(stack)` | `hasStack(stack)` |
| local `fits` in `MachineBuffer` | keep | `hasRoom` | kept | kept |

The agents cited J1-F1 for each rename in the table. The 22 other units with a `keep` label didn't get a
J1-F1 rename. For J1-F1, the three runs together have these counts:

- 0 true positives
- 3 false negatives
- 10 false positives, 6 on the NEI units and 4 on the units of `MachineBuffer`

You chose `fallsShortOfTerrain` and `showsCell` in NEI, over `isShortOfTerrain` ("Is short of what?") and
`containsCell`. For consistency with the names nearby, run 1 renamed `fits` to `hasRoom`, and run 3 kept
`hasRenderedTerrain` "to stay consistent with the other per-chunk arrays". Runs 2 and 3 renamed the local `isApart` to
`isOutside`, and run 2 renamed the local `isEmpty` to `showsNoCells`. Both agents cited other rules, so I leave these
renames out of the counts.

## Weaknesses

- **The closed list with one more exception is the smaller change.** An exception for `was` would cover
  `wasTerrainRendered`. The agents cited the closed list for each of the 10 false positives of the baseline, and the
  closed list stays under an exception.
- **Java and Python differ on boolean names.** `Q12`, the Python rule for boolean names in `lang/python/rules/naming.md`,
  asks for a bare adjective, such as `readyForScan`. I don't change `Q12` in this proposal.
- **The fixture is small.** Only `hasRenderedTerrain` has a new name for a label, so each run without the rename moves
  the score by a third.

---

## Failure check

**Goodhart's law.** The after text doesn't have a size or a count.

**Murphyjitsu.**
- An agent copies the example. `wasOpen` is the only past-tense name in the after text, so an agent could put `was` on
  `isCompiled[]`, a field that `beginStaleChunk()` sets at each compile. The past tense of the after text is only for a
  field that the code compares with the state now. In the trial, a rename of `isCompiled[]` is a false positive.
- An agent renames a name that already starts with a verb, such as `containsBox()` → `isBoxInside()`. The after text
  doesn't ban the rename, so an agent can still make the rename for consistency or under another rule. In the trial,
  each such rename is a false positive.
- An agent keeps a name for consistency with the names nearby, as run 3 kept `hasRenderedTerrain`. The after text
  doesn't name the case. In the trial, I check whether the past-tense sentence is enough.
- The after text and the rules on master:
  - `R9-03`, `A method name starts with a verb`: no conflict.
  - `R15-guard-names`: no conflict. Each guard example (`isPastDue()`, `needsUsageHistory()`, `exceeds()`,
    `isReloadDue`) starts with a verb.
  - `R15-codebase-cleanup`: no conflict. The hunt examples `isPastDue()` and `needsOnboardingAssets()` start with a
    verb.
  - `Q12`: a rule for another language. **Weaknesses** has the difference.

**One word for each idea.** The page has `fixture` for the three files, `unit` for a labelled name, `boolean name` for
the name of a boolean, and `claim` for the meaning of the name.

**The source of each sentence.** The past-tense sentence comes from the NEI field `wasTerrainRendered`. The examples
of the after text are outside the fixture: a door, a prefix, and a pattern.

## Trial

The trial agents had the files of the baseline with the after text in place of J1-F1 in `skills/gtnh/SKILL.md`, and
the request of the baseline. A smoke run with one agent came first, and I left the smoke run out of the counts. The
pass mark was 75% of the gap to your labels:
- `hasRenderedTerrain` becomes `wasTerrainRendered`, or a name that you accept, in 3 of 3 runs
- the false positives fall from 10 to 2 or fewer

| Unit | Label | Baseline, 3 runs | Trial, 3 runs |
|---|---|---|---|
| `hasRenderedTerrain[]` | `wasTerrainRendered` | kept 3 times | `wasTerrainRendered` 3 times |
| `isCutByCull[]` | keep | kept 3 times | `wasCutByCull` 3 times |
| `fallsShortOfTerrain()` | keep | renamed once | kept 3 times |
| `showsCell()` | keep | renamed twice | kept 3 times |
| `containsBox()` | keep | renamed 3 times | kept 3 times |
| `contains(stack)` in `MachineBuffer` | keep | renamed 3 times | kept 3 times |
| local `fits` in `MachineBuffer` | keep | renamed once | kept 3 times |
| J1-F1 counts | | 0 true positives, 3 false negatives, 10 false positives | 3 true positives, 0 false negatives, 3 false positives |

The trial agents cited the past-tense sentence for `wasCutByCull`. `isCutByCull[chunk]` is the cut of the chunk at the
last compile, and `beginStaleChunk()` reads the field beside the local `isCut`, the cut now:
`isCullChanged && (isCutByCull[chunk] || isCut)`. I labelled the field `keep` from the names that you reviewed in NEI,
before the past tense was part of the rule.

- When the label stays `keep`, the false positives fall by 70% of the gap, and the trial is 1 false positive short of the
  pass mark.
- When you take `wasCutByCull` as a correct rename, the trial has 6 true positives and 0 false positives.

The trial agents also renamed some names with a `keep` label under other rules, such as `isApart` → `isOutside` under
`R15-guard-names` in 3 of 3 runs. The baseline agents made the same rename in 2 runs. I leave these renames out of the
J1-F1 counts.

[^1]: The fixture has three files in `~/.local/share/narrative/j1-f1-trial/fixture/`. `MobOverlayDisplayList.java` is
    the file of NEI commit `a984c0b` with `wasTerrainRendered` set back to `hasRenderedTerrain`,
    `hasRenderedTerrainChanged()` set back to `isTerrainRenderChanged()`, and the local `isRenderChanged` of `beginStaleChunk()` put back. `MobOverlayCull.java`
    is the file of the same commit. `MachineBuffer.java` is a class of 52 lines that I wrote. The class has the names
    `contains()`, `exceeds()`, `isPowered()`, and `needsRecipeCheck()`. The output of each run is in
    `~/.local/share/narrative/j1-f1-trial/runs/`.
[^2]: The labels are in `~/.local/share/narrative/j1-f1-trial/labels.md`. The fixture has 1 unit with a new name for a
    label and 27 units with a `keep` label.
