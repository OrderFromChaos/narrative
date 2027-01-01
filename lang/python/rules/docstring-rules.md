### Docstring rules

Write a summary line when the summary line has a fact that isn't in the name of the function, the parameters, or the
first line of the body. Cut a summary line without such a fact, such as `Load the font.` above
`return loadFont(FONT_PATH)`, and don't write another summary line in place of the cut line. (R15-raises-only)

Put the opening `"""` of a docstring with only a `Raises:` section on a separate line, so that the indent of each
entry stays as written after `ruff format`:

```python
def readRateTable(self) -> RateTable:
    """
    Raises:
        StoreError: rates.json is malformed.
    """
```

**Cut a sentence when any of these is true:**

- **The code has the same fact.** Cut `The record can't be changed.` above `@dataclass(frozen=True)`.
- **Its negation would be a bug, an absurdity, or code that a developer wouldn't ship.** `the field is never set to a
  value missing from the file` negates to a bug. `An empty line doesn't have a value` negates to an absurdity. `Files
  without the .m3u suffix are skipped, so a playlist can share the folder with its songs` negates to a loader that
  fails on the first song file. A developer wouldn't ship that loader. Cut all three.
- **The fact is a rule of the language.** `Such a field can be None` repeats what optional means.
- **A later commit can make the sentence false, and the tools don't check the sentence.** Keep a sample of text that
  the module reads or writes.

**Compress what survives:**

- **Name the property.** `Running the import twice adds no row. The table after the second run is the same as after
  the first. A failed run can run again.` → `Rows are keyed on playlist, track, and position, so runs are idempotent.`
- **State an ordering as its sort key.** In prose, a multi-level sort is ambiguous between one composite key and two
  separate sorts. `Lines sort by (-late, -delay, line). Trains inside a line sort by (-delay, train)` settles that,
  and the tie-break on `line` is visibly ascending while the numbers run descending.
- **List a ranking of three or more groups as bullets.** Put the bullets in rank order. Keep a sort by the fields of a
  record as a sort key. `Rank the open invoices, then the disputed invoices, then the paid invoices` →
  ```
  Rank the invoices in this order:
  - open invoices
  - disputed invoices
  - paid invoices
  ```
  (R15-ranking-bullets)
- **In the summary line, use the real name of what the code produces.** `Write the timetable in a form that calendar
  apps can read.` → `Write an iCalendar file of the timetable.`
- **Stop at the fact.** Keep `` `loadTimetable()` stops at the first malformed row. ``, and cut a following sentence
  on why stopping is right, whether the reason is the design or a style guide (R9-02). When a reason has to stay,
  put it in a `#` comment at the line that the reason is about.

**Write a docstring body only for these:** (R9-09)

- an **ordering or tie-break**, invisible without reading a sort key
- a **unit, a nullability, or a provenance** absent from the annotation — `Sizes are plain byte
  counts`, `host is null when the entry's report doesn't have a host`
- **where the leftover, default, and failure cases go**
- a **sample** of concrete text the module reads or writes
- a **constraint from outside the program** — `` the standard logging formatter discards `extra` ``
- a **guarantee a caller needs** — `` `dryRun()` doesn't write a file, print output, or log an event ``
- Where semantics vary by implementation (file moves, copies, path manipulation), **show a
  concrete before/after example** in place of prose. (R3a-11)

#### Docstrings to write, and their sections

- **Write a docstring for a function whose name and body comments don't say what the function does**, and check each
  entry of the `NAR116` review list of `verify.py`. For each docstring or comment on a class, a function, a module
  constant, or a class field, name the fact that the name and code don't give. When you can put the fact in a name or
  a type, make the change and cut the docstring or comment. When you can't name such a fact, cut the docstring or
  comment.
  (Q05, R8-D18-resolved, R12-python-review-list, R15-refactor-first)

- **Apply the cut rules above to the docstring of a command in a command-line framework such as Typer or Click, which
  prints the docstring as `--help` text.** (R15-framework-docstrings) Cut a help text with only the words of the
  command name, such as `"""Export the invoices."""` on `export_invoices()`. The `--help` output then has the
  command without a description.

- **Write a `Raises:` section when the function raises. Write `Args:` and `Returns:` only for a fact absent from the
  signature.** `NAR004` checks for `Raises:`, because exceptions aren't part of a type annotation. (R8-D28-resolved)

  Write `Returns:` for an ordering, a nullability, a unit, or a count whose meaning is not obvious:
  `The number of rows this call added. A repeat run adds 0.` Do not write `The parsed policy`
  above `-> Policy`. Write an `Args:` entry for a parameter the body does not consume in the obvious
  way: `manifest: Where the text came from, for the rejection message.` Do not write
  `path: The file to read.`

  A section that duplicates the module docstring is worse than an absent one. When exit codes are
  already in the module docstring, leave them out of the docstring of `main()`.

- Write only facts that are true of the code, and cut a sentence that follows from an earlier sentence. (Q05)

- **Write a docstring about its file alone.** Do not assert what another module does, do not claim to be the only place
  something happens, and do not count callers. `only this module imports sqlite3` and `this is the one place that builds
  it` are claims that the tools don't check, and that the next commit can make false. Name another module only where a
  reader of *this* file needs the name to use this file. (R9-02)
