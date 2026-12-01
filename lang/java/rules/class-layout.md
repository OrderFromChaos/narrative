## Class layout

```java
package com.example.planner.data;

import java.nio.file.Path;                           // import order and groups are a spotless setting
import java.util.List;

/** Read plan files from the config directory of the mod. */
public final class PlanFiles {

    public static final String PLAN_SUFFIX = ".plan";   // constants first, grouped BY CONCERN
    public static final int MAX_PLANS = 64;

    private final Path planDir;                       // the fields and then the constructors follow

    public PlanFiles(Path planDir) {
        this.planDir = planDir;
    }

    public List<Plan> readAll() throws PlanException {  // the entry point comes next
        ...                                           // callees follow in first-call order
    }

    private Plan readOne(Path planPath) throws PlanException { ... }

    /** One plan file, parsed. */
    public record Plan(String name, int machineCount) {}  // nested types go LAST
}
```

- **Write a new class and a rewrite of a class in first-call order.** A method goes below the first method that calls
  the method. The entry point of the class is first: the public API, or the lifecycle handler. Nested types are last.
  In another change, put a new method below a method that calls the new method, and don't move a method only to
  change the order. `NAR101` flags a new method without a caller above the method. (J1-P02, Q10, R2-10,
  R15-order-scope)

- Order constants by concern. Constants a developer would look for at the same moment go together.
  No blank lines inside the block. (R3a-16, R3a-15)

- Layout is a spotless setting. Lines are broken at 120 columns by the GTNH Eclipse formatter, with
  each call of a chain after the first on a separate line. Do not fight it. (J1-D01)

- **Re-wrap with `verify.py`.** Spotless splits a comment line over 120 columns but never joins
  short lines, so after an edit the line breaks of the first draft remain: `The product is` / `a` /
  `float, …`. Before Gradle runs, `verify.py` fills each paragraph of the javadoc and the whole-line
  `//` comments up to column 120 of the line, so spotless doesn't split a line. When `--no-fix` is
  given, `NAR125` flags each paragraph that the re-wrap would change, and `javachecks.py --rewrap` on the file
  re-wraps each such paragraph. (R11-rewrap-fill)

- Separate logically self-contained blocks inside a method with **one blank line**. That is its only
  meaning here. Short guards written as a group stay grouped. (R3a-01)

  **The tools don't check this.** Place a blank line by these five rules: (`R8-NAR008`, `R8-NAR008-rule`)

  - a body of **8 lines or under doesn't take an internal blank**
  - blanks **recur into nested blocks**, and one loop body can take four
  - **a multi-line statement and the statement that consumes the result are
    one step**, so a builder chain then the `return` of the chain stay adjacent
  - a blank precedes a `return` when the phase before the `return` is unrelated, and not when the
    returned value was just built
  - **length is not the trigger**, in either direction

- If a guard grows to three lines because it logs before throwing, move the log call into a
  `reject*()` helper that logs and returns the exception. The guards are two lines again and group:
  `throw rejectLine(raw_line, "no machine count");` (R4-05)

- **More than 3 parameters is a question for review.** `verify.py` lists each method and constructor
  with more than 3 parameters (`NAR131`). For each entry, ask whether the parameters are a group of
  values that belongs in a record or a builder, or the method's real inputs. Values that callers
  always pass together become a parameter record, or a builder where Lombok is present
  (`@Builder(toBuilder = true)`). Real inputs stay parameters. Don't move them into a factory that
  returns a lambda. An `@Override` has the signature of the platform and isn't on the list. `NAR102`
  flags a call with two or more `null` arguments, because a `null` for a skipped argument is
  replaced by a builder or a parameter record. (J1-P03-revised, R2b-B1, R5-06)

- **Long strings.** In user-facing text, never `+` (J1-P04). Outside it, `+` joins a long one-line
  string. A text block is for multi-line data only. The incidental indent of a text block is removed
  at compile time, but the value still depends on the position of the closing `"""`. (J1-P04, Q03)

