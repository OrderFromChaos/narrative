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
