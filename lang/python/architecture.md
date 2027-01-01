# Narrative Python architecture

`SKILL.md` applies to one file. This document applies to several.

Open this document when the program spans more than one module, or imports a third-party package.
Skip this document for a single-file program. The rules here don't apply to one file, and loading
them costs context.

The reason for each rule is in the rule's text. The ids are provenance and resolve in
`tests/benchmark/decisions.jsonl` in the source repository. That repository does not ship with the skill. A rule that
the tools can't check is marked as such.

## The measure

**Name the change before you make it. The name must be enough for you to know the one file to
open.** (`R7-M01`)

Say what the change is in the words a colleague would use: "the vendor revised the frame format",
"the retention window moved to 90 days", "we added a third lockfile format". A design passes when
each of those sentences has exactly one destination, and when the person making the change knows
which destination before they read the program. It fails when the answer is "it depends" or "three
places".

**Measure how much the person making an edit must know.** The number of files the edit touches isn't the
measure.
(`R7-A05-measure`)

Two designs can touch the same number of files and not be the same design. One writes a wire format
and magic bytes into the entry point. The other writes a module name twice. A reviewer of the second
diff does not need to know what the device is.

**The exchange rate**, dearest first (`R7-M02`):

1. a parameter threaded through functions that do not use it
2. one more file
3. one more named type. A named type is free when the field belongs to the thing the field is about

Spend a named type or a file to delete a threaded parameter. Never the reverse.

## Fact placement

**Ask whose property the fact is, and put the fact in that thing's module.** (`R7-A05-property`)

A per-vendor retry cap is a property of the manufacturer's networking stack, so the retry cap
belongs with the vendor and not in a generic backoff module. A retention window is a property of the
data, and the window doesn't belong in the scheduler that runs the cleanup. Four questions that look unrelated have their
answer in this one rule:

- **Do not make a caller pass what the callee can compute from its arguments and imports.**
  (`R7-A01-revised`) A store module may import a config module, so that a caller doesn't have to pass
  the store module a lookup. **This outranks dependency direction.** The two rules collide often.

- **An exception type must be in the shared vocabulary, even when one module raises the exception.**
  (`R7-A04-revised`) Any module may catch the exception, so the exception type doesn't belong to one
  module. The alternative pays for a circular import.

- **Centralise a type once the type appears in a signature.** (`R7-B07`, `R7-B07-bound`) A shape
  built and consumed inside one function is a step, and must not get a type. The three values a
  `struct.unpack` produces must stay unnamed.

  **Every type in a signature that other modules use must go in the shared vocabulary**, with no
  exception for a type that only one other module reads. (`R8-D19-resolved`) A config record built
  in one module and read in three crosses. A round report built in one module and returned to the
  entry point crosses. The modules then contain functions and constants, and the glossary contains
  every type passed between them. A module of types alone **must not take a `### vocabulary`
  divider**, because the divider separates types from the code above them, and that module has only
  types.

- **A log field set must belong to whatever emits the record.** Keep the set out of the formatter.
  You may use a flat shared list while one module produces the records, and the list is a smell once
  two producers need different keys. (`R7-E02-fields`)

- **Give a one-line body a name when the expression encodes a domain decision.** Don't give the body
  a name when the expression is a plain language or stdlib operation. (`R9-12`)

  ```python
  # No. A dict lookup with a default is not a concept.
  def canonicaliseRegion(region: RegionName, reconcile_rules: ReconcileRules) -> RegionName:
      return reconcile_rules.region_aliases.get(region, region)

  # Yes. The pattern and fold are the PEP 503 rule. A reader learns that from the name.
  def normalizeName(name: PackageName) -> PackageName:
      return _NAME_SEPARATORS.sub('-', name.strip().lower())
  ```

  These two examples show the boundary, because only one token separates them:

  ```python
  sorted(path for path in directory.iterdir() if path.is_file())                    # inline it
  sorted(path for path in directory.iterdir() if path.is_file() and isReport(path))  # name it
  ```

  The first is three `Path` calls. The second composes `isReport`, a concept from the
  problem. From the name of the whole, a reader learns that the two conditions belong together.

  This is judgement, and the tools don't check it. Measured over eight packages, seven functions forwarded to
  a single expression and only one was the defect, so a mechanical threshold would be six false
  positives in seven.

**Two participants that must agree on a byte layout must share one module, beside them.** (`R7-A05`)
A copy on each side is the worst option, because drift between copies is a bug that a type checker
or a linter doesn't report.

## Which module imports which

**There isn't a layer table or a directory rule. A reviewer judges the direction, and the tools don't check
it.**
(`R7-A05-levels`)

`io/reader.py` importing `io/checksum.py` is correct, because a checksum is below a reader whatever
the directory layout. Directory depth is not the level. A declared layer order fails for a different
reason. Layers inferred from current imports make every existing edge legal by construction.

**A cycle is a wrong cut, and the fix is a new cut.** (`R7-A02`) Break it with a shared vocabulary
module. Do not reach for `if TYPE_CHECKING`. It is cheap only because the future import is
mandatory. Do not dissolve the shared type into primitives. **When a callee takes primitives, every
caller has to destructure the shared type.**

**Call a first-party module by name.** `from collector import store`, then `store.insertReading`.
(`R7-B06`) `R3a-08` applies here too. Import a class by name, and call a function through its module.

**The qualifier is not part of the function name.** `store.insertReading` reads well because
`insertReading` reads well without the prefix. Behind a module qualifier, a shorter and vaguer function
name looks fine. That name breaks `SKILL.md`'s naming rules. The name must make sense to a reader who has never
opened the module. The import also uses up the name `store` at module scope, so a local of that
type becomes `results_store: Store`. (`R9-03`, `R8-B06-Q11`)

## Where cuts go

**Give a coherent concern a module. Line count is not the criterion**, in either direction. Give a
28-line concern a separate file, and split a 340-line file with six concerns into six.
(`R7-B01-B03-criterion`)

**The test is whether you can name it without saying "and".** (`R8-D12-resolved`) `retention.py` is
retention. `store.py` is storage. A `protocol.py` that also has `crc32Of` is "the wire format
**and** checksums", so the checksum leaves and gets a separate module. This is `R7-C05-naming` one
level up. A group described only with "and" is two groups.

**Split.** (`R7-B01`) Six modules of 40 to 90 lines are better than one file of 340, because each
module is a bucket a reader can put a group of functions into. Do not wait for a second program to
use the code.

**There is no fixed split axis.** (`R7-B02`) Cut by technical role when the program has one of
everything. Cut by subject when it has several vendors, several formats, or several sites. Apply the
measure directly. Cut on the axis the expected changes land in more cleanly.

**Naming a concept and crossing a boundary are two tests, and they can disagree.** (`R7-B04`,
`R8-D39`) A helper that leaves the package must be findable by someone who did not write the helper,
which forces the helper to name a concept. A checksum earns `checksum.py`. A byte formatter and a
batcher that never leave may share one module. But a version comparator can be a clean concept that
only one module imports, and that doesn't cross a boundary. When the two tests disagree, the rules
don't settle an order between them. Treat the case as a question for review.

**Shared code inside one system must start as one `common.py`, scoped to that system's directory.**
(`R7-A05-growth`) Split it when it grows: definitions first, then implementation. This must never be
a project-wide `utils.py`.

## Package surface

**Prefix every internal module-level name with an underscore:** functions, constants, classes, and
type aliases. (`R7-B08`, `R7-B08-scope`) A module filename must not take one.

Decide by the callers the name has now. The callers you expect don't count. **A name that only this
module calls today must take the underscore.** When a later change uses it elsewhere, drop the
underscore in that change. A module that code can't import doesn't have a public surface to mark. So
the rule doesn't reach `__main__.py`, and the names of `__main__.py` must stay bare.

**Declare a package's exports with `__all__`.** (`R7-B05`) A library's `__init__.py` must be a
re-export façade with `__all__`, and must not have state or constants. An application package's
`__init__.py` must be empty.

**`main` must be in `__main__.py`.** (`R7-B09`) Users type `python3 -m collector` and never see the
dunder. Split the workflow out only when `main` grows long.

**The docstring of `__main__.py` must have the purpose of the program and the usage example
(NAR009).** A docstring is about the file of the docstring alone, so the modules must not be in the
docstring of `__main__.py`. (`R9-02`, `R15-no-module-map`)

**`main()`-first generalises to a library.** (`R7-E05`) The public entry must take the position of
`main()`, the other functions must follow by **File layout**, and the types must be last under the
divider. The entry must not replace the module docstring.

## Classes, Protocols, and bundles

**Give values that could differ between instances a class.** (`R7-C01-C02-revised`) Two connections
can coexist, so a store is a class (`R7-C02`). A frame format is the same everywhere, so the parser
is a module. The test is neither lifetime ownership nor shared state, because shared state would
make every file a class.

`SKILL.md` governs when a `Protocol` is earned, and that is a different question from this one. Give
a seam a `Protocol` once the seam has more than one real implementation. Give a thing a class once
two of that thing can exist at once. One object, one implementation, and a class is the right
answer.

**One coordinator must call the stages in turn.** (`R7-C03`) When code doesn't reuse a stage alone,
the stage must not call the next stage. One function must call them in turn, with intermediates in
the function's local variables.

**A pure core earns its place by the number of decisions in the core.** (`R7-C06`, `R7-C07`) Four
routing rules and three effects earn one. Compute a plan, then apply the plan. One f-string does
not. Build the line where you emit it.

**Every case of a closed set must be in one module, in an exhaustive `match`.** (`R7-A06`) A decorator that registers
each handler at import inverts the import arrows and puts the dispatch table beyond the type checker's reach. Adding a
member must fail the type check. A failure at runtime is too late.

**Centralise a type before anything shares the type. Do not generalise behaviour before you need
it.**
(`R7-B07-preemption`) Moving a type later is a mechanical edit that a type checker verifies.
Removing a wrongly general dispatch is not. This is a deliberate asymmetry.

## Resources, state, and config

**A resource must be opened at the scope whose lifetime the resource matches**, and the open must be
at the top of that scope, where the reader finds the open. (`R7-A03`)

**Idle time is not the variable. What the handle costs on the far side is.** (`R7-A03-idle`) A local
file handle is free to hold open. A network connection, a device socket or a licensed SDK seat has a
timeout, a limit, or a seat count, and an idle hold can fail with no sign in the program.

**You may use a module-level singleton for anything never closed.** (`R7-E01`) A logger may be a
global. A connection must not be. An operator-tunable default must not be either. It must be in the
config file.

**One program-scoped config object must reach every module.** (`R7-E03`) Per-module slices make
consumers re-derive a local version, and each version is new surface. There must be one config for
the whole program. Unlike every other bundle, the config must not get a wrapping class with
behaviour.

**The config object must be a module-level singleton.** Don't pass the config object as a parameter.
(`R8-D09-resolved`) Parse the config once at import into a frozen record and import that name where
that name is needed. A frozen config isn't closed, so the singleton rule above already allows a
frozen config. Not allowed under that rule: a *hardcoded default* invented in a module. A default
must be in the config file. The singleton must be **assigned once and never rebound.** A function
that reassigns it mutates module state and owes a `global`, and fails `NAR001`.

**Leaf modules should import the constants they need**, when those constants exist at import time.
(`R7-A07`) Thread the config object instead when the program resolves the config object at run time.
*The tools don't check this, and both forms work.*

**Pass a flag no further down than the function that branches on the flag.** (`R7-C04`) A flag may
go further inside a named config.

**Put the clock inside the function that reads the clock.** (`R7-E04`) Test through the real clock
and assert on ordering and bounds. Don't assert on an instant. Inject it only for a measured speedup
on a hot loop. Then justify it.

## Third-party code

Two steps, often mistaken for one.

**Take the dependency when it is simpler at the call site.** (`R7-D02`) **The dependency must be
simpler there.** `json`, `struct`, `sqlite3`, `pathlib`, and `dataclasses` already read well, and a
package doesn't improve on them. When ergonomics are equal, use the standard library, because the
standard library is free to install. (`R7-D02-stdlib`)

**Then contain it.** (`R7-D03`, `R7-D01`) Only one module may import the library. Everything
downstream must get a domain type.

**Contain handles, and let values cross.** (`R7-D01-D03-containment`) **A handle is a thing that
must be closed:** a connection, a client, a socket, an open file. (`R7-D01-D03-handle`) `datetime`,
`Decimal`, and an array may cross freely, because a wrapper adds only a conversion at every
boundary.

**Depend rather than vendor or reimplement**, weighted by adoption: downloads, age, dependents.
(`R7-D05`, `R7-D05-trust`) Reimplement when you must change the thing wholesale. Vendor only when
one frozen version fits with no changes. *A package can be popular and bad, and no adoption number
measures that.*

**A pin is a property of the deployment, never of the library.** (`R7-D06`) A library must have a
version floor. The repository must pin the exact set in one lock file. A library that pins exact
makes its constraint everyone's.

## Services, libraries, and monorepos

**One shared logger from one logs module.** (`R7-E02`) A shared logger makes `record.name` constant,
so the formatter must emit `module`, `lineno`, and `funcName` to locate the record instead.
(`R7-E02-fields`)

**Shared code must go in the shared library**, even when one program used the code first. (`R7-E06`)

**The source must push and the service must follow**, when the source can push. (`R7-E07`) A poll loop is the fallback.
This was decided for instruments on a socket, and it extends to any source with notifications, such as a queue, a
filesystem watch, or a webhook. It does **not** reach a source that can only be asked, such as an HTTP endpoint you do
not control. There, polling is the shape and not a defeat.

When a program doesn't run in rounds, the program doesn't have a natural batch, so the reporting
unit must be a **time window**. `Q24` then aggregates over a window rather than over a batch.

## Where degrade-and-report splits

**The module doing the work must collect per-item failures, and the module above must log the
aggregate.** (`Q24`, `R7-A08`) The rule is in `SKILL.md`. This is the only thing a module boundary
adds to the rule. Real dependencies in tests (`R2-02`, `R7-C08`) don't need an adjustment at module
scale.

## Comments

Comment rules are in `SKILL.md`, **Comments**, including the ban on decision citations
(`NAR012`).

A program may contain the name of a rule that the program **implements**. `checks.py` has the
comment `names bound in the function are locals, covered by NAR006`, where `NAR006` is an identifier
of `checks.py` itself. A name from the same program is not a citation.

## Other lessons

**Name the value of the last return.** (`R7-return-naming`) At the end of a long function, the name of
the returned value is enough, and the reader does not scroll to the signature. Early returns and
guard exits are exempt, because a name on those produces near-identical pairs and creates the rote
diffing banned by `R2b-P0`. `RET504` stays disabled, so this form is legal. *The rule doesn't have a size threshold. Apply it where the signature is off the screen.*

**Order module constants by who changes the value.** (`R7-A05-ordering`) Operator-tunable first,
developer-only bindings last. Where execution order forces a constant later in the block, keep the
constant in the block rather than at the head of the block. Do not contort around it (`R4-03`).

**Take `ruff format`'s signature indentation.** (`R7-indent`, `R7-indent-resolved`) PEP 8 allows a
hanging double indent, and the indent reads better. `ruff format` rewrites the indent, and doesn't have a
setting to turn the rewrite off. Accept the constraint rather than work around it.

## Rules without a check

Stated plainly, as `SKILL.md` does for constant placement.

- **Dependency direction.** There isn't a layer table or a directory rule. (`R7-A05-levels`)
- **Where a fact belongs.** Ownership is a judgement about meaning. (`R7-A05-property`)
- **Split axis, and whether a concern is coherent.** (`R7-B02`, `R7-B01-B03-criterion`)
- **Whether a bundle is a real thing.** (`R7-C05-naming`)

Four more are checkable in principle and **the tools don't have a checker for them**, so they are review
judgement too: import cycles, a cross-module import of an underscore-prefixed name, an `__all__`
with an undefined name, and a handle type in a signature outside the handle type's owning module.
