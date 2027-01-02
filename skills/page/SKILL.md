---
name: page
description: The base Narrative rules for each page that people read, such as a report, a proposal or a README. The rules cover the target audience, the scope and the structure of a page, executive summaries, titles and headings as noun phrases, plain wording without marketing copy or rhetorical setups, coined and overloaded terms, and charts and diagrams. Load with nar:core to write or review a page. A category skill such as nar:proposal, nar:brief or nar:runbook loads this skill and adds the rules for one kind of page.
---
**Before you write or review a page, load the skill `nar:core` with the Skill tool**, unless
`nar:core` is loaded already. `nar:core` has sentence rules, agent-verb rules, and the steps of
**Prose review**. This skill has rules for each page, and a skill for one kind of page, such as
`nar:pr` or `nar:proposal`, has rules for that kind of page.
# Narrative: pages

These rules cover a page that people read, such as:
- an HTML report
- a findings page
- a proposal
- a runbook
- a README

`nar:core` covers each sentence. This skill covers these parts of a page:
- reader
- scope
- structure
- titles
- register
- terms
- charts and diagrams

A category skill, such as `nar:proposal`, `nar:brief`, or `nar:runbook`, has the rules for one kind
of page, on top of the rules of this skill.

In these rules, the reader is the target audience of the page, which you must name before you write
(R13-name-reader).

**Before you plan the page, load `nar:core`, and load the category skill of the page when one
exists.** (R13-steps)

**To write a new page, name the reader and the question that you answer on the page, write the page,
and run `verify.py` once.** (R13-steps) Fix each finding, take **Prose review** of `nar:core`, and
check the page against the checklist at the end of this skill.

**To clean up a page, choose to keep, move, or cut each section before you reword a sentence.**
(R14-cleanup-steps)
1. Name the reader and the question that you answer on the page.
2. Label each section `keep`, `move`, or `cut` (R14-triage).
3. Move each `move` section to the page named in the section's label, cut each `cut` section, and
   check that each moved fact is on that page.
4. Replace each word that is relative to the time of writing (R14-dated).
5. Run `verify.py --prose-cleanup`, fix each finding, and take **Prose review**.
## Reader

**Name the readers of the page before you write.** (R13-name-reader) A job title is too broad, so
name `the depot managers of routes 12 and 40` in place of `managers`. A finance director, a
supplier's sales team, and a bus mechanic each need a different page.

**Before you write the page, state each inference about the readers of the page, the question that
you answer on the page, and the kind of page, such as a findings brief.** (R14-announce-inference)
An inference is a choice that the user didn't state in the request. Write the inferences in capitals
at the start of a message, with evidence for each inference. When an inference is a guess without
evidence, ask the user. For the request `Look into the Monday delays on routes 12 and 40, in a page
that I can keep up to date for the depots`:

```
ASSUMED READERS: the depot managers of routes 12 and 40. The user asked for a page for the depots
of routes 12 and 40.
ASSUMED QUESTION: which stops cause Monday delays. The user asked about Monday delays, and the GPS
logs have the delay at each stop.
ASSUMED KIND OF PAGE: a findings brief. The cause of the delays is still unknown, and the user asked
for a page to keep up to date.
```

**Leave out what the reader knows already, and leave out detail that the reader can't use.**
(R13-reader-knows) A seed supplier's sales team knows the germination rate of each seed the supplier
sells, and doesn't learn anything from a slide with that number. A finance director knows the
approval steps of a purchase order. A sales team can't use the folder layout on a customer's file
server.

**Use the reader's term for a thing and the same term in each place, and name the unit or the thing
that a number counts.** (R13-reader-terms, R13-real-name)
- `schedule` → `timetable`
- `disabled-friendly` → `wheelchair-accessible`
- `in the vehicle` → `on board`
- `garage` → `depot`
- `12 kg` → `12 kg of flour`
- `the bubbly jar` → `sourdough starter`

Leave a term that the readers use in their work without a gloss, such as EBITDA for a finance team.
Put a code after the term, in parentheses, such as `concession (fare_code = 6)`. A reader takes a
bare `fare_code 6` for the sixth fare.
## Scope

**Write a page that a reader can follow without another file.** (R13-standalone) Don't refer to
material off the page, such as another file like the supplier comparison, `the surveyed shops`, `the
note above the boxes` on a page without such a note, `steps 2 to 5` of a procedure that isn't on the
page, or `the manager's check` in a process without such a step. Don't refer to the session of the
page, such as `as before` or `the previous candidate`.

**Keep to the question of the page.** (R13-on-question) Delete or narrow a section without an answer
to the question. Don't put a comparison with a rival bakery's prices on a page about delivery
routes. Cite a text only for a claim in the text. `Food-labelling law requires a label on each
delivery crate`, with a citation of a rule for packaged bread → cut the citation. Leave out a case
with a cause outside the question. When a page is about delays from road works, leave out a late
delivery that followed an urgent phone call to the driver.

**Check each claim.** (R13-check-claims) Don't copy a value from an earlier document without
checking the value. Label a claim without data as a hypothesis, or delete the claim. Name an
assumption as an assumption. A spike at 08:30 may be the school run and unrelated to the timetable
change.

**Replace each relative time with a release or a date from the history of the project.** (R14-dated) `Exports from
this version on have a route column` → `Exports from 1.1.0 on have a route column`. Do the same for `older bundles`,
`recently`, `(current)` and `found later`.

**Don't claim more than the data shows.** (R13-no-overclaim) When a pattern has a simpler cause,
name the cause. Tread depth only falls, so each puncture happens at the lowest tread depth on
record. A puncture at that depth isn't evidence that low tread causes punctures.

**Leave out an estimate of the time to write or change code, or to take a git step, such as a commit, a rebase, or a
merge.** (R15-no-code-time) Cut `the refund form takes about 2 days to build` and `the fix takes an hour`. A time of a
run with a structured runtime may stay, such as `the route index has 3,000 routes, and the last rebuild ran at 300
routes a minute, so a rebuild takes about 10 minutes`.

**Leave out each remark that a stakeholder could read as a dig.** (R13-no-dig) Don't argue against a
phrase that a reader of the page used in passing, such as `the current system is fine`.

**Leave out an unflattering detail that doesn't change the reader's decision.**
(R13-no-unflattering) Leave the 2025 price rise out of a pitch to a new stockist.

**Keep each finding that the user called important.** (R13-keep-important) Keep the conclusion of
the finding, and leave out data and steps behind the conclusion. Before you delete such a finding,
ask the user. When the user calls drivers' break times very important on a page about late buses,
keep the finding on break times as two sentences, and leave out the tables of shifts.
## Structure

**In a cleanup, label each section `keep`, `move`, or `cut` before you change a sentence.** (R14-triage) For each
label, write:
- `keep`: the reader's action for the section (R13-section-use)
- `move`: the reader and the page that get the section
- `cut`: the reason for the cut

An action is a step that the reader takes, such as a change of the rota. Put the labels and the share of the page that
you cut or moved in the reply to the user. Label a table of driver shifts on the depot manager's page about late buses
as a `move` to the rota planner's page.

**Name the reader's use of each section.** (R13-section-use) Do the same for each paragraph, table,
chart and table row in the section, and delete what the reader can't use, even when the data is
true, measured and hard to get. Delete a paragraph with the values of a chart or a table in words. A
reader skips a paragraph without content, and on a page of such paragraphs, the reader skips the few
with content too.

**Order the sections by the reader's priorities.** (R13-order) Put first the sections the reader
acts on. When the page is for a finance director who approves a purchase, put the budget section
right after the section of steps for the approval. Mark the start of technical detail with a
divider.

**Put each note on method or provenance in a footnote at the end of the page.** (R13-order,
R13-footnotes) A note on method or provenance is one of:
- a file name
- the time zone
- the method, sampling, or source of a reading

**Put numbers in a table or a chart, and keep ranges out of paragraphs.** (R13-tables) Put a new
result on a question already on the page into the table for that question. Write one conclusion for
the table. Rainfall against late arrivals must go into the AUC table, and must stay out of the prose
under the table.

**Show data on one question once.** (R13-one-view) When data on one question is in two charts,
tables, paragraphs or code blocks, merge the two into one. When a table duplicates the data of a
chart, move each value of the table that isn't on the chart onto the chart as a label, then delete
the table. The table of late trips on a page about a bus route had the times, delays and rainfall of
the daily chart. Only the driver changes and detours were new, so the rewrite has those events as
labels on the chart.

**Use bullets for a run of separate statements.** (R13-bullets) Give each glossary entry a line.

**State a fact once, then refer back to the fact.** (R13-once) Cut these parts:
- a repeated section
- a subhead with the words of the heading above the subhead, such as `Rented vans` under `Vans on a
  rental contract`
- a sentence with a list of the section headings, such as `This page covers costs, routes, and
  staffing`

You may repeat the conclusion of a section in the summary (R13-summary).

**Write the summary as an executive summary.** (R13-summary) In a section such as `In short` or
`Summary`, give:
- the conclusion
- the status of the conclusion
- the decision or next step

Write each of the three as one short line or bullet. Leave out:
- the data recap
- the list of findings
- each number other than the number behind the conclusion

After the summary alone, a reader must know the next action. Keep evidence in the sections. Cut five
paragraphs of `In short` on a three-page brief to the conclusion, the status of the conclusion, and
the next step.

**List answered questions and open questions in two separate groups.** (R13-questions)

**Give times in the time zone of the readers.** (R13-time-zone) Label the zone once, in a footnote
(R13-footnotes). Convert each time from another zone, such as a UTC time from a log, before you
write the time on the page.
## Titles and headings

**Name a page with the name the team uses for the subject, in two to five words.** (R13-title-name)
`Route 12 Delays`, `Oven Logs`, `Supplier Onboarding`. `What the delay information shows` is a
clause. Put the finding in the first sentence, and the name of the subject in the title.

**Give a page, a section, or a card one title.** (R14-one-title) `Bus network · Route audit · v2` over
`Route 12 delays` → `Route 12 delays`. Put `v2` in the first sentence.

**When an item has a short name, use the name in each place, and leave out a letter or a code for the item.**
(R14-name-not-letter) `cause B` → `late starts`. Leave a numbered name such as `Bake 2` on a run of a test plan
(R13-test-plan).

Drop a leading `The` that a reader doesn't need, and sweep words such as `Every`, `All` and
`Everything`.

**Name the subject in a heading, and put the finding or the answer in the first sentence under the
heading.** (R13-heading-topic, R13-heading-question)
- `Route 12 runs late on Mondays because of the market` → `Monday market delays`
- `Buses run late without traffic` → `Delay without traffic`
- `Is the new route affordable?` → `Cost`

**Use the words a reader types to find the page later.** (R13-heading-search) `what we
found` → `route delays`.

**Start a dated heading with the date.** (R13-heading-date) `05-02 detour on Main Street`, `05-09
council reply`.

**Write a heading without the words of the parent heading or of the first line under the heading.**
(R13-heading-repeat)
## Register

Choose the content of the page by the rules of **Reader** and **Scope**, such as R13-reader-knows
and R13-on-question, and the wording by these rules.

**Report facts, and leave promotional wording out.** (R13-report) Replace an evaluative word with
the measurement or fact behind the word, or remove the word.
- `fast` → `takes 12 minutes from depot to terminus`
- `reliable` → `on time on 98% of trips`

**Leave out promotional words.** (R13-promo-words)
- seamless
- robust
- powerful
- cutting-edge
- state-of-the-art
- leverages
- unlocks
- empowers
- ensures
- effortless
- game-changing
- world-class
- best-in-class

**Leave out intensifiers and importance labels.** (R13-importance)
- critical
- key
- crucial
- significant
- extremely
- truly
- highly

Give the reason in place of the label.
- `critical check` → `check that blocks checkout when payment fails`

**Leave out intensifiers and importance labels.** (R13-importance) critical, key, crucial,
significant, extremely, truly, highly. Give the reason in place of the label: `a critical check` →
`a check that stops the order`. Keep a word in the domain's sense, such as an API key, a critical
section, or a statistically significant result.

**Leave out tagline headings.** (R13-tagline) `Built for speed`, `Why it matters`.

**Say what a mechanism does, and leave out the benefit to the reader.** (R13-mechanism)
## Rhetorical setups

A rhetorical setup is a common LLM tell. To test a sentence, delete the setup, and write the fact
that is left as the sentence.

**Leave out a denied strawman.** (R13-strawman) `Not just X, but Y`, `This isn't X. It's Y`, or `X, not Y` when
a reader didn't think X. Write Y. `NAR024` flags `X, not Y` and `not merely`, and this rule covers
the other forms too. When a reader is likely to assume X, write the fact about X in a separate
sentence, with the reason X is wrong.
- `Ovens aren't the bottleneck, proofing is` → `Ovens wait on proofing. Each tray is proofed before
  an oven is free.`

**Leave out a setup question before an answer.** (R13-question-setup) `The result?`, `Why does this
matter?`, and `The catch?` are such questions. Write the answer. Put a question on a page only as a
question without an answer yet.

**Write a sentence in place of a label and a colon in running prose.** (R13-label-colon) A colon or
a dash splits the sentence into a label without a verb and the rest, with the short part on either
side. A short tail is a reveal, such as `The fix: one line.` or `Here's the catch: …`. A short head
is a label on an explanation, such as `AUC 0.9: a cut on rainfall separates …`, `Evidence: …` or
`The user's point: …`. People don't speak this way. Write one ordinary sentence with a subject and a
verb: `The north depot's delay is the only delay on each day of the week.` You may write a label
with a colon in a bullet, a table cell, a caption, a glossary entry, and before a list.

**Leave out a kicker at the end of a section.** (R13-kicker) A kicker is a closing line with a
summary of the section, such as:
- `In short, …`
- `The bottom line: …`
- `That's the whole story.`
- `Nothing else.`

End a section on the last fact.

**Leave out signposts.** (R13-signposts) A signpost is a phrase about the text that follows, such
as:
- `Here's what you need to know`
- `Let's break it down`
- `It's worth noting that`
- `Importantly,`
- `This is where X comes in.`

Delete the signpost and keep the rest.

**Leave out a run of adjectives or fragments without a fact behind each word.** (R13-fragments) Such
runs include `Simple. Fast. Reliable.` and `faster, simpler, and safer`. List only items with a fact
on the page, and give the fact.

**Leave out dramatic punctuation.** (R13-punctuation) Leave out each of these:
- an em dash for a pause or a reveal
- an exclamation mark
- a one-word paragraph

Use a comma, a period, or parentheses. Keep an em dash for an aside only.

**Leave out before and after framing without a change for the reader.** (R13-before-after) `No more
waiting`, `Gone are the days`. Say what happens, with the number.
## Terms

Leave an acronym that the readers use in their work without a gloss (R13-gloss-statistic). A reader
asks `Both what?`, `What is the second check?`, `which boxes?`, or `what is replay mode?` at a term
with several meanings, or at a term that stands for facts beyond the words of the term.

**Don't coin a term.** (R13-no-coined) Use the name in the system, the name that the readers use in
their work, or a plain description. Coin a term only when the thing doesn't have a name and the term
recurs on the page, and define the term in one sentence at first use.
- `late rule` → `lateness threshold`
- `ways around the queue` → `queue exceptions`
- `fast track` → `priority boarding`

**Of two phrases with one meaning, write the shorter phrase.** (R14-short-phrase) Each sentence with
a long phrase in place of a short phrase is longer, and the long phrase is a common sign of a page
that an AI wrote. The short phrase often has a prefix such as `non-`, or a noun before a noun. A
short phrase of plain words isn't a coined term (`R13-no-coined`). Keep the long phrase when the
short phrase stands for a procedure (`R13-packed-modifier`).
- `buses other than electric buses` → `non-electric buses`
- `loaves that aren't sourdough` → `non-sourdough loaves`
- `timetable for the weekend` → `weekend timetable`

**Give each term one meaning on the page.** (R13-one-meaning) Don't use one word for two things on
one page, such as `late` for a bus behind the timetable and for the rule of counting first delays.
Don't use two words for one thing, such as `rider` and `passenger` for one person (R13-real-name).

**Write out a method or a condition in place of a packed modifier.** (R13-packed-modifier) `flagged
trip`, `clean week`, and `first-delay AUC` each stand for a procedure, and `clean week` sounds like
a judgement. Write the procedure out, such as `trip on the first Monday with a detour`, or use a
plain name with a definition.

**Treat a capitalized or quoted label as a coined term**, unless the label is a product, a proper
noun, or a defined term. (R13-capitalized-label) Replace a made-up `Delay Window` or a word in scare
quotes as R13-no-coined says.

**Name the members of a group again when the members are more than a sentence away.**
(R13-group-label)
- `both` → `refund form and exchange form`
- `the boxes` → `flour and sugar boxes`
- `these cases` → `late starts and missed stops`

**Rewrite a phrase that a reader has to ask about.** (R13-ask-about)
- `a big order` (how big?) → `an order of over 50 items`
- `at full speed` (of what?) → `at 200 loaves an hour`
- `correct with one cutoff` (which cutoff?) → `correct with a cutoff of 10 minutes late`
- `a small depot van` (how small?) → `a 3.5-tonne depot van`

**When a condition is true of only a few things, name the things in place of the condition.**
(R14-name-cases) A reader takes a condition for a sign of more cases than the few that exist.
`Routes with more than 30% late trips` → `routes 12 and 40`.

**Gloss a statistic at first use, unless the target audience uses the statistic in their work.**
(R13-gloss-statistic) This covers AUC, p, r and a confidence interval. Judge by the people who read
the page, and leave the job title aside. Write the gloss as an ordinary sentence on what the number
means for the question of the page. Leave out a textbook definition. For example, `With an AUC of
0.9, one rainfall threshold puts the late trip above the on-time trip in 90% of pairs.` Give a page
for several audiences the gloss. When you don't know whether the readers use the statistic, ask the
user.

**Use a technical word in the exact sense of the word.** (R13-exact-sense) `a moving average removes
the trend` → `a 7-day moving average smooths the daily counts`.
## Charts

**Make a chart stand alone.** (R13-chart-standalone, R13-chart-frame) Give each chart a title, a
label with units on each axis, and a legend inside the chart. Define the marks in the legend, and
keep the caption free of mark definitions. A reader can forward a chart alone, so a label must not
have `as before`, `current` or `previous candidate`.

**Draw gridlines.** (R13-gridlines) Draw gridlines on each chart at the ticks of each axis. Draw
gridlines in a light colour behind the data. When a chart doesn't have gridlines, a reader can't
read a value off a point or a line.

**Title a chart with the quantities and events plotted, exactly.** (R13-chart-title,
R13-title-window) `Delay vs. rainfall`. Name which events and which time window the chart covers.
`Bus delays before a breakdown` → `Bus delays around 5 breakdowns on route 12`. When the title has
`a`, the reader can't tell one breakdown from each breakdown, and `before` is wrong for a window on
both sides of each breakdown. Use the subtitle for the scale only, such as `log scale`. Keep legend
labels short, with a qualifier in parentheses, such as `05-14 detour (planned)`.

**Label axes in physical units.** (R13-chart-units) `GPS field 7` → `Minutes late`.

**Make a series for each group that you compare, and pool the readings of each source in the series
of the group.** (R13-pool) Draw route 12 and route 40 as two series, or weekdays and weekends. Pool
GPS readings with driver reports, and readings of the March export with readings of the April
export, in the series of each group. Put the source of each reading in a footnote.

**Style an HTML page in one dark theme, unless the user asks for a light theme.** (R14-dark-only)
Leave out light colours and `prefers-color-scheme` rules, and check the contrast of each colour
against the dark background only.

**Highlight the syntax of each code block on an HTML page.** (R14-code-highlight) Name the language of each block,
such as `class="language-java"`, load highlight.js 11.9.0 from cdnjs, and paste `${CLAUDE_SKILL_DIR}/a11y-dark.css`
into the `<style>` of the page. Each colour of the `a11y-dark` theme has a contrast of at least 7:1 on the theme's
background.

**Keep the standard colour of a value, such as green for added lines and red for removed lines of a diff.**
(R14-standard-colour) GitHub and `git diff` show added lines in green and removed lines in red, so a reader expects
those colours on a count of changed lines. Write `+363 −67` with `+363` in green and `−67` in red. Show a failed test in
red and a passed test in green by the same rule.

**Give each item of a set one colour, and use that colour for the item in the cards, tables and
charts of the page.** (R14-item-colour) Give four causes of late buses four colours, and give `late
starts` one colour on the card, table and chart.

**Give each data series a different colour.** (R13-series-colour) Keep the colour of each series far
in hue from the colour of each other series on the page. Next to red breakdown markers, a reader
takes an orange delay line for part of the same series. A colour for a status, such as red for an
error, may repeat across the page.

**Keep the marks readable.** (R13-chart-marks) Draw each mark clear of other marks. Use one size
scale across the series. Draw each mark at one size, whatever the number of readings at the mark.
When large dots for busy stops sat over small squares for quiet stops, a correct average looked
wrong. For a summary line, give the reason for the mean over the median.

**Leave out a label for a feature that the chart shows plainly**, such as `where a threshold would
lie`. (R13-chart-obvious)

**Leave out a label for a feature that the chart shows plainly**, such as `where a threshold would
lie`. (R13-chart-obvious) Delete a bare date such as `the 3rd` on a chart. The reader can't tell
which event happened on the date. (R13-annotation)

**Draw an uncertain interval as a shaded region.** (R13-chart-interval) The first day of the new
timetable lies between 05-08 and 05-12, so shade the span on the chart. A reader takes a line at one
date for a known date.

**Drop points that don't bear on the question.** (R13-chart-points) Take trips cancelled before
departure off the delay chart.

**Chart each relevant variable, and include the reference series for a comparison.**
(R13-chart-variables) Chart the delay of each route, and don't chart the busiest route alone. In a
chart of a test or a change, plot readings from before the test or change too, so the reader sees
the change against earlier readings. (R13-before)

**Add new data to each chart on the question.** (R13-update-all) When new data arrives on a
question, add the data to each chart and table on the question, and update the date range in each
title. A reader takes a chart with an older date range for a stale chart.
## Diagrams

**Draw an arrow for a message or a flow only.** (R13-arrow) Write a state or a condition as a note.
An arrow labelled `no orders while the shop is closed` → a note `orders taken only while the shop is
open`.

**Make the sender and the receiver of each arrow clear.** (R13-arrow-owner)
- colour the lifeline of each receiver
- in a sequence diagram taller than one screen, repeat the row of participant names
- draw a node that many arrows reach, such as a head office, as a hub in the middle, in place of
  long crossing arrows

**Give a legend for each colour, node shape, and line style.** (R13-legend) Write a legend entry for
each, such as `dashed arrow: reply` and `grey node: system outside the shop`.

**Draw each path that the argument depends on.** (R13-paths) Draw the path to the archive for the
order files, prices.csv and stock.csv, or a reader can't tell which step writes each file.

**Split or delete a catch-all node**, such as `kitchen, tills, delivery`. (R13-catch-all)

**Draw separate diagrams for steps with different people, and draw a loop as a loop.**
(R13-split-flow) Give the order request (shop to warehouse) and the restock request (warehouse to
supplier) two diagrams. Pack, check and re-pack is a loop, and a diagram of three boxes in a line
doesn't show the loop.

**Write diagram text by the rules of the page.** (R15-diagram-text) Diagram text is the text of each
node, participant, arrow, note, and group of a diagram. Name each step in diagram text by the act of
the step, and leave out a step number or a step name from another file (R13-standalone). Give each
word of diagram text the meaning that the word has in the prose of the page (R13-one-meaning).
`checks 1 to 3 on the files` → `stock, price, and address checks on the order files`.

**In a Markdown page, draw each diagram as one fence with the language `mermaid`.**
(R15-mermaid-fence) The Claude app renders the fence as the diagram, and the toggle `</>` of the
diagram switches to the source. Leave out a second copy of the diagram, such as the source in
another code block, an image of the diagram, or a list of the calls of the diagram.
## Tables

**Keep column headers short.** (R13-header) Remove each word of a column header that the reader gets
from the neighbouring column. When the column on the left has the breakdowns, `Cause of the
breakdown` → `Cause`. Put a method detail in a footnote, such as the 5 minutes of grace after the
timetable time before a bus counts as late.

**Align each column header with the column's values.** (R13-header-align) Right-align a numeric
column with the column's header, and left-align a text column with the column's header.

**Group the rows of a table by kind of value, and sort the rows of each group by value.**
(R14-row-order) Put groups of numbers first, and rows without a number last. A table of fares must
have fares in pounds from low to high, then fares in tokens from low to high, then `free`, then `not
sold`.
## Verify a page

**Check the whole page in each turn with a change to the page.** (R13-whole-page) Run `verify.py` on
the whole page without `--since`, and apply the rules of this skill to the whole page once, after
the last edit of the turn. `verify.py` runs only the wording checks of `wording.py` and
`agentverbs.py` on a page, and runs without a `pyproject.toml`.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" docs/report.html --no-fix
```

For a cleanup, add `--prose-cleanup`. The last review list of the run has one entry for each section of the page. Label
each entry `keep`, `move`, or `cut` (R14-triage). The cleanup's base is the page at the start of the run's turn. In a
later turn of the same cleanup, pass the `--cleanup-base` that the first run printed, so the word counts cover the whole
cleanup.

A path of `-` is a page read from stdin, such as a draft that is not in a file yet. Take the steps
of **Prose review** (R10-prose-inventory) of `nar:core` for each review list of the run, and handle
each finding as R15-finding-fix of `nar:core` says.

**Take a screenshot of the page in a headless browser after a change to the style of a table or a
chart**, before you publish. (R13-look) Check each table and chart in the screenshot. A cell style
can break the columns of a table.

After the prose review, check the page against the rules of this skill with this checklist, one item at a time, and fix
each failure.

1. The title must be a noun phrase of two to five words, without:
   - a clause
   - a question
   - a finding
   - a word for the writer's work, such as `checked` or `read` (R13-heading-subject)

   Each heading must have the same form.
2. The page must not have any of these forms:
   - a promotional word or an intensifier (R13-promo-words, R13-importance)
   - a tagline heading, such as `Built for speed` (R13-tagline)
   - a denied strawman, such as `Not just X, but Y` (R13-strawman)
   - a question before the question's answer, such as `The result?` (R13-question-setup)
   - a label and a colon in running prose, such as `The fix: one line.` (R13-label-colon)
   - a closing line with a summary of the section, such as `In short, …` (R13-kicker)
   - a signpost, such as `Here's what you need to know` (R13-signposts)
   - a run of fragments, such as `Simple. Fast. Reliable.` (R13-fragments)
   - an exclamation mark (R13-punctuation)
   - an announcement of an end, such as `No more waiting` (R13-before-after)
   - two titles for one page, section, or card (R14-one-title)
3. Each term must be the system's name, the name that the readers use in their work, or a plain
   description. A coined term must recur on the page and have a definition at first use. Each term
   must have one meaning on the page.
4. The summary, if the page has one, must have the conclusion, status, and next step.
5. The page must not refer to material off the page or to the session.
6. Each section, paragraph, table, chart and table row must have a use for the reader. A paragraph
   must not have the values of a chart or a table in words, and data on one question must be in one
   chart or table.
7. Each note on method or provenance must be in a footnote.
8. Each chart must pass **Charts**, and must have these parts:
   - a title
   - axis labels with units
   - a legend inside the chart
   - gridlines
   - a colour for each series
   - one mark size
   - data up to the newest reading on the page (R13-update-all)

   Each diagram must pass **Diagrams**, and each table must pass **Tables**.
9. For a cleanup, the reply to the user must have the `keep`, `move`, or `cut` label of each
   section, and the share of the page that you cut or moved.
