### Published prose

A README, a doc page or an HTML report that you write follows the prose rules of this skill, as a
comment does. Which part of a page the rules cover depends on the skill loaded with this one:
**Scope of a change** in `nar:repo` for a page in a code repository, and **Verify a page** in
`nar:page` for a page outside one. Name each page to the `verify.py` of that skill. For a page in a
repository, the command is under **Pages** in **Comments in <language>**, in the skill
`nar:<language>`.

Write a page about current code and data, with no changelog wording such as `now`, `no longer`, or
`was changed to`. Changelog wording belongs only in a changelog file that already exists in the
repository, such as `CHANGELOG.md`. Create a changelog file only when the user asks for one.
(R11-page-changelog)

Load `nar:page` to clean up a page. (R14-load-page)

State the current fact and the condition of the fact. Don't write the history of the page, such
as an earlier figure or a change of mind: `far smaller than it first looked` → `9% less code on a
spec with fixed outputs`. (R12-page-history)

A heading is the name of the topic: `What goes in a body, and what does not` → `Docstring body`.
(R12-topic-heading)

Open a README with the benefit to the reader. Give a number for the benefit when you have one.
Then put a cost of adoption in a short caveat, and then an example. Put evidence and process in
other documents, and link to those documents from the README. (R12-readme-order)

**In instructions for an agent, name the act in place of a verb of perception.**
(R12-no-perception-verb) Instructions for an agent are a skill or a prompt. A verb of perception is
`read`, `see`, `look` or `notice` with the agent as the subject. Write an act with a result, such as
`check`, `run`, `open`, `search` or `follow`:
- `read the invoice against the order` → `check the invoice against the order`
- `read the oven log for each fault` → `search the oven log for each fault code`
- `look for the backup on the shared drive` → `search the shared drive for the backup`
- `read the price list before you quote` → `open the price list before you quote`

Give `check` the thing to check against: `check the delivery note` → `check the delivery note
against the order`.

A person who reads a page and code that reads a file keep the verb, such as `a driver can't read
the timetable in the dark` and `loadRoutes() reads routes.csv`.

**Leave out `the` when the sentence means the same without `the`.** (R14-needless-the) Check
each `the` before a plural or a mass noun, and each `the` in a title, a heading, an example, a list
item, or a table cell. Keep `the` when the sentence without `the` isn't correct English, such as
`Route 12 starts at the depot`. Write `the` once before a list of nouns.
- `Leave the timetables and the fares out of the email` → `Leave timetables and fares out of the
  email`
- `the fare, the route, and the stop from each trip` → `fare, route, and stop from each trip`
- `Mix the flour, the salt, and the water` → `Mix the flour, salt, and water`

**State a fact in the positive form when a positive form exists.** (R14-positive-form)
`Staff tickets don't need a seat number` → `Staff tickets are valid on any seat`.

Only the wording checks and `agentverbs.py` run on a page. `verify.py` writes the lists of
**Prose review** for each named page too. When `--since` is given, only passages of a page with a
changed line are checked and listed. Take the steps of **Prose review** for each sentence you
wrote, and handle each finding by the rule **A finding is information**. (R10-published-prose,
R11-page-inventory)
