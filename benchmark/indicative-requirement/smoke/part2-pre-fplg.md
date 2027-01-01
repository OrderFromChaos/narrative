# Narrative Python architecture

`SKILL.md` applies to one file. This document applies to several.

Open this document when the program spans more than one module, or imports a third-party package.
Skip this document for a single-file program. The rules here don't apply to one file, and an agent
that loads the rules spends context on them.

The reason for each rule is in the rule's text. The ids are provenance and resolve in
`benchmark/decisions.jsonl` in the source repository. That repository doesn't ship with the skill. A rule that
the tools can't check is marked as such.

## The measure

**Name the change before you make it. The name must be enough for you to know the one file to
open.** (`R7-M01`)

Say what the change is in the words a colleague would use:

- "the vendor revised the frame format"
- "the retention window moved to 90 days"
- "we added a third lockfile format"

A design passes when each of those changes has exactly one file to open, and when the person making
the change knows which file before they read the program. A design fails when the answer is "it
depends" or "three places".

**Measure how much the person making an edit must know.** The number of files the edit touches isn't the
measure.
(`R7-A05-measure`)

An edit can touch the same number of files in two designs, and the person making the edit must know
more in one design than in the other. In the first design, the person writes a wire format and
magic bytes into the entry point. In the second design, the person writes a module name twice. A
reviewer of the second diff doesn't need to know what the device is.

**The costs of a design have this order from the highest cost to the lowest** (`R7-M02`):

1. a parameter threaded through functions that don't use it
2. one more file
3. one more named type. A named type is free when the field belongs to the thing the field is about

Spend a named type or a file to delete a threaded parameter. Don't thread a parameter to save a
named type or a file.

## Fact placement

**Ask whose property the fact is, and put the fact in that thing's module.** (`R7-A05-property`)

A per-vendor retry cap is a property of the vendor's networking stack, so the retry cap belongs in
the vendor's module. Keep the retry cap out of a generic backoff module. A retention window is a
property of the data, and the window doesn't belong in the scheduler that runs the cleanup. These
questions look unrelated, and the answer to each question is in this rule:

- **Don't make a caller pass what the callee can compute from the callee's arguments and imports.**
  (`R7-A01-revised`) A store module may import a config module, so that a caller doesn't have to pass
  the store module a lookup. **This rule outranks the rule of dependency direction.** The two rules
  collide often.

- **An exception type belongs in the shared vocabulary, even when one module raises the
  exception.** (`R7-A04-revised`) Any module may catch the exception, so the exception type doesn't
  belong to one module. An exception type in the module that raises the exception leads to a
  circular import.

- **Centralise a type once the type is in a signature.** (`R7-B07`, `R7-B07-bound`) A shape built and
  consumed inside one function is a step, and doesn't get a type. The three values that
  `struct.unpack()` returns stay unnamed.

  **A type in a signature that other modules use goes in the shared vocabulary**, even when only
  one other module reads the type. (`R8-D19-resolved`) A config record built in one module and read
  in three modules crosses a module boundary. A round report built in one module and returned to the
  entry point crosses a module boundary. The modules then have functions and constants, and the
  shared vocabulary has each type passed between the modules. A module of types alone **doesn't take
  a `### vocabulary` divider**, because the divider separates types from the code above them, and
  that module has only types.

- **A log field set belongs to the module that emits the record.** Keep the set out of the formatter. A flat shared list
  is fine while one module produces the records, and is a smell once two producers need different
  keys. (`R7-E02-fields`)

- **Write a function for a one-line body when the expression encodes a domain decision.** Inline
  the expression when the expression is a plain operation of the language or the standard library.
  (`R9-12`)

  ```python
  # No. A dict lookup with a default is not a concept.
  def canonicaliseRegion(region: RegionName, reconcile_rules: ReconcileRules) -> RegionName:
      return reconcile_rules.region_aliases.get(region, region)

  # Yes. The pattern and fold are the PEP 503 rule. A reader learns that from the name.
  def normalizeName(name: PackageName) -> PackageName:
      return _NAME_SEPARATORS.sub('-', name.strip().lower())
  ```

  These two examples show the boundary, because the examples differ in one condition:

  ```python
  sorted(path for path in directory.iterdir() if path.is_file())                    # inline it
  sorted(path for path in directory.iterdir() if path.is_file() and isReport(path))  # name it
  ```

  The first expression has calls of `sorted()` and of two `Path` methods. The second expression
  calls `isReport()` too, and `isReport()` is a concept from the problem. A reader learns from the
  name of the whole expression that the two conditions belong together.

  This rule is a judgement, and the tools don't check the rule. In eight packages, seven functions
  forwarded to a single expression, and one of the seven was a defect, so a mechanical threshold
  would have six false positives in seven.

**Two participants that must agree on a byte layout share one module, and that module is beside the
two participants.** (`R7-A05`) A
copy on each side is the worst option, because drift between copies is a bug that a type
checker or a linter doesn't report.

## Which module imports which

**There isn't a layer table or a directory rule. A reviewer judges the direction of each import, and
the tools don't check the direction.**
(`R7-A05-levels`)

`io/reader.py` importing `io/checksum.py` is correct, because a checksum is below a reader whatever
the directory layout. Directory depth isn't the level of a module. A declared layer order fails,
because layers inferred from current imports make each existing import legal by construction.

**A cycle is a wrong cut, and the fix is a new cut.** (`R7-A02`) Break the cycle with a shared
vocabulary module. Don't use `if TYPE_CHECKING`. `if TYPE_CHECKING` is cheap only because the
future import is mandatory. Don't replace the shared type with primitives. **When a callee takes
primitives, each caller has to destructure the shared type.**

**Call a first-party module by name.** Write `from collector import store`, then
`store.insertReading()`. (`R7-B06`) Import a class by name, and call a function through the
function's module (`R3a-08`).

**The qualifier isn't part of the function name.** `store.insertReading()` reads well because
`insertReading()` reads well without the qualifier. Behind a module qualifier, a shorter and vaguer function
name looks fine. That name breaks `SKILL.md`'s naming rules. The name must make sense to a reader who has never
opened the module. The import also binds the name `store` at module scope, so give a local of type
`Store` another name, such as `results_store: Store`. (`R9-03`, `R8-B06-Q11`)

## Where cuts go

**Give a coherent concern a module. Line count isn't the criterion.** Give a 28-line concern a
separate file, and split a 340-line file with six concerns into six files.
(`R7-B01-B03-criterion`)

**The test is whether you can name the concern without saying "and".** (`R8-D12-resolved`) `retention.py` is
retention. `store.py` is storage. When `protocol.py` also has `crc32Of()`, the concern is "the wire
format **and** checksums", so move `crc32Of()` to a separate module. This test is the naming test
of a bundle (`R7-C05-naming`) at the level of a module. A group described only with "and" is two
groups.

**Split a file with several concerns.** (`R7-B01`) Six modules of 40 to 90 lines are better than one file of 340, because each
module is a bucket a reader can put a group of functions into. Don't wait for a second program to
use the code.

**There isn't a fixed split axis.** (`R7-B02`) Cut by technical role when the program has one of
everything. Cut by subject when the program has several vendors, several formats, or several sites. Apply the
measure directly. Cut on the axis where more of the expected changes have one file to open.

**Naming a concept and crossing a boundary are two tests, and they can disagree.** (`R7-B04`,
`R8-D39`) A helper that leaves the package must be findable by someone who didn't write the helper.
So give the helper's module the name of a concept. Put a checksum in `checksum.py`. A byte
formatter and a batcher that don't leave the package can share one module. But a version comparator
can be a concept that only one module imports, and the comparator then doesn't cross a boundary.
When the two tests disagree, the rules don't have an order for the two tests. Treat the case as a
question for review.

**Shared code inside one system starts as one `common.py` in that system's directory.**
(`R7-A05-growth`) Split `common.py` when `common.py` grows. Split out the definitions first, then
the implementation. Don't make `common.py` a project-wide `utils.py`.

## Package surface

**Prefix each internal module-level name with an underscore.** The rule covers functions,
constants, classes, and type aliases. (`R7-B08`, `R7-B08-scope`) A module filename doesn't take an
underscore.

Decide by the callers the name has now. The callers you expect don't count. **A name that only this
module calls today takes the underscore.** When a later change uses the name elsewhere, drop the
underscore in that change. A module that code can't import doesn't have a public
surface to mark. So the rule doesn't apply to `__main__.py`, and the names of `__main__.py` don't
take the underscore.

**`__all__` declares a package's exports.** (`R7-B05`) A library's `__init__.py` is a re-export façade
with `__all__`, and doesn't have state or constants. An application package's `__init__.py` is empty.

**`main()` is in `__main__.py`.** (`R7-B09`) Users type `python3 -m collector` and don't see the
name `__main__.py`. Split the workflow out only when `main()` grows long.

**The docstring of `__main__.py` has the purpose of the program and the usage example (NAR009).** A docstring is about
the file of the docstring alone, so the modules aren't in the docstring of `__main__.py`. (`R9-02`,
`R15-no-module-map`)

**`main()`-first generalises to a library.** (`R7-E05`) The public entry takes the position of `main()`, the other
functions follow by **File layout**, and the types are last under the divider. The entry doesn't replace the module
docstring.

## Classes, Protocols, and bundles

**Write a class for values that could differ between instances.** (`R7-C01-C02-revised`) Two
connections can coexist, so a store is a class (`R7-C02`). A frame format is the same everywhere, so
the parser is a module. The test is neither lifetime ownership nor shared state, because shared
state would make each file a class.

The rule for when to write a `Protocol` is in `SKILL.md`, and the question of a `Protocol` is
different from the question of a class. Write a `Protocol` for a seam once the seam has more than
one real implementation. Write a class for a thing once two of that thing can exist at once. When
the program has one object and one implementation, a class is the right answer.

**One coordinator calls the stages in turn.** (`R7-C03`) When code doesn't reuse a stage alone,
the stage doesn't call the next stage. One function calls the stages in turn, and the intermediate
values are in the function's local variables.

**Judge a pure core by the number of decisions in the core.** (`R7-C06`, `R7-C07`) Four
routing rules and three effects are enough for a pure core. Compute a plan, then apply the plan.
One f-string isn't enough. Build the line where you emit it.

**Put each case of a closed set in an exhaustive `match` of one module.** (`R7-A06`) A decorator
that registers each handler at import reverses the direction of the imports, and the type checker
can't check the dispatch table. Adding a member must fail the type check. A failure at runtime is too late.

**Centralise a type before a second module uses the type. Don't generalise behaviour before you
need it.**
(`R7-B07-preemption`) Moving a type later is a mechanical edit that a type checker verifies.
Removing a wrongly general dispatch isn't mechanical.

## Resources, state, and config

**Open a resource at the top of the scope whose lifetime the resource matches.** (`R7-A03`)

**Decide whether to keep an idle handle open by the cost of the open handle on the far side. The
length of the idle time isn't the test.** (`R7-A03-idle`) Keeping a local file handle open is free.
A network connection, a device socket, or a licensed SDK seat has a timeout, a limit, or a seat
count, and an idle handle can fail without a sign in the program.

**A module-level singleton is fine for an object that is never closed.** (`R7-E01`) A logger is a
module-level singleton. A connection isn't. An operator-tunable default isn't either. An
operator-tunable default belongs in the config file.

**The modules of a program share one program-scoped config object.** (`R7-E03`) Per-module slices make
consumers re-derive a local version, and each version is new surface. Unlike other bundles, the
config doesn't get a wrapping class with behaviour.

**The config object is a module-level singleton.** Don't pass the config object as a parameter.
(`R8-D09-resolved`) Parse the config once at import into a frozen record, and import the record
in each module that uses the config. A frozen config isn't closed, so the singleton rule above already allows a
frozen config. The singleton rule doesn't allow a *hardcoded default* invented in a module.
The singleton is **assigned once and never rebound.** A function that reassigns the singleton
mutates module state, needs a `global` statement, and fails `NAR001`.

**Leaf modules import the constants they need**, when those constants exist at import time.
(`R7-A07`) Thread the config object instead when the program resolves the config object at run
time. *The tools don't check this rule, and both forms work.*

**Pass a flag no further down than the function that branches on the flag.** (`R7-C04`) A flag may
go further inside a named config.

**The clock goes inside the function that reads the clock.** (`R7-E04`) Test through the real clock
and assert on ordering and bounds. Don't assert on an instant. Inject the clock only for a measured speedup on a hot
loop. Then justify the injection.

## Third-party code

Take these two steps for a third-party package. The two steps are often mistaken for one step.

**Take the dependency when it is simpler at the call site.** (`R7-D02`) Call sites of `json`,
`struct`, `sqlite3`, `pathlib`, and `dataclasses` are simple, and a package doesn't make the call
sites simpler. When ergonomics are equal, use the standard library, because the
standard library is free to install. (`R7-D02-stdlib`)

**Then contain the dependency.** (`R7-D03`, `R7-D01`) One module imports the dependency. Each
module downstream gets a domain type.

**Contain handles, and let values cross.** (`R7-D01-D03-containment`) **A handle is a thing that
must be closed**, such as a connection, a client, a socket, or an open file. (`R7-D01-D03-handle`) `datetime`,
`Decimal`, and an array cross freely, because a wrapper adds only a conversion at each boundary.

**Depend rather than vendor or reimplement.** Weigh the choice by the adoption of the package. The
adoption numbers are downloads, age, and dependents.
(`R7-D05`, `R7-D05-trust`) Reimplement when you must change the package wholesale. Vendor only when
one frozen version fits without changes. *A package can be popular and bad, and the adoption
numbers aren't a measure of the quality of the package.*

**A pin is a property of the deployment.** (`R7-D06`) A library has a version
floor. The repository pins the exact set of versions in one lock file. When a library pins an exact
version, each program that depends on the library has the same constraint.

## Services, libraries, and monorepos

**Use one shared logger from one logs module.** (`R7-E02`) A shared logger makes `record.name` constant,
so the formatter emits `module`, `lineno`, and `funcName` to locate the record instead.
(`R7-E02-fields`)

**Shared code goes in the shared library**, even when one program used the code first. (`R7-E06`)

**The source pushes and the service follows**, when the source can push. (`R7-E07`) A poll loop
is the fallback. The rule covers any source with notifications, such as an instrument on a socket,
a queue, a filesystem watch, or a webhook. The rule **doesn't** cover a
source that can only be asked, such as an HTTP endpoint you don't control. Polling is the design
for such a source.

When a program doesn't run in rounds, the program doesn't have a natural batch, so the reporting unit
becomes a **time window**. The module above then logs the aggregate of each time window rather than
of each batch (`Q24`).

## Where degrade-and-report splits

**The module doing the work collects per-item failures, and the module above logs the aggregate.**
(`Q24`, `R7-A08`) The degrade-and-report rule is in `SKILL.md`. The split between the two modules
is the only thing that a module boundary adds to the rule. The rule of real dependencies in tests
(`R2-02`, `R7-C08`) is the same at module scale.

## Comments

Comment rules are in `SKILL.md`, **Comments**, including the ban on decision citations
(`NAR012`).

A program may have the name of a rule that the program **implements**. `checks.py` has the
comment `names bound in the function are locals, covered by NAR006`. `NAR006` is an identifier
of `checks.py`. A name from the same program isn't a citation.

## Other lessons

**Name the value of the last return.** (`R7-return-naming`) At the end of a long function, the
reader learns from the name of the returned value what the function returns, and doesn't scroll to
the signature. Early returns and guard exits are exempt, because a name on an early return or a
guard exit produces near-identical pairs, and the reader has to diff the pairs by rote
(`R2b-P0`). `RET504` stays disabled, so this form is legal. *The rule doesn't have a size threshold. Apply the rule where the signature is off the screen.*

**Order module constants by who changes the value.** (`R7-A05-ordering`) Put operator-tunable
constants first, and developer-only bindings last. When execution order requires a constant later
in the block, put the constant later in the block. Don't restructure the code to keep the constant
first (`R4-03`).

**Take `ruff format`'s signature indentation.** (`R7-indent`, `R7-indent-resolved`) PEP 8 allows a
hanging double indent, and the indent reads better. `ruff format` rewrites the indent, and doesn't have a
setting to turn the rewrite off. Accept the constraint rather than work around it.

## Rules without a check

A reviewer judges each of these rules:

- **Dependency direction.** There isn't a layer table or a directory rule. (`R7-A05-levels`)
- **Where a fact belongs.** Ownership is a judgement about meaning. (`R7-A05-property`)
- **Split axis, and whether a concern is coherent.** (`R7-B02`, `R7-B01-B03-criterion`)
- **Whether a bundle is a real thing.** (`R7-C05-naming`)

A tool could check four more rules, and **the tools don't have a checker for them**. A reviewer
judges these four rules too:

- import cycles
- a cross-module import of an underscore-prefixed name
- an `__all__` with an undefined name
- a handle type in a signature outside the handle type's owning module
