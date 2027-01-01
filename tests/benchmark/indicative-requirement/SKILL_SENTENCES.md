# Requirements in Rule Files

## Summary

- **Conclusion:** 184 sentences in 53 rule files of the skill have the form of `R16-requirement-form`:
  an imperative, `must`, `must not`, `should`, or `may`. 119 sentences in 10 other documents for agents have the
  form too. I left 8 sentences of the rule files and 10 sentences of the other documents as written.
- **Status:** On 2026-12-31 you approved a change of each class of the list. The changes are uncommitted in the
  worktree `adoring-zhukovsky-7817ca`. The build check of the skills and `verify_docs.py` pass.
- **Next step:** Rule on the test plan in [TEST_PLAN.md](TEST_PLAN.md). You approved the 8 sentences of the rule
  files under **Sentences left as written** on 2026-12-31.

## Sentences left as written

Each of these sentences is a fact by the test of the rule, or has an earlier ruling of yours. You approved the list
on 2026-12-31, and gave the rewrite `Type usually correlates, and concern must decide.` for a ninth sentence.

| Place | Sentence | Rewrite of the search | Reason |
|---|---|---|---|
| [comments.md:10](../../../core/rules/comments.md) | **Comments are not thinking traces.** | **Don't write a thinking trace as a comment.** | On 2026-12-03 you kept this heading as written. |
| [published-prose.md:57](../../../core/rules/published-prose.md) | `Staff tickets don't need a seat number` → `Staff tickets are valid on any seat`. | `Staff tickets don't need a seat number` → `The holder of a staff ticket may take any seat`. | The sentence is the example of `R14-positive-form`, which is a rule on facts. The rewrite is a permission. |
| [intro.md:41](../../../lang/java/rules/intro.md) | **Each rule of this skill has an id or a check behind the rule.** | **Each rule of this skill must have an id or a check behind the rule.** | The sentence is a fact about the skill for the agent that loads the skill. |
| [file-layout.md:82](../../../lang/python/rules/file-layout.md) | **Calls are exempt.** |  | The sentence is the scope of the rule, and a search agent didn't write a rewrite. |
| [intro.md:46](../../../lang/python/rules/intro.md) | **Each rule of this skill has an id, or a check of `verify.py` or of a linter.** | **Each rule of this skill must have an id, or a check of `verify.py` or of a linter.** | The sentence is a fact about the skill for the agent that loads the skill. |
| [proposal.md:52](../../../page/categories/proposal.md) | design: `The refund form has a field for the order number.` | design: `The refund form should have a field for the order number.` | The sentence is the example of a description of a design, which is a fact. |
| [diagrams.md:3](../../../page/rules/diagrams.md) | `orders taken only while the shop is open` | `orders must be taken only while the shop is open` | The text is a note on a state in a diagram. |
| [rhetoric.md:10](../../../page/rules/rhetoric.md) | Each tray is proofed before an oven is free. | Each tray must be proofed before an oven is free. | The sentence is a fact about the bakery in the example of a denied strawman. |

## Other documents for agents

On 2026-12-31 you asked for a check of the other files that an agent loads. Two agents judged 924 sentences of 12
files, and listed 127. 119 sentences changed, in 10 files: the architecture documents of `lang/python` and
`lang/java`, `lang/java/tooling.md`, `lang/java/README.md`, `core/critic/prompt-template.md`,
`agents/cleanup-lead.md`, and the four project skills under `.claude/skills`. `lang/python/tooling.md` and
`core/critic/critic.md` don't have a change. These 10 sentences stayed as written:

| Place | Sentence | Reason |
|---|---|---|
| `core/critic/critic.md:3` | A critic agent that has not seen the session reads one draft rule or proposal page against the items below, before the user sees the draft. | An overview of the procedure for the critic. |
| `core/critic/prompt-template.md:4` | Your sources are the checklist and the inbox below. | A later sentence of the prompt has the limit, and allows the review lists too. |
| `.claude/skills/release-changelog/SKILL.md:26` | A message has a `lead`, a `table` of a `header` and `rows`, and a `tail`. | A fact about the format that `discord_changelog.py` reads. |
| `.claude/skills/self-consistency-narrative/SKILL.md:8` | This pass finds the violations, fixes the clear ones and reports the rest. | An overview of the pass. |
| `lang/python/architecture.md:106`, `lang/java/architecture.md:79` | A reviewer judges the direction, and the tools don't check it. | A fact about the checks. |
| `lang/python/architecture.md:198`, `lang/java/architecture.md:134` | **A pure core earns its place by the number of decisions in the core.** | The test of a pure core. The next sentences have the acts. |
| `lang/python/architecture.md:307` | `RET504` stays disabled, so this form is legal. | A fact about the lint config of the skill. |
| `lang/java/architecture.md:45` | Any class can catch the exception, so the exception type doesn't belong to one class. | A fact about Java. |

Two texts outside the 12 files have the form of a fact, and I didn't change the two. A message of
`hooks/narrative_hooks.py` has `A finding that you take for a tool error goes in your report with the file and line`.
The `NAR118` message of `lang/java/tools/javachecks.py` has `A top-level type has one of at least one sentence`.

## Changed sentences

Six agents judged 2,443 sentences of the 80 rule files against the rule, and listed 187.[^lists] The table has one
sentence of each class.

| Class | Changed | Before | After |
|---|---:|---|---|
| Requirement on the agent | 61 | A caller goes above the callees. | Put a caller above the callees. |
| Requirement on a text or on code | 36 | The two briefs differ only in the Hunt letter and the file of proposed rows. | The two briefs must differ only in the Hunt letter and the file of proposed rows. |
| Bold opening sentence of a rule | 28 | **A finding is information.** | **Treat a finding as information.** |
| Sentence of a worked example | 14 | For `seat` in `seatPrice`, the row has one seat, and not a price. | For `seat` in `seatPrice`, the row must have one seat, and not a price. |
| Permission | 5 | A true fact can still go. | A true fact may still go. |
| Permission with `is allowed` or `is fine` | 13 | A fact about a function that this function calls is allowed. | You may write a fact about a function that this function calls. |
| Act of a subagent or of another person | 9 | Each subagent loads the skills of the subagent's step. | Each subagent must load the skills of the subagent's step. |
| Definition, scope of a rule, or fact | 18 | A **Marker** is exempt from the tests. | A **Marker** doesn't have to pass the tests. |

Three changes are outside the lists of the agents:

- `lang/java/rules/structure.md` had the sentence `A name for the block isn't a reason to extract the block.` of
  `lang/python/rules/structure.md`, and has the same rewrite.
- `core/rules/rule-critic.md` and `lang/java/rules/javadoc-rules.md` each cite a bold sentence by name, and have the
  new wording of the sentence: **Treat a finding as information** and **Don't give most members a javadoc**.

## Weaknesses

- **One agent judged each sentence once.** I checked each listed sentence against the rule, and I didn't check the
  2,256 sentences that the agents left out. In the test of the rule, one of three agents left one of the six
  requirements of the manifesto draft in the present tense.
- **Each rewrite of a requirement on a text has `must`.** One rewrite has `should`. Two rewrites have `as the
  default` in an imperative, such as `Use asyncio as the default for I/O-bound work.`
- **An agent didn't run with the changed skill.** The lint of the 80 rule files has two new findings: `NAR017 'screen
  shows'` on a quoted example of the fault, and `NAR017 'concern must decide'` on the rewrite that you gave. The tool
  tests of `core/tests` don't cover the text of a rule file.
- **Requirements without a verb aren't in the list.** The agents for the Python rules and the Java rules left out 30
  such sentences, such as `No blank lines inside the block.` A sentence without a verb doesn't have the form of a
  fact.
- **Seven decision records have the earlier wording.** `R10-other-modules`, `J1-P16`, `J1-P31b`,
  `R13-chart-standalone`, `R13-chart-frame`, `R13-standalone`, and `R13-pr-changelog` in `benchmark/decisions.jsonl`
  each quote a sentence from before the change.

## Alternatives

I didn't weigh an alternative.

---

## Sentences by class

Each place is the file and the line where the paragraph or the list item of the sentence started before the change.

### Requirement on the agent

| Place | Before | After |
|---|---|---|
| [cleanup-intro.md:3](../../../core/rules/cleanup-intro.md) | You find the scope, make the refactors and the renames, clean up the comments, and review the result. | Find the scope, make the refactors and the renames, clean up the comments, and review the result. |
| [cleanup.md:55](../../../core/rules/cleanup.md) | A change of an output, such as an error message, isn't a reason. | Don't count a change of an output, such as an error message, as a reason. |
| [cleanup.md:63](../../../core/rules/cleanup.md) | The triage file is `.narrative_cache/triage.tsv`. | Write the triage file to `.narrative_cache/triage.tsv`. |
| [comment-kinds.md:204](../../../core/rules/comment-kinds.md) | a negation is on the verb, such as `doesn't`, `isn't`, or `can't`. | put a negation on the verb, such as `doesn't`, `isn't`, or `can't`. |
| [comment-kinds.md:290](../../../core/rules/comment-kinds.md) | a comment line over the line limit is wrapped onto the next line. | wrap a comment line over the line limit onto the next line. |
| [comment-kinds.md:303](../../../core/rules/comment-kinds.md) | A reason that covers each branch goes above the branches once. | Put a reason that covers each branch above the branches once. |
| [comment-kinds.md:306](../../../core/rules/comment-kinds.md) | Above the enclosing block is too far. | Don't put the comment above the enclosing block. |
| [comment-kinds.md:376](../../../core/rules/comment-kinds.md) | A finding that you take for a tool error goes in your report with the file and line. | Put a finding that you take for a tool error in your report with the file and line. |
| [comments.md:33](../../../core/rules/comments.md) | The existing comment's terms, framing and sentence order are not reference material. | Don't use the existing comment's terms, framing and sentence order as reference material. |
| [names.md:9](../../../core/rules/names.md) | A term that passes neither test gets a plainer word or a definition at the term's first use. | Give a term that passes neither test a plainer word or a definition at the term's first use. |
| [published-prose.md:11](../../../core/rules/published-prose.md) | Changelog wording belongs only in a changelog file that already exists in the repository, such as `CHANGELOG.md`. | Put changelog wording only in a changelog file that already exists in the repository, such as `CHANGELOG.md`. |
| [writing-a-comment.md:140](../../../core/rules/writing-a-comment.md) | Dead code that an open issue or a plan in the repository names is a question for the user. | Ask the user about dead code that an open issue or a plan in the repository names. |
| [writing-a-comment.md:140](../../../core/rules/writing-a-comment.md) | A cut of other dead code isn't a question (R15-clear-behaviour). | Don't ask the user about a cut of other dead code (R15-clear-behaviour). |
| [comments-java.md:9](../../../lang/java/rules/comments-java.md) | An identifier in javadoc is a link: `{@link #getMachineModes}` or `{@link ExtendedBlockStorage}`. | Write an identifier in javadoc as a link: `{@link #getMachineModes}` or `{@link ExtendedBlockStorage}`. |
| [concurrency.md:3](../../../lang/java/rules/concurrency.md) | World and GUI state change only on the thread that uses them. | Change world and GUI state only on the thread that uses them. |
| [configuration.md:8](../../../lang/java/rules/configuration.md) | Third-party log noise is off globally, with a debug setting to turn the noise on. | Turn third-party log noise off globally, with a debug setting to turn the noise on. |
| [constants.md:8](../../../lang/java/rules/constants.md) | A primitive or `String` constant is a local `final`, in UPPER_SNAKE. | Make a primitive or `String` constant a local `final`, in UPPER_SNAKE. |
| [constants.md:8](../../../lang/java/rules/constants.md) | An object constant, such as a `Pattern`, is `private static final`, directly above the constant's only method. | Make an object constant, such as a `Pattern`, `private static final`, directly above the constant's only method. |
| [constants.md:14](../../../lang/java/rules/constants.md) | Constants that a developer changes, and that are not implementation details, stay at the top of the class. | Keep constants that a developer changes, and that are not implementation details, at the top of the class. |
| [errors.md:3](../../../lang/java/rules/errors.md) | The exception class for a parse error of a file, a packet, or NBT extends `Exception`, so a call site without a `try` or a `throws` clause doesn't compile. | Make the exception class for a parse error of a file, a packet, or NBT extend `Exception`, so a call site without a `try` or a `throws` clause doesn't compile. |
| [errors.md:3](../../../lang/java/rules/errors.md) | The exception class for a broken invariant extends `RuntimeException`. | Make the exception class for a broken invariant extend `RuntimeException`. |
| [javadoc-rules.md:3](../../../lang/java/rules/javadoc-rules.md) | Any other field, constant, or method gets a javadoc only for a fact that the name, type, value, and signature do not show. | Give any other field, constant, or method a javadoc only for a fact that the name, type, value, and signature do not show. |
| [procedures.md:3](../../../lang/java/rules/procedures.md) | **Writing a comment** applies to each comment as you write the comment. | Apply **Writing a comment** to each comment as you write the comment. |
| [procedures.md:3](../../../lang/java/rules/procedures.md) | **Verify** and **Prose review** follow once the code is written. | Take **Verify** and **Prose review** once the code is written. |
| [procedures.md:3](../../../lang/java/rules/procedures.md) | **Published prose** applies to each page you write, such as a README. | Apply **Published prose** to each page you write, such as a README. |
| [structure.md:13](../../../lang/java/rules/structure.md) | A name for the block isn't a reason to extract the block. | Don't take a name for the block as a reason to extract the block. |
| [testing.md:3](../../../lang/java/rules/testing.md) | A test double is a last resort for something you cannot run. | Use a test double only as a last resort for something you cannot run. |
| [types.md:18](../../../lang/java/rules/types.md) | In per-frame code each wrapper is an allocation, so there the name of the primitive is the type: `int scanId`. | In per-frame code each wrapper is an allocation, so there use the name of the primitive as the type: `int scanId`. |
| [types.md:37](../../../lang/java/rules/types.md) | Game time is a `long` named `…Ticks`, at 20 ticks per second. | Make game time a `long` named `…Ticks`, at 20 ticks per second. |
| [comments-python.md:62](../../../lang/python/rules/comments-python.md) | A comment on an argument goes above the call that passes the argument, such as above `pendulum.parse(raw_at, tz=None)`. | Put a comment on an argument above the call that passes the argument, such as above `pendulum.parse(raw_at, tz=None)`. |
| [concurrency.md:3](../../../lang/python/rules/concurrency.md) | asyncio is the default for I/O-bound work. | Use asyncio as the default for I/O-bound work. |
| [constants.md:8](../../../lang/python/rules/constants.md) | A log path, an archive directory, a glob, exit codes, and operator-tunable timeouts stay at module level. | Keep a log path, an archive directory, a glob, exit codes, and operator-tunable timeouts at module level. |
| [data-at-boundaries.md:7](../../../lang/python/rules/data-at-boundaries.md) | Where one input format has a field and another does not, the field is optional on the shared record, and the check that reads the field skips an absent value. | Where one input format has a field and another does not, make the field optional on the shared record, and skip an absent value in the check that reads the field. |
| [docstring-rules.md:36](../../../lang/python/rules/docstring-rules.md) | The bullets are in rank order. | Put the bullets in rank order. |
| [docstring-rules.md:36](../../../lang/python/rules/docstring-rules.md) | A sort by the fields of a record stays a sort key. | Keep a sort by the fields of a record as a sort key. |
| [errors.md:3](../../../lang/python/rules/errors.md) | Custom exception types subclass `RuntimeError`. | For custom exception types, subclass `RuntimeError`. |
| [errors.md:21](../../../lang/python/rules/errors.md) | A parser with six raise sites does not get six log statements. | Don't give a parser with six raise sites six log statements. |
| [file-layout.md:41](../../../lang/python/rules/file-layout.md) | `main()` returns an exit code. | Return an exit code from `main()`. |
| [file-layout.md:41](../../../lang/python/rules/file-layout.md) | All executable code is in `main()`. | Put all executable code in `main()`. |
| [file-layout.md:44](../../../lang/python/rules/file-layout.md) | A caller goes above the callees. | Put a caller above the callees. |
| [file-layout.md:54](../../../lang/python/rules/file-layout.md) | Constants a dev would look for at the same moment go together. | Put constants a dev would look for at the same moment together. |
| [file-layout.md:70](../../../lang/python/rules/file-layout.md) | **a multi-line statement and the statement that uses the result go in one group of statements**, so `executemany` then `commit`, and a constructor then the `return` of the constructor's result, stay adjacent | **put a multi-line statement and the statement that uses the result in one group of statements**, so `executemany` then `commit`, and a constructor then the `return` of the constructor's result, stay adjacent |
| [module-docstring.md:3](../../../lang/python/rules/module-docstring.md) | A reader meets the docstring first, before `main()`, so the docstring is about what the program is *for*. | A reader meets the docstring first, before `main()`, so write the docstring about what the program is *for*. |
| [structure.md:13](../../../lang/python/rules/structure.md) | A name for the block isn't a reason to extract the block. | Don't take a name for the block as a reason to extract the block. |
| [structure.md:18](../../../lang/python/rules/structure.md) | The owner is a **class** when the program can have two sets of the values at once, and a **module** otherwise. | Make the owner a **class** when the program can have two sets of the values at once, and a **module** otherwise. |
| [structure.md:18](../../../lang/python/rules/structure.md) | A frozen record fits only a group of values without methods. | Use a frozen record only for a group of values without methods. |
| [testing.md:3](../../../lang/python/rules/testing.md) | A test double is a last resort for something you cannot run. | Use a test double only as a last resort for something you cannot run. |
| [types.md:15](../../../lang/python/rules/types.md) | A computation that yields fractions of a cent, such as rate × minutes × multiplier, stays in `Decimal`, integers, or `Fraction` until that one rounding. | Keep a computation that yields fractions of a cent, such as rate × minutes × multiplier, in `Decimal`, integers, or `Fraction` until that one rounding. |
| [types.md:41](../../../lang/python/rules/types.md) | A callable becomes a `Protocol`. | Make a callable a `Protocol`. |
| [types.md:41](../../../lang/python/rules/types.md) | Anything else becomes a dataclass. | Make anything else a dataclass. |
| [pr.md:51](../../../page/categories/pr.md) | A cell with two cases is `- case<br>- case`. | Write a cell with two cases as `- case<br>- case`. |
| [pr.md:68](../../../page/categories/pr.md) | A compile-only dependency gets a row too. | Give a compile-only dependency a row too. |
| [pr.md:142](../../../page/categories/pr.md) | A new dependency stays in the summary by R13-pr-dependency. | Keep a new dependency in the summary by R13-pr-dependency. |
| [pr.md:163](../../../page/categories/pr.md) | For a list option, the default is the in-game names of the entries | For a list option, give the default as the in-game names of the entries |
| [pr.md:209](../../../page/categories/pr.md) | The settings of the scene, such as the time of day, go in the caption only when the setting differs between the two sides of the image. | Put the settings of the scene, such as the time of day, in the caption only when the setting differs between the two sides of the image. |
| [pr.md:209](../../../page/categories/pr.md) | `gh` can't upload an image, so the image line has the path of the screenshot. | `gh` can't upload an image, so put the path of the screenshot in the image line. |
| [proposal.md:37](../../../page/categories/proposal.md) | A workflow that starts under the proposal, such as a trial with several agents, gets one diagram. | For a workflow that starts under the proposal, such as a trial with several agents, draw one diagram. |
| [register.md:38](../../../page/rules/register.md) | A word in the domain's sense stays, such as an API key, a critical section, or a statistically significant result. | Keep a word in the domain's sense, such as an API key, a critical section, or a statistically significant result. |
| [rhetoric.md:13](../../../page/rules/rhetoric.md) | A question belongs on a page only as a question without an answer yet. | Put a question on a page only as a question without an answer yet. |
| [structure.md:30](../../../page/rules/structure.md) | A new result on a question already on the page goes into the table for that question. | Put a new result on a question already on the page into the table for that question. |
| [terms.md:52](../../../page/rules/terms.md) | A page for several audiences gets the gloss. | Give a page for several audiences the gloss. |

### Requirement on a text or on code

| Place | Before | After |
|---|---|---|
| [cleanup.md:21](../../../core/rules/cleanup.md) | The two briefs differ only in the Hunt letter and the file of proposed rows. | The two briefs must differ only in the Hunt letter and the file of proposed rows. |
| [cleanup.md:80](../../../core/rules/cleanup.md) | The cleanup report has the lines of the last `--cleanup` run, the merged list with each refactor and each rename made or left out with the reason, each code change and each behaviour change, each cut of dead code, the test result, each finding that you left with the reason, the count of entries that you judged in each review list, the last line of the last `--words` run, and each open item. | The cleanup report must have the lines of the last `--cleanup` run, the merged list with each refactor and each rename made or left out with the reason, each code change and each behaviour change, each cut of dead code, the test result, each finding that you left with the reason, the count of entries that you judged in each review list, the last line of the last `--words` run, and each open item. |
| [comment-kinds.md:61](../../../core/rules/comment-kinds.md) | A description such as `any single character` stays plain. | A description such as `any single character` must stay plain. |
| [comment-kinds.md:113](../../../core/rules/comment-kinds.md) | how one function uses a type, written on the type: `member order is the order plan.json lists a snapshot's rules` belongs with the function that writes plan.json, or nowhere if the order is already plain in that function (R10-usage-placement) | how one function uses a type, written on the type: `member order is the order plan.json lists a snapshot's rules` must go with the function that writes plan.json, or nowhere if the order is already plain in that function (R10-usage-placement) |
| [comment-kinds.md:126](../../../core/rules/comment-kinds.md) | A one-line comment stays one clause, or two short sentences. | A one-line comment must stay one clause, or two short sentences. |
| [comment-kinds.md:133](../../../core/rules/comment-kinds.md) | a one-line comment has a lowercase start, and doesn't end with a period. | a one-line comment must have a lowercase start, and must not end with a period. |
| [comment-kinds.md:133](../../../core/rules/comment-kinds.md) | Several lines, and each docstring, are sentences. | Several lines, and each docstring, must be sentences. |
| [comment-kinds.md:154](../../../core/rules/comment-kinds.md) | each clause has a subject and a verb. | each clause must have a subject and a verb. |
| [comment-kinds.md:159](../../../core/rules/comment-kinds.md) | each noun phrase refers to one real thing, at the moment the sentence is about. | each noun phrase must refer to one real thing, at the moment the sentence is about. |
| [comment-kinds.md:212](../../../core/rules/comment-kinds.md) | The clause has a subject and a verb. | The clause must have a subject and a verb. |
| [comment-kinds.md:271](../../../core/rules/comment-kinds.md) | a worked example matches what the code does for every case in the example: not `with a->b and b->c, a and c compare unequal` when a and b also compare unequal (R10-worked-example) | a worked example must match what the code does for every case in the example: not `with a->b and b->c, a and c compare unequal` when a and b also compare unequal (R10-worked-example) |
| [comment-kinds.md:303](../../../core/rules/comment-kinds.md) | a comment on one branch of a `match`, `switch`, or `if` chain is about what only that branch does. | a comment on one branch of a `match`, `switch`, or `if` chain must be about what only that branch does. |
| [intro.md:28](../../../core/rules/intro.md) | A triage file has a line with `cut` or `keep` and a reason for each fact of the comments, by step 2 of **Cleaning up comments** in this skill. | A triage file must have a line with `cut` or `keep` and a reason for each fact of the comments, by step 2 of **Cleaning up comments** in this skill. |
| [names.md:68](../../../core/rules/names.md) | A row has the type of the value, the quantity, and one example value or the code that computes the value. | A row must have the type of the value, the quantity, and one example value or the code that computes the value. |
| [class-layout.md:52](../../../lang/java/rules/class-layout.md) | Short guards written as a group stay grouped. | Short guards written as a group must stay grouped. |
| [concurrency.md:3](../../../lang/java/rules/concurrency.md) | The client thread never waits for that work. | The client thread must not wait for that work. |
| [verify.md:16](../../../lang/java/rules/verify.md) | `verify.py` then reports findings only on lines that the diff against `merge-base(HEAD, base)` adds or changes, and on each line of an untracked file, and the author of the PR fixes only those findings. | `verify.py` then reports findings only on lines that the diff against `merge-base(HEAD, base)` adds or changes, and on each line of an untracked file, and the author of the PR must fix only those findings. |
| [constants.md:8](../../../lang/python/rules/constants.md) | The latter is an implementation detail and belongs **inside** the function, still `ALL_CAPS`. | The latter is an implementation detail and must go **inside** the function, still `ALL_CAPS`. |
| [charts.md:3](../../../page/rules/charts.md) | A reader can forward a chart alone, so a label doesn't have `as before`, `current` or `previous candidate`. | A reader can forward a chart alone, so a label must not have `as before`, `current` or `previous candidate`. |
| [intro.md:22](../../../page/rules/intro.md) | In these rules, the reader is the target audience of the page, which you name before you write (R13-name-reader). | In these rules, the reader is the target audience of the page, which you must name before you write (R13-name-reader). |
| [structure.md:64](../../../page/rules/structure.md) | After the summary alone, a reader knows the next action. | After the summary alone, a reader must know the next action. |
| [verify.md:28](../../../page/rules/verify.md) | The title is a noun phrase of two to five words, without: | The title must be a noun phrase of two to five words, without: |
| [verify.md:34](../../../page/rules/verify.md) | Each heading has the same form. | Each heading must have the same form. |
| [verify.md:35](../../../page/rules/verify.md) | The page doesn't have any of these forms: | The page must not have any of these forms: |
| [verify.md:47](../../../page/rules/verify.md) | Each term is the system's name, the name that the readers use in their work, or a plain description. | Each term must be the system's name, the name that the readers use in their work, or a plain description. |
| [verify.md:47](../../../page/rules/verify.md) | A coined term recurs on the page and has a definition at first use. | A coined term must recur on the page and have a definition at first use. |
| [verify.md:47](../../../page/rules/verify.md) | Each term has one meaning on the page. | Each term must have one meaning on the page. |
| [verify.md:50](../../../page/rules/verify.md) | The summary, if the page has one, has the conclusion, status, and next step. | The summary, if the page has one, must have the conclusion, status, and next step. |
| [verify.md:51](../../../page/rules/verify.md) | The page doesn't refer to material off the page or to the session. | The page must not refer to material off the page or to the session. |
| [verify.md:52](../../../page/rules/verify.md) | Each section, paragraph, table, chart and table row has a use for the reader. | Each section, paragraph, table, chart and table row must have a use for the reader. |
| [verify.md:52](../../../page/rules/verify.md) | A paragraph doesn't have the values of a chart or a table in words, and data on one question is in one chart or table. | A paragraph must not have the values of a chart or a table in words, and data on one question must be in one chart or table. |
| [verify.md:55](../../../page/rules/verify.md) | Each note on method or provenance is in a footnote. | Each note on method or provenance must be in a footnote. |
| [verify.md:56](../../../page/rules/verify.md) | Each chart passes **Charts**, and has these parts: | Each chart must pass **Charts**, and must have these parts: |
| [verify.md:65](../../../page/rules/verify.md) | Each diagram passes **Diagrams**, and each table passes **Tables**. | Each diagram must pass **Diagrams**, and each table must pass **Tables**. |
| [verify.md:66](../../../page/rules/verify.md) | For a cleanup, the reply to the user has the `keep`, `move`, or `cut` label of each section, and the share of the page that you cut or moved. | For a cleanup, the reply to the user must have the `keep`, `move`, or `cut` label of each section, and the share of the page that you cut or moved. |
| [intro.md:25](../../../repo/rules/intro.md) | a PR to another project, whose codebase you take as human | a PR to another project, whose codebase you must take as human |

### Bold opening sentence of a rule

| Place | Before | After |
|---|---|---|
| [comment-kinds.md:363](../../../core/rules/comment-kinds.md) | **A finding is information.** | **Treat a finding as information.** |
| [class-layout.md:67](../../../lang/java/rules/class-layout.md) | **More than 3 parameters is a question for review.** | **Treat more than 3 parameters as a question for review.** |
| [configuration.md:3](../../../lang/java/rules/configuration.md) | **A value that players or pack makers tune is a field of the mod's Config class**, from Forge `Configuration` or GTNHLib `@Config`. | **Make a value that players or pack makers tune a field of the mod's Config class**, from Forge `Configuration` or GTNHLib `@Config`. |
| [constants.md:8](../../../lang/java/rules/constants.md) | **An implementation detail is inside the method.** | **Put an implementation detail inside the method.** |
| [constants.md:12](../../../lang/java/rules/constants.md) | **A value that players or pack makers tune is a field of the Config class** (under **Configuration**). | **Make a value that players or pack makers tune a field of the Config class** (under **Configuration**). |
| [data-at-boundaries.md:10](../../../lang/java/rules/data-at-boundaries.md) | **A parsed record contains only what its input contains.** | **Give a parsed record only what its input contains.** |
| [data-at-boundaries.md:15](../../../lang/java/rules/data-at-boundaries.md) | **A record is the default for data.** | **Use a record as the default for data.** |
| [gtnh.md:47](../../../lang/java/rules/gtnh.md) | **Deterministic order is a property of the field.** | **Make deterministic order a property of the field.** |
| [javadoc-rules.md:3](../../../lang/java/rules/javadoc-rules.md) | **Most members don't get a javadoc.** | **Don't give most members a javadoc.** |
| [javadoc-rules.md:77](../../../lang/java/rules/javadoc-rules.md) | **A javadoc is about its class alone.** | **Write a javadoc about its class alone.** |
| [naming.md:14](../../../lang/java/rules/naming.md) | **A method name starts with a verb.** | **Start a method name with a verb.** |
| [naming.md:14](../../../lang/java/rules/naming.md) | For a method that returns a value other than a boolean, the object of the verb names the returned value: `parsePlan`, `readManifest`, `computeDeletionCutoff`. | For a method that returns a value other than a boolean, make the object of the verb name the returned value: `parsePlan`, `readManifest`, `computeDeletionCutoff`. |
| [naming.md:39](../../../lang/java/rules/naming.md) | **Raw and parsed forms get different names.** | **Give raw and parsed forms different names.** |
| [types.md:26](../../../lang/java/rules/types.md) | **A path is a `java.nio.file.Path` object**, never a `String` built with `+` or `/`. | **Make a path a `java.nio.file.Path` object**, never a `String` built with `+` or `/`. |
| [types.md:34](../../../lang/java/rules/types.md) | **Amounts are exact.** | **Keep amounts exact.** |
| [data-at-boundaries.md:7](../../../lang/python/rules/data-at-boundaries.md) | **A parsed record contains only what its input contained.** | **Put in a parsed record only what its input contained.** |
| [docstring-rules.md:91](../../../lang/python/rules/docstring-rules.md) | **A docstring is about its file alone.** | **Write a docstring about its file alone.** |
| [errors.md:29](../../../lang/python/rules/errors.md) | **Level follows from what an operator can act on.** | **Set the level from what an operator can act on.** |
| [logging.md:15](../../../lang/python/rules/logging.md) | **A service, or any program whose logs are collected, logs JSONL.** | **In a service, or any program whose logs are collected, log JSONL.** |
| [logging.md:18](../../../lang/python/rules/logging.md) | **A single-file tool run by hand uses the short field formatter below.** | **In a single-file tool run by hand, use the short field formatter below.** |
| [module-docstring.md:3](../../../lang/python/rules/module-docstring.md) | **Every module opens with a docstring.** | **Open every module with a docstring.** |
| [module-docstring.md:3](../../../lang/python/rules/module-docstring.md) | Anything runnable has a usage example. | Give anything runnable a usage example. |
| [naming.md:14](../../../lang/python/rules/naming.md) | **A name is clear without its module**, and the module qualifier does not count toward the name. | **Write a name that is clear without its module**, and do not count the module qualifier toward the name. |
| [naming.md:31](../../../lang/python/rules/naming.md) | **Raw and parsed forms get different names.** | **Give raw and parsed forms different names.** |
| [types.md:11](../../../lang/python/rules/types.md) | **A file path is a `Path`** from the boundary inward. | **Make a file path a `Path`** from the boundary inward. |
| [types.md:15](../../../lang/python/rules/types.md) | **Money is exact.** | **Keep money exact.** |
| [charts.md:3](../../../page/rules/charts.md) | **A chart stands alone.** | **Make a chart stand alone.** |
| [scope.md:3](../../../page/rules/scope.md) | **A reader can follow the page without another file.** | **Write a page that a reader can follow without another file.** |

### Sentence of a worked example

| Place | Before | After |
|---|---|---|
| [names.md:44](../../../core/rules/names.md) | For `seat` in `seatPrice`, the row has one seat, and not a price. | For `seat` in `seatPrice`, the row must have one seat, and not a price. |
| [configuration.md:5](../../../lang/java/rules/configuration.md) | The setting has the levels High, Medium, and Low. | Give the setting the levels High, Medium, and Low. |
| [brief.md:17](../../../page/categories/brief.md) | A timetable from another city's bus operator has the status `hypothesis`. | Give a timetable from another city's bus operator the status `hypothesis`. |
| [proposal.md:32](../../../page/categories/proposal.md) | Before: A finance director approves each refund over ~~£200, and a second manager signs the refund~~. | Before: A finance director must approve each refund over ~~£200, and a second manager must sign the refund~~. |
| [proposal.md:32](../../../page/categories/proposal.md) | After: A finance director approves each refund over *£500*. | After: A finance director must approve each refund over *£500*. |
| [proposal.md:37](../../../page/categories/proposal.md) | A proposal to move the approval of a refund from the finance director to the shop manager gets a diagram of the refund request before the move and after the move. | For a proposal to move the approval of a refund from the finance director to the shop manager, draw a diagram of the refund request before the move and after the move. |
| [charts.md:35](../../../page/rules/charts.md) | A failed test in red and a passed test in green follow the same rule. | Show a failed test in red and a passed test in green by the same rule. |
| [charts.md:40](../../../page/rules/charts.md) | Four causes of late buses get four colours, and `late starts` has one colour on the card, table and chart. | Give four causes of late buses four colours, and give `late starts` one colour on the card, table and chart. |
| [charts.md:65](../../../page/rules/charts.md) | Trips cancelled before departure come off the delay chart. | Take trips cancelled before departure off the delay chart. |
| [diagrams.md:21](../../../page/rules/diagrams.md) | The order request (shop to warehouse) and the restock request (warehouse to supplier) get two diagrams. | Give the order request (shop to warehouse) and the restock request (warehouse to supplier) two diagrams. |
| [scope.md:9](../../../page/rules/scope.md) | A comparison with a rival bakery's prices doesn't belong on a page about delivery routes. | Don't put a comparison with a rival bakery's prices on a page about delivery routes. |
| [structure.md:9](../../../page/rules/structure.md) | A table of driver shifts on the depot manager's page about late buses is a `move` to the rota planner's page. | Label a table of driver shifts on the depot manager's page about late buses as a `move` to the rota planner's page. |
| [structure.md:30](../../../page/rules/structure.md) | Rainfall against late arrivals goes into the AUC table, and stays out of the prose under the table. | Rainfall against late arrivals must go into the AUC table, and must stay out of the prose under the table. |
| [tables.md:11](../../../page/rules/tables.md) | A table of fares has fares in pounds from low to high, then fares in tokens from low to high, then `free`, then `not sold`. | A table of fares must have fares in pounds from low to high, then fares in tokens from low to high, then `free`, then `not sold`. |

### Permission

| Place | Before | After |
|---|---|---|
| [writing-a-comment.md:75](../../../core/rules/writing-a-comment.md) | A true fact can still go. | A true fact may still go. |
| [types.md:13](../../../lang/java/rules/types.md) | `EnumMap` and `EnumSet` keep their types: `new EnumMap<>(map)` and `EnumSet.copyOf(set)` throw on an empty argument of another type. | You may keep the types `EnumMap` and `EnumSet`: `new EnumMap<>(map)` and `EnumSet.copyOf(set)` throw on an empty argument of another type. |
| [data-at-boundaries.md:58](../../../lang/python/rules/data-at-boundaries.md) | A migration, a healing script, or a one-off backfill can still use one: declare `# ruff: noqa: TID251` in that module. | A migration, a healing script, or a one-off backfill may still use one: declare `# ruff: noqa: TID251` in that module. |
| [pr.md:200](../../../page/categories/pr.md) | A screenshot in the issue can be the image before the PR. | A screenshot in the issue may be the image before the PR. |
| [charts.md:44](../../../page/rules/charts.md) | A colour for a status, such as red for an error, can repeat across the page. | A colour for a status, such as red for an error, may repeat across the page. |

### Permission with `is allowed` or `is fine`

| Place | Before | After |
|---|---|---|
| [comment-kinds.md:3](../../../core/rules/comment-kinds.md) | A fact about a function that this function calls is allowed. | You may write a fact about a function that this function calls. |
| [comment-kinds.md:154](../../../core/rules/comment-kinds.md) | A label for the thing is fine: `least recently used first`, `Exact, case-sensitive comparison.` | You may write a label for the thing: `least recently used first`, `Exact, case-sensitive comparison.` |
| [comment-kinds.md:154](../../../core/rules/comment-kinds.md) | A predicate with the subject cut is not: `Bound to one machine` → `` `LicenseKey` is bound to one machine ``, and `named, so a recreated container gets it back` → `named volumes persist when a container is recreated (e.g. docker compose down && docker compose up)`. | Don't write a predicate with the subject cut: `Bound to one machine` → `` `LicenseKey` is bound to one machine ``, and `named, so a recreated container gets it back` → `named volumes persist when a container is recreated (e.g. docker compose down && docker compose up)`. |
| [comment-kinds.md:232](../../../core/rules/comment-kinds.md) | A label is fine on a constant, an enum constant, or a field when the label has a fact that isn't in the name, such as the look of a style. | You may write a label on a constant, an enum constant, or a field when the label has a fact that isn't in the name, such as the look of a style. |
| [comment-kinds.md:274](../../../core/rules/comment-kinds.md) | A colon is fine before a code example or a bulleted list (R12-colon) | You may write a colon before a code example or a bulleted list (R12-colon) |
| [comment-kinds.md:321](../../../core/rules/comment-kinds.md) | A dash after a list-item term is allowed. | You may write a dash after a list-item term. |
| [writing-a-comment.md:11](../../../core/rules/writing-a-comment.md) | Deleting is a valid outcome of a rewrite when the content fails the test. | You may delete the comment in a rewrite when the content fails the test. |
| [errors.md:38](../../../lang/java/rules/errors.md) | Two broad catches are allowed: | You may write two broad catches: |
| [data-at-boundaries.md:48](../../../lang/python/rules/data-at-boundaries.md) | **An ORM is fine where it makes database work easier, as long as the ORM doesn't add run-time validation that the database already does.** | **You may use an ORM where it makes database work easier, as long as the ORM doesn't add run-time validation that the database already does.** |
| [pr.md:10](../../../page/categories/pr.md) | Any length is fine. | The title may have any length. |
| [pr.md:30](../../../page/categories/pr.md) | **Changelog wording is allowed in a PR body.** | **A PR body may have changelog wording.** |
| [pr.md:30](../../../page/categories/pr.md) | `Raise the fuel value of seed oil from 120 to 160 per bucket` is fine. | You may write `Raise the fuel value of seed oil from 120 to 160 per bucket`. |
| [rhetoric.md:17](../../../page/rules/rhetoric.md) | A label with a colon is fine in a bullet, a table cell, a caption, a glossary entry, and before a list. | You may write a label with a colon in a bullet, a table cell, a caption, a glossary entry, and before a list. |

### Act of a subagent or of another person

| Place | Before | After |
|---|---|---|
| [cleanup-intro.md:3](../../../core/rules/cleanup-intro.md) | Each subagent loads the skills of the subagent's step. | Each subagent must load the skills of the subagent's step. |
| [cleanup.md:3](../../../core/rules/cleanup.md) | Each subagent ends with a final message that has the step's report. | Each subagent must end with a final message that has the step's report. |
| [cleanup.md:20](../../../core/rules/cleanup.md) | The judge takes the steps of R15-referents with `nar:words`. | The judge must take the steps of R15-referents with `nar:words`. |
| [cleanup.md:55](../../../core/rules/cleanup.md) | The second judge writes the rows. | The second judge must write the rows. |
| [cleanup.md:113](../../../core/rules/cleanup.md) | You propose changes, and the cleanup's lead makes the changes. | Propose changes, and the cleanup's lead makes the changes. |
| [names.md:97](../../../core/rules/names.md) | In a cleanup, a subagent takes these steps in the step **Word judge** of `nar:cleanup-lead`, and each Hunt takes the steps from **Describe the value** to **Pick another word** for each new name that the Hunt proposes. | In a cleanup, a subagent must take these steps in the step **Word judge** of `nar:cleanup-lead`, and each Hunt must take the steps from **Describe the value** to **Pick another word** for each new name that the Hunt proposes. |
| [words-intro.md:3](../../../core/rules/words-intro.md) | The word judge of a cleanup loads this skill. | The word judge of a cleanup must load this skill. |
| [writing-a-comment.md:117](../../../core/rules/writing-a-comment.md) | A subagent with a list of files can't make a change outside the list. | A subagent with a list of files must not make a change outside the list. |
| [pr.md:209](../../../page/categories/pr.md) | Before you open the PR, give the author the path of each screenshot, and the author drags the file into the GitHub editor. | Before you open the PR, give the author the path of each screenshot, and ask the author to drag the file into the GitHub editor. |

### Definition, scope of a rule, or fact

| Place | Before | After |
|---|---|---|
| [comment-kinds.md:65](../../../core/rules/comment-kinds.md) | A **Marker** is exempt from the tests. | A **Marker** doesn't have to pass the tests. |
| [comment-kinds.md:333](../../../core/rules/comment-kinds.md) | A table, figure, or example on the page can show what is in the table, figure, or example: `the table below shows the totals`. | A table, figure, or example on the page may show what is in the table, figure, or example: `the table below shows the totals`. |
| [comment-kinds.md:333](../../../core/rules/comment-kinds.md) | A program or an element of a screen doesn't show anything: `the summary shows the totals` → `the summary has the totals`. | Don't write that a program or an element of a screen shows something: `the summary shows the totals` → `the summary has the totals`. |
| [comments.md:33](../../../core/rules/comments.md) | Reordering or trimming the existing comment's sentences is not a rewrite. | Don't reorder or trim the existing comment's sentences in place of a rewrite. |
| [writing-a-comment.md:85](../../../core/rules/writing-a-comment.md) | In a cleanup that `nar:cleanup-lead` runs, the Hunts' renames replace the check of each name. | In a cleanup that `nar:cleanup-lead` runs, you may leave out the check of each name, because the Hunts' renames replace the check. |
| [javadoc-rules.md:34](../../../lang/java/rules/javadoc-rules.md) | Most javadocs that you keep have only the summary sentence. | Most javadocs that you keep should have only the summary sentence. |
| [procedures.md:3](../../../lang/java/rules/procedures.md) | **Setup** happens once per machine. | Do **Setup** once per machine. |
| [setup.md:3](../../../lang/java/rules/setup.md) | Each machine has one lint venv. | Make one lint venv for each machine. |
| [data-at-boundaries.md:58](../../../lang/python/rules/data-at-boundaries.md) | A suppression belongs to the module. | Put a suppression in the module. |
| [file-layout.md:54](../../../lang/python/rules/file-layout.md) | Type usually correlates, and concern decides. | Type usually correlates, and concern must decide. |
| [file-layout.md:69](../../../lang/python/rules/file-layout.md) | apply these rules inside each nested body too, so a loop body can have four blank lines | apply these rules inside each nested body too, so a loop body may have four blank lines |
| [logging.md:12](../../../lang/python/rules/logging.md) | **JSONL output is for machine reading.** | **Use JSONL output only for machine reading.** |
| [python-floor.md:12](../../../lang/python/rules/python-floor.md) | **`except TimeoutError` is correct** around `asyncio.wait_for`. | **Write `except TimeoutError`** around `asyncio.wait_for`. |
| [structure.md:13](../../../lang/python/rules/structure.md) | A one-line helper called once is residue. | Inline a one-line helper called once. |
| [types.md:37](../../../lang/python/rules/types.md) | **An annotation you cannot say out loud needs a name.** | **Give a name to an annotation you cannot say out loud.** |
| [pr.md:68](../../../page/categories/pr.md) | The reason is the fault that the PR would have without the dependency. | Give as the reason the fault that the PR would have without the dependency. |
| [terms.md:32](../../../page/rules/terms.md) | **A capitalized or quoted label is a coined term**, unless the label is a product, a proper noun, or a defined term. | **Treat a capitalized or quoted label as a coined term**, unless the label is a product, a proper noun, or a defined term. |
| [intro.md:33](../../../repo/rules/intro.md) | When you rewrite part of a page, the rules of this skill and of `nar:core` cover the section you changed. | When you rewrite part of a page, apply the rules of this skill and of `nar:core` to the section you changed. |

### Other documents for agents

| Place | Before | After |
|---|---|---|
| [SKILL.md:8](../../../.claude/skills/new-narrative-rule/SKILL.md) | Supplied artifacts stay out of the repository. | Supplied artifacts must stay out of the repository. |
| [SKILL.md:18](../../../.claude/skills/new-narrative-rule/SKILL.md) | The rule fixes narrative output. | The rule must fix narrative output. |
| [SKILL.md:27](../../../.claude/skills/release-changelog/SKILL.md) | The lead of a message starts with a bold section header, such as `**1. New prose rules**`. | The lead of a message must start with a bold section header, such as `**1. New prose rules**`. |
| [SKILL.md:27](../../../.claude/skills/release-changelog/SKILL.md) | The first message starts with ``**Changes in Narrative `SHA`** (DATE)``. | The first message must start with ``**Changes in Narrative `SHA`** (DATE)``. |
| [SKILL.md:27](../../../.claude/skills/release-changelog/SKILL.md) | For a range, the first message starts with ``**Changes in Narrative since `SHA`** (DATE to DATE, N commits)``. | For a range, the first message must start with ``**Changes in Narrative since `SHA`** (DATE to DATE, N commits)``. |
| [SKILL.md:30](../../../.claude/skills/release-changelog/SKILL.md) | The header of a table is `Rule \| Before \| After`, `Case \| Before \| After`, or `Area \| Before \| After`. | The header of a table must be `Rule \| Before \| After`, `Case \| Before \| After`, or `Area \| Before \| After`. |
| [SKILL.md:37](../../../.claude/skills/release-changelog/SKILL.md) | OUT and PROSE go in the scratchpad. | OUT and PROSE must go in the scratchpad. |
| [SKILL.md:53](../../../.claude/skills/self-consistency-narrative-gtnh/SKILL.md) | **Fixtures**: `python3 lang/java/tests/run_fixtures.py --gradle <gradle>` reports 0 files with the wrong codes. | **Fixtures**: `python3 lang/java/tests/run_fixtures.py --gradle <gradle>` must report 0 files with the wrong codes. |
| [SKILL.md:53](../../../.claude/skills/self-consistency-narrative-gtnh/SKILL.md) | `~/.local/share/narrative/lintenv/bin/python lang/java/tests/run_rewrap.py` and `lang/java/tests/run_review.py`, with the same interpreter, each report 0 cases wrong. | `~/.local/share/narrative/lintenv/bin/python lang/java/tests/run_rewrap.py` and `lang/java/tests/run_review.py`, with the same interpreter, must each report 0 cases wrong. |
| [SKILL.md:58](../../../.claude/skills/self-consistency-narrative-gtnh/SKILL.md) | **Records and build**: `python3 verify_docs.py` reports 0 problems. | **Records and build**: `python3 verify_docs.py` must report 0 problems. |
| [SKILL.md:60](../../../.claude/skills/self-consistency-narrative-gtnh/SKILL.md) | A change to a rule goes to the user first. | A change to a rule must go to the user first. |
| [SKILL.md:55](../../../.claude/skills/self-consistency-narrative/SKILL.md) | Held-out gold sets come from private artifacts and stay outside the repository, such as `~/.cache/narrative-agentverb-case/gold_gtnh.tsv`. | Held-out gold sets come from private artifacts and must stay outside the repository, such as `~/.cache/narrative-agentverb-case/gold_gtnh.tsv`. |
| [SKILL.md:71](../../../.claude/skills/self-consistency-narrative/SKILL.md) | a colon, dash or semicolon joining two clauses (a colon before a list or a code example is fine) | a colon, dash or semicolon joining two clauses (a colon may come before a list or a code example) |
| [SKILL.md:107](../../../.claude/skills/self-consistency-narrative/SKILL.md) | Long proposals go in a file under `benchmark/round10/` and the question stays short. | Long proposals must go in a file under `benchmark/round10/` and the question must stay short. |
| [SKILL.md:109](../../../.claude/skills/self-consistency-narrative/SKILL.md) | A changed example that a decision quotes gets a note on that decision. | A changed example that a decision quotes must get a note on that decision. |
| [cleanup-lead.md:1](../../../agents/cleanup-lead.md) | Only the command /nar:cleanup starts this agent. | Only the command /nar:cleanup may start this agent. |
| [prompt-template.md:1](../../../core/critic/prompt-template.md) | You review a draft rule of the Narrative skill in place of the user, before the user reads the draft. | Review a draft rule of the Narrative skill in place of the user, before the user reads the draft. |
| [prompt-template.md:35](../../../core/critic/prompt-template.md) | A free modifier in a bullet or a table cell is fine. | A bullet or a table cell may have a free modifier. |
| [prompt-template.md:44](../../../core/critic/prompt-template.md) | Each finding has the quoted words of the draft, the fault, the fix, and the source: a checklist item, an inbox sentence or a review list entry. | Each finding must have the quoted words of the draft, the fault, the fix, and the source: a checklist item, an inbox sentence or a review list entry. |
| [README.md:23](../../../lang/java/README.md) | For example, under jabel a record has `@Desugar`. | For example, under jabel a record must have `@Desugar`. |
| [architecture.md:45](../../../lang/java/architecture.md) | **An exception type belongs in the shared vocabulary, even when one class throws the exception.** | **An exception type must be in the shared vocabulary, even when one class throws the exception.** |
| [architecture.md:49](../../../lang/java/architecture.md) | **A type centralises once it appears in a signature.** | **Centralise a type once the type appears in a signature.** |
| [architecture.md:49](../../../lang/java/architecture.md) | A shape built and consumed inside one method is a step, and doesn't get a type. | A shape built and consumed inside one method is a step, and must not get a type. |
| [architecture.md:49](../../../lang/java/architecture.md) | **Every type in a signature that other packages use goes in the shared vocabulary package**, with no exception for a type that only one other package reads. | **Every type in a signature that other packages use must go in the shared vocabulary package**, with no exception for a type that only one other package reads. |
| [architecture.md:54](../../../lang/java/architecture.md) | **A log field set belongs to whatever emits the record.** | **A log field set must belong to whatever emits the record.** |
| [architecture.md:56](../../../lang/java/architecture.md) | **A one-line body earns its name when the expression encodes a domain decision.** | **Give a one-line body a name when the expression encodes a domain decision.** |
| [architecture.md:56](../../../lang/java/architecture.md) | It does not when the expression is a plain language or library operation. | Don't give the body a name when the expression is a plain language or library operation. |
| [architecture.md:73](../../../lang/java/architecture.md) | A packet is encoded and decoded in one `IMessage` class, `toBytes()` beside `fromBytes()`. | A packet must be encoded and decoded in one `IMessage` class, `toBytes()` beside `fromBytes()`. |
| [architecture.md:73](../../../lang/java/architecture.md) | Two participants that must agree on a byte layout share one class. | Two participants that must agree on a byte layout must share one class. |
| [architecture.md:92](../../../lang/java/architecture.md) | **A coherent concern earns a class.** | **Give a coherent concern a class.** |
| [architecture.md:109](../../../lang/java/architecture.md) | **Shared code inside one subsystem starts in one package of that subsystem.** | **Shared code inside one subsystem must start in one package of that subsystem.** |
| [architecture.md:114](../../../lang/java/architecture.md) | The lifecycle handlers of the `@Mod` class call the registration method of each subsystem and don't contain other logic. | The lifecycle handlers of the `@Mod` class must call the registration method of each subsystem and must not contain other logic. |
| [architecture.md:118](../../../lang/java/architecture.md) | The public entry takes the first position, the other methods follow by **Class layout**, and the nested types are last. | The public entry must take the first position, the other methods must follow by **Class layout**, and the nested types must be last. |
| [architecture.md:123](../../../lang/java/architecture.md) | **Values that could differ between instances earn a class.** | **Give values that could differ between instances a class.** |
| [architecture.md:127](../../../lang/java/architecture.md) | An `interface` is earned once a seam has more than one real implementation (`J1-P18`). | Give a seam an `interface` once the seam has more than one real implementation (`J1-P18`). |
| [architecture.md:127](../../../lang/java/architecture.md) | A class is earned once two of it can exist at once. | Give a thing a class once two of that thing can exist at once. |
| [architecture.md:131](../../../lang/java/architecture.md) | **One coordinator calls the stages in turn.** | **One coordinator must call the stages in turn.** |
| [architecture.md:131](../../../lang/java/architecture.md) | (`R7-C03`) When code doesn't use a stage alone, the stage doesn't call the next stage. | (`R7-C03`) When code doesn't use a stage alone, the stage must not call the next stage. |
| [architecture.md:131](../../../lang/java/architecture.md) | One method calls them in turn, with the intermediates in the method's local variables. | One method must call them in turn, with the intermediates in the method's local variables. |
| [architecture.md:138](../../../lang/java/architecture.md) | **Every case of a closed set is in one class, in an exhaustive `switch`.** | **Every case of a closed set must be in one class, in an exhaustive `switch`.** |
| [architecture.md:147](../../../lang/java/architecture.md) | **A resource is opened at the scope whose lifetime the resource matches**, in try-with-resources, and the reader finds the open at the top of that scope. | **A resource must be opened at the scope whose lifetime the resource matches**, in try-with-resources, and the open must be at the top of that scope, where the reader finds it. |
| [architecture.md:152](../../../lang/java/architecture.md) | **A static singleton is fine for anything never closed.** | **You may use a static singleton for anything never closed.** |
| [architecture.md:152](../../../lang/java/architecture.md) | A logger is a static field. | A logger may be a static field. |
| [architecture.md:152](../../../lang/java/architecture.md) | A connection is not. | A connection must not be. |
| [architecture.md:155](../../../lang/java/architecture.md) | **One mod-wide Config class reaches every package.** | **One mod-wide Config class must reach every package.** |
| [architecture.md:155](../../../lang/java/architecture.md) | Its fields are static, and `NAR110` exempts them. | Its fields must be static, and `NAR110` exempts them. |
| [architecture.md:155](../../../lang/java/architecture.md) | A default belongs in the Config class. | A default must be in the Config class. |
| [architecture.md:158](../../../lang/java/architecture.md) | **Leaf classes read the constants they need.** | **Leaf classes should read the constants they need.** |
| [architecture.md:162](../../../lang/java/architecture.md) | **The clock goes inside the method that reads the clock.** | **Put the clock inside the method that reads the clock.** |
| [architecture.md:174](../../../lang/java/architecture.md) | Every reference to the optional mod is in one class, and the mod is `compileOnly`. | Every reference to the optional mod must be in one class, and the mod must be `compileOnly`. |
| [architecture.md:175](../../../lang/java/architecture.md) | That class is called only behind a guard such as `Loader.isModLoaded("gregtech")`. | That class must be called only behind a guard such as `Loader.isModLoaded("gregtech")`. |
| [architecture.md:177](../../../lang/java/architecture.md) | `NoClassDefFoundError` is caught at that boundary only. | `NoClassDefFoundError` must be caught at that boundary only. |
| [architecture.md:178](../../../lang/java/architecture.md) | Common code never references a client-only class (`@SideOnly(Side.CLIENT)`, the client proxy). | Common code must never reference a client-only class (`@SideOnly(Side.CLIENT)`, the client proxy). |
| [architecture.md:182](../../../lang/java/architecture.md) | An `ItemStack` or a `FluidStack` crosses freely. | An `ItemStack` or a `FluidStack` may cross freely. |
| [architecture.md:182](../../../lang/java/architecture.md) | A network channel or an open file does not. | A network channel or an open file must not. |
| [architecture.md:191](../../../lang/java/architecture.md) | **The class doing the work collects per-item failures, and the class above logs the aggregate.** | **The class doing the work must collect per-item failures, and the class above must log the aggregate.** |
| [architecture.md:196](../../../lang/java/architecture.md) | The name of a rule that the program **implements** is allowed, such as the NAR code of a check, in the check. | A program may contain the name of a rule that the program **implements**, such as the NAR code of a check, in the check. |
| [architecture.md:205](../../../lang/java/architecture.md) | (`R7-A05-ordering`) Pack-tunable values are in the Config class. | (`R7-A05-ordering`) Pack-tunable values must be in the Config class. |
| [architecture.md:205](../../../lang/java/architecture.md) | Developer-only bindings are last in the block. | Developer-only bindings must be last in the block. |
| [tooling.md:84](../../../lang/java/tooling.md) | A new rule of Java itself, with no Python form, gets `-java`. | A new rule of Java itself, with no Python form, must get `-java`. |
| [architecture.md:53](../../../lang/python/architecture.md) | **An exception type belongs in the shared vocabulary, even when one module raises the exception.** | **An exception type must be in the shared vocabulary, even when one module raises the exception.** |
| [architecture.md:57](../../../lang/python/architecture.md) | **A type centralises once it appears in a signature.** | **Centralise a type once the type appears in a signature.** |
| [architecture.md:57](../../../lang/python/architecture.md) | A shape built and consumed inside one function is a step, and doesn't get a type. | A shape built and consumed inside one function is a step, and must not get a type. |
| [architecture.md:57](../../../lang/python/architecture.md) | The three values a `struct.unpack` produces stay unnamed. | The three values a `struct.unpack` produces must stay unnamed. |
| [architecture.md:61](../../../lang/python/architecture.md) | **Every type in a signature that other modules use goes in the shared vocabulary**, with no exception for a type that only one other module reads. | **Every type in a signature that other modules use must go in the shared vocabulary**, with no exception for a type that only one other module reads. |
| [architecture.md:61](../../../lang/python/architecture.md) | A module of types alone **doesn't take a `### vocabulary` divider**, because the divider separates types from the code above them, and that module has only types. | A module of types alone **must not take a `### vocabulary` divider**, because the divider separates types from the code above them, and that module has only types. |
| [architecture.md:69](../../../lang/python/architecture.md) | **A log field set belongs to whatever emits the record.** | **A log field set must belong to whatever emits the record.** |
| [architecture.md:69](../../../lang/python/architecture.md) | A flat shared list is fine while one module produces the records, and is a smell once two producers need different keys. | You may use a flat shared list while one module produces the records, and the list is a smell once two producers need different keys. |
| [architecture.md:73](../../../lang/python/architecture.md) | **A one-line body earns its name when the expression encodes a domain decision.** | **Give a one-line body a name when the expression encodes a domain decision.** |
| [architecture.md:73](../../../lang/python/architecture.md) | It does not when the expression is a plain language or stdlib operation. | Don't give the body a name when the expression is a plain language or stdlib operation. |
| [architecture.md:100](../../../lang/python/architecture.md) | Two participants that must agree on a byte layout share one module, beside them. | Two participants that must agree on a byte layout must share one module, beside them. |
| [architecture.md:130](../../../lang/python/architecture.md) | **A coherent concern earns a module.** | **Give a coherent concern a module.** |
| [architecture.md:130](../../../lang/python/architecture.md) | A 28-line concern earns a separate file, and a 340-line file with six concerns becomes six. | Give a 28-line concern a separate file, and split a 340-line file with six concerns into six. |
| [architecture.md:147](../../../lang/python/architecture.md) | A byte formatter and a batcher that never leave can share one module. | A byte formatter and a batcher that never leave may share one module. |
| [architecture.md:154](../../../lang/python/architecture.md) | **Shared code inside one system starts as one `common.py`, scoped to that system's directory.** | **Shared code inside one system must start as one `common.py`, scoped to that system's directory.** |
| [architecture.md:154](../../../lang/python/architecture.md) | This is never a project-wide `utils.py`. | This must never be a project-wide `utils.py`. |
| [architecture.md:160](../../../lang/python/architecture.md) | A module filename does not take one. | A module filename must not take one. |
| [architecture.md:163](../../../lang/python/architecture.md) | **A name that only this module calls today takes the underscore.** | **A name that only this module calls today must take the underscore.** |
| [architecture.md:163](../../../lang/python/architecture.md) | So the rule doesn't reach `__main__.py`, and the names of `__main__.py` stay bare. | So the rule doesn't reach `__main__.py`, and the names of `__main__.py` must stay bare. |
| [architecture.md:168](../../../lang/python/architecture.md) | **`__all__` declares a package's exports.** | **Declare a package's exports with `__all__`.** |
| [architecture.md:168](../../../lang/python/architecture.md) | A library's `__init__.py` is a re-export façade with `__all__`, and doesn't have state or constants. | A library's `__init__.py` must be a re-export façade with `__all__`, and must not have state or constants. |
| [architecture.md:168](../../../lang/python/architecture.md) | An application package's `__init__.py` is empty. | An application package's `__init__.py` must be empty. |
| [architecture.md:171](../../../lang/python/architecture.md) | **`main` is in `__main__.py`.** | **`main` must be in `__main__.py`.** |
| [architecture.md:174](../../../lang/python/architecture.md) | **The docstring of `__main__.py` has the purpose of the program and the usage example (NAR009).** | **The docstring of `__main__.py` must have the purpose of the program and the usage example (NAR009).** |
| [architecture.md:174](../../../lang/python/architecture.md) | A docstring is about the file of the docstring alone, so the modules aren't in the docstring of `__main__.py`. | A docstring is about the file of the docstring alone, so the modules must not be in the docstring of `__main__.py`. |
| [architecture.md:178](../../../lang/python/architecture.md) | The public entry takes the position of `main()`, the other functions follow by **File layout**, and the types are last under the divider. | The public entry must take the position of `main()`, the other functions must follow by **File layout**, and the types must be last under the divider. |
| [architecture.md:178](../../../lang/python/architecture.md) | The entry doesn't replace the module docstring. | The entry must not replace the module docstring. |
| [architecture.md:184](../../../lang/python/architecture.md) | **Values that could differ between instances earn a class.** | **Give values that could differ between instances a class.** |
| [architecture.md:189](../../../lang/python/architecture.md) | A seam earns a `Protocol` once the seam has more than one real implementation. | Give a seam a `Protocol` once the seam has more than one real implementation. |
| [architecture.md:189](../../../lang/python/architecture.md) | A thing earns a class once two of that thing can exist at once. | Give a thing a class once two of that thing can exist at once. |
| [architecture.md:194](../../../lang/python/architecture.md) | **One coordinator calls the stages in turn.** | **One coordinator must call the stages in turn.** |
| [architecture.md:194](../../../lang/python/architecture.md) | (`R7-C03`) When code doesn't reuse a stage alone, the stage doesn't call the next stage. | (`R7-C03`) When code doesn't reuse a stage alone, the stage must not call the next stage. |
| [architecture.md:194](../../../lang/python/architecture.md) | One function calls them in turn, with intermediates in the function's local variables. | One function must call them in turn, with intermediates in the function's local variables. |
| [architecture.md:202](../../../lang/python/architecture.md) | **Every case of a closed set is in one module, in an exhaustive `match`.** | **Every case of a closed set must be in one module, in an exhaustive `match`.** |
| [architecture.md:213](../../../lang/python/architecture.md) | **A resource is opened at the scope whose lifetime the resource matches**, and the reader finds the open at the top of that scope. | **A resource must be opened at the scope whose lifetime the resource matches**, and the open must be at the top of that scope, where the reader finds it. |
| [architecture.md:220](../../../lang/python/architecture.md) | **A module-level singleton is fine for anything never closed.** | **You may use a module-level singleton for anything never closed.** |
| [architecture.md:220](../../../lang/python/architecture.md) | A logger is a global. | A logger may be a global. |
| [architecture.md:220](../../../lang/python/architecture.md) | A connection is not. | A connection must not be. |
| [architecture.md:220](../../../lang/python/architecture.md) | An operator-tunable default is not either. | An operator-tunable default must not be either. |
| [architecture.md:220](../../../lang/python/architecture.md) | It belongs in the config file. | It must be in the config file. |
| [architecture.md:224](../../../lang/python/architecture.md) | **One program-scoped config object reaches every module.** | **One program-scoped config object must reach every module.** |
| [architecture.md:224](../../../lang/python/architecture.md) | There is one config for the whole program. | There must be one config for the whole program. |
| [architecture.md:224](../../../lang/python/architecture.md) | Unlike every other bundle, the config doesn't get a wrapping class with behaviour. | Unlike every other bundle, the config must not get a wrapping class with behaviour. |
| [architecture.md:228](../../../lang/python/architecture.md) | **The config object is a module-level singleton.** | **The config object must be a module-level singleton.** |
| [architecture.md:228](../../../lang/python/architecture.md) | A default belongs in the config file. | A default must be in the config file. |
| [architecture.md:228](../../../lang/python/architecture.md) | The singleton is assigned once and never rebound. | The singleton must be assigned once and never rebound. |
| [architecture.md:236](../../../lang/python/architecture.md) | **Leaf modules import the constants they need**, when those constants exist at import time. | **Leaf modules should import the constants they need**, when those constants exist at import time. |
| [architecture.md:243](../../../lang/python/architecture.md) | **The clock goes inside the function that reads the clock.** | **Put the clock inside the function that reads the clock.** |
| [architecture.md:256](../../../lang/python/architecture.md) | One module imports the library. | Only one module may import the library. |
| [architecture.md:256](../../../lang/python/architecture.md) | Everything downstream gets a domain type. | Everything downstream must get a domain type. |
| [architecture.md:259](../../../lang/python/architecture.md) | `datetime`, `Decimal`, and an array cross freely, because a wrapper adds only a conversion at every boundary. | `datetime`, `Decimal`, and an array may cross freely, because a wrapper adds only a conversion at every boundary. |
| [architecture.md:268](../../../lang/python/architecture.md) | A library has a version floor. | A library must have a version floor. |
| [architecture.md:268](../../../lang/python/architecture.md) | The repository pins the exact set in one lock file. | The repository must pin the exact set in one lock file. |
| [architecture.md:274](../../../lang/python/architecture.md) | A shared logger makes `record.name` constant, so the formatter emits `module`, `lineno`, and `funcName` to locate the record instead. | A shared logger makes `record.name` constant, so the formatter must emit `module`, `lineno`, and `funcName` to locate the record instead. |
| [architecture.md:278](../../../lang/python/architecture.md) | **Shared code goes in the shared library*** | **Shared code must go in the shared library*** |
| [architecture.md:280](../../../lang/python/architecture.md) | **The source pushes and the service follows**, when the source can push. | **The source must push and the service must follow**, when the source can push. |
| [architecture.md:286](../../../lang/python/architecture.md) | When a program doesn't run in rounds, the program doesn't have a natural batch, so the reporting unit becomes a **time window**. | When a program doesn't run in rounds, the program doesn't have a natural batch, so the reporting unit must be a **time window**. |
| [architecture.md:292](../../../lang/python/architecture.md) | **The module doing the work collects per-item failures, and the module above logs the aggregate.** | **The module doing the work must collect per-item failures, and the module above must log the aggregate.** |
| [architecture.md:312](../../../lang/python/architecture.md) | Where execution order forces a constant later in the block, the constant joins the block rather than leading the block. | Where execution order forces a constant later in the block, keep the constant in the block rather than at the head of the block. |

[^lists]: The search files are in `~/.local/share/narrative/rule-tests/requirement-form/depoison/`. Each agent got a
    list of the prose sentences of one group of rule files, without the sentences that have `must`, `should`, `may`,
    `has to`, or `needs to`. I added 4 sentences from the brief templates in code blocks and from sentences of three
    words, which the lists don't have.
