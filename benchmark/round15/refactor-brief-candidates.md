# Refactor Brief Candidates

## Summary

- Conclusion: candidates 1, 3, 4 and 5 together would cut about $3 of the $28.01 of nei-s12 at list prices. nei-s12
  would then cost about $25, and nei-s8 cost $22.06. Candidate 4 saves the most, about $2. The refactor subagent spent
  about 29 of 72 turns on runs of `verify.py --words` and rows of `words.md`, when the context was 200k to 390k tokens.
- Cause of the gap to nei-s8: in nei-s12 the code work took 162 turns in 6 agents and cost $17.27. In nei-s8 the code
  work took 55 turns in 1 agent and cost $6.22. The judges and the Hunts cost $5.11 less in nei-s12.
- Status: the estimates come from the transcripts of the agents of nei-s12. I haven't tested a candidate.
- Next step: the plan "Cleanup Lead Design" of 2026-12-06 moves the code work and the review back into the lead,
  and takes candidates 4 and 5. Trial nei-s13 tests the plan.

## Choice

The refactor subagent cost $7.77 of the $28.01 of nei-s12. Candidates 2 and 4 cut the same turns, so take one of the
two.

| Candidate | Estimated saving | Risk to quality |
|---|---:|---|
| 4. Rows of `words.md` in the second judge | $1.50 to $2.20 | medium. The second judge runs on each cleanup with a rename, and writes the rows of new names |
| 2. Short output of `--words` | $1.20 to $1.60 | low. The output has each name without a row, and leaves the word descriptions out |
| 5. A 1-hour cache for the lead subagent | $0.70 | low. The lead's text and turns stay the same |
| 3. `nar:hunt-gtnh` in place of nar:core and nar:gtnh | $0.45 | medium. The refactor subagent doesn't load the rules for the comments of new code |
| 1. No review lists in step 6 | $0.15 | low. The comment subagent and the review subagent judge the review lists |

## Cost of nei-s12

The list price of each agent for each kind of token:[^1]

| Agent | Turns | Output | Cache writes | Cache reads | Total |
|---|---:|---:|---:|---:|---:|
| Refactor subagent | 72 | $2.42 | $1.91 | $3.44 | $7.77 |
| Hunt A and Hunt B | 45 | $3.31 | $2.02 | $1.11 | $6.44 |
| Review subagent | 34 | $1.21 | $0.99 | $0.97 | $3.16 |
| Comment subagent | 31 | $1.13 | $0.88 | $0.75 | $2.76 |
| First judge | 18 | $1.43 | $0.85 | $0.29 | $2.58 |
| Lead subagent | 11 | $0.74 | $1.58 | $0.05 | $2.37 |
| Second judge | 13 | $0.58 | $0.88 | $0.26 | $1.72 |
| Setup subagent | 12 | $0.20 | $0.38 | $0.12 | $0.70 |
| Your session | 2 | $0.04 | $0.46 | $0.00 | $0.51 |
| All agents | 238 | $11.06 | $9.96 | $6.99 | $28.01 |
| nei-s8, all agents | 159 | $8.58 | $8.53 | $4.95 | $22.06 |

The turns of the refactor subagent by work:

| Work | Turns | Cost |
|---|---:|---:|
| runs of `--words`, reads of the output, and rows of `words.md` | 33 | $3.52 |
| refactors, renames, and reads of the code | 20 | $2.23 |
| report | 2 | $0.59 |
| check of behaviour and tests | 8 | $0.58 |
| runs of `--cleanup` | 4 | $0.36 |
| skill loads and first reads | 3 | $0.36 |
| review lists | 2 | $0.14 |

4 of the 33 turns of the words work were reads of the files of proposed rows and the ledger before the first refactor.

## Code work

The code work is each step of a cleanup but the judges and the Hunts. In nei-s8, your session was the lead and did the
code work. In nei-s11, your session and one code subagent did the code work. In nei-s12, the lead subagent and the
setup, refactor, comment and review subagents did the code work.

| Measure | nei-s8 | nei-s11 | nei-s12 |
|---|---:|---:|---:|
| agents of the code work | 1 | 2 | 6 |
| turns of the code work | 55 | 91 | 162 |
| cost of the code work | $6.22 | $11.15 | $17.27 |
| cost of the judges and the Hunts | $15.85 | $10.33 | $10.74 |
| cost of the trial | $22.06 | $21.48 | $28.01 |

A turn of the code work cost about $0.11 in each trial, so the cost rises with the count of turns. The turns of the code
work by kind:

| Kind of work | nei-s8 turns | nei-s12 turns | nei-s8 cost | nei-s12 cost |
|---|---:|---:|---:|---:|
| runs of `--words`, reads of the output, and rows | 10 | 41 | $1.03 | $4.27 |
| reads and searches of the sources | 14 | 34 | $1.30 | $3.58 |
| runs of `--cleanup`, the output, and the review lists | 9 | 28 | $0.74 | $1.93 |
| starts of subagents | 3 | 7 | $0.51 | $1.40 |
| reports | 1 | 8 | $0.10 | $1.36 |
| edits of the sources | 10 | 13 | $1.12 | $1.37 |
| triage file | 2 | 9 | $0.31 | $1.00 |
| tests and the check of behaviour | 4 | 12 | $0.94 | $0.86 |
| skill loads, your session, and other | 2 | 10 | $0.17 | $1.50 |
| all | 55 | 162 | $6.22 | $17.27 |

Each code agent of nei-s12 loaded the skills, opened the sources, opened the review lists, and wrote a report. In the
comment subagent and the review subagent, these four kinds of work cost $1.16 and $1.25. Three agents of nei-s12 ran
`--words`, and the refactor subagent and the review subagent took 36 turns for runs of `--words` and rows. The lead of
nei-s8 rewrote whole files with 4 writes, and the lead of nei-s8 didn't write a report to another agent.

The rules changed between nei-s8 and nei-s12, so part of the turns can come from the rules and not from the split. The
check of behaviour and the files of proposed rows are new in nei-s12.

## Candidate 4: rows of `words.md` in the second judge

The refactor subagent moved the rows of the renames from the files of proposed rows to `words.md`, wrote rows for new
names, and ran `--words` until each name had a row. The second judge starts at about 20k tokens, and takes the steps of
R15-referents for rows already. The words work cost $3.52 in the refactor subagent. The second judge would take about 8
more turns for the rows, and the turns would cost about $0.80. The context of the judge would be 100k to 180k tokens in
these turns.

Refactor brief:

> Before: ~~4. Move each rename's row from `.narrative_cache/proposed-a.md` or `.narrative_cache/proposed-b.md` to
> `.narrative_cache/words.md`. Take the steps of R15-referents for each new name without a row.~~
>
> Before: ~~7. Run `VERIFY --words --files FILES` until the run doesn't fail on a row of words.md.~~

The report of the refactor subagent has each new name in place of the last line of `--words`:

> Before: Return these items as short lists in your final message: the merged list with each refactor and each rename
> made or left out with the reason, each code change with the file and the line, each behaviour change, each cut of dead
> code, the behaviour check at the base and at the end, and ~~the last line of the last `--words` run~~.
>
> After: … the behaviour check at the base and at the end, and *each new name of a field, a method, a class, or a
> parameter. For a rename, give the name at the base too*.

Lead step 5:

> Before: 5. **Second judge.** When ~~the last `verify.py --words` line in the refactor report has open words~~, start a
> new judge with the brief of step 2.
>
> After: 5. **Second judge.** When *the refactor report has a new name*, start a new judge with the brief of step 2*,
> and the new names of the refactor report*.

Brief of the word judge, a new step before the judging:

> *For each new name of the refactor report, move the row of the name from `.narrative_cache/proposed-a.md` or
> `.narrative_cache/proposed-b.md` to `.narrative_cache/words.md`. Take the steps of R15-referents for each new name
> without a row.*

In the two diagrams, a solid arrow is a brief, and a dashed arrow is a report.

Before:

```mermaid
sequenceDiagram
    participant Lead
    participant Refactor as Refactor subagent
    participant Judge as Second judge
    Lead->>Refactor: brief with the two Hunt reports
    Note over Refactor: refactors and renames,<br/>rows of words.md,<br/>verify.py --words until each name has a row
    Refactor-->>Lead: report with the last --words line
    opt the --words line has open words
        Lead->>Judge: brief of the word judge
        Note over Judge: verdicts of the open words
        Judge-->>Lead: verdicts
    end
```

After:

```mermaid
sequenceDiagram
    participant Lead
    participant Refactor as Refactor subagent
    participant Judge as Second judge
    Lead->>Refactor: brief with the two Hunt reports
    Note over Refactor: refactors and renames
    Refactor-->>Lead: report with the new names
    opt the report has a new name
        Lead->>Judge: brief of the word judge and the new names
        Note over Judge: rows of the new names,<br/>verdicts of the open words
        Judge-->>Lead: verdicts
    end
```

## Candidate 2: short output of `--words`

In turns 30 to 70, the refactor subagent opened the output of `--words` in 14 parts. Each output had 574 to 613 lines
and about 30k tokens. For each word without a verdict, the output has the names of the word with type and place, and
the rows of the word. The refactor subagent needs only the names without a row and the rows that can't be read. A new
option `--rows` prints all of these, and the line `judged M of N words`. The agent opens the whole output of `--rows`,
and doesn't filter the output.

> Before: 7. Run `VERIFY --words --files FILES` until the run doesn't fail on a row of words.md.
>
> After: 7. Run `VERIFY --words *--rows* --files FILES` until the *output doesn't have a name without a row, or a row
> that can't be read*.

## Candidate 5: cache of the lead subagent

Claude Code keeps the cache of the context of a subagent for 5 minutes. The lead waits for each step for 2 to 20
minutes, so in 5 of 11 turns the lead wrote the whole context to the cache again. The cache writes of the lead cost
$1.58, and the cache reads of the lead cost $0.05. If the cache lasted 1 hour, the lead would write each token once. A
write for 1 hour costs $8 per million tokens in place of $5, so the cache of the lead would cost about $0.95 in all.

Claude Code 2.1.329 reads `experimental.cacheTtl` in the definition of an agent type. The command starts the lead as a
new agent type `cleanup-lead` of the plugin:

```markdown
---
name: cleanup-lead
description: The lead of a Narrative cleanup. Only the command /nar:cleanup starts this agent.
experimental:
  cacheTtl: 1h
---
```

> Before: Start one subagent with this brief, and don't load another skill or open a source file for the cleanup:
>
> After: Start one subagent *of the type `nar:cleanup-lead`* with this brief, and don't load another skill or open a
> source file for the cleanup:

I found the field `experimental.cacheTtl` in the text of the settings schema in the program of Claude Code. When I build
this candidate, I check the field on the tiny fixture by the count of 1-hour cache writes in the agent file of the lead.

## Candidate 3: skill of the refactor subagent

The context of each turn of the refactor subagent had 44k tokens of nar:core and nar:gtnh. `nar:hunt-gtnh` has about 21k
tokens of rules for names, words, dead code and Java code. `nar:hunt-gtnh` doesn't have the list of code changes of
**Cleaning up comments**, so step 3 gets the list.

> Before: Load ~~nar:core and LANGUAGE SKILL~~ with the Skill tool.
>
> After: Load *REFACTOR SKILL* with the Skill tool.

> Before: 3. Make each refactor and each rename of the merged list in one tree, ~~by step 1 of **Cleaning up comments**
> in nar:core~~.
>
> After: 3. Make each refactor and each rename of the merged list in one tree. *A code change can be a rename, a type or
> an enum, a class, a shared function, an exception class, a parse of the input where the input enters the program, or
> a fix of a defect from the text of a comment.*

The lead's list of placeholders gets one entry:

> *REFACTOR SKILL: `nar:hunt-gtnh` for Java in a GTNH mod, or nar:core and LANGUAGE SKILL for another language*

## Candidate 1: review lists

The refactor subagent opened the review lists in 2 turns. The context was about 290k tokens in each turn.

> Before: 6. Run `VERIFY --cleanup` on the files, fix each finding of a code check, ~~and open the review lists~~.
>
> After: 6. Run `VERIFY --cleanup` on the files, and fix each finding of a code check. *The comment subagent judges the
> review lists.*

## Weaknesses

- The estimates come from one transcript of each step. A second run of the refactor step can take another number of
  turns. In nei-s11 the code subagent cost $5.24, and in nei-s12 the refactor subagent cost $7.77.
- After candidate 4, the second judge runs on each cleanup with a rename. In nei-s8, nei-s11 and nei-s12, each refactor
  subagent made renames, so the second judge ran on each trial.
- After candidate 4, a name without a row stays in the code from the refactor step to the second judge. When the second
  judge crashes, the names stay without a row, and the comment subagent's run of `--words` fails on the names.
- After candidate 3, the refactor subagent writes the javadoc of a new method without the javadoc rules of nar:gtnh.
  The comment subagent triages each comment and javadoc of the files after the refactors.
- Claude Code 2.1.329 has the field of candidate 5 under `experimental`. Anthropic can rename or drop the field in a
  version after 2.1.329, and the lead then runs with a cache of 5 minutes again.
- The candidates don't close the gap to nei-s8. The table under **Code work** has the cause of the gap.

---

## Method

Before a full trial, I test the chosen candidates on the refactor step from a saved state. The seed has the judged words
of the Hunt comparison, and the reports of the `nar:hunt-gtnh` Hunts 1 and 2 as Hunt A and Hunt B. The test has 2 runs
of the base brief and 2 runs of the new brief. The 4 runs cost about $30 at list prices. When the new brief has
candidate 4, each run has a second judge after the refactor step. The measures are the list price by kind of token, the
minutes, the tests, and the refactors made of each merged list.

[^1]: Prices of claude-opus-5-5 in US dollars per million tokens: $20 of output, $0.20 of cache reads, $5 of cache
    writes for 5 minutes, $8 of cache writes for 1 hour, and $4 of other input. The sum of the agents at these prices
    equals the cost in the result record of each trial. The source is the session folder of each trial under
    `~/.config/narrative-bugfind/claude-config/projects/`. The scripts are `agent_cost.py` and `turn_cost.py` in
    `~/.cache/narrative-eval/cleanup/analysis/`. A script sorted each turn of the refactor subagent into one kind of
    work by the tool calls of the turn. The words work has each run of `--words`, each read of the output after the
    run, and each command on `words.md`, the files of proposed rows, or the ledger.
