# Shlemiel steps in a Narrative cleanup

## Summary

- Conclusion: five steps of a codebase cleanup repeat work that an earlier step did. Together the five steps add about
  325k tokens to the contexts of the subagents of one cleanup, and cause about 3.6M cache-read tokens.
- Status: measured on the NEI mob overlay trials nei-s6, nei-s7 and nei-s8. The costs of fixes 2 and 4 are in each
  trial, and the cost of fix 5 is in two trials. The second judge pass is the cost of a rule that the trial leads
  haven't followed. Fix 3 is an estimate from one read-only rerun of a trial.
- Next step: pick the fixes to make. The rules and the tools stay as they are until you pick a fix.

## Terms

- the lead is the main agent of a cleanup
- a judge is the subagent of the step **Judge the words** of **Cleaning up a codebase** in `nar:core`. The judge
  writes `words.md`, the rows of the names, and `judged-words.md`, the ledger of a verdict for each word
- a hunt is one of the two subagents of the step **Hunt**
- the key of a word is a hash of the names of the word. A verdict counts only while the key is the same
- a cache read is a token of the context that a turn of an agent reads again. Each turn reads the whole context, so the
  tokens of a tool result count once as a cache write, and again in each later turn of the agent

## Recommended fixes

Each number is the mean of the three trials for one cleanup. The rows are in order of the tokens of repeated work.

| # | Repeated work | Tokens added | Cache reads | Fix |
|---:|---|---:|---:|---|
| 1 | A second judge pass after the renames, because a rename changes the key of each word of the name | 219k | 2.2M | rule |
| 2 | Each hunt reads all of `words.md` and `judged-words.md` | 38k | 0.6M | rule |
| 3 | Step 3 of R15-referents runs the `--words --name` command again, and prints the rows of the judged words again | 38k | 0.3M | rule and tool |
| 4 | The judge loads `nar:gtnh` and `nar:repo` | 21k | 0.39M | rule |
| 5 | The judge reads the source of `referents.py` for the columns of `words.md` | 9k | 0.1M | tool |

### Fix 1, one subagent for the second judge pass

After the renames of nei-s6, 62 of 109 verdicts stop counting, and `verify.py --words` lists 88 words again. The rule
asks for a new subagent for each word. Each new subagent loads the skills (45.6k tokens) and the files of the scope
(32k tokens) again. The recommendation is one subagent for all the words that `verify.py --words` lists again.

`core/rules/writing-a-comment.md`, **Cleaning up a codebase**, step 1:

> Before: When `verify.py --words` ~~lists a~~ judged ~~word~~ again after ~~a rename~~, give the ~~word~~ to a new
> subagent with the same task.
>
> After: When `verify.py --words` *prints* judged *words* again after *the renames*, give the *words* to *one* new
> subagent with the same task.

After fix 1, the second pass still costs about one judge pass. **Weaknesses** has a second option, a change of
`referents.py`.

### Fix 2, the rows of `multiple` words in the hunt prompt

A hunt needs the rows of the words with the verdict `multiple`, which are 27% to 45% of the characters of `words.md`.
The task of the judge requires these rows in the report of the judge. After the `--name` fix in the main checkout, each
`verify.py --words --name` run prints the rows of each judged word of the proposed names too.

`core/rules/writing-a-comment.md`, **Cleaning up a codebase**, step 2:

> Before: 2. **Hunt.** Give two subagents with a fresh context the files of the scope and these questions:
>
> After: 2. **Hunt.** Give two subagents with a fresh context the files of the scope, *the words with the verdict
> `multiple` from the report of* **Judge the words** *with the rows of each definition,* and these questions:

> Before: Which words have the verdict `multiple` in ~~`.narrative_cache/judged-words.md`~~? For each such word,
> propose a new word by `R15-one-word` for each definition but one. Give the rows of each definition from
> ~~`.narrative_cache/words.md`~~.
>
> After: Which words have the verdict `multiple` in *the report of* **Judge the words**? For each such word, propose a
> new word by `R15-one-word` for each definition but one. Give the rows of each definition from *the report*.

`core/rules/comments.md`, R15-referents:

> Before: When an agent gives you a task, such as a hunt, use the rows that the agent wrote in `words.md`.
>
> After: When an agent gives you a task, such as a hunt, use the rows that the agent wrote in `words.md`*.
> `verify.py --words --name` prints the rows of each word of the names. Don't open `words.md` to judge a word.*

### Fix 3, a second run for the open words only

Step 1 of R15-referents writes the row of the new name before step 2. So the output of step 2 has each row of a judged
word side by side. In the read-only rerun of the 70 names of hunt A of nei-s7, 43.5k of the 58.8k characters are rows
of judged words. The recommendation is a second run that prints the words without a verdict.

`core/rules/comments.md`, R15-referents, step 3:

> Before: 3. **Judge each word.** Run the command of **Write the rows** again. The review list of the run has the rows
> of each word ~~of `words.md`~~ side by side. For each word, judge whether the rows have one definition or multiple
> definitions.
>
> After: 3. **Judge each word.** *Judge a word with a verdict from the rows of the output of* **Write the rows**. Run
> the command of **Write the rows** again *with `--open`*. The review list of the run has the rows of each word
> *without a verdict* side by side. For each word, judge whether the rows have one definition or multiple definitions.

Tool change: an `--open` option of `referents.py` and of `verifycore.addArguments()`. When the run has `--name` and
`--open`, the run prints the words of the names without a verdict that counts in the ledger.

### Fix 4, nar:core alone for the judge

The judge leaves the code as it is, and follows R15-referents of `nar:core`. The judge needs the path of the
`verify.py` of the language skill, and the lead has the path.

`core/rules/writing-a-comment.md`, **Cleaning up a codebase**, step 1:

> Before: `Load nar:core ~~and the language skill of the files~~. Take the steps of R15-referents for a cleanup of
> FILES, until the last line of verify.py --words --files FILES is judged M of M words. ...`
>
> After: `Load *only* nar:core. Take the steps of R15-referents for a cleanup of FILES *with the command VERIFY --words
> --files FILES*, until the last line *of the command* is judged M of M words. ...` *Put the path of the `verify.py`
> of the language skill of the files in place of VERIFY.*

### Fix 5, the header of `words.md` in the output

The run prints the header of the ledger, and doesn't print the header of `words.md`. The judges of nei-s7 and nei-s8
opened `referents.py` for the columns.

> Before: `no row in words.md`
>
> After: `no row in words.md`*. Write a row for each name under the header
> `| Word | Name | Type | Quantity | Example |`*

## Weaknesses

- After fix 1, the second judge pass still costs about one judge pass. The judge pass of nei-s6 added 219k tokens. A
  second option is a change of `referents.py`. After the change, a verdict counts after a rename when each name of the
  word has a row in `words.md`. Then a verdict counts for a word whose new name has a second definition, unless an
  agent judged the new name. A hunt takes steps 1 to 4 of R15-referents for each name that the hunt proposes. A rename
  by the lead outside the list of a hunt doesn't get that check.
- The trial leads haven't run the second judge pass. The lead of nei-s6 had the rule and renamed names, and didn't
  start a subagent after the hunts.
- Fix 2 depends on the report of the judge. When the report leaves out the rows of a `multiple` word, the hunt doesn't
  have the rows. The task of the judge in **Cleaning up a codebase** has the words `list in the report each word with
  the verdict multiple and the rows of each definition`. Check the report of the judge in the next trial.
- Fix 3 is an estimate. The trials ran before the `--name` fix of the main checkout, and the 74% share comes from one
  rerun. The hunts of nei-s8 ran before the fix, and ran `--name` 139 and 159 times for 73 and 56 names.
- Fix 4 can fail by literal compliance. `nar:core` tells an agent to load `nar:repo` and the language skill with
  `nar:core`, so a judge can load both skills anyway. The judge can also lose naming rules that bear on a verdict. Run
  a trial of the judge with each prompt to test both.
- Each number comes from one fixture of 7 files and 685 declarations. The cost of fixes 1 to 3 grows with the number
  of words in the scope.

---

## Measurements

### Cost of each step in one cleanup

The mean of nei-s6, nei-s7 and nei-s8.[^1][^2]

| Step | Characters read | Tokens added | Cache reads |
|---|---:|---:|---:|
| Skill text, each subagent | 121k | 45.6k | 0.5M to 0.8M |
| Six source files, each subagent | 68k to 72k | 32k | 0.5M |
| `words.md` and `judged-words.md`, two hunts | 110k | 55k | 0.86M |
| `--words --name` output before the fix, two hunts | 149k | 65k | 0.35M |
| `--words --files` pages, judge | 98k | 43k | 0.36M |
| `referents.py` source, judge | 23k | 9k | 0.1M |
| Review lists, lead | 19k | 9k | 0.03M |

### Judge pass of nei-s6

| Measure | Value |
|---|---:|
| Turns | 19 |
| Cache writes | 219k tokens |
| Cache reads | 2.2M tokens |
| Verdicts that stop counting after the renames | 62 of 109 |
| Words listed again | 88 |
| Characters of the first page of 40 words | 50.6k |

### Steps below the threshold

| Step | Measure | Cost per cleanup |
|---|---|---|
| A next page of the review lists with `--from-sentence` | `verify.py` runs ruff, pylint, mypy, checks.py, vermin and agentverbs.py again for each page. A run takes 10.2 s for Python (median of 975 runs) and 18.7 s for Java (median of 1,165 runs) | 0 page runs in 52 cleanup trials and in the session logs. Agents pass `--all-sentences` (52 runs) |
| Review lists read again | 3 reads by the lead (median) | 5.8k characters of repeated lines (median), 13.5k (mean) |
| Pages of `--words --files` | 40 new words on each page | the header line, 1.2k characters a page |
| `verify.py` run again | 7 runs (median) | 5.5k characters of output, 1 to 2 min |
| Hooks | a Python start of 40 ms for each Skill, Bash and Read call, and a session log of 360 lines or fewer. The snapshot runs once in a session | no tokens |
| Wall time | tools take 0.5 min of 13.5 min of a hunt in nei-s8 | the fixes save tokens more than minutes |

The skill text and the source files are in the table of costs, and are not findings. A hunt uses the naming rules of
`nar:gtnh`, and opens each file of the scope by the rule of the step **Hunt**.

### Reference

The `--name` loop that the main checkout fixed read 322k characters in hunt A of nei-s7. That loop added 136k tokens
and caused 0.61M cache reads.

[^1]: Transcripts are in `~/.cache/narrative-eval/cleanup/<trial>/transcript.jsonl`. The output size after the
    `--name` fix comes from a read-only run of `skills/gtnh/referents.py` of the main checkout on the trees of nei-s6
    and nei-s7.
[^2]: The cache reads of a tool result are the tokens of the result times the turns of the agent after the result.
    Characters per token come from the growth of the context between two turns: 2.66 for skill text, 2.24 for Java
    source, 2.28 for `--words` output, and 1.98 for `words.md`.
