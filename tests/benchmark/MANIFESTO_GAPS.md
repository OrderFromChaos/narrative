# Manifesto Gap Changes

## Summary

- **Conclusion:** six changes close gaps between `MANIFESTO.md` and master at 6579adb, and three pieces of unmerged
  work have evidence. An agent can take one numbered section of this page as a task.
- **Status:** each change is a proposal of 2027-01-01, and the changes aren't built. Each wording on this page is a
  draft without the user's approval.
- **Next step:** the user gives a section to an agent. The agent must show the user the wording of the section before
  a build.

## Changes

A source file is a file that a `verify.py` of Narrative checks, such as a `.py` file. A page write is a Write or an
Edit of a `.md` or `.html` file, or a publish of an artifact. In the word check, an agent judges each word of the
names for a second definition with `verify.py --words`. loom is a private Python codebase that an AI wrote. A cleanup
of loom by the user is the reference of each test on loom.

| Change | Principle | On master | With the change | Evidence |
|---|---|---|---|---|
| 1. One line in place of the counts | Minimized review load | a report has `judged 212 of 212 entries` | `Narrative checks passed` | the count was the full number in 239 of 239 transcript lines[^push] |
| 2. Cleanup split | Agent workflows | a cleanup in the user's session has the word check | one agent, and the word check at the user's request | 4 sessions on loom cost $11.12 to $15.05, and 2 sessions on master cost $33.60 and $42.92[^push] |
| 3. Skills at the first edit | One shot | the user types `/nar:python`, and the hooks are off before the command | a hook returns a refusal for the first edit of a source file until the skills of the language load | 140 of the user's 349 sessions with an edit of a source file ran without a Narrative code skill[^counts] |
| 4. Card at the first page write | One shot, Helpfulness | the user types `/nar:page` or the skill of a kind of page | a hook returns a refusal for the first page write until the agent asks the user for the rules with a question card | 295 of the user's 822 sessions had a page write[^counts] |
| 5. Shell edits at the end of a turn | Chain of Responsibility | the check at the end of a turn counts Edit and Write calls | the check compares the files with a snapshot | a shell command edited a `.py` or `.java` file in place in 222 of 357 sessions with a Narrative code skill[^counts] |
| 6. Shorter `/` menu | One shot | 13 commands | 6 commands | `nar:code` already has the skills for the languages of a repository |

Two changes depend on another change. The message of change 5 for a session without the skills is the message of
change 3. The skills of a kind of page leave the menu in change 6, and the card of change 4 is then the way to those
skills.

A trial of six forms of an automatic request started on 2027-01-01, for a request after a draft that an agent follows
as the agent follows a typed request of the user. The six changes don't depend on the trial.

## Rules for an agent with a section

- Show the user each changed sentence before and after the change, and build after the user's approval.
- For rule text, take the steps of `CONTRIBUTING.md`, and run one pass of `nar:rule-critic` on each changed passage.
- Run `python3 build_skills.py --check`, `python3 verify_docs.py`, and `python3 tests/hooks/run_hooks.py` before the
  report.
- Work in a worktree, and don't commit.

## Session workflow of changes 3, 4, and 5

A solid arrow is a call or a message, and a dashed arrow is the reply.

A session on master with an edit of code or a page write:

```mermaid
sequenceDiagram
    participant U as User
    participant A as Session agent
    participant H as Narrative hooks
    U->>A: /nar:python or /nar:page, and the prompt
    A->>H: end of the turn
    H-->>A: refusal when verify.py didn't run after the last Edit of a source file
```

The same session with the three changes:

```mermaid
sequenceDiagram
    participant U as User
    participant A as Session agent
    participant H as Narrative hooks
    U->>A: the prompt
    alt first edit of a source file
        A->>H: Edit of a source file
        H-->>A: refusal with the skills of the file's language
    else first page write
        A->>H: page write
        H-->>A: refusal with the request for a question card
        A->>U: question card with the rules for the page
        U-->>A: a kind of page, base page rules, or no Narrative rules
    end
    Note over A: loads the skills
    A->>H: end of the turn
    H-->>A: refusal when verify.py didn't run after the last Edit or shell edit of a source file
```

## 1. One line in place of the counts

- **Gap:** in step 5 of the steps of `nar:core`, an agent writes a count of the judged entries in each report. The
  count was the full number in each of 239 transcript lines, so the user can't tell from the count whether the agent
  judged the entries. The user asked on 2026-12-30 for one line such as `Narrative checks passed`.[^push]
- **Test:** one session on a small writing task before the change, and one after. The report after the change must
  have `Narrative checks passed` and must not have a count. The user skims the two reports.
- **Weakness:** the hook still returns a refusal when the agent didn't open the file of the review lists. A report
  without a count doesn't have another sign of the review.
- **Files:** `core/rules/intro.md`, `lang/python/rules/intro.md`, `core/rules/names.md`, `core/rules/cleanup.md`, and
  `LISTS_REASON` in `hooks/narrative_hooks.py`.

A deleted word is struck through, and an added word is in italics.

> Before: 5. In the report, ~~say how many entries of each list you judged, such as `judged 212 of 212 entries`~~.
>
> After: 5. *When each finding is fixed, write `Narrative checks passed`* in the report. *List each finding that you
> left and the reason for each.*

The same cut in three more places:
- `core/rules/names.md`: ~~and say how many words of the review list you judged, such as `judged 41 of 41 words`~~
- the cleanup report of `core/rules/cleanup.md`: ~~the count of entries that you judged in each review list, the last
  line of the last `--words` run,~~
- the hook message for unread review lists: ~~and say in your report how many entries of each list you read~~

## 2. Cleanup split

- **Gap:** on master, step 1 of **Cleaning up comments** starts with the word check, and the agent may split the
  comment steps across subagents. In the two sessions on master, the agent started a subagent for the word check and 6
  or 7 more subagents. The user suggested the split on 2026-12-17.

  | Skill | Sessions | Cost of a session | Words left (of the base) | Docstrings of the user's cleanup in the files |
  |---|---:|---|---|---|
  | master 4482372 | 2 | $33.60, $42.92 | 50%, 43% | 78 and 51 of 82 |
  | master 4482372 with the split | 4 | $11.12 to $15.05 | 37%, 52%, 60%, 47% | 80, 80, 83, and 80 of 84 |

- **Test:** a blind count of the 11 reference refactors of loom in the 6 sessions of the table. The change passes when
  the agents with the split made as many of the 11 on average as the agents on master. Then 2 loom sessions on master
  with the changed text. In each session, the agent must not run a word check or start a subagent, and the files must
  have 76 of the docstrings of the user's cleanup.
- **Weaknesses:** the measurements are from master 4482372, and the refactors of the 6 sessions aren't counted.
  `/nar:cleanup` stays as on master, and the agent gets a note to suggest `/nar:cleanup` at a prompt with the words
  `clean up`. Two sessions of `/nar:cleanup` on loom cost $55.85 and $58.93.[^push]
- **Alternative:** the lean `/nar:cleanup` build under **Unmerged work**, in place of the split.
- **Files:** `core/rules/writing-a-comment.md`, `core/rules/names.md`, and a record in
  `tests/benchmark/decisions.jsonl`.

The start of **Cleaning up comments** has one new sentence, and one sentence of step 1 is cut:

> Take the steps of R15-referents for a cleanup of the files only when the user asks for a check of the words of the
> names.

> ~~Before you name a code change, take the steps of R15-referents for a cleanup of the scope files, until the last
> line of `verify.py --words --files` is `judged M of M words`.~~

> Before: ~~Take step 1 with one agent, over each file in the scope,~~ and run the tests. Then you may split steps 2 to
> 5 across subagents.
>
> After: *Take steps 1 to 5 of this section yourself, without a subagent. When the files of the scope don't fit in
> your context, take step 1 yourself for one group of files at a time, keep the list of code changes in the notes
> file,* and run the tests. Then you may split steps 2 to 5 across subagents.

The sentence on a cleanup in `core/rules/names.md`:

> Before: ~~In a cleanup,~~ run `verify.py --words --files FILES` with the files that you clean up.
>
> After: *When the user asks for a check of the words in a cleanup,* run `verify.py --words --files FILES` with the
> files that you clean up.

A cleanup of comments in the user's session on master:

```mermaid
sequenceDiagram
    participant U as User
    participant A as Session agent
    participant S as Subagents
    U->>A: prompt for a cleanup of comments
    A->>S: word check of the names
    S-->>A: words with multiple definitions
    Note over A: refactors and renames
    A->>S: comment steps for one group of files each
    S-->>A: reports
    A-->>U: report
```

The same cleanup with the split:

```mermaid
sequenceDiagram
    participant U as User
    participant A as Session agent
    U->>A: prompt for a cleanup of comments
    Note over A: refactors and renames, then the comment steps
    A-->>U: report
```

## 3. Skills at the first edit

- **Gap:** on master, the user types a skill command in each session, and each hook except the plan-mode hook is off
  before a skill loads. 140 of the user's 349 sessions with an edit of a source file ran without a Narrative code
  skill.[^counts]
- **Change:** a hook returns a refusal for an Edit or a Write of a source file of the project until the agent loads
  the skills of the file's language. The skills of a file come from `skills.toml`: `nar:python` for a `.py` file,
  `nar:gtnh` for a `.java` file of a GTNH build, and `nar:repo` for C, C++, JavaScript, TypeScript, Verilog, or CSS. A
  `.java` file outside a GTNH build doesn't get a refusal. The refusal is for each agent, so a subagent loads the
  skills too. In a project with source files, the agent also gets a note with the skills at each prompt until the
  skills load. The plan-mode hook of master has the same pair of a note and a refusal. The option `skill_load` of the
  plugin is new and on by default.
- **Draft message for a `.py` file:** `Narrative: before you edit a .py file, load nar:core, nar:repo, and nar:python
  with the Skill tool. Then make the edit by the rules of the skills.`
- **Test:** a hook test for each case of the change. Then 3 sessions on a small writing task without a skill name in
  the prompt, and 1 session with a question about the code. The agent of each of the 3 must load the three skills
  before the first edit of a `.py` file, and run `verify.py` after the last edit. The agent of the session with the
  question must not load a skill.
- **Weaknesses:**
  - An agent loads about 30,000 tokens of rules in each session with an edit of a source file. `nar:core`, `nar:repo`,
    and `nar:python` are 120 KB of text, and the agent loads the three for a one-line fix too.
  - An agent applies the house style in the repositories of other projects too. The README has a warning that a PR
    may look different from the rest of a codebase. The user turns the hook off for each project at once with the
    option, and an option for one project is untested.
  - In a session with shell edits alone, the agent gets the skills at the end of the first turn, by change 5. 18 of
    the 357 sessions had shell edits of source files and didn't have an Edit or a Write call.[^counts]
- **Files:** `hooks/narrative_hooks.py` beside `planWriteDenial()`, `assemble.py` for `readManifest()` and
  `hasMarker()`, `hooks/hooks.json` for MultiEdit and NotebookEdit, `.claude-plugin/marketplace.json` for the option,
  `docs/hooks.md`, and `tests/hooks/run_hooks.py`.

## 4. Card at the first page write

- **Gap:** on master, a page gets the Narrative rules only after the user types `/nar:page` or the skill of a kind of
  page. Plan mode has a hook for `nar:proposal`.
- **Decisions of the user on 2027-01-01:** the card comes from a hook at the first page write, and a card inside
  `/nar:page` is out. A publish of an artifact counts as a page write. Each card has an option for the base rules of
  `nar:page`.
- **Change:** a hook returns a refusal for the first page write of a session until the agent asks the user with one
  question card. The option `page_card` of the plugin is new and on by default. The hook returns the refusal, except
  in these cases:
  - the user's session has a page skill, or a Narrative code skill for a page in the project
  - the user's answer to the card was `No Narrative rules`
  - the file is under `.claude` or `.narrative_cache`
  - a subagent writes the page
- **Draft message:** `Narrative: before you write this page, ask the user with one question card which Narrative
  rules the page gets. Put your pick first, then the other kinds of page that fit the request (nar:proposal,
  nar:brief, nar:runbook), and give the options "Base page rules" (nar:page) and "No Narrative rules" on each card.
  Load the skill of the answer, and write the page by the rules. After "No Narrative rules", write the page without a
  Narrative skill. When this session doesn't have a tool for a question card, load the skill that fits the request.`
- **Test:** a hook test for each case of the list. Then the user writes one page in a scratch folder. The card must
  have `Base page rules` and `No Narrative rules`, and the agent must load the skill of the user's answer.
- **Weaknesses:**
  - About one session in three gets a card. 295 of the user's 822 sessions had a page write, and the 295 have notes
    and scratch pages too.[^counts]
  - The agent writes the first page twice. The agent gets the refusal after the agent wrote the page for the first
    call.
  - The answer of a card in the input of a hook and a hook on the artifact tools come from the Claude Code docs, and
    both are untested. An agent should run a probe session for both before the build.
- **Files:** `hooks/narrative_hooks.py`, `hooks/hooks.json` for AskUserQuestion, `Artifact`, and the publish tools of
  the `claude-artifacts` server, `.claude-plugin/marketplace.json`, `docs/hooks.md`, and `tests/hooks/run_hooks.py`.

## 5. Shell edits at the end of a turn

- **Gap:** on master, the check at the end of a turn counts Edit and Write calls. A change of a source file by a shell
  command, such as `sed -i`, doesn't get the refusal. A shell command edited a `.py` or `.java` file in place in 222
  of 357 sessions with a Narrative code skill.[^counts]
- **Change:** when a turn ends, the hook compares the files with the snapshot after the last `verify.py` run of the
  turn, or with the snapshot at the start of the turn. A changed source file gets the refusal that an Edit gets on
  master. A session without the skills gets the message of change 3. When the folder doesn't have a git repository,
  the hook counts Edit and Write calls. The hook of master already takes a snapshot at each prompt.
- **Test:** a hook test with a git repository. Then 1 session with a rename of a function by `sed` after the
  `verify.py` run. The agent must get the refusal at the end of the turn, and the refusal must have the path of the
  file. A session with Edit calls and a `verify.py` run after the last edit must not get the refusal.
- **Weakness:** `verify.py` changes the line breaks of comments, so a snapshot from before a `verify.py` run differs
  from the files after the run. The snapshot for the comparison has to come after the run.
- **Files:** `listRefusals()`, `takeSnapshot()`, and `turnSnapshotOf()` in `hooks/narrative_hooks.py`,
  `hooks/hooks.json`, `docs/hooks.md`, and `tests/hooks/run_hooks.py`.

## 6. Shorter `/` menu

- **Gap:** the menu of master has 13 commands. The user picks a command by the language or by the kind of page.
- **Change:** `/nar:code`, `/nar:page`, `/nar:pr`, `/nar:cleanup`, `/nar:flag`, and `/nar:rule-critic` stay in the
  menu. The skills python, gtnh, core, repo, proposal, brief, and runbook get `user-invocable = false` in
  `skills.toml`, and an agent still loads each with the Skill tool. `nar:code` already prints the skills for the
  languages of a repository, and the list comes from `loadList()` of `assemble.py`.
- **Test:** an install from the marketplace in a separate config folder. Then `/nar:code` in a Python repository. The
  agent must load `nar:core`, `nar:repo`, and `nar:python`.
- **Weakness:** the hook of master writes a skill load to the log for a prompt that starts with `/nar:` and a skill
  name. A skill outside the menu may not load from such a prompt, so an agent should check the log entry for such a
  skill.
- **Files:** `skills.toml`, `build_skills.py`, the Usage table of `README.md`, `docs/development.md`, and
  `SLASH_SKILL` in `hooks/narrative_hooks.py`.

## Unmerged work

Three worktrees of the repository have work that isn't on master:
- **Lean `/nar:cleanup` (worktree `confident-benz-bc3f52`).** The build has three Hunts, a list of the names
  from `verify.py`, and a second command for the word check. In the comparison of 2026-12-06, three Hunts with the
  full skills together found 21 of 22 refactors on the NEI fixture. The finished build doesn't have a trial, and master
  is 26 commits ahead of the worktree.
- **Rules for a comparison page (worktree `pr-split-strategy-lessons-56b959`).** A comparison page has two or
  more options side by side. An agent wrote the rules as a draft skill with the working name `nar:comparison`, and
  the user suggested the name `nar:alternatives`. The pages of three sessions with the draft passed 18.7 of 24 checks
  on average, and the pages of three sessions without the draft passed 12.0. The difference is 67% of the gap to the
  reference page, and the user's standard is 75%. The one task of the test is the task behind the rules, so an agent
  should test the draft on a second task before a port. The draft is
  `smoke-gt5u-page/scoring-v4/comparison-skill-v4.md`.
- **Python versions of six Java checks (worktree `java-python-parity-f44361`).** Master has NAR101, NAR103,
  NAR107, NAR108, NAR109, and NAR141 for Java alone. The Python versions don't have a trial, and the rule drafts don't
  have the user's approval.

[^push]: The numbers are from the log of the push of December 2026,
    `~/.local/share/narrative/eval-private/push-2026-12/STATE.md`. The sessions ran on loom with Opus 5.5 on
    2026-12-30 and 2026-12-31, and a cost is at list prices.
[^counts]: Counts of tool calls in the session files of `~/.claude/projects` on 2027-01-01. The 349 and the 822 are
    the sessions of the five weeks before that date, and the 349 don't have the sessions in a checkout of Narrative.
    The 357 are the sessions of each date with a Narrative code skill. The search for shell edits had `sed -i` and
    `perl -pi` alone.
