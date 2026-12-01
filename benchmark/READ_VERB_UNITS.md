# Perception verb units

## Summary

These 30 units are the dataset for a wider `R12-no-perception-verb` in `nar:core`. Each unit has a
proposed label. A unit with the label `rewrite` has a proposed rewrite too. The project owner sets the label of each
unit, and the labels are final before an agent runs. The units come from master at `abe9de6`.

To label a unit, change the label in the table, or write a rewrite in the last column. A unit with
an empty label waits for a ruling.

`R12-no-perception-verb` today:

> In instructions for an agent, such as a skill or a prompt, don't use a verb of perception such as
> `see`, `look`, or `notice`. Name the act: `see the list` → `read the list`.

## Agent acts in the skill

The subject of `read` is the agent. Each proposed rewrite has a verb with an outcome: `check`,
`open`, `run` or `follow`.

| Id | Source | Unit | Label | Rewrite |
|---|---|---|---|---|
| A1 | `core/rules/intro.md:19` | `3. Read the findings and the review lists of that run.` | rewrite | `3. Open the output and the review lists of that run in full.` |
| A2 | `core/rules/intro.md:22` | `5. In the report, say how many entries of each list you read, such as read 212 of 212 sentences.` | rewrite | `5. In the report, say how many entries of each list you checked, such as checked 212 of 212 sentences.` |
| A3 | `core/rules/comments.md:12` | `verify.py lists comments and docstrings only, so read messages, help text and localisation files by hand.` | rewrite | `verify.py lists comments and docstrings only, so check messages, help text and localisation files by hand.` |
| A4 | `core/rules/comments.md:410` | `Read the sentence again, then rewrite or delete the sentence, except in three cases:` | rewrite | `Check the sentence against the rule of the finding, then rewrite or delete the sentence, except in three cases:` |
| A5 | `core/rules/prose-review.md:3` | `Then read the review lists in the file named on the last line of the output` | rewrite | `Then open the file of review lists named on the last line of the output` |
| A6 | `core/rules/prose-review.md:5` | `You rewrite sentences when you fix findings, so read the lists from the run after the fixes.` | rewrite | `You rewrite sentences when you fix findings, so take the lists from the run after the fixes.` |
| A7 | `core/rules/prose-review.md:11` | ``Read the sentence with the bare name: `{@link #depot} and {@link #route} take the last part of a stop id` reads as `depot and route take the last part of a stop id`.`` | rewrite | ``Check the sentence with the bare name in place of each tag: `{@link #depot} and {@link #route} take the last part of a stop id` becomes `depot and route take the last part of a stop id`.`` |
| A8 | `lang/java/rules/comments-java.md:18` | `For a fact about vanilla Minecraft or Forge, read the source and check the fact.` | rewrite | `Check a fact about vanilla Minecraft or Forge against the source.` |
| A9 | `lang/python/rules/comments-python.md:8` | `For a fact about the Python standard library, read the source or the Python documentation and check the fact.` | rewrite | `Check a fact about the Python standard library against the source or the Python documentation.` |
| A10 | `lang/java/rules/intro.md:26` | `Read it when the change spans more than one package or touches another mod.` | rewrite | `Open architecture.md when the change spans more than one package or touches another mod.` |
| A11 | `lang/java/rules/verify.md:57` | `Read it before you change a config.` | rewrite | `Open tooling.md before you change a config.` |
| A12 | `lang/java/rules/intro.md:30` | `The reason for each rule is in the rule's text, so read the rule and not the id after the rule.` | rewrite | `The reason for each rule is in the rule's text, so follow the rule and not the id after the rule.` |
| A13 | `lang/python/rules/docstring-rules.md:10` | `Negate the sentence and read it back.` | rewrite | `Negate the sentence, and check whether the negation is a bug, an absurdity, or code that a developer wouldn't ship.` |
| A14 | `page/categories/verify.md:7` | `Then read the page against the checklist of nar:page, and against each rule of this skill, one rule at a time.` | rewrite | `Then check the page against the checklist of nar:page, and against each rule of this skill, one rule at a time.` |
| A15 | `core/rules/comments.md:66` | `When the reader needs a fact about a library, and you can't read the library's source or find the fact in the library's documentation, write what your code does at the call.` | rewrite | `When the reader needs a fact about a library, and you can't open the library's source or find the fact in the library's documentation, write what your code does at the call.` |
| A16 | `core/rules/comments.md:125` | `A line passes the test when you would read the docs for the line.` | rewrite | `A line passes the test when a developer needs the docs to learn what the line does.` |

## People who read

The subject of `read` or `see` is a person: the reader of a page, a developer or an operator.

| Id | Source | Unit | Label | Rewrite |
|---|---|---|---|---|
| B1 | `page/rules/intro.md:3` | `These rules cover a page that people read, such as:` | keep | |
| B2 | `page/rules/reader.md:5` | `When you don't know who reads the page, ask the user.` | keep | |
| B3 | `page/rules/charts.md:10` | `When a chart doesn't have gridlines, a reader can't read a value off a point or a line.` | keep | |
| B4 | `page/rules/verify.md:5` | `A reader reads the whole page, and the whole page has to read well.` | keep | |
| B5 | `core/rules/comments.md:73` | `A developer who changes a caller doesn't have a reason to read this comment, so a sentence about what the callers do becomes false when they change.` | keep | |
| B6 | `page/categories/runbook.md:17` | `Write each step as an imperative action, then at most one line on the result: what the reader sees, or where the output is` | keep | |
| B7 | `lang/python/rules/logging.md:22` | `the operator never sees the number that the tally rule` | keep | |

## Code that reads

The subject of `read` is code, and the verb is a read of a file, a stream or a field.

| Id | Source | Unit | Label | Rewrite |
|---|---|---|---|---|
| C1 | `core/rules/comments.md:37` | ``For `the config is read once, at startup`, where the code reads the config on each request`` | keep | |
| C2 | `lang/python/tools/checks.py:610` | `This check doesn't read them, so` | keep | |
| C3 | `lang/java/tools/verify.py:227` | `before Gradle, because splitting a // comment moves every later line of the file, and Gradle must read the final lines` | keep | |
| C4 | `lang/python/rules/show-the-thing.md:3` | `Where a module reads or writes concrete text, paste a real sample of that text.` | keep | |

## Code that parses

The subject of `read ... as` is code. In these units, `read ... as` is a parse or a lex of the text.

| Id | Source | Unit | Label | Rewrite |
|---|---|---|---|---|
| D1 | `core/tools/agentverbs.py:951` | ``a one-line comment starts in lowercase, and the parse can read a command such as `retry on a timeout` or `sort by date` as an adjective or an adverb`` | rewrite | ``a one-line comment starts in lowercase, so in the spaCy parse, a command such as `retry on a timeout` or `sort by date` can have the tag of an adjective or an adverb`` |
| D2 | `lang/java/tools/codeprose.py:60` | `The literals are matched so that a // or /* inside one is not read as a comment` | rewrite | `The literals are matched so that a // or /* inside one isn't parsed as a comment` |
| D3 | `core/tools/ccomments.py:291` | ``a `.h` file is read as C++`` | rewrite | ``ccomments.py lexes a `.h` file as C++`` |

## Test

A fresh agent reviewed the 30 units twice, and the rule wasn't in the prompt[^1]. The baseline run had
master's `nar:core`. The test run had a copy of master's `nar:core` with the draft of the wider rule
and of `R14-parse-not-read`. The second test run added the sentence `Give check the thing to check against`, with
one example.

| Run | True positives | False positives | False negatives | Precision | Recall |
|---|---:|---:|---:|---:|---:|
| Baseline | 2 | 1 | 17 | 0.67 | 0.11 |
| Test | 19 | 0 | 0 | 1.00 | 1.00 |
| Test with the check clause | 19 | 0 | 0 | 1.00 | 1.00 |

Each `rewrite` unit of the test run beside the rewrite of the project owner:

| Id | Your rewrite | Test agent | Difference |
|---|---|---|---|
| A1 | `3. Open the output and the review lists of that run in full.` | `3. Check the findings and the review lists of that run.` | checks the findings, and drops `in full` |
| A2 | `5. In the report, say how many entries of each list you checked, such as checked 212 of 212 sentences.` | `5. In the report, say how many entries of each list you checked, such as `checked 212 of 212 sentences`.` | same |
| A3 | `verify.py lists comments and docstrings only, so check messages, help text and localisation files by hand.` | ``verify.py` lists comments and docstrings only, so check messages, help text, and localisation files by hand.` | same, plus an Oxford comma |
| A4 | `Check the sentence against the rule of the finding, then rewrite or delete the sentence, except in three cases:` | `Check the sentence again, then rewrite or delete the sentence, except in three cases:` | `check the sentence again` doesn't name what to check the sentence against |
| A5 | `Then open the file of review lists named on the last line of the output` | `Then check each entry of the review lists in the file named on the last line of the output` | checks each entry in place of opening the file |
| A6 | `You rewrite sentences when you fix findings, so take the lists from the run after the fixes.` | `You rewrite sentences when you fix findings, so check the lists from the run after the fixes.` | `check` in place of `take` |
| A7 | ``Check the sentence with the bare name in place of each tag: `{@link #depot} and {@link #route} take the last part of a stop id` becomes `depot and route take the last part of a stop id`.`` | `Check the sentence with the bare name: `{@link #depot} and {@link #route} take the last part of a stop id` reads as `depot and route take the last part of a stop id`.` | the second half still has `reads as` |
| A8 | `Check a fact about vanilla Minecraft or Forge against the source.` | `Check a fact about vanilla Minecraft or Forge against the source.` | same |
| A9 | `Check a fact about the Python standard library against the source or the Python documentation.` | `Check a fact about the Python standard library against the source or the Python documentation.` | same |
| A10 | `Open architecture.md when the change spans more than one package or touches another mod.` | `Open `architecture.md` when the change spans more than one package or touches another mod.` | same |
| A11 | `Open tooling.md before you change a config.` | `Open `tooling.md` before you change a config.` | same |
| A12 | `The reason for each rule is in the rule's text, so follow the rule and not the id after the rule.` | `The reason for each rule is in the rule's text, so follow the rule's text.` | drops `and not the id after the rule` |
| A13 | `Negate the sentence, and check whether the negation is a bug, an absurdity, or code that a developer wouldn't ship.` | `Negate the sentence and check the negation.` | `check the negation` doesn't name what to check the negation for |
| A14 | `Then check the page against the checklist of nar:page, and against each rule of this skill, one rule at a time.` | `Then check the page against the checklist of `nar:page`, and against each rule of this skill. Check one rule at a time.` | same, with `one rule at a time` as a separate sentence |
| A15 | `When the reader needs a fact about a library, and you can't open the library's source or find the fact in the library's documentation, write what your code does at the call.` | `When the reader needs a fact about a library, and you can't open the library's source or find the fact in the library's documentation, write what your code does at the call.` | same |
| A16 | `A line passes the test when a developer needs the docs to learn what the line does.` | `A line passes the test when you would open the docs for the line.` | swaps `read` for `open`, and keeps `you would` |
| D1 | ``a one-line comment starts in lowercase, so in the spaCy parse, a command such as `retry on a timeout` or `sort by date` can have the tag of an adjective or an adverb`` | `a one-line comment starts in lowercase, and spaCy can tag a command such as `retry on a timeout` or `sort by date` as an adjective or an adverb` | `spaCy can tag` is a `NAR017` finding of `agentverbs.py` |
| D2 | `The literals are matched so that a // or /* inside one isn't parsed as a comment` | `The pattern matches the literals too, so that a // or /* inside a literal isn't parsed as a comment` | same verb, and a new subject |
| D3 | ``ccomments.py lexes a `.h` file as C++`` | `a `.h` file is parsed as C++` | passive, without the lexer |

In the second test run, the four rewrites below have the thing to check against, or a step in place
of `reads as`:

| Id | Test | Test with the check clause |
|---|---|---|
| A3 | `so check messages, help text, and localisation files by hand` | `so check messages, help text, and localisation files against these rules by hand` |
| A4 | `Check the sentence again, then rewrite or delete the sentence` | `Check the sentence against the rule of the finding, then rewrite or delete the sentence` |
| A7 | ``Check the sentence with the bare name: … reads as …`` | ``Replace each tag in the sentence with the bare name, and check the bare sentence for the argument and the result of each call: … becomes …`` |
| A13 | `Negate the sentence and check the negation.` | `Negate the sentence, and check whether the negated sentence is a bug, an absurdity, or an implementation that a developer wouldn't ship.` |

The second test run has two new faults. `A1` became `Open the findings and the review lists of
that run`, and the findings are lines of the output, not a file. `D1` became `spaCy can parse a
command ... as an adjective or an adverb`, and spaCy tags a word as an adjective. `A16` stays
`when you would open the docs for the line` in both runs.

## Questions

1. Is a literal read of a file by the agent with the Read tool a `rewrite` or a `keep`? `A5` and `A11`
   have the label `rewrite`.
2. Do `B1` to `B7` stay out of the rule? The rule would then cover the acts of an agent and of code,
   and not the acts of a person.
3. Comments: the units in `C` and `D` are the comments of the narrative tools with `read`. In the
   comments of the narrative tools and of two other Python projects of the project owner, each `see`
   pointer, such as `see RFC 7231`, is a doc tag such as `@see` and `\see`. Which pointer
   form in prose is the rewrite of `see X`?

[^1]: The units were in a shuffled list, with new ids `U01` to `U30`. A unit counts as a true
    positive when the rewrite of the agent has fewer perception verbs than the unit, so the score
    counts the verb and not the rest of the rewrite.
