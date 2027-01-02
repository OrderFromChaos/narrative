---
name: python
description: Write or review Python in the Narrative house style, with mixedCase functions, main() first with types last, parse-at-the-boundary dataclasses, no ORM that re-validates what the database checks, explicit global on mutation, exhaustive match without a fallback arm, and a verified ruff/pylint/mypy toolchain. Covers multi-module architecture too. Which module may import which, when one file becomes several, what goes in a package __init__.py, where a shared type belongs, and when to take or contain a third-party dependency. Use for any Python written in or for this codebase, when planning a change, when laying out modules or packages, and when reviewing a diff against this style. Always load nar:core with this skill: nar:core has the rules for comments, docstrings and error messages.
---
**Before you write or review anything, load the skills `nar:core` and `nar:repo` with the Skill
tool**, unless they are loaded already. `nar:repo` has the rules for which files and lines a change
in a code repository may touch.

# Narrative Python

**Spend the reader's effort on the design, and spare the reader any diff by rote.** (R2b-P0)
Every rule below is a case of this first principle or of the second principle, which is stated
once, below.

Four near-identical lines that differ in one token make the reader compare them token by token, and
each comparison is a chance to miss the difference. When one parameterised call replaces the four
lines, the reader doesn't compare lines.

These rules follow from the first principle:
- DRY (don't repeat yourself)
- one name for each thing
- one order for parallel items
- one form for parallel code

When two rules conflict, follow the rule under which the reader diffs less.

The second principle covers a representation choice. **Prefer a form that the type checker and the
IDE can follow**, even when a looser form is more flexible. A `dict[str, Any]` of state passes
`mypy --strict` only with a `cast()` or a key lookup at each use. Typed attributes pass with
neither. (R3-P2-rank)

**Take these steps in order.** (R11-steps-summary) Details are in **Procedures**, the last section.
1. Load `nar:core` and this skill before you plan a change.
2. Run `verify.py` once on the files of the task: after a batch of edits, or on the files of a
   review without edits.
3. Open the output and review lists of that run in full. Do not filter the output with `grep`, `head`, or `tail`. When
   the output is too long for the run's result, `verify.py` prints the path of `verify-output.txt`. Open the whole file.
   (R15-verify-output)
4. Fix every finding and answer every list entry from that one run, then run `verify.py` once more.
5. In the report, say how many entries of each list you checked, such as `checked 212 of 212 sentences`.

The rules of this skill apply to each module of a package as they apply to a single-file program.

`architecture.md` has the rules between files:
- which module may import which
- where a shared type belongs
- when one file becomes several
- which modules may import a third-party package

Open `architecture.md` when the program spans more than one module or imports a third-party
package.

The reason for each rule is in the rule's text. The id after a rule is provenance only. The ids
resolve in `tests/benchmark/decisions.jsonl` in the source repository,
`github.com/OrderFromChaos/narrative`. That repository does not ship with the skill. **Each rule of
this skill has an id, or a check of `verify.py` or of a linter.**
## File layout

```python
from __future__ import annotations   # an annotation can then name a class defined lower in the file

import logging                       # plain imports, alphabetised
import struct
import sys
from dataclasses import dataclass    # then `from` imports, alphabetised
from enum import Enum
from pathlib import Path
from typing import NewType
                                     # TWO blank lines
                                     
LOG_PATH = Path('jsonl_logs/app.jsonl')     # tunable constants, grouped BY CONCERN
DEFAULT_DB_PATH = Path('app.db')
EXIT_SUCCESS = 0
EXIT_FAILURE = 1
                                     # one blank line
LOG = logging.getLogger(__name__)    # globals baked into the design sit apart


def main() -> int:                   # FIRST. A reader starts here
    ...


def stepOne(...) -> ...:             # workflow functions follow, in first-call order
def stepTwo(...) -> ...:
def leafHelper(...) -> ...:


### vocabulary #########################################################################

ScanId = NewType('ScanId', int)      # types go LAST, after the high-level design
class Outcome(Enum): ...
class ConfigError(RuntimeError): ...
@dataclass(frozen=True)
class ScanHeader: ...
```

- Return an exit code from `main()`. Call it as `sys.exit(main())`. Put all executable code in
  `main()`. (Q10)

- **Write a new file and a rewrite of a file in first-call order.** Put a caller above the callees. A rewrite is a
  refactor that changes most of the functions of a file. In another change, put a new function below a function that
  calls the new function, and don't move a function only to change the order. (R2-10, R15-order-scope)

- **Code at module level runs at import, so call or subclass only a name defined above the call.** An annotation is
  safe, because the future import makes the annotation lazy. (R3a-03)

- **Define a constant whose value is an Enum member or a class right after the Enum or the class in
  `### vocabulary`**, and nowhere else at module level. (R4-03)

- Order constants by concern. Put constants a dev would look for at the same moment together. All
  `_S` durations adjacent, then non-duration limits, then hosts, then wire literals. Type usually
  correlates, and concern must decide. No blank lines inside the block. (R3a-16, R3a-15)

- Keep each line within 120 columns. Use absolute imports only. Use single quotes, and double quotes for docstrings and
  multiline strings.

- Separate self-contained groups of statements inside a function with **one blank line**. Put
  adjacent short guards in one group of statements, such as two adjacent two-line `if ...: raise`
  checks. Don't put a blank line after a docstring. (R3a-01)

  **`verify.py` doesn't check blank lines.**
  Place a blank line by these five rules: (`R8-NAR008`, `R8-NAR008-rule`)

  - **don't put a blank line in a body of 8 lines or under**
  - apply these rules inside each nested body too, so a loop body may have four blank lines
  - **put a multi-line statement and the statement that uses the result in one group of
    statements**, so `executemany` then `commit`, and a constructor then the `return` of the
    constructor's result, stay adjacent
  - put a blank line before a `return` when the statements above the `return` don't build the
    returned value
  - **above 8 lines, ignore the length of a statement**: don't put a blank line after a long
    statement, and put a blank line between two short groups of statements

- If a guard grows to three lines because it logs before raising, move the log call into a
  `reject*()` helper that logs and returns the exception. Each guard is then two lines, and the
  guards form one group of statements. (R4-05, Q23)

- In a `def` with more than 3 **positional** parameters, put each parameter on a separate line, with
  a trailing comma, even under 120 columns. **Calls are exempt.** (R2b-B1)

- **Keyword-only parameters do not count**, so a function may take any number of them. That is also
  the escape hatch at exactly four. Put `*` before the optional ones and they stop counting, and they read as optional in the signature anyway. (R5-06)

- Write a long string as implicit concatenation in parens. Don't write data as a `"""` string,
  because the indentation of the string's lines becomes part of the value. (Q03)
## Python 3.11 floor

`ruff` targets `py311`. Check the code against the floor with `vermin -t=3.11- --violations`.
(R7-E07-floor)

Run tasks in an `asyncio.TaskGroup` when an exception in one task should cancel the others. With
`asyncio.gather()`, an exception in one task leaves the other tasks running. Run each independent
handler, such as the handler of one client connection, in a separate task outside the `TaskGroup`,
because the group cancels the other tasks of the group when one task of the group raises.
(R7-E07-floor, R10-taskgroup-scope)

- **Write `except TimeoutError`** around `asyncio.wait_for`. At 3.11 `asyncio.TimeoutError` *is* the
  builtin, so the two are one class. (R3a-06)

- Use only features of 3.11 and earlier. The `type` statement and PEP 695 generics are features of
  3.12.

- In a comment on a guard for a Python version above the floor, name the version:
  `# wait_closed() waits for open connections from 3.12.1 on`. (R10-version-guard)
## Structure inside a function

- Use a guard clause and an early return in place of a nested block. (Q06)

- **When a loop skips an item that fails several tests, write the condition as `not (...)` around
  the tests that a kept item passes:** `if name_match is None or entry.is_symlink() or not
  entry.is_file():` → `if not (name_match and entry.is_file() and not entry.is_symlink()):`.
  (R10-positive-guard)

- Comprehensions may have any number of `if` clauses at a single level. Write a comprehension with
  a second `for` clause, or a comprehension inside another, as an explicit loop. (Q07)

- **Extract a block when you can foresee reusing or testing it separately.** Don't take a name for the block as a reason
  to extract the block. `computeChecksum` extracts because many places could call it. The two halves of `openDatabase`
  do not extract, even though each is nameable. Inline a one-line helper called once. (R2-09, R2b-E1, R2b-E2)

- When an extracted function would have 5 or more parameters, the values lack an owner. Find the owner of the values,
  and don't leave the code inline. Make the owner a **class** when the program can have two sets of the values at once,
  and a **module** otherwise. Use a frozen record only for a group of values without methods. When you can't find a
  general name for all the values, the values aren't a real group. Keep the values as separate parameters.
  (R7-C05-resolved, R7-C05-naming)

- Always collapse duplicated-but-drifting code, even when the shared version takes an extra
  parameter. To localise the difference is the whole point. (R2b-E4)

- Put parentheses around each `and` group in a condition that mixes `and` and `or`: `A and B or C
  and D` → `(A and B) or (C and D)`. `NAR007` of `verify.py` flags a mixed condition without
  parentheses. (R2b-B4)

- Merge branches that share a body **only where mypy narrows the merged branch the same way.** A
  merged `isinstance` condition makes mypy widen the subject to a union. (R2b-B5)

- Keep the layout of collection literals that `ruff format` gives. A literal of short words may stay
  packed between `# fmt: off` and `# fmt: on`. (R2b-B2)
## Naming

- Module filenames `snake_case`. Functions and methods `mixedCase`. Classes and types `PascalCase`. Variables and
  parameters `snake_case`. Module constants `ALL_CAPS`. **In a PR to another project, match the naming of the project.**
  Check the names of the project before you write a name.

- Spell names out. No `img_arr`, `cfg`, `idx`. (Q11)

- **Start a function name with a verb. In a function that returns a value, make the object of the verb the returned
  value.** `parsePolicy`, `readManifest`, `extractPackagesFromLockfileText`, `computeDeletionCutoff`. A predicate is
  the exception (see the predicate bullet). Rename a name built from a preposition: `policyIn(manifest)` →
  `parsePolicy(manifest)`. (R9-03)

- **Write a name that is clear without its module**, and do not count the module qualifier toward the name.
  `requirements_lock.packagesIn` is clear at the call site and unclear at the definition, and neither ruff nor mypy
  flags a second `packagesIn` in a second module. **Use each function name once among the module-level functions of a
  package.** (R9-03, R7-B06)

  Write the clear name, also when the clear name is the longer one.

- A predicate returns a bool. Name a predicate with an adjective and no verb: `isReadyForScan` → `readyForScan`, and
  `checkBelowMinimum` → `belowMinimum`. (Q12) Keep the name that Python gives a dunder or protocol method.

- **Do not restate a domain type in a parameter name**: `rebin_config: RebinConfig` →
  `config: RebinConfig`. (Q11)

- **When the type of a parameter constrains only the shape of the value, such as `Path` or `str`, name the value in
  the parameter name.** `path: Path` → `policy_json_path: Path`, and `text: str` → `manifest_text: str`. Keep a
  prefix with the name of the value. Q11 cuts only a prefix with the name of the type.

- **Give raw and parsed forms different names.** Prefix the raw form with `raw_`: `raw_at: str` from
  the file, `at: DateTime` once parsed. (R10-raw-names)

- **Restate the type where the bare name would shadow an import.** After `import store`, `store: Store` →
  `results_store: Store`. (R8-B06-Q11)

- Import a class by name: `pathlib.Path` → `from pathlib import Path`. Call a function through its module, such as
  `json.loads` or `struct.unpack`. (R3a-08)
## Constant placement

Name every magic number. (Q09) Then place it by this test:

> Could someone change this value safely knowing only what the program **does**, or would they need
> to understand how the function **works**?

The latter is an implementation detail and must go **inside** the function, still `ALL_CAPS`. Put
`MAGIC`, `HEADER_FORMAT`, a padding byte, a derived size, a checksum mask, and the SQL of a single
function inside. Keep a log path, an archive directory, a glob, exit codes, and operator-tunable
timeouts at module level. (R3a-12)

*`verify.py` doesn't check constant placement, so check the place of each constant by hand.*
## Types

- Annotate every parameter and return. `mypy strict = true`, `disallow_any_explicit` left **off**
  so a written `Any` is visible and greppable. (R2-11)

- Annotate the true requirement. A function that only iterates should use `Iterable`, and a `list` is too narrow.
  (Q13)

- `NewType` for domain primitives (`ScanId`, `SampleRef`), so a bare `int` is a type error. (Q15)

- **Make a file path a `Path`** from the boundary inward. A `str` path only where an outside API
  requires one, or for an argument echoed exactly as typed, named `raw_…`: `raw_input_dir`. (R3a-10,
  R10-path-type)

- **Keep money exact.** Parse an amount from the string with `Decimal(raw)`. `Decimal(0.1)` keeps
  the float's error. Round once, with the mode explicit: `cents = int((Decimal(raw) *
  100).to_integral_value(ROUND_HALF_UP))`. When the mode is implicit, `Decimal` rounds half to even.
  Keep a computation that yields fractions of a cent, such as rate × minutes × multiplier, in
  `Decimal`, integers, or `Fraction` until that one rounding. Store and serialise integer cents,
  named `…_cents`. `json` and `sqlite3` reject a `Decimal`. (R10-money-cents, R10-money-decimal)

- **Use `pendulum` for dates and times.** Keep `datetime` in a repository where more than half of
  the modules import `datetime`. In any other repository, replace each `datetime` use with
  `pendulum`. A library that returns `datetime` values, such as `tomllib`, `sqlite3`, or a JSON
  decoder, is a boundary. Convert each value to pendulum where the value enters. (R10-pendulum,
  R10-pendulum-boundary)

- Use an `Enum` for a closed set, and `.value` at a serialisation boundary. Don't use `Literal`,
  `IntEnum` or `StrEnum`. `json.dumps` writes the value of an `IntEnum` or a `StrEnum` member
  without an error, such as `20` for `LogLevel.INFO`, and raises `TypeError` for a plain `Enum`
  member. (R2-08, R4-03, R7-E07-floor)

- Use a `Protocol` for a seam with more than one real implementation, and not an `ABC`, because an
  `ABC` is inheritance. (R2-01)

- **Give a name to an annotation you cannot say out loud.** The test is conversational. Could you refer to this type in
  a normal discussion with another programmer? `park(car: Car)` reads and discusses. `park(car: dict[str,
  list[tuple[float, float]]])` does neither. (NAR005, R8-D27-resolved)

  **The measure is how many names it contains, below the outermost.** `Car` doesn't contain a name.
  `dict[str, list[tuple[float, float]]]` contains five, and above four, give the annotation a name.
  Make a callable a `Protocol`. Make anything else a dataclass. (`NAR005`, `R8-D27`)

  **The DB-API is the standing exception.** `sqlite3.executemany` takes a sequence per row and
  raises `ProgrammingError: parameters are of unsupported type` on a dataclass. Instead, use a
  `NamedTuple` for rows. It is a tuple, so `executemany` takes a `NamedTuple`. Its fields have
  names. Use `?` placeholders. (`R8-D27`, `R10-namedtuple-rows`)

  ```python
  class FindingRow(NamedTuple):
      path: str
      line: int
      code: str
      detail: str


  def storeFindings(connection: sqlite3.Connection, rows: list[FindingRow]) -> None:
      connection.executemany('INSERT INTO findings VALUES (?, ?, ?, ?)', rows)
      connection.commit()
  ```

  The reason is a shared name. A plain alias doesn't make the code type safe. Only `NewType` makes swapped coordinates a type
  error (Q15).

- Composition over inheritance, always. (R2-01)

### Exhaustive dispatch with no fallback arm

```python
def severityFor(outcome: Outcome) -> LogLevel:
    match outcome:
        case Outcome.INGESTED:
            return LogLevel.INFO
        case Outcome.REJECTED:
            return LogLevel.WARNING
        # no `case _`. Adding a member then fails mypy with: error: Missing return statement
```

**Don't add a `case _: raise RuntimeError(...)` arm.** mypy doesn't report a `match` with that arm
when a member doesn't have a case. Don't write an `assert_never` call or a helper function, because
the missing return already fails mypy. (Q18, R3a-07)

The form works only when the match returns a value. A side-effecting `-> None` dispatch
doesn't get the protection. Restructure it to return something.

**Keep the `match` even when a mapping looks more natural.** Only a `match` fails mypy when a new
member goes unhandled. A `dict` lookup type-checks clean and raises `KeyError` at run time for a
missing member.
## Data at boundaries

- Parse untrusted input into a **frozen dataclass at one boundary gate**, then don't validate the record again.
  Pydantic validates a model each time code builds one, and a validating ORM validates on each read and write.
  (Q02, Q14, Q17)

- **Put in a parsed record only what its input contained.** Where one input format has a field and
  another does not, make the field optional on the shared record, and skip an absent value in the
  check that reads the field. Leave an absent field as `None`, so that the output has only the facts
  of the input. (R9-01)

  A lockfile of `name==version` lines doesn't have a source. Give the record `source: SourceName |
  None` and let the source check pass on `None`. Don't set `source` to `'pypi'` for a package without a source. When
  a policy allows only `internal` and the parser sets `'pypi'`, each line of the lockfile fails the
  source check.

- **You may use Pydantic to standardize user input, in the gate module only.** `TID251` bans the import, so declare
  `# ruff: noqa: TID251` in the gate module, and name the gate function in the gate module docstring. (R8-D10,
  R10-pydantic)

- **Don't let a framework validate output.** FastAPI makes a route's return annotation the route's
  response model, so every response is validated at run time. Pass `response_model=None` in the
  route decorator, and keep the annotation for mypy. (R10-pydantic)

- **Declare each dataclass with `frozen=True`.** (R8-D11-resolved)

- Declare a dataclass mutable only when a **field's value is mutable**, and first try an immutable type for the
  field, such as a `tuple` in place of a `list`. A frozen dataclass with a `list` field can still be changed through
  the list, and neither `dataclasses` nor mypy flags the write. A `Mapping` field for the remainder of schemaless
  input is the exception (see the next bullet).

- **For schemaless input, promote the fields that the program computes on to typed attributes, and put the remainder
  in one `Mapping[str, object]` field.** A JSON string in place of the mapping has three costs:
  - code downstream calls `json.loads` a second time
  - `jq` can't query the fields of the remainder
  - the loaded value has the type `Any`

  (R4-04)

  A remainder field has two traps:

  - **Never splat the remainder into an output record.** `{'source': path, **entry.extra}` replaces `source` with the
    `source` key of an untrusted log line. Nest it: `{'source': path, 'extra': dict(entry.extra)}`.

  - `frozen=True` plus a mapping field is **not hashable**. `set(entries)` raises `TypeError` at
    run time with no linter warning. The code works until someone dedupes.

- **You may use an ORM where it makes database work easier, as long as the ORM doesn't add run-time validation that the
  database already does.** Run-time validation costs time on each row and each request, and the most on a hot path, such
  as an endpoint that returns database values. SQLAlchemy, peewee, Piccolo, and Django models don't validate on write or
  on read. `TID251` bans these ORMs, which validate on write and read:
  - SQLModel
  - ormar
  - Tortoise
  - Pony
  - SQLObject

  A migration, a healing script, or a one-off backfill may still use one: declare `# ruff: noqa:
  TID251` in that module. Don't add a `per-file-ignores` list. Put a suppression in the module. A
  glob in `per-file-ignores` goes stale when a module is moved or renamed. Leave a `# ruff: noqa:
  TID251` of a migration, a healing script, or a backfill without a comment. (Q17, R6-03, R6-07,
  R7-D04, R7-D04-generalised, R10-orm-validation)
## Errors

- For custom exception types, subclass `RuntimeError`. Don't subclass `Exception` directly. (Q20)
- End the name of an exception class in `Error`, such as `RejectedSourceError` for
  `SourceRejected`. Ruff reports a name without the suffix as `N818`.

- Handle each failure mode narrowly and separately. Never one `try` around the whole operation with
  a tuple of unrelated exception types. (Q19)

- **Merge two `except` arms into `except (A, B)` when the two failures get the same handling.** Two
  failures with a shared base class may get different handling. Before you merge two arms into one,
  check that the two failures get the same message. Give different messages to a timeout and to an
  unreachable host. (R8-D24-resolved)

- Raise the new error with `raise NewError(...) from exc`, and log the new error. (Q21)

- **Put the expected form in the error message for malformed input:** `bad --now value
  '2028-11-05' (expected "2028-11-05T08:00:00Z")`. Or give an example of the expected form in the
  docstring of the function that parses the input. (R10-expected-form)

- **Log the generic fact once at the raise site, however you factor that.** Don't give a parser with
  six raise sites six log statements. Route them through a helper that logs and returns the
  exception, then `raise rejectLine(...) from exc`. The helper emits the same records as six inline
  log calls and costs fewer lines. (Q23, R4-02)

- **Where a failure is handled, log what the failure meant there. In a loop that continues past a
  bad item (Q24), log a tally.** Log each item at DEBUG and a tally per file at WARNING. (R4-02)

- **Set the level from what an operator can act on.** An operator cannot act on line 4,812 of one
  file. An operator can act on "4,812 of 10,000 lines rejected". (R4-02)

- Check a condition before the call (LBYL) in place of catching an exception after the call (EAFP),
  because an implementation can raise an undocumented exception. (Q22)

- For a batch, continue past a bad item (Q24):
  - process each item
  - collect the failures
  - log a tally
  - exit nonzero when an item failed

- **Raise on the first malformed config entry, and exit.** (R8-D25-resolved) `Q24` is about the
  batch that a program processes. When a config is half valid, the job that the operator asked
  for is unknown. A program that continues past a malformed entry runs a job that the operator
  didn't ask for.
## Module state

- Declare `global` when a function mutates module state. A read is exempt. (R2b-G1)

- Ruff and pylint don't flag these mutations of module state, and `NAR001` does:
  - `CONFIG.clear()`
  - `CONFIG['k'] = v`
  - `CONFIG.attr = v`

- `NAR001` also flags a call to a method of a module name when the method name matches one of two
  lists of `checks.py` (V-03):
  - `MUTATING_METHODS`, the mutating methods of a list, a dict, and a set, such as `append`,
    `update`, and `clear`
  - `MUTATING_PREFIXES`, such as `set`, `add`, `register`, and `close`, alone or before a capital
    letter: `addHandler` matches, and `address` doesn't

  Declare `global LOG` in a function that calls `LOG.addHandler(...)`, even when the function
  doesn't rebind `LOG`.

- Declare each attribute in `__init__`, and don't test an attribute with `hasattr(self, ...)`. (Q04)
## Logging

Log a stable event name as the message, and put each value in `extra={...}`. Then a search for the
event name matches each record of the event. (Q08)

**Get each module's logger with `logging.getLogger(__name__)`.** In a package used as a library, add
`logging.NullHandler()` to the package logger once, in the package's top-level `__init__.py`.
When the package logger doesn't have a NullHandler, the last-resort handler prints the package's warnings to
stderr in a program that doesn't configure logging.
In a program, configure logging once, in `main()`, and don't add a NullHandler. (R10-nullhandler)

**Use JSONL output only for machine reading. For terminal output, don't use JSONL.** (R5-03,
R8-D23-resolved)

- **In a service, or any program whose logs are collected, log JSONL.** Always import JSONL logging
  from a shared module. Don't vendor JSONL logging.

- **In a single-file tool run by hand, use the short field formatter below.**

**Use a formatter that prints the fields of `extra`, such as `FieldFormatter`.** `logging.Formatter`
drops the fields of `extra`. When logging is set up with `basicConfig(format='%(levelname)s
%(message)s')`, `LOG.warning('merge.rejected', extra={'rejected': 4812, 'total': 10000})` prints
`WARNING merge.rejected`, and the printed line doesn't have the counts (R4-02). (R5-09)

```python
_STANDARD = frozenset(logging.LogRecord('', 0, '', 0, '', None, None).__dict__) | {'message', 'asctime'}
_LOCATION = ('module', 'lineno', 'funcName')


class FieldFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        extra = {k: v for k, v in record.__dict__.items() if k not in _STANDARD}
        located = {key: getattr(record, key) for key in _LOCATION}
        fields = ' '.join(f'{k}={v}' for k, v in sorted({**located, **extra}.items()))
        return f'{record.levelname} {record.getMessage()} {fields}'
```

When the handler has `FieldFormatter`, the `merge.rejected` call prints `WARNING merge.rejected
funcName=merge lineno=88 module=loader rejected=4812 total=10000`. The line has the counts
`rejected` and `total`, and the module, function, and line of the call.
## Configuration

Take a setting from the first source of this list that fits the setting:

1. **A config file tracked in the repo**, parsed into a frozen dataclass. Put each deployment
   setting in this file, except a secret or a DB URL (item 3). (R3a-02)

2. **CLI arguments** for inputs of a batch tool invoked by hand, parsed with `argparse`.

3. **Environment** for secrets and DB URLs, via `python-decouple`. Don't read `os.environ` directly. (R2-06)

4. **`ALL_CAPS` constants** for a tuning setting that is the same in each deployment.
## Concurrency

Use asyncio as the default for I/O-bound work. (R2-04)
## Testing

- **Real dependencies.** Use a real socket on loopback, a real temp SQLite file, and a real temp
  directory. Use a test double only as a last resort for something you cannot run. Flag each one as
  a known gap. When the transport is fake, tests pass while production fails. (R2-02, Q16)

- **Write a hypothesis property test for each invariant**, such as:
  - a round trip
  - an ordering
  - a conserved total
  - a numeric range

  A very slow stateful property test, such as one over real I/O, may be opt-in for developers and stay out of CI.
  (R2-12)

- **Name a test function in `mixedCase` with a `test` prefix**, such as `testHeaderRoundTrips`. pylint's naming
  check, with the `mixedCase` setting of the skill, flags `test_parse_header_roundtrips`. pylint accepts
  `testHeaderRoundTrips`, and pytest collects the function under the default setting `python_functions = test*` of
  pytest.

- **Put tests in a module apart from the program file.** An import used only by tests, such as
  `from hypothesis import given`, raises `ModuleNotFoundError` at module scope on a machine without the library.

  Where a single file is required, put tests behind `### tests` before the
  `### vocabulary` divider and import hypothesis lazily.

- **No test only because a bug was fixed.** Write a regression test when the code under test is
  likely to break the same way again, or when the test checks an invariant of the program. Write the
  case and the expected result in the name of the test. Use the present tense.
  (R12-no-changelog-tests)
## Module docstring

**Open every module with a docstring. Give anything runnable a usage example.** A reader meets the
docstring first, before `main()`, so write the docstring about what the program is *for*. How the
program works is in the code. (R5-02, NAR009)

Use the term of the field, such as `API`, `idempotent`, or `tuple`, in place of a longer description of the term.
Write one idea in each sentence. **Use one word for each thing. When the code has an identifier for the thing, use
the identifier.** When a docstring has `unassigned` and the code has `unattributed`, a grep for `unassigned`
returns only the docstring. (R9-09)

**Comments** in `nar:core` has the prose rules for comments and docstrings.

```python
"""Load a CSV file into a new SQLite table.

load_csv.py picks INTEGER, REAL, or TEXT for each column from the column's values, skips a row with a
value of another type, and lists the skipped rows on stderr. When the table exists, load_csv.py exits
with code 2 and doesn't write to the database.

Usage:
    $ python3 load_csv.py readings.csv readings.db measurements
    $ python3 load_csv.py readings.csv readings.db measurements --sample-rows 200

Exit codes:
    0  every row loaded
    1  one or more rows skipped
    2  unreadable file, unwritable database, existing table, or invalid arguments
"""
```

Required:

- what it does
- an example invocation per meaningful mode
- exit codes when there are more than two
- shape of input and output where the shape is not obvious from the arguments

`NAR009` enforces the docstring. For a module with a `__main__` block, `NAR009` also enforces the
example.
### Samples of output

**Where a module reads or writes concrete text, paste a real sample of that text.** A rendered
table, a log line, a report, a converted value, an input format. **Delete the prose the sample
replaces** rather than keeping both. (R9-08)

**Run the program and paste what the program printed, or paste the `repr` of what the function returned.** A reader
can't tell an invented sample from a real one. For a module that returns records, paste the `repr` of the records.

**Show one line of each shape of the output.** One team row, one over-quota line, one file
outcome, and no repeats. The reader needs each shape the module can emit, once.

**A sample goes stale, and `verify.py` doesn't check the sample.** Paste the sample again when the output changes.

**Expect a sample to cost lines.** The sample is there for exactness. A reader learns the column order, the units, and
the alignment from three rows of a table, and can't learn the three from a sentence about the columns of the table. When
the net word count stays above zero because of a sample, name the sample as the reason in the report.

```python
"""Format departures from one stop as a table for a terminal.

    LINE  DESTINATION   DUE     DELAY
    42    Harbour       14:05  +6 min
    7     Old Town      14:08  +2 min
    15    Airport       14:10       -

Late buses come first, latest first. A bus on time has `-` as its delay.
"""
```

**Keep at least one line of the docstring body at column 0**, such as `Late buses come first` in the example. `ruff
format` strips the common leading indent from a docstring body, so a docstring whose body is *entirely* indented gets
flattened and the sample loses alignment. When one line is at column 0, `ruff format` keeps the indent. `NAR011` checks
for a docstring body that is entirely indented (see `tooling.md`).

Avoid the same table as prose:

```python
"""Format departures from one stop as a table for a terminal.

The table has one row for each bus, with the line, the destination, the due time, and the delay in
minutes. Late buses come first, latest first. A bus on time has no delay.
"""
```

For a conversion, paste a table of cases in place of a sentence for each case:

```python
"""Convert a size with a unit suffix to a count of bytes, and back.

    4096   ->          4096
    12K    ->         12288
    1.5G   ->    1610612736
    2T     -> 2199023255552

A unit is a power of 1024. A number with no suffix is a count of bytes.
"""
```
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
## Comments in Python

These rules add to **Comments** in `nar:core`. Each heading below is the name that `nar:core` uses
for the rule.

### Library facts

Check a fact about a library, in the standard library or a dependency, against the code or the documentation
of the library. (R11-rewrite-from-code)

### Source facts

Write a fact about a value from outside the code above the code that reads the value (J1-F12):

```python
# databases written before 2025-04-03 lack the account_id column
account_id = row['account_id'] if 'account_id' in row.keys() else None
```

### Decoding aids

- `SIZE_PATTERN = re.compile(...)  # number, then an optional binary unit suffix`
- `HEADER = struct.Struct('<HI')  # a little-endian 2-byte count, then a 4-byte offset`
- a regex, with a string the regex matches and one the regex rejects:
  ```python
  # matches:
  # `search_v2`
  # `db-host`
  # rejects:
  # `x.y`
  BARE_KEY = re.compile(r'[A-Za-z0-9_-]+')
  ```

(R10-Q42, R10-Q46, R10-regex-sample, R10-regex-literals)

### Fence

- `# joinpath() drops the base before an absolute part. Strip the leading slash too` →
  `# joinpath() alone drops the base before an absolute part such as '/etc'`
- `# isdigit() admits non-ASCII digits such as '²'. Check isascii() too` →
  `# isdigit() alone admits non-ASCII digits such as '²'`
- the `X would` form in full:
  ```python
  # read_text() would turn \r\n and \r into \n, even inside a quoted CSV field
  csv_bytes = csv_path.read_bytes()
  ```

(R10-fence-form, R10-fence-fact, R10-fence-alternative, R15-fence-breaks)

### Depth

```python
# The vendor API returns at most 100 rows per page, and doesn't return a total count. After a full last page, the next
# request returns an empty page.
while len(page := fetchPage(cursor)) == PAGE_SIZE:
```

(R10-depth-example)

### Placement

Put a comment on an argument above the call that passes the argument, such as above
`pendulum.parse(raw_at, tz=None)`. (R10-argument-placement)

### FIXME

`verify.py` reports a `FIXME:` as `NAR010` when `main()` or code at module level calls the function that has the
`FIXME:`, directly or through other functions. Fix each `NAR010` before the merge. In a function without a caller, a
`FIXME:` is a note for a developer who adds a call to the function. In a module without a `main()` function or an
`if __name__ == '__main__':` block, `verify.py` treats each function as called. (R8-D02)

### noqa

The exceptions to **Never add a `noqa` yourself** of `nar:core` (R11-findings) are the `# ruff: noqa: TID251` lines
of R8-D10 and R7-D04 in **Data at boundaries**.

### Pages

Pass the path of each page to `verify.py`:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" README.md docs/report.html
```

## Procedures

Take the Narrative procedures in this order:

1. Run **Setup** once per machine and once per project.
2. Follow **Writing a comment** for each comment you write.
3. Run **Verify** and then **Prose review** once the code is written. For a review without edits, run **Verify**
   with `--no-fix` on the reviewed files, and then **Prose review**.
4. Follow **Published prose** for each page you write, such as a README. (R10-procedures)

**Writing a comment**, **Prose review**, and **Published prose** are in `nar:core`.
### Setup

Once per machine, make one lint venv and reuse the venv across projects. A venv per project means
a separate install of about 430 MB in each. (R10-setup)

Linux and macOS:

```bash
uv venv --python 3.11 ~/.local/share/narrative/lintenv
uv pip install --python ~/.local/share/narrative/lintenv/bin/python -r "${CLAUDE_PLUGIN_ROOT}/core/tools/requirements-lock.txt"
```

Windows (PowerShell):

```powershell
uv venv --python 3.11 $env:LOCALAPPDATA\narrative\lintenv
uv pip install --python $env:LOCALAPPDATA\narrative\lintenv\Scripts\python.exe -r "${CLAUDE_PLUGIN_ROOT}/core/tools/requirements-lock.txt"
```

When `requirements-lock.txt` changes in a skill update, run the `uv pip install` line again.
`install.sh` and the plugin installer copy `requirements-lock.txt` and leave the venv unchanged.
`verify.py` uses this venv by default, and when the venv is missing, `verify.py` prints the `uv venv`
command and the `uv pip install` command for the current platform. Pass `--venv` for a venv at another path. On
Windows, run scripts with `py` or `python` wherever `python3` appears in this document.

Once per project, merge `${CLAUDE_PLUGIN_ROOT}/lang/python/tools/pyproject-snippet.toml` into the project's
`pyproject.toml`, or copy `pyproject-snippet.toml` as the `pyproject.toml` of a new project. The file must be named
`pyproject.toml`. Ruff reads a config file with any other name as a `ruff.toml`, where the keys are at
the top level and not under `[tool.ruff]`. `verify.py` checks the name, and exits 2 for any other name.

### Verify

Run `verify.py`. Do not call tools by hand.

```
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" . README.md --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" . --since origin/main
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" .
```

Pass `verify.py` any path. Every Python file below that path is checked, and each file of another language that
`verify.py` reads. Run `verify.py` from the
project root, because the default `--config` is `./pyproject.toml`. `verify.py` rewrites files with
`checks.py --rewrap`, `ruff check --fix`, and `ruff format`, unless you pass `--no-fix`. For each
tool that fails, `verify.py` prints that tool's output. Pass `--cache-dir DIR` to put
`.narrative_cache` in DIR, such as when you may not write in the checkout. A path of `-` is a
page read from stdin, such as an unsaved draft.

`--since HEAD` covers the uncommitted edits of every language in one run. Name each changed page too, such as
`README.md`. Run `verify.py .` only when the user asks for the whole project, because the run re-wraps the comments of
each file in the project.

**To check only what changed, pass `--since` with the commit before your edits**, in any repository: `--since HEAD`
for uncommitted edits, or `--since main` on a branch. In a repository with no commits, name the changed files as
paths, and do not filter the output. In a stacked PR, pass `--since` with the branch that you created the PR's branch
from, such as the branch of PR 2 for PR 3. (R11-since-any)

**In a PR to another project, pass `--since` with the base branch.** Upstream code already breaks
some rules of this skill, so leave a finding on a line outside the changes of the PR. `verify.py`
reports only lines added or changed since `merge-base(HEAD, base)`, and each line of an untracked
file. A finding on a `def` or `class` line counts for every line of the
definition, and a finding in a comment or docstring counts for every line of the passage. When
`--since` is given, `verify.py` applies a fix of `ruff check` only when the fix edits a changed
line, and `ruff format` formats only changed lines. When the project's `pyproject.toml` is not a
Narrative config, pass `--config` with a copy of `pyproject-snippet.toml` named `pyproject.toml`,
outside the project. When the base version of a changed line or definition has a reported finding
too, such as a function over the length limit before the PR, list the finding under
`upstream findings kept`, and ask the user once whether to fix those findings. (R11-upstream-ask)
(R11-since, R11-same-workflow)

**For a cleanup of comments, pass `--cleanup`.** (R15-refactor-first, R15-cleanup-start) `verify.py` prints the number
of code lines, comment words, and docstring words of each changed file, against the base of the cleanup, and the net LOC
and net word count of the change. The base is the files at the start of the turn of the first `verify.py --cleanup` run
of the cleanup. A cleanup that `/nar:cleanup` starts ends with the lead subagent. A cleanup in the user's session ends
with the turn. A move of `HEAD` ends a cleanup too, and the next `--cleanup` run starts a new cleanup. When the run has
`--since REF`, `verify.py` prints a second line with the same counts for the change since `merge-base(HEAD, REF)`, such
as a whole PR. To measure a later turn or session of a cleanup from the same base, pass the `--cleanup-base` that the
first run printed, or the commit at the cleanup's start. Put the net LOC and net word count in the report. Pass with
`--triage` each file of `keep` and `cut` lines from step 2 of **Cleaning up comments** in `nar:core`. (R15-triage-form)

`verify.py` resolves every tool to an absolute path. **Do not replace `verify.py` with a loop that greps tool output
for findings.**
When a missing binary or config produces empty output, such a loop reads the empty output as a pass.

`verify.py` runs these tools in this order, so that a fix by one tool doesn't undo a fix by an earlier tool:

1. `checks.py --rewrap`
2. `ruff check --fix`
3. `ruff format`
4. `pylint`
5. `mypy --strict`
6. `checks.py`
7. `vermin`
8. `agentverbs.py`

A run with exit 0 or 1 writes seven lists to `.narrative_cache/review-lists.txt`, the input to **Prose
review**. Each language of the run has a heading in the file, and a named page is under `other`:

- every sentence of every comment and docstring
- every verb whose subject cannot act
- every sentence with a pronoun
- every sentence with a free modifier
- each docstring and member comment, and each function over 20 body lines (`NAR116`)
- each docstring summary line whose words are all in the name of the function, the parameters, or the first line of
  the body (R15-raises-only)
- the refactor candidates of **Prose review** in `nar:core` (R15-refactor-first):
  - each comment on a class field
  - each sentence of a comment or docstring in two or more places
  - each function body that matches another body after `verify.py` blanks the names, except a name after `.`, the
    strings, and the numbers

The file and number of entries in each list are on the last line of the output. When `--since` is
given, the lists cover only changed lines of code and pages. Otherwise each list stops after 1000
entries, and the last line of the list has the command or the option for the rest. `verify.py` keeps spaCy results of each comment in
`.narrative_cache/`, in the current directory or in the `--cache-dir` directory, so a run after a
small change parses only changed comments. (R11-lists-on-failure, R11-page-inventory,
R11-list-pages, R11-prose-cache)

| exit | meaning |
|---|---|
| 0 | every tool passed |
| 1 | at least one tool had a finding |
| 2 | toolchain or config is missing, so `verify.py` didn't check a file, or review lists could not be written |

The job of each tool, and the tool defaults that break rules of this skill, are in `tooling.md`. For
example, `ruff check --fix` collapses blank lines after imports, and the `SIM114` fix merges branches
and loses type narrowing. Open `tooling.md` before you change config.

