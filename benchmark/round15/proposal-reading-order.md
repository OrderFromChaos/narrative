# Reading order

You decided on 2026-11-30 to retire the module map in the docstring of `__main__.py`, and to limit the first-call order
of the functions of a file to a new file and a rewrite. A new function in another change goes below a caller. In your
words, the order is `reasonable to do ... for fresh files, fresh functions, and completely transformative refactors, but
not for most changes`, because the order `leads to useless movement diffs when the call sequencing changes`. I recommend
the wordings below.

## Wordings

**Python file layout** in `lang/python/rules/file-layout.md`. The bullet of `R2-10` and `R3a-03` becomes two bullets:

> - **Write a new file and a rewrite of a file in first-call order.** A caller goes above the callees. A rewrite is a
>   refactor that changes most of the functions of a file. In another change, put a new function below a function that
>   calls the new function, and don't move a function only to change the order. (R2-10, R15-order-scope)
> - **Code at module level runs at import, so the code calls or subclasses only a name defined above the code.** Check
>   for a constant whose value is an Enum member or a class. An annotation is safe, because the future import makes
>   the annotation lazy. (R3a-03)

The next bullet opens with `That is an **ordering** rule`, and `That` stands for the bullet of `R2-10`. The bullet
becomes:

> - **A constant whose value is an Enum member is legal in `### vocabulary` right after the Enum**, and nowhere else at
>   module level. Don't contort the code around the rule. (R4-03)

**Python architecture** in `lang/python/architecture.md`. The paragraphs of `R7-A05-entry`, `R7-B01-map` and the
exception to `R9-02` become one paragraph:

> **The docstring of `__main__.py` has the purpose of the program and the usage example (NAR009).** A docstring is about
> the file of the docstring alone, so the modules aren't in the docstring of `__main__.py`. (R9-02,
> R15-no-module-map)

In `lang/python/architecture.md` and `lang/java/architecture.md`, the paragraph of `R7-E05` has `callees follow in
first-call order` without the limit to new code. The paragraph becomes:

> **`main()`-first generalises to a library.** (`R7-E05`) The public entry takes the position of `main()`, the other
> functions follow by **File layout**, and the types are last.

**Java class layout** in `lang/java/rules/class-layout.md`. The bullet of `Caller before callee` becomes:

> - **Write a new class and a rewrite of a class in first-call order.** A method goes below the first method that calls
>   the method. The entry point of the class is first: the public API, or the lifecycle handler. Nested types are last.
>   In another change, put a new method below a method that calls the new method, and don't move a method only to
>   change the order. `NAR101` flags a new method without a caller above the method. (J1-P02, Q10, R2-10,
>   R15-order-scope)

**The Java check.** `javachecks.py` keeps a `NAR101` finding for `--since` only when the diff changes the first line of
the method, so `NAR101` doesn't flag an old method that the diff leaves alone. I don't change the check. A change of the
signature of an old method is a change of the first line, and gets the finding too. In `lang/java/architecture.md`, the
paragraph of `J1-A03` loses the id `R7-A05-entry`.

## Weaknesses

- **A reader of a package doesn't get a map.** In `__main__.py`, a reader gets the purpose and the usage, and gets the
  modules from the file list of the package.
- **The line between a rewrite and another change is a judgement.** An agent that calls a refactor of a third of the
  functions a rewrite moves functions, and the diff has the moves that the rule is against.
- **The order of an existing file drifts.** A new function goes below the first caller, and an edit that changes the
  calls doesn't move a function. After many edits, the order of a file differs from first-call order.
- **The retirement of the order for every change is the alternative.** The diffs then don't have moves for the order,
  and a new file doesn't get the order either.

---

## Evidence

In the loom runs of 2026-11-30, the subagents of `keep-bar` cut the module map of `loom/__main__.py` with the reason
`About other modules, goes stale unchecked`. The cut is against `R7-B01-map`. The subagents of `dead-code` kept the
module map, and added the missing module `cadence` to the map. The hand-guided end state of loom has the map.
