# Cleanup Token Costs

## Summary

- Conclusion: the fixes of 2026-12-05 to the words workflow cut the cost of the second judge from 11.49M to 2.32M cache
  reads, but the second judge was 29% of the cache reads of nei-s9. Skill text, hidden thinking, and the Java sources
  make up 60% of the re-read tokens of nei-s10, and each agent reads this text again on each turn. Hidden thinking is a
  fixed cost of the work. To cut more, the workflow has to take fewer turns at a large context, and load less skill text
  into the judges and the Hunts.
- Status: the measures come from one trial of each version, nei-s9 and nei-s10 of 2026-12-05. The savings of each change
  below are estimates from nei-s10.
- Next step: choose the changes to try, and run one more trial on the fixture nei-overlay for each change.

## Trials at list prices

Each trial on the fixture nei-overlay is measured at the list prices of claude-opus-5-5, by kind of token.[^prices]
The measures of nei-s9 and nei-s10 in the sections after this table are cache reads. Cache reads were 22% to 25% of
the cost of nei-s8, nei-s11 and nei-s12.

| Trial | Design | Minutes | Output | Cache writes | Cache reads | All |
|---|---|---:|---:|---:|---:|---:|
| nei-s8 | the lead makes the code changes | 50.3 | $8.58 | $8.53 | $4.95 | $22.06 |
| nei-s11 | thin lead, one code subagent | 52.4 | $8.61 | $7.83 | $5.04 | $21.48 |
| nei-s12 | thin lead, setup, refactor, comment and review subagents | 70.1 | $11.06 | $9.96 | $6.99 | $28.01 |
| nei-s13 | lead subagent with a cache of 1 hour makes the code changes and the review | 46.6 | $8.04 | $6.84 | $4.16 | $19.04 |

## Terms

- context: the tokens that an agent reads on one turn. The agent reads the whole context again on each turn, as cache
  reads
- re-read tokens: the tokens of one item, such as the output of a tool, times the turns of the agent after the item
- second judge: the judge subagent that the lead starts after the renames, for the words that the renames opened again

## Recommended changes

The changes are in the order of the estimated saving. The estimates overlap. A change that cuts turns also cuts the
re-read skill text of those turns.

| Change | Kind of change | Cost in nei-s10 | Estimated saving |
|---|---|---:|---:|
| Small skills for the judges and the Hunts | packaging of the skills | 3.88M | 2.6M |
| Output of `verify.py` in a fixed file | `verify.py` and the hook of nar | 2.00M | 2.0M |
| A code subagent for the code change, the triage and the prose review | workflow rule | 9.74M | 1.9M |
| Shorter output of `verify.py --words` | `referents.py` | 2.14M | 1.0M |
| A file of proposed rows for each Hunt | `referents.py` and the Hunt step | 1.38M | not estimated |

### Small skills for the judges and the Hunts

The lead writes the code and the comments of the cleanup with the full nar:core and nar:gtnh, and the `verify.py` runs
of the lead check the final code. The judges and the Hunts don't write code. Each agent loads nar:core and nar:gtnh
before the first tool call, and the two skills have about 45k tokens. The four subagents re-read 3.88M tokens of skill
text, and the lead re-read 2.59M.

A judge writes the rows of `words.md` and the verdicts of the ledger `judged-words.md`. A judge uses the steps for the
words of a new name and the format of the table, and these rules are a few thousand tokens. A skill such as `nar:words`
with only these rules would have about 5k tokens. The two judges took 42 turns after the skill load, so the two judges
would read about 1.8M tokens less.

A Hunt proposes the new names, so a Hunt needs the rules for names besides the steps for the words:
- one sense for each word in the names and the comments of a package
- the names of guards
- the two term tests
- a descriptive word in a term is a claim
- the naming rules of nar:gtnh

The two Hunts took 40 turns after the skill load, so the two Hunts would read about 0.9M tokens less with a skill of
about 25k tokens with these rules. `build_skills.py` can build the small skills from the source files of the rules, so
each rule has one source text.

### Output in a fixed file

In 11 turns of nei-s10, an agent only read the output file of the `verify.py` run of the turn before, and the output was
under 3k tokens.[^2] The agents read 2.0M tokens of context in these turns. The agents redirected the `verify.py` runs
to files. When an agent pipes the output of `verify.py` into a filter such as `tail`, the hook of nar blocks the call
and prints a message with the advice to write the output to a file.

The hook blocks a pipe, so an agent can't read part of the output through a filter. The hook doesn't check a redirect to
a file. The pattern `VERIFY_PIPE` of `hooks/narrative_hooks.py` doesn't match `verify.py . > out.txt; tail out.txt`, and
the hook writes an event only for a `Read` of the review lists. When the agent doesn't redirect the output, the whole
output is in the result of the run. An agent still needs a file for a long output, such as the 70 to 116 KB of each
`verify.py --words` run in nei-s10. The longest output that one result of the Bash tool shows isn't measured here.

The change has three parts, and the hook still blocks a partial read of the output:
- `verify.py` writes the whole output to a fixed file, such as `.narrative_cache/verify-output.txt`.
- When the output is shorter than a limit, `verify.py` prints the whole output. The limit is below the longest output of
  one Bash result. For a longer output, `verify.py` prints the counts of the findings and the path of the file.
- The path of the file is fixed, so the hook can block `grep`, `head`, `tail`, and `sed` on the file. The hook can also
  write an event for a `Read` of the file. The hook writes such an event for a `Read` of the review lists.

The message of the hook for a pipe changes too:

> Before: Narrative: run verify.py without a pipe. The findings are on stdout, and the file of the three review lists is
> named on the last line of the output. ~~To keep the output, write the output to a file and read the whole file.~~
>
> After: Narrative: run verify.py without a pipe *or a redirect*. The findings are on stdout, and the file of the three
> review lists is named on the last line of the output. *verify.py writes the whole output to
> .narrative_cache/verify-output.txt. When stdout has only the counts of the findings, read the whole file.*

When the limit is below 70 KB, a smaller page of `referents.py`, such as 15 words in place of 40, would put the words
output in the result of the run too.

A run of `verify.py` now:

```mermaid
sequenceDiagram
    participant agent as Agent
    participant verify as verify.py
    participant file as Output file in .scratch
    agent->>verify: run, with the output redirected to the file
    verify->>file: findings and review list path
    verify-->>agent: exit code
    Note over agent: the next turn reads the whole context
    agent->>file: Read
    file-->>agent: findings and review list path
```

A run of `verify.py` with the fixed file:

```mermaid
sequenceDiagram
    participant agent as Agent
    participant verify as verify.py
    participant file as verify-output.txt
    participant hook as Hook of nar
    agent->>verify: run
    verify->>file: findings and review list path
    alt output shorter than the limit
        verify-->>agent: findings and review list path
    else longer output
        verify-->>agent: counts of the findings and path of the file
        Note over agent: the next turn reads the whole context
        agent->>file: Read
        Note over hook: writes an event for the Read, and blocks grep, head, tail, and sed on the file
        file-->>agent: findings and review list path
    end
```

Legend of both diagrams: a solid arrow is a call, and a dashed arrow is a result.

### Code subagent

The lead took 44 turns after the Hunts and read 9.74M tokens in those turns. The context of the lead grew from 142k to
293k tokens in those turns. In those turns the lead changed the code, wrote the triage, and took the prose review. A
fresh subagent for the same work would start at about 92k tokens: skill text, the system prompt, and the Java sources.
The lead started those turns at 142k tokens, so the subagent would read about 50k tokens less on each turn, or 2.2M over
44 turns. The turns of the lead to brief the subagent and to read the report cost about 0.3M. This estimate is for a
subagent with the same 44 turns.

The workflow now:

```mermaid
flowchart TD
    lead([Lead]) -->|brief| judge1([First judge])
    judge1 -->|rows and verdicts| words[(words.md and judged-words.md)]
    lead -->|brief and the multiple words| hunts([Hunt A and Hunt B])
    hunts -->|proposed rows| words
    hunts -->|refactors and renames| lead
    lead -->|code changes, triage, prose review| code[Files of the scope]
    lead -->|brief and the open words| judge2([Second judge])
    judge2 -->|rewrite of each row and each verdict| words
```

The workflow with the code subagent and a file of proposed rows for each Hunt:

```mermaid
flowchart TD
    lead([Lead]) -->|brief| judge1([First judge])
    judge1 -->|rows and verdicts| words[(words.md and judged-words.md)]
    lead -->|brief and the multiple words| hunts([Hunt A and Hunt B])
    hunts ==>|proposed rows| proposals[(proposed rows of each Hunt)]
    hunts -->|refactors and renames| lead
    lead ==>|merged list of refactors and renames| coder([Code subagent])
    proposals ==>|rows of the names in the merged list| coder
    coder ==>|rows of the new names| words
    coder ==>|code changes, triage, prose review| code[Files of the scope]
    coder ==>|report| lead
    lead -->|brief and the open words| judge2([Second judge])
    judge2 -->|verdicts of the open words| words
```

Legend of both diagrams:
- rounded node: an agent
- cylinder: a file in `.narrative_cache`
- rectangle: the Java files of the scope
- thick arrow: a call that the change adds or moves

### Shorter words output

The words output was 9% of the re-read tokens. Two parts of the output are longer than the reader of the output needs:
- The first `--words --name` run of each Hunt printed all rows of each judged word of the names, such as 18 rows for
  `cell`: 31k tokens for Hunt A and 26k tokens for Hunt B. For a word with a verdict, the reason of the ledger, such as
  `the axis across moveAxis`, names the definition in one line.
- The first judge read each batch of words twice. The first read had the names of each word, and the judge wrote the
  rows from the names. The second read had the rows, and the judge gave the verdicts from the rows.

### Proposed rows of each Hunt

Both Hunts appended rows with `(proposed)` to `words.md` at the same time, and Hunt B changed the rows of Hunt B by line
numbers 502 to 616. An edit by line numbers after an append of the other Hunt changes the wrong rows. The rows of the
proposals that the lead didn't take stayed in the table. The second judge wrote `dump.py` and `stale.py` to find rows of
names that weren't in the code, and wrote the whole table of 745 lines again with one Write.

The change:
- Each Hunt writes the proposed rows to a file of the Hunt, such as `.narrative_cache/proposed-a.md`, and `referents.py
  --name` reads the rows of the proposed names from that file.
- After the lead picks the renames, the lead or the code subagent moves the row of each rename to `words.md`.

The two Hunts then write to different files, and `words.md` has only the rows of names in the code. The saving isn't
estimated. Most of the 1.38M is the rewrite of the table by the second judge, and the lead or the code subagent takes
one more step to move the rows.

## Weaknesses

- The evidence is one trial of each version. The renames differ between runs. When the code is the same, the renames of
  nei-s9 left 41 words open and the renames of nei-s10 left 50.
- Rules of nar:core outside the naming rules can still shape the names that a Hunt proposes, and the transcript of
  nei-s10 doesn't have a record of the rules that the Hunts used. In a trial with the small skills, check the proposed
  names, the renames, and the verdicts against nei-s10, besides the token count.
- A long output in the fixed file still costs a turn to read the file. In nei-s10, 13 turns read an output file of 3k
  tokens or more. The agents read 2.1M tokens of context in these turns.
- The workflow with a code subagent has one more handoff. The lead of nei-s10 used the Hunt reports and the judge
  reports while the lead changed the code, and the brief of the code subagent has to name the merged list and the
  reasons behind each rename.

## Net LOC after a rename

`verify.py --cleanup` reported a net LOC of +102 in nei-s10 for a change that git counts as −7 lines, and the lead spent
two turns on an explanation of the +102. The base of the measure didn't have `MobOverlayDisplayList.java`, so each line
of `MobOverlayDisplayLists.java` counted as new code. nei-s10 ran on dfa4a25, and the base of a cleanup at dfa4a25 is
the snapshot at the first load of a Narrative skill in the session. From 6d81f61 of 2026-12-05 on, the base is the
snapshot at the start of the turn of the first `verify.py --cleanup` run. The measure on the tree of nei-s10 hasn't run
again with 6d81f61.

---

## Measures

Re-read tokens by kind of item:[^1]

| Item | nei-s9 | nei-s10 | Share in nei-s10 |
|---|---:|---:|---:|
| skill text | 9.28M | 6.30M | 26.8% |
| hidden thinking | 8.84M | 4.61M | 19.6% |
| Java sources | 4.84M | 3.24M | 13.8% |
| words output | 3.61M | 2.14M | 9.1% |
| system prompt and tool definitions | 2.94M | 2.04M | 8.7% |
| other Bash output | 2.46M | 1.25M | 5.3% |
| own Write input | 1.74M | 0.86M | 3.6% |
| subagent reports | 0.81M | 0.80M | 3.4% |
| review lists | 0.51M | 0.79M | 3.4% |
| own Bash input | 1.04M | 0.78M | 3.3% |
| other items | 3.00M | 0.68M | 2.9% |
| total | 39.07M | 23.49M | 100% |

The lead's phases, split at each subagent call:

| Phase | nei-s9 turns | nei-s10 turns | nei-s9 cache reads | nei-s10 cache reads |
|---|---:|---:|---:|---:|
| before the first judge | 14 | 12 | 1.10M | 0.86M |
| between the first judge and the Hunts | 2 | 3 | 0.23M | 0.35M |
| between the Hunts and the second judge | 37 | 31 | 7.67M | 6.20M |
| after the second judge | 17 | 13 | 4.77M | 3.54M |

[^1]: The source is the transcript of each trial, `~/.cache/narrative-eval/cleanup/nei-s9/transcript.jsonl` and
    `nei-s10/transcript.jsonl`. The growth of the context between two turns of an agent is exact. The growth is split
    over the tool results and the tool inputs between the two turns at 2.6 characters a token, and the growth that these
    items don't cover counts as hidden thinking. Two agents of nei-s10 read the 7 Java files of the scope in one turn
    each, and the context of each grew by 32.3k tokens, about 2.3 characters a token for Java.

[^2]: A turn counts as a read of an output file when the only call of the turn is a `Read` of a file in `.scratch` that
    a `verify.py` run of the turn before wrote. The size of the output is the size of the result of the `Read`.

[^prices]: Prices in US dollars for each million tokens: $20 of output, $0.20 of cache reads, $5 of cache writes for 5
    minutes, $8 of cache writes for 1 hour, and $4 of other input. The script
    `~/.cache/narrative-eval/cleanup/analysis/agent_cost.py` sums the agent files of a trial, and the sum equals the
    `total_cost_usd` of the result record of the trial.
