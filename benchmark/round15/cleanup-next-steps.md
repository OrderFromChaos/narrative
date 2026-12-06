# Cleanup Next Steps

## Summary

- Conclusion: nei-s13 cost $19.04 at list prices and took 46.6 minutes. nei-s8 cost $22.06 in 50.3 minutes, and nei-s12
  cost $28.01 in 70.1 minutes. In nei-s13 a lead subagent with a cache of 1 hour made the code changes and the review.
  The design is the plan "Cleanup Lead Design" of 2026-12-06.
- Status: one trial. The tests pass. nei-s8 made 4 changes that nei-s13 left out, and nei-s11 and nei-s12 left out 3 or
  4 of the 4 too. The lead writes the whole report in the lead's last message, and writes the report again after a
  refusal of a hook.
- Next step: test the Hunt skill for the code rules. Most of the quality of a cleanup comes from the Hunts, so a fix of
  the Hunts has the largest effect.

## nei-s13

List price of each agent:[^prices]

| Agent | nei-s8 | nei-s12 | nei-s13 | Estimate of the plan |
|---|---:|---:|---:|---:|
| User's session | | $0.51 | $0.10 | $0.51 |
| Lead, with the scope, the code work, the comments and the review | $6.22 | $16.76 | $7.00 | $6.00 to $7.50 |
| First judge | $3.15 | $2.58 | $2.46 | $2.58 |
| Hunt A and Hunt B | $8.36 | $6.44 | $5.53 | $6.44 |
| Second judge | $4.34 | $1.72 | $3.95 | $2.50 |
| All agents | $22.06 | $28.01 | $19.04 | $18.00 to $19.50 |

In nei-s8 the user's session was the lead. In nei-s12 the lead, the setup, the refactor, the comment and the review
subagents did the work of the lead row.

- The cache of 1 hour lasted through the waits. After waits of 9.4, 11.6 and 9.7 minutes for subagents, the lead read
  115k to 279k tokens from the cache, and wrote only the new tokens. The lead didn't write a cache of 5 minutes in 54
  turns.
- The second judge cost $1.45 more than the estimate, and wrote the rows of about 70 new names.
- The lead took 14 turns of `verify.py --words` and rows for the new names of the code work and the review. The 14 turns
  cost $1.67.
- The Stop hook of nar returned a refusal of the end of the lead's turn after the cleanup report, because the net LOC
  was +6. The lead's answer to the refusal was the lead's last message, so the agent of the user's session got only the
  answer, and told the user that the review steps "may not have run".
- nei-s8 made 4 changes that nei-s13 left out: a fix of the neighbour lookup in `fillNeighbourModes()`, the UV of each
  vertex in `addVertex()`, a cached `STYLES` array for `parseStyle()`, and the alpha of each style as an argument of the
  style's constructor. Hunt A of nei-s13 proposed the UV change. The lead left the change out, because the vertex data
  of the untextured styles would change. In the steps of the lead, a change of an output isn't a reason.
- In the trial on the tiny fixture, the lead ran `verify.py` through a shell variable, such as `V=.../verify.py; python3
  $V`. The hook of nar didn't count such a run. `hooks/narrative_hooks.py` now replaces a variable of the command with
  the value before the checks of a run.

## Quality gap to nei-s8

nei-s8 made 4 changes that nei-s13 left out. Each row has a change, the agents with a proposal of the change, and the
trials with the change:

| Change of nei-s8 | Proposed by | Made in |
|---|---|---|
| fix of the neighbour lookup in `fillNeighbourModes()` | the lead of nei-s8, in the code work | nei-s8 |
| UV of each vertex in `addVertex()` | Hunt B of nei-s8, both Hunts of nei-s11, Hunt B of nei-s12, Hunt A of nei-s13 | nei-s8, nei-s11 |
| a cached `STYLES` array for `parseStyle()`, so `parseStyle()` doesn't allocate in the draw of each frame | Hunt B of nei-s8, Hunt B of nei-s11 | nei-s8 |
| the alpha of each style as an argument of the constructor, in place of the `computeAlpha()` switch | Hunt B of nei-s8, both Hunts of nei-s11 | nei-s8 |

- The fix of the neighbour lookup came from one lead in four trials, and the Hunts didn't propose the fix.
- The lead of nei-s13 left the UV change out, because the vertex data of the untextured styles would change. In the
  steps of the lead, a change of an output isn't a reason. The lead may not take vertex data for an output.
- The Hunts of nei-s8 and nei-s11 loaded nar:core and nar:gtnh, and proposed the `STYLES` cache or the alpha change. The
  Hunts of nei-s12 and nei-s13 loaded `nar:hunt-gtnh`, and didn't propose either change. `nar:hunt-gtnh` has the rules
  on allocation in a draw method and on a property of each enum constant, about 270 lines lower than nar:gtnh has the
  rules. nei-s12 also added the rows of new names to the Hunt brief, so the two trials don't separate the skill from the
  brief.

Most of the quality of a cleanup comes from the Hunts. A refactor that a Hunt doesn't propose is rare in the code of a
trial, and the 4 trials differ most in the proposals of the Hunts. A fix of the Hunts, such as the skill or the brief of
a Hunt, has the largest effect on the quality for the cost of the fix. The user on 2026-12-06: "the quality seems to be
mostly hunt driven".

The fixture doesn't have a gold of refactors. The gold of the comments has 1,122 code lines and 789 words, more than the
base, so the counts of code lines and words aren't a measure of quality.

## Growth refusals

Up to 2026-12-06, the hook of nar returned a refusal when the net LOC or the net word count of the last `verify.py
--cleanup` run was above zero. The refusals of the trials on the fixture nei-overlay:

| Trial | Agent | What the agent did after the refusal |
|---|---|---|
| nei-s10 | the lead | showed that the net LOC of +102 came from a renamed file, which `verify.py` counted as a new file |
| nei-s12 | the refactor subagent | added `scanColumns()`, and cut 5 code lines |
| nei-s12 | the comment subagent | wrote the report again |
| nei-s12 | the review subagent | wrote the reason for the +10 in the report |
| nei-s13 | the lead | wrote the reason for the +6. The answer was the lead's last message, and the user's session didn't get the cleanup report |

One of the 5 refusals led to a code change. In nei-s13 the Hunts proposed `scanColumns()`, and the lead made the change
without a refusal. The user dropped the refusal on 2026-12-06, and `hooks/narrative_hooks.py` doesn't refuse a growth.

## nei-s12

Cache reads of each agent, in millions of tokens:[^1]

| Agent | nei-s8 | nei-s11 | nei-s12 | Estimate of the plan |
|---|---:|---:|---:|---:|
| User's session, the lead in nei-s8 and nei-s11 | 10.05 | 10.04 | 0.02 | 0.1 |
| Lead subagent | | | 0.27 | 0.5 |
| Setup subagent | | | 0.59 | 0.5 |
| First judge | 2.54 | 1.73 | 1.46 | 1.7 |
| Two Hunts | 9.05 | 4.42 | 5.54 | 2.9 |
| Code subagent of nei-s11 | | 7.14 | | |
| Refactor subagent | | | 17.22 | 2.7 |
| Second judge | 2.17 | 0.87 | 1.28 | 0.9 |
| Comment subagent | | | 3.74 | 3.2 |
| Review subagent | | | 4.83 | 1.8 |
| All agents | 23.80 | 24.20 | 34.94 | 14.3 |
| Minutes of the trial | 50.3 | 52.4 | 70.1 | |
| Cost at list prices | $22.06 | $21.48 | $28.01 | |

The minutes and the turns of each step of nei-s12:

| Step | Turns | Minutes | Largest context |
|---|---:|---:|---:|
| Setup | 12 | 2.2 | 84k |
| First judge | 18 | 9.8 | 178k |
| Hunt A and Hunt B, at the same time | 21 and 24 | 12.1 | 209k |
| Refactors | 72 | 18.8 | 389k |
| Second judge | 13 | 4.0 | 183k |
| Comments | 31 | 9.4 | 183k |
| Review | 34 | 9.3 | 205k |

The lead wrote the brief of each step in 1 to 2 minutes, and took 11 turns in all.

### Refactor subagent

The refactor subagent started at about 100k tokens of context: nar:core and nar:gtnh, the brief with the two Hunt
reports, and the 7 Java files. The context grew by about 4k tokens on each turn. The turns of the subagent by work:

| Work | Turns | Context read |
|---|---:|---:|
| refactors, renames, and reads of the code | 41 | 10.2M |
| `verify.py --cleanup`, the output file, and the review lists | 14 | 4.1M |
| check of behaviour | 11 | 2.1M |
| rows of `words.md` | 5 | 0.9M |
| report | 1 | 0.4M |

The brief has the steps 6 and 7 of the template **Refactors**: a `verify.py --cleanup` run with the review lists, and
`verify.py --words` runs until a run passes. The comment subagent and the review subagent each judge the review lists of
a later run again. Each output of `verify.py --words` had 574 to 613 lines, about 30k tokens, and the subagent read the
output 4 times in parts.

The check of behaviour is new in nei-s12. The subagent wrote a test that writes 15,410 lines of outputs of the culls, the
decoders of a cell, the parse of a style, and the vertices of each style. The output after the changes was the same as at
the base. nei-s11 had only the 5 tests of the package.

### Quality

| Measure | Base | nei-s8 | nei-s11 | nei-s12 |
|---|---:|---:|---:|---:|
| code lines of the fixture | 1,097 | 1,075 | 1,065 | 1,105 |
| comment and javadoc words of the fixture | 895 | 595 | 618 | 614 |
| words `one`, `multiple`, `skip` in the last `--words` run | | 112, 7, 8 | 100, 14, 8 | 112, 6, 8 |
| tests | pass | pass | pass | pass |

The first judges of nei-s11 and nei-s12 gave the same counts on the base: `judged 117 of 117 words: 81 one, 28 multiple,
8 skip`. Of the words with the verdict `multiple` at the end of nei-s11 and the verdict `one` at the end of nei-s12:

| Word | nei-s11 at the end | nei-s12 at the end |
|---|---|---|
| `to` | `toX`, `toY`, and `lowTo` for a last position or an end position | renamed. Only the preposition of `moveTo()` and `toString()` is left |
| `end` | `sliceEnd`, an index | renamed. Only the end of a phase of a `begin` method is left |
| `max` | `maxX`, `maxY`, `maxZ` of `containsBox()`, one block past the box | renamed to `limitX`, `limitZ`. The rows of `worldMaxHeight` outside the scope have the claim `inclusive`, and `world.getHeight()` is one past the top block |
| `i` | loop counters | renamed to `boxX`, `boxY`, `boxZ` |
| `z` | a split by quantity: positions from 4 origins, a displacement, a length, and a velocity | one row `the z axis` for `velocityZ`, `offsetZ`, `farthestZ`, and `z1`. The judge gave `y` the verdict `multiple` for the same coordinates of `renderChunkBounds()` |
| `move` | a length of a move, and a change of position | the same two definitions, with the verdict `one` |
| `style` | `rawStyle`, a `String`, and a `MobOverlayStyle` | `styleName`, a `String`, in a row with the type `MobOverlayStyle` |
| `start` | `computeSegmentStart()`, a position | `columnStart`, an index, and `computeTileStart()`, a position, both as `first of a range` |

The ledger `judged-words.md` has the verdicts of words that a rename took out of the code too, so `compare_ledgers.py`
counts 20 words `multiple` in nei-s11 and 10 in nei-s12.

nei-s11 moved `compileChunkFaces()` and the code of the compile out of `WorldOverlayRenderer` into
`MobOverlayDisplayList`, a change of 79 lines less in `WorldOverlayRenderer`. A Hunt of nei-s11 proposed the move. The
Hunts of nei-s12 didn't propose the move, and the code of nei-s12 has 40 lines more than the code of nei-s11.

The 4 changes that the lead of nei-s11 made after the code subagent:

| Change in nei-s11 | nei-s12 |
|---|---|
| a field `scan` in `MobOverlayDisplayList`, so `isCompileDue()` takes 3 parameters | left out. The review subagent judged the 4 parameters as the real inputs of the method |
| renames of 4 test loop counters | made. Hunt A proposed the renames, and the refactor subagent made the renames |
| a rewrite of the javadoc of `MobOverlayStyle` | made |
| a fix of 4 malformed rows of `words.md` | not needed. The last `--words` run: `judged 126 of 126 words: 112 one, 6 multiple, 8 skip` |

### Start and end of the cleanup

- The user's session took 2 turns, and each step subagent ran at depth 2.
- The guard didn't refuse a call.
- Claude Code refused 8 writes of report files in 7 of the 9 agents. Each agent then returned the report as text.
  The revision of 2026-12-05 has the reports as text.

## Next steps

1. Build and test the plan "Cleanup Lead Design" (path in the summary). The scripts `agent_cost.py`, `turn_cost.py`,
   `work_kinds.py`, `start_report_cost.py` and `turn_latency.py` in `~/.cache/narrative-eval/cleanup/analysis/` measure
   a trial in list prices. The candidates of `refactor-brief-candidates.md` fall away, because the plan has no refactor
   subagent.
2. Plan the cleanup of a large scope. gtnh-determinism has 184 Java files (28.6k lines) and 77 Python files (15.5k
   lines). The setup, Hunt, comment, and review subagents each open each file of the scope. The 7 files of the fixture
   are about 32k tokens. A first sketch:
   - the lead splits the scope by package into groups of about 10 files
   - the judge covers the whole package, because each word of a package has one sense
   - the Hunts and the comment subagents split by group
   - the refactor subagent stays one agent, because a rename changes several files
   - each group gets the `verify.py` of the language of the group
3. Run a trial of the revision with `/nar:cleanup` in the prompt.

## Thin lead

The user's session starts one lead subagent. The lead loads `nar:cleanup-lead`, and starts one subagent for each step:
setup, judge of the words, two Hunts, refactors, a second judge when words are open, comments, and review.

| Part | First version, in nei-s12 | Revision of 2026-12-05 |
|---|---|---|
| Start | a prompt hook at `cleanup` and the name of a skill for code | the command `/nar:cleanup`, which only the user runs, and a prompt hook that adds a suggestion of the command |
| Lead skill | `nar:cleanup` | `nar:cleanup-lead`, hidden from the `/nar:` menu |
| End of a cleanup | the end of the lead, or `/nar:cleanup-off` | the end of the lead, or the end of the turn of the user's session. `/nar:cleanup-off` is gone |
| Page cleanup | `verify.py --cleanup` | `verify.py --prose-cleanup`. A later turn passes the `--cleanup-base` that the first run printed |
| Reports | files in `.narrative_cache` | text in the final message of each subagent. The lead copies the parts of the reports with a placeholder in the template of the next step into the next brief |
| New names of the review | a third judge | the review subagent checks each new name with `--proposed` before the rename |

In Claude Code 2.1.329, a Write of a subagent fails for a file named `REPORT*`, `SUMMARY*`, `FINDINGS*` or `ANALYSIS*`
with the suffix `.md`. The user chose to follow the rule, and not to rename the files around the rule.

## Trigger trials

The trials of the revised start ran on a package of 3 Python files.

| Trial | Prompt | Result | Cost |
|---|---|---|---:|
| Command | `/nar:cleanup the billing package` | one lead, 7 step subagents at depth 2, 3 of 3 tests pass, 13.8 minutes | $5.49 |
| Suggestion | `/nar:python can you clean up the comments of the billing package?` | no edit, and a suggestion of `/nar:cleanup billing` | $0.23 |
| Page | `/nar:page clean up docs/notes.md` | `--prose-cleanup`, then `--cleanup-base` from the printed base | $0.54 |
| Depth 1 | the command, with `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` | the lead stops, and the report has the setting to raise | $0.21 |

When the lead is at the depth limit, Claude Code leaves the Agent tool out of the lead, and doesn't return `Subagent
nesting limit reached`. `nar:cleanup-lead` covers both cases.

## Answered items

- The user adopted `nar:hunt-gtnh` on 2026-12-05: 35% fewer cache reads for each Hunt, the same renames and errors,
  and 17% fewer refactors, at 9.7 against 11.7 in each run. The record R15-hunt-skill has the result.
- Two Hunts stay: one Hunt finds 10.7 of the 22 distinct refactors, and two Hunts find 15.5.
- The first judge doesn't run beside the Hunts. The Hunts would propose renames without the verdicts, and a later step
  would take the renames of the words with the verdict `multiple`.

## Open items

- The verdicts of the words come from the judges, so a count of the verdicts is the judges' own measure. The user labels
  the meaning of each word of the names of the base code and of nei-s11 and nei-s12 in the private file
  `names-gold.md` of the fixture, and `score_names.py` scores a trial against the labels.
- The two Hunts of nei-s12 read 5.54M, 25% more than the Hunts of nei-s11 without `nar:hunt-gtnh`. The Hunts took 21
  and 24 turns, against 17 and 19. The evidence is one run.
- The citations of `R15-referents` don't have a decision record. The rule comes from the session Narrative
  refactoring over comments. That session asked to keep this work out of the main checkout until the user's push.
- The judge brief of the Hunt comparison didn't have the scope note of nei-s11, so 8 words outside the scope got `one`
  in place of `skip`.

---

## Files

- the changes: this worktree, on master 17007f2, with a copy of the uncommitted work of worktree
  `narrative-refactor-comments-f76ee5`
- the plan of the thin lead: `~/.claude/plans/pasted-content-id-449b-load-n-stateless-hinton-of-1b0fd4d4-683e-43b9-8820-d31177654553.md`
- the trials: `~/.cache/narrative-eval/cleanup/nei-s*`. nei-s12 uses the prompt `nei-s12-prompt.txt`, with `/nar:gtnh`
  in front of the prompt of the fixture. The traces of the agents of nei-s12 are in `nei-s12/trace/`
- the trigger trials and the tiny fixture: `~/.cache/narrative-eval/dummy-cleanup/`, with `events.py` for a summary of
  a transcript
- the analysis scripts: `~/.cache/narrative-eval/cleanup/analysis/`. `subagent_files.py` measures a trial with a lead
  subagent
- the Hunt comparison: `~/.cache/narrative-eval/hunt-ab/`

[^1]: The source of nei-s8 and nei-s11 is the transcript of `run_fixture.py`. Claude Code writes the turns of a subagent
    at depth 2 only to the file of the subagent, so the source of nei-s12 is the session folder
    `~/.config/narrative-bugfind/claude-config/projects/-home-order--cache-narrative-eval-cleanup-nei-s12-repo/`. Each
    turn counts once. The sum of nei-s12 equals the cache reads of the result record of the trial. The result records of
    nei-s8 and nei-s11 have 0.94M and 0.98M more than the sum of the turns of the transcript.

[^prices]: Prices of claude-opus-5-5 in US dollars for each million tokens: $20 of output, $0.20 of cache reads, $5 of
    cache writes for 5 minutes, $8 of cache writes for 1 hour, and $4 of other input. The script
    `~/.cache/narrative-eval/cleanup/analysis/agent_cost.py` sums the agent files of each trial.
