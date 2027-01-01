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
