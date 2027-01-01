### Published prose

Apply the prose rules of this skill to a README, a doc page, or an HTML report that you write, as to
a comment. The scope of the rules and the `verify.py` of a page depend on where the page is:
- For a page in a code repository, the scope is under **Scope of a change** in `nar:repo`. Pass the
  path of the page to the `verify.py` of `nar:<language>`, by **Pages** in **Comments in
  <language>** of `nar:<language>`.
- For a page outside a code repository, the scope is under **Verify a page** in `nar:page`. Pass the
  path of the page to the `verify.py` of `nar:page`.

Write a page about current code and data, with no changelog wording such as `now`, `no longer`, or
`was changed to`. Put changelog wording only in a changelog file that already exists in the
repository, such as `CHANGELOG.md`. Create a changelog file only when the user asks for one.
(R11-page-changelog)

Load `nar:page` to clean up a page that exists, in a code repository or outside one. (R14-load-page)

State the current fact and the condition of the fact. Don't write the history of the page, such
as an earlier figure or a change of mind: `far smaller than it first looked` → `9% less code on a
spec with fixed outputs`. (R12-page-history)

Name the topic in a heading: `What goes in a body, and what does not` → `Docstring body`.
(R12-topic-heading)

Open a README with the benefit to the reader. Give a number for the benefit when you have one.
Then put a cost of adoption in a short caveat, and then an example. Put evidence and process in
other documents, and link to those documents from the README. (R12-readme-order)

**In instructions for an agent, name the act in place of a verb of perception.**
(R12-no-perception-verb) Instructions for an agent are a skill or a prompt. A verb of perception is
`read`, `see`, `look`, or `notice` with the agent as the subject. Write an act with a result, such
as `check`, `run`, `open`, `search`, or `follow`:
- `read the invoice against the order` → `check the invoice against the order`
- `read the oven log for each fault` → `search the oven log for each fault code`
- `look for the backup on the shared drive` → `search the shared drive for the backup`
- `read the price list before you quote` → `open the price list before you quote`

Give `check` the thing to check against: `check the delivery note` → `check the delivery note
against the order`.

Keep `read` when the subject is a person who reads a page, or code that reads a file, such as `a
driver can't read the timetable in the dark` and `loadRoutes() reads routes.csv`.

**Leave out `the` when the sentence means the same without `the`.** (R14-needless-the) Check each
`the`:
- before a plural or a mass noun
- in a title or a heading
- in an example, a list item, or a table cell

Keep `the` when the sentence is wrong English without `the`, such as `Route 12 starts at the depot`.
Write `the` once before a list of nouns.
- `Leave the timetables and the fares out of the email` → `Leave timetables and fares out of the
  email`
- `the fare, the route, and the stop from each trip` → `fare, route, and stop from each trip`
- `Lock the door, the gate, and the shed` → `Lock the door, gate, and shed`

**State a fact in the positive form when a positive form exists.** (R14-positive-form)
`Staff tickets don't need a seat number` → `Staff tickets are valid on any seat`.

**Write a requirement with `must` or `should`, and keep a fact as written.** (R16-requirement-form) A requirement in
the present tense has the form of a fact. To test a sentence of a page or of instructions for an agent, suppose one case
that doesn't match the sentence, such as a driver who skips the tyre check for `Each driver checks the tyres before a
shift`. When the right fix is a change of the sentence, the sentence is a fact. When the right fix is a change of what
the person, the program, or the text does, the sentence is a requirement:
- Write `must` when an exception isn't allowed: `Each driver checks the tyres before a shift` → `Each driver must
  check the tyres before a shift`
- Write `must not` for a ban: `A driver doesn't leave the depot with a warning light on` → `A driver must not leave the
  depot with a warning light on`
- Write `should` when a person may do otherwise for a good reason: `A timetable has one name for each stop` → `A
  timetable should have one name for each stop`

Write a permission with `may`: `A driver swaps a shift with another driver` → `A driver may swap a shift with another
driver`. When a requirement is on the reader, you may write an imperative in place of `must` or `must not`, such as
`Check the tyres before each shift` or `Don't leave the depot with a warning light on` in a handbook for drivers.

`Route 12 has 14 stops` and `Drivers skip the tyre check when a bus is late` are facts. Keep a sentence with `must`,
`should`, `may`, `has to`, or `needs to` as written.

`verify.py` runs only the checks of `wording.py` and `agentverbs.py` on a page. `verify.py` writes
the lists of **Prose review** for each named page too. When the run has `--since`, `verify.py`
checks and lists only the passages of a page that have a changed line. Take the steps of **Prose
review** for each sentence that you write, or keep in a cleanup, and handle each finding by
R15-finding-fix in **Comments**. (R10-published-prose, R11-page-inventory)
