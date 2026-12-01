### Docstring rules

A docstring has a summary line, unless the docstring is only a `Raises:` section. **A body usually doesn't earn its
place.** (R9-09, R15-raises-only) Cut a summary line whose words are all in the name of the function, the parameters
or the first line of the body: `Read the rate table.` above `return self._loadJson(RATE_TABLE_PATH)` goes.

A docstring of a `Raises:` section alone has the opening `"""` on a separate line. Then `ruff format` leaves the indent
of each entry as written:

```python
def readRateTable(self) -> RateTable:
    """
    Raises:
        StoreError: rates.json is malformed.
    """
```

**Cut a sentence when any of these is true:**

- **It is visible in the file.** `frozen=True` is on the line above. `| None` is in the signature.
  A reader who has the file open does not need either restated.
- **Its negation would be a bug, an absurdity, or an implementation that a developer wouldn't
  ship.** Negate the sentence, and check whether the negation is a bug, an absurdity, or code that a
  developer wouldn't ship. `the field is never set to a value missing from the file` negates to a
  bug. `An empty line doesn't have a value` negates to an absurdity. `Other files are skipped, so
  the quota file can share the directory` negates to a scanner that dies on a stray file. A
  developer wouldn't ship that scanner. All three are free sentences and all three go. **Assume the
  reader expects competent code, and document only the departures.**
- **It is a language feature, explained.** `Such a field can be None` repeats what optional means.
- **It goes stale and the tools don't check it**, unless it is a sample you accept that cost for.

**Compress what survives:**

- **Name the property, do not explain it.** `Rows are keyed on team, total and quota, so runs are
  idempotent` replaces three sentences about idempotence.
- **State an ordering as its sort key.** In prose, a multi-level sort is ambiguous between one
  composite key and two separate sorts. `Teams sort by (-over, -used, team). Paths inside a team
  sort by (-size, path)` settles that, and the tie-break on `team` is visibly ascending while the
  numbers run descending. In prose, the same information is longer than the key.
- **List a ranking of three or more groups as bullets.** The bullets are in rank order. A sort by the fields of a
  record stays a sort key. `Rank the open invoices, then the disputed invoices, then the paid invoices` → three
  bullets. (R15-ranking-bullets)
- **In the summary line, use the real name of what the code produces.** `Read the quota file, and
  construct a QuotaPolicy accordingly` beats `Read the quota file, and answer what it states about a
  team and about a path`, a paraphrase of a type that already has a name.
- **Stop at the fact.** `` `readPolicy()` stops at the first malformed field. `` is the rule. A following
  sentence on why stopping is right is not functionality. This is `R9-02` one step further in. The
  ban is not only on style-guide justification but on justifying the design at all. Where a reason
  has to survive, it is a `#` comment at the line the reason concerns.

**A body earns its place for these, and in practice for nothing else:**

- an **ordering or tie-break**, invisible without reading a sort key
- a **unit, a nullability or a provenance** absent from the annotation — `Sizes are plain byte
  counts`, `host is null when the entry's report doesn't have a host`
- **where the leftover, default, and failure cases go**. Most awkward docstrings are awkward because
  they circle an unstated default.
- a **sample** of concrete text the module reads or writes
- a **constraint from outside the program** — `the standard formatter of logging discards extra`
- a **guarantee a caller needs** — `` `dryRun()` doesn't write a file, print output or log an event ``

- **A function gets a docstring when a reader can't learn from the name of the function and the comments of the body
  what the function does.** Answer one question for each entry of the `NAR116` review list of `verify.py`:
  - a function without a docstring: can a reader learn what the function does from the function name
    and the comments of the body? If not, write a docstring.
  - a docstring or a comment on a class, a function, a module constant, or a class field: what does
    a reader learn from the docstring or comment, and not from the name and code? When you can put the
    same fact in a name or a type, make the change and cut the docstring or comment. If the reader doesn't
    learn more, cut the docstring or comment.
  (Q05, R8-D18-resolved, R12-python-review-list, R15-refactor-first)

- **Take the docstring test for a docstring that users read as help text.** (R15-framework-docstrings) With a
  command-line framework such as Typer or Click, the docstring of a command is the help text of the command. Cut a
  help text with only the name of the command in other words: `"""Export the invoices."""` on `export_invoices()`
  goes, and `--help` lists the command without a description.

- **The docstring has a `Raises:` section when the function raises, and a summary unless the `Raises:` section is all
  that a reader needs. It has `Args:` and
  `Returns:` only where they give a fact absent from the signature.** `NAR004` enforces `Raises:`, because an exception is
  the one part of a contract absent from every annotation. (R8-D28-resolved)

  Write `Returns:` for an ordering, a nullability, a unit, or a count whose meaning is not obvious:
  `The number of rows this call added. A repeat run adds 0.` Do not write `The parsed policy`
  above `-> Policy`. Write an `Args:` entry for a parameter the body does not consume in the obvious
  way: `manifest: Where the text came from, for the rejection message.` Do not write
  `path: The file to read.`

  A section that duplicates the module docstring is worse than an absent one. When exit codes are
  already in the module docstring, leave them out of the docstring of `main()`.

- Don't write a fact in a docstring that the code doesn't do, or a consequence that an earlier
  sentence already implies. (Q05)

- **A docstring is about its file alone.** Do not assert what another module does, do not claim to
  be the only place something happens, and do not count callers. `only this module imports
  sqlite3` and `this is the one place that builds it` are claims that the tools don't check,
  and that the next commit can make false. Name another module only where a reader of *this* file needs
  the name to use this file. (R9-02)

- Where semantics vary by implementation (file moves, copies, path manipulation), **show a
  concrete before/after example** in place of prose. (R3a-11)

