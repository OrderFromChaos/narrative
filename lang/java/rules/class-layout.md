## Class layout

```java
package com.example.planner.data;

import java.nio.file.Path;                           // import order and groups are a spotless setting
import java.util.List;

/** Reads machine plans from the files in {@code config/planner/}. */
public final class PlanFiles {

    public static final String PLAN_SUFFIX = ".plan";   // constants first, grouped BY CONCERN
    public static final int MAX_PLANS = 64;

    private final Path planDir;                       // fields, then constructors

    public PlanFiles(Path planDir) {
        this.planDir = planDir;
    }

    public List<Plan> readAll() throws PlanException {  // public methods next
        ...                                           // callees in first-call order
    }

    private Plan readOne(Path planPath) throws PlanException { ... }

    public record Plan(String name, int machineCount) {}  // nested types LAST
}
```

- **Write a new class in first-call order:** (J1-P02, Q10, R2-10, R15-order-scope)
  - the public methods or the lifecycle handler right after the constructors
  - each other method below the first method that calls the method
  - nested types last

  When a change replaces most methods of a class, put the whole class in this order. When a change adds a method to an
  existing class, put the method below the first caller of the method. Don't move a method only to change the order.
  `NAR101` flags a method above the first caller of the method in the class.

- Group the constants by concern: put together the constants that a developer would look for at the same moment.
  Don't put a blank line between the groups or inside a group. (R3a-16, R3a-15)

- Spotless breaks lines at 120 columns and puts each call of a chain after the first on a separate line. Keep the line
  breaks that spotless makes. (J1-D01)

- **Re-wrap with `verify.py`.** Spotless splits a comment line over 120 columns and doesn't join short lines, so a
  comment can have short lines after an edit: `The product is` / `a` / `float, …`. Before Gradle runs, `verify.py`
  re-wraps each javadoc paragraph and each whole-line `//` comment to 120 columns, so spotless doesn't split a line.
  With `verify.py --no-fix`, `NAR125` flags each paragraph that `javachecks.py --rewrap` would change.
  `verify.py FILE --prose-only` re-wraps the paragraphs of FILE. (R11-rewrap-fill)

- Separate logically self-contained blocks inside a method with **one blank line**. Short guards written as a group must
  stay grouped. (R3a-01)

  No check of `verify.py` tests blank lines. Place a blank line by these rules: (`R8-NAR008`, `R8-NAR008-rule`)

  - Don't put a blank line in a body of **8 lines or fewer**.
  - In a longer body, put a blank line only where one step ends and the next step starts.
  - Apply these rules inside a nested block too.
  - Don't put a blank line between **a multi-line statement and the statement that uses the result**, such as a
    builder chain and the `return` of the chain.
  - Put a blank line before a `return` that doesn't return the value of the step above the `return`.

- When a guard logs before it throws, move the log call into a `reject*()` helper that logs and returns the exception.
  Each guard is then two lines: `throw rejectLine(rawLine, "no machine count");` (R4-05)

- **Treat more than 3 parameters as a question for review.** `verify.py` lists each method and constructor with more
  than 3 parameters (`NAR131`). For each entry, decide whether some of the parameters are a group of values that callers
  always pass together, or whether all of them are the real inputs of the method. Make such a group a parameter record,
  or a builder where Lombok is present (`@Builder(toBuilder = true)`). Keep real inputs as parameters, and don't move
  them into a factory that returns a lambda. `NAR102` flags a call with two or more `null` arguments. Replace a `null`
  for a skipped argument with a builder or a parameter record. (J1-P03-revised, R2b-B1, R5-06)

- **Don't join user-facing text with `+`.** In other code, join a long one-line string with `+`, and use a text block
  for multi-line data only. (J1-P04, Q03)
