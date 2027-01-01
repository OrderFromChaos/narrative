---
name: rule-critic
description: Lint a draft rule of a skill with verify.py, check the draft against the critic checklist critic.md and the Claudish inbox in one fresh `claude -p` call for each pass, then fix the correct findings and show each fix before and after. Use when the user says "/nar:rule-critic", "check this against critic.md", "run the critic", or asks for another critic pass on a draft rule or a proposal page of rules.
---

# Critic passes on a draft rule

A draft rule is a change to the rule files of a skill, a proposal page for the change, or both. Run this skill on the
rule files of any skill. Each item of the checklist `critic.md` is a correction that the author of Narrative made to an
earlier draft. Each item with a C number has the id of a rule of Narrative or the name of a step of the skill
`new-narrative-rule` of the Narrative repository. Each gap item has a G number, and is a candidate for a rule. The
critic prompt has the records of the Claudish inbox of Narrative too. Each record has a sentence that the author of
Narrative flagged, and the author's rewrite or a note on the fault.

`SKILL_DIR` below is the base directory of this skill. The base directory is on the first line of the skill after the
session agent loads the skill. The checklist `critic.md` and the script `critic_prompt.py` are in `SKILL_DIR`.

`S` below is the folder `~/.local/share/narrative/rule-critic/SLUG/`, where `SLUG` is a short name of the draft, such
as `cleanup-rules`. `N` is the number of the pass, and the first pass is pass 1. Each call of a session reads the whole
conversation of the session again, so a pass costs less in a new session. A new session can take the next pass from
the files of `S`.

Load `nar:core` and `nar:page` with the Skill tool before step 1.

## 1. Lint

Run the `verify.py` of `nar:page` on the proposal page and on each changed rule file. Leave out `PROPOSAL.md` when the
draft doesn't have a proposal page. In narrative-python, the `verify.py` of `nar:page` is `skills/page/verify.py`. In
another repository, use the `verify.py` in the base directory of the loaded `nar:page` skill:

```bash
python3 skills/page/verify.py PROPOSAL.md RULE_FILE.md --no-fix --cache-dir S/lint
```

Handle each finding of the run by the steps under **Treat a finding as information** in `nar:core`, and each review list
by **Prose review** of `nar:core`. Then run the command again. In a rule module of Narrative, the id in parentheses
after a rule is the provenance of the rule, so leave each `NAR012` finding, a decision id in the text, on such an id.
Take this step before each critic pass, so that the findings of the critic are about faults outside the checks of
`verify.py`.

## 2. Critic

For the first pass, write the diff of each changed rule file to `S/pass-1.diff`, against the commit that the draft
starts from, such as `git merge-base HEAD master`. Run `git diff BASE RULE_FILES` for the files that git tracks, and
`git diff --no-index /dev/null FILE` for each new file. Copy each file of the draft to `S/pass-N/`, so that you can diff
the draft of the next pass against the draft of this pass. Then write the prompt:

```bash
python3 SKILL_DIR/critic_prompt.py --fault 'FAULT' --diff S/pass-N.diff --proposal PROPOSAL.md \
    --review S/lint/review-lists.txt > S/critic-prompt-N.md
```

`FAULT` is the fault of agent output that the draft rule is for, in the user's words when the user gave the fault. When
the user didn't name the fault, write the fault in one sentence, and give the sentence in the report. Leave out `--diff`
or `--proposal` when the draft doesn't have that part.

Send the prompt to the critic in one `claude -p` call. Run the call in the background:

```bash
claude -p --safe-mode --model opus --effort high --tools '' --no-session-persistence --output-format json \
    < S/critic-prompt-N.md > S/critic-N.json
```

The flag `--safe-mode` turns off each CLAUDE.md, skill, plugin, and hook of the user for the call. The flag
`--tools ''` turns off each tool of the critic, so the critic gets the whole prompt in one piece. The `result` field of
`S/critic-N.json` has the JSON object of findings, sometimes in a fence of the language `json`.

## 3. Fix

For each finding, check the quote against the draft, and check the fault against the rules that the draft touches.
When the source of a finding has a Narrative rule id, such as an id that starts with `R13-`, search for the id, and
check the finding against the text of the rule:
1. in `core/`, `page/`, `repo/`, and `lang/`, when the repository is narrative-python
2. else in the `skills/` folder of the installed `nar` plugin, the parent of the base directory of a loaded `nar` skill

When neither place has Narrative, check the finding against the text of the checklist item only, go on with the pass,
and write in the report that Narrative isn't in either place.

A finding is correct when the quote is in the draft, the quoted text breaks the cited item, record, or rule, and the
draft after the fix still has each wording, each limit, and each ruling that the user gave, such as a decision in
`tests/benchmark/decisions.jsonl` of narrative-python. Fix each correct finding in the draft, and leave the draft
unchanged for each other finding. Make the fixes of a pass in one batch of edits, and then take step 1 again on the files of the
draft. In narrative-python, run `python3 build_skills.py` after an edit of a rule module, because `build_skills.py`
writes the files of `skills/` from the rule modules.

## 4. Report

In chat, give the counts of findings, fixes, and findings without a fix. Then give each fix, and put first each fix that
changes what an agent does under the edited rule, such as a fix that adds a condition. Open each fix with a bold line
with the file, the line number, and the fault in one sentence. Write each fix as a separate paragraph, and keep the
fixes out of a numbered list. The renderer of the chat starts the numbers of a list again after a block quote or a code
block in an item, and drops the indent of the item.
- When the sentence after the fix has most words of the sentence before the fix, put the passage in one block quote.
  Strike through each deleted word with `~~`, and put each added word in italics.
- When a fix adds or cuts a sentence, or changes most words of a sentence, put the passage before and the passage after
  in two code blocks. Put the line `Before:` above the first block, and the line `After:` above the second block.

When a fix changes what an agent does under the edited rule, give the user the context of the decision below the
before and the after:
- the whole rule, when the passage doesn't have the first sentence of the rule
- the quoted source of the fix: a rule, an inbox record, or a decision of `tests/benchmark/decisions.jsonl` in
  narrative-python
- one case where an agent that follows the rule acts in another way after the fix, such as a cleanup of a file with a
  config key that another program reads: what the agent does before the fix, and what the agent does after the fix.
  Take the case from a file of the repository or from the output of a run, and leave out this bullet when you don't find
  such a case in a file or a run

Leave out each finding without a fix, unless the fix would change a wording, a limit, or a ruling that the user gave.
Give each such finding and the reason in one line.

## 5. Next pass

Run one critic pass for each request of the user, and leave the number of passes to the user. Give the path of `S` in
the report of each pass, so that the user can ask for the next pass in a new session. When the user asks for another
pass, give the critic only the text that changed since the last pass. Write the diff of the draft against `S/pass-N/` to
`S/pass-N+1.diff` with `git diff --no-index`. Pass `critic_prompt.py` a proposal file with only the sections of the
proposal page that changed. Then take steps 2 to 4.
