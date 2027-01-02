---
name: gtnh
description: Write or review Java in the Narrative house style for GTNH (GregTech New Horizons) Minecraft 1.7.10 mods, on Java 25 with jvmDowngrader, on jabel and on Java 8. Covers caller-before-callee order, records for data, an exhaustive switch with no default arm, checked exceptions at boundaries, localized user-facing text, no allocation per frame, the comment and javadoc rules of nar:core with their NLP checks, and a verified spotless/javac/Checkstyle/PMD toolchain with a --since mode for upstream PRs. Also multi-package architecture and optional-mod containment. Use for any Java written in or for a GTNH mod, when planning a change, and when reviewing a Java diff against this style. For Python files in the same repository, load nar:python too, or load nar:code in place of both. Always load nar:core with this skill: nar:core has the rules for comments, javadoc and error messages.
---
**Before you write or review anything, load `nar:core` and `nar:repo` with the Skill tool**, unless they are loaded
already. `nar:core` has:
- the rules for comments, javadoc, error messages, and pages
- the **Writing a comment** and **Prose review** procedures

`nar:repo` has the rules for which files and lines a change in a code repository may touch.

# Narrative Java

**Write code so that a reader spends effort on the design and none on comparing near-identical lines.** (R2b-P0)

Four near-identical lines that differ in one token make the reader compare them token by token, and a reader can
miss the difference in any comparison. When the code makes one parameterised call in place of the four lines, the
reader doesn't need to compare them.

These rules follow from the principle:
- DRY
- one name for each thing
- a consistent order
- no gratuitous variation

When two rules conflict, follow the rule that leaves fewer near-identical lines to compare.

**Prefer a form that javac and the IDE can follow, such as a type in place of a string key, even when a looser form is
more flexible.** (R3-P2-rank)

**Take these steps in order.** (R11-steps-summary) The details are in **Procedures**, the last section.
1. Load `nar:core` and this skill before you plan a change or start a review.
2. After your edits, run `verify.py` once for all edits since the last run. For a review without edits, run
   `verify.py` once on the files under review.
3. Open the output and the review lists of that run in full. Don't filter the output with `grep`, `head`, or `tail`.
   When the output is too long for the run's result, `verify.py` prints the path of `verify-output.txt`. Open the whole
   file. (R15-verify-output)
4. Fix each finding and answer each list entry of that run, then run `verify.py` once more.
5. In the report, give the number of entries that you answered in each list, such as `answered 212 of 212 entries`.

`architecture.md` has the rules between packages:
- which package may use which
- where a shared type belongs
- when to split a class
- how a mod contains an optional mod

Open `architecture.md` when the change spans more than one package or touches another mod. `tooling.md` has the job
of each tool, and each tool default that conflicts with a rule of this skill. Open `tooling.md` before you change a
config.

The reason for each rule is in the text of the rule, so follow the text and not the id after the rule. Each id is the
key of an entry in `tests/benchmark/decisions.jsonl` in `github.com/OrderFromChaos/narrative`. That repository doesn't
ship with the skill. **Each rule of this skill has an id or a check behind the rule.**
## Scope

narrative-gtnh checks GTNHGradle projects at three Java levels. `verify.py` reads the level from
`enableModernJavaSyntax` in `gradle.properties`, accepts the values that GTNHGradle accepts, and prints the level
on the `level` line of each run. (J1-levels)

| level | `enableModernJavaSyntax` | toolchain | syntax | library |
|---|---|---|---|---|
| Java 25 | `jvmDowngrader`, `modern` | 25 | Java 25 | Java 25, where the GTNHLib stubs of jvmDowngrader cover the API |
| jabel | `jabel`, `true` | 17 | Java 17, with `@Desugar` on a record, and no sealed types | Java 8, with `--release 8` |
| Java 8 | `false`, or no value | 8 | Java 8 | Java 8 |

`true` and `false` are case-insensitive. `verify.py` exits 2 on any other value, and on a
`forceToolchainVersion` other than `-1` or the toolchain of the level. javac runs on the toolchain of the level, so
a call to a method outside the class library of the level is a compile error. Checkstyle and PMD run on a JDK 25 at
every level.

- Don't use preview features.
- Name the Java version in the comment on a guard for a runtime newer than the runtime of the level:
  `// Thread.ofVirtual() needs Java 21`. (R10-version-guard)

### Rules by level

Each rule and check applies at each level, except the rules in this list. When an example of another rule is a
record, a `List.copyOf` call, or a `switch` expression, write the version of the code for the level from this
list.

- In a Java 25 build, write a record. In a jabel build, write a record with `@Desugar`
  (`com.github.bsideup.jabel.Desugar`). GTNH's fork of Jabel compiles a record for Java 8 only with `@Desugar`. In a
  Java 8 build, write a final class with:
  - private final fields
  - one constructor
  - a getter for each field, such as `getName()`
  - `equals()` and `hashCode()`, when code compares two instances

  `NAR108`, the check for an array component in a record, fires only on a record, so `NAR108` doesn't check the final
  class of a Java 8 build. (J1-P21-levels)
- In a jabel or Java 8 build, write Guava `ImmutableList.copyOf`, `ImmutableSet.copyOf`, or `ImmutableMap.copyOf` in
  place of `List.copyOf`, `Set.copyOf`, or `Map.copyOf`. (J1-P21-levels)
- For a `switch` over an enum in a Java 25 or jabel build, write a `switch` expression without a `default` arm. javac
  rejects a `switch` expression without a case for each constant at both levels. Java 8 doesn't have a `switch`
  expression. In a Java 8 build, write a mapping that is a property of the constant on the constant, as an abstract
  method or a constructor argument, which javac requires of each constant. When only one caller needs the mapping,
  write a `switch` statement with:
  - a case for each constant
  - no `default` arm
  - a throw after the switch

  `NAR107` flags a `default` arm at each level. (J1-P19-java8)
- Write a sealed type only in a Java 25 build, so the `sealed abstract class` exception of `NAR106` and the `NAR107`
  check of a `switch` over a sealed type apply only there. (J1-levels)
- Write a pattern in a `switch` or a record pattern only in a Java 25 build. In a jabel build, write an `instanceof`
  pattern in an `if` chain. In a Java 8 build, write `instanceof` and a cast. (J1-levels)
- Write `var`, a text block, and an `instanceof` pattern only in a Java 25 or jabel build. (J1-levels)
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
## Structure inside a method

- Return early from a method when a guard fails, and leave the rest of the method unnested. (Q06)

- **Write a skip guard as the negation of what a valid item is.**
  `if (!matchesName || Files.isSymbolicLink(path) || !Files.isRegularFile(path)) continue;` →
  `if (!(matchesName && Files.isRegularFile(path) && !Files.isSymbolicLink(path))) continue;`
  (R10-positive-guard)

- **When a stream lambda would have another stream inside the lambda, write a loop.** Write a loop in place of a
  stream in a per-frame or draw method too. `NAR103` flags a stream inside a stream lambda. (J1-P06, Q07)

- **Extract a block when you can foresee a second caller of the block, or a separate test of the block.** Don't take a
  name for the block as a reason to extract the block. Inline a one-line helper that has one caller. (R2-09, R2b-E1,
  R2b-E2)

- When an extracted method would have 5 or more parameters, the values lack an owner. Move the values to an owner, and
  don't leave the code inline. Use a **class** when the program can have two sets of the values at once, and a final
  utility class with a private constructor and static methods otherwise. Use a record only for a group of values without
  methods. When you can't find a general name for all the values, the values aren't a real group. Keep the values as
  separate parameters. (R7-C05-resolved, R7-C05-naming)

- **Merge copies of code that have drifted apart into one method, even when the merged method takes an extra parameter
  for the difference.** One method puts the difference in one place. (R2b-E4)

- In an expression with both `&&` and `||`, put each `&&` group in parentheses: `(a && b) || (c && d)` in place of
  `a && b || c && d`. `NAR123` flags the form without parentheses. (R2b-B4)
## Naming

- Use the standard Java case:
  - camelCase for methods, fields, locals, and parameters
  - PascalCase for types
  - UPPER_SNAKE for constants

  A local compile-time constant may be UPPER_SNAKE too (under **Constants**). `NAR130` checks the case with
  Checkstyle, and allows SRG and MCP names (`func_…`, `field_…`, `p_…`) in an override of a Minecraft method.
  (J1-P01)

- Spell names out. No `cfg`, `idx`, `tmp`. (Q11)

- **Start a method name with a verb. For a method that returns a value other than a boolean, make
  the object of the verb name the returned value:** `parsePlan`, `readManifest`,
  `computeDeletionCutoff`. `planFrom` and `cutoffFor` break the rule. Record accessors and
  `@Override` methods of the platform are exempt. (R9-03)

- **Write in the name of a static method what the method does, without help from the class name:**
  `Plans.parse` → `parsePlan`. Overload a method only for one operation over different argument types. Interface
  implementations are exempt. (J1-P07, R9-03, R7-B06)

  Where the clear name is longer, write the longer name.

- **Start the name of a boolean method, field, or local with a verb in the third person, so that the name reads as a
  claim that is true or false:** `isReady()`, `hasPower()`, `canExtract()`, `startsWith(prefix)`. (J1-F1) A name that
  starts with a verb passes this rule, such as `matches(pattern)`. When a field has an earlier state for a comparison
  with the state now, write the verb in the past tense.

  - `ready()` → `isReady()`
  - `isOpen`, set on the last tick and compared with `door.isOpen()` → `wasOpen`

- **Do not restate a domain type in a parameter name:** `RebinConfig rebinConfig` →
  `RebinConfig config`. (Q11)

- **When the type of a parameter is `Path`, `String`, `int`, `Object`, or another type that constrains only the
  shape of a value, name the thing in the parameter name:** `Path path` → `Path policyJsonPath`, and
  `String text` → `String manifestText`.

- **Give raw and parsed forms different names.** Prefix the raw form with `raw`: `String rawAt` from the file, `Instant
  at` once parsed. Don't name the raw value `at` beside the parsed value `parsed.at()`. (R10-raw-names)

- **No fully-qualified name in code.** Import the type. Call a static method through its class
  when the class name is part of the meaning: `Math.max`, `Objects.requireNonNull`.
  Static-import test assertions, and members used on most lines of a file. `NAR104` flags a
  qualified name outside the imports. Where two types with one simple name are used in one file,
  import the more frequent type, and write the full name of the other type. `NAR104` skips a qualified name that
  clashes with an import or with a type declared in the file. (J1-P08, R3a-08, J1-no-noqa)
## Constants

Name every magic number. (Q09) Then place it by this test:

> Could someone change this value safely knowing only what the program **does**, or would they need
> to understand how the method **works**?

- **Put an implementation detail inside the method.** Make a primitive or `String` constant a local
  `final`, in UPPER_SNAKE. It is a compile-time constant, so javac inlines the value at each use.
  Make an object constant, such as a `Pattern`, `private static final`, directly above the
  constant's only method. (J1-P09, R3a-12)
- **Make a value that players or pack makers tune a field of the Config class** (under
  **Configuration**). (J1-P09)
- Keep constants that a developer changes, and that are not implementation details, at the top of
  the class.

*The place of a constant is a review judgement, with no check in `verify.py`.*
## Types

- **No raw types.** Write `Object` for "any type", so that you can search for each use. `var` only where the type is
  written in the right-hand side: `var plans = new ArrayList<Plan>()`. `NAR121` reports the raw-type and unchecked
  warnings of javac. (J1-P10, R2-11)

- **Annotate the true requirement.** Declare each parameter with the narrowest interface that the method uses:
  - `Iterable`
  - `Collection`
  - `List`
  - `Map`

  Never `ArrayList` or `HashMap` in a signature. `SortedMap` where the order matters (under **GTNH**). `NAR140` flags a
  concrete collection type in a signature, a field, or a local. You may keep the types `EnumMap` and `EnumSet`: `new
  EnumMap<>(map)` and `EnumSet.copyOf(set)` throw on an empty argument of another type. (J1-P11, Q13, J1-F03)

- **Domain primitives.** A one-component record, `record ScanId(int value)`, at boundaries and in
  code that runs rarely, so a bare `int` is a type error. In per-frame code each wrapper is an
  allocation, so there use the name of the primitive as the type: `int scanId`. (J1-P12, Q15)

- **Mark a nullable value with `@Nullable`** from the annotation package of the project, such as `javax.annotation`
  (JSR-305), with `@ParametersAreNonnullByDefault` in each `package-info.java`. `Optional` only as a return type.
  (J1-P13, R9-01)

- **Make a path a `java.nio.file.Path` object**, never a `String` built with `+` or `/`. Forge
  returns `java.io.File`, as from `FMLPreInitializationEvent.getModConfigurationDirectory()`, so
  call `toPath()` on the `File` as soon as Forge returns the `File`. Use `Files` methods for file
  operations. `File.delete()`, `renameTo()`, and `mkdirs()` return `false` on failure, and
  `File.listFiles()` returns `null`. `Files.delete()`, `Files.move()`, and
  `Files.createDirectories()` throw an `IOException` with the cause. `NAR115` flags a `File`
  operation. (J1-P14, R3a-10)

- **Keep amounts exact.** `long` for item, fluid, and EU counts. `Math.addExact` and
  `Math.multiplyExact` where overflow is reachable. A rate may be a `double`. (J1-P15)

- **Use `java.time` for time.** Make game time a `long` named `…Ticks`, at 20 ticks per second. (J1-P16)

- **`enum` for closed sets.** Never write `ordinal()` to NBT, a packet, or JSON. After a reorder of the constants, a
  saved world or a client of another version reads the wrong constant. Serialise `name()`, or an explicit code
  field. `NAR105` flags `ordinal()` in NBT, packet, or JSON code. (J1-P17, R2-08)

- **Composition over inheritance.** An `interface` for a seam with two real implementations. Don't write an `abstract
  class` in project code, except a `sealed abstract class` whose permitted subclasses share fields, so the fields are
  declared once, in the class. Write a sealed type only at the Java 25 level of **Scope**. `NAR106` flags every other
  abstract class. `extends` only for a class the platform requires:
  - Forge `Block`, `Item`, and `TileEntity`
  - MUI2 widgets
  - GT bases

  (J1-P18, R2-01, J1-F05, J1-levels)

- **Give a name to a type with more than four names below the outermost one**: a record, or a functional interface
  for a callable. `Map<String, List<Pair<Float, Float>>>` has five names below the outermost one. `NAR122` counts
  the names. (NAR005, R8-D27-resolved)

### Exhaustive dispatch with no default arm

```java
private static Level levelOf(Outcome outcome) {
    return switch (outcome) {
        case INGESTED -> Level.INFO;
        case REJECTED -> Level.WARN;
    };
}
```

For an `enum` or `sealed` type, write a `switch` expression without a `default` arm. javac then rejects a missing
constant. **A `default ->` arm compiles clean and accepts the missing case.** `NAR107` flags a `default` arm in a
switch over an enum or a sealed type of the project. (J1-P19, Q18, R3a-07) For Java 8, which doesn't have a `switch`
expression, follow the `switch` bullet of **Rules by level** in **Scope**. (J1-P19-java8)

- javac doesn't check that a `switch` **statement** over an enum covers every constant. Rewrite it as a `switch`
  expression that returns a value.
- **Keep the `switch` even where an `EnumMap` looks natural.** `EnumMap.get()` returns `null` for a
  missing key, at run time.
- In a jvmDowngrader build, the synthetic default of an exhaustive `switch` throws a stub
  `MatchException`, and in a jabel build an `IncompatibleClassChangeError`. The synthetic default is reachable only
  when a newer enum class is loaded than the one compiled against.
- **Where the behaviour is a property of the constant**, such as the amount format of a resource, write the
  behaviour on the constant, as an abstract method or a constructor argument. javac then requires it of every
  constant, and call sites don't branch on the constant. **Where only one caller needs a mapping**, such as a log
  level for each outcome, put the `switch` in that caller. (J1-P19)
- A type-pattern switch over a type that is not sealed, such as an NEI handler object, needs a
  `default` arm.
## Data at boundaries

- **Parse untrusted input into a record in the method that reads the input**, and don't validate the fields of the
  record again. A GTNH mod reads untrusted input in these places: (J1-P20, Q02, Q14)
  - `readFromNBT`
  - a packet decode
  - a Gson load
  - a config load

- **Give a parsed record only what its input contains.** Where one input format has a field and another doesn't, make
  the component `@Nullable` on the shared record, and skip a null value in the code that uses the component. **Leave an
  absent field null, and don't fill in a default.** When code fills in a default, the output has a fact that the input
  doesn't have. (R9-01)

- **Use a record as the default for data.** Don't wrap a nested record in a class. In a jabel or Java 8 build, write the
  record in the form of the build, under **Rules by level** in **Scope** (J1-P21-levels). In other classes, make each
  field `final` unless code reassigns the field. `NAR141` flags a field that could be final. (J1-P21, R8-D11-resolved)

- **A record is shallowly immutable.** Copy each collection component in the compact constructor with `List.copyOf`
  or Guava `ImmutableList.copyOf`. In a jabel or Java 8 build, use Guava `ImmutableList.copyOf`. **Don't give a record
  an array component.** `equals()` and `hashCode()` of a record compare arrays by identity, so two records with equal
  arrays compare unequal. `NAR108` flags an array component. (J1-P22)

- For input without a schema, promote the fields that the program computes on to typed components, and put the
  remainder in one `JsonObject` or `Map<String, JsonElement>` component. Nest the remainder in one field of the output
  too. An untrusted key with the name of an output field would replace that field when code merges the remainder into
  the output object. (R4-04)
## Errors

- **Throw a checked exception for a boundary or I/O failure, and an unchecked exception for every other failure.** Make
  the exception class for a parse error of a file, a packet, or NBT extend `Exception`, so a call site without a `try`
  or a `throws` clause doesn't compile. Make the exception class for a broken invariant extend `RuntimeException`.
  (J1-F2, Q20)

  A checked exception cannot leave a lambda for a JDK functional interface, or an override of a
  Minecraft or Forge method. Catch it there:

  ```java
  @Override
  public void readFromNBT(NBTTagCompound compound) {
      super.readFromNBT(compound);
      try {
          plan = parsePlan(compound.getString("plan"));
      } catch (PlanException exception) {
          LOG.warn("plan.unreadable x={} y={} z={}", xCoord, yCoord, zCoord, exception);
          plan = null;
      }
  }
  ```

  An exception that leaves `readFromNBT()` is caught by Forge, which logs "its state cannot be
  restored" and drops the tile entity. A `@Mod.EventHandler` or `@SubscribeEvent` method is not an
  override, so a `throws` clause on the method compiles.

- **End the name of an exception class with `Exception`:** `PlanError` or `PlanFailure` → `PlanException`. Don't
  extend `Error`. The JDK reserves `Error` for a serious problem, such as `OutOfMemoryError`. `NAR109` flags an
  exception class whose name doesn't end in `Exception`, and a class that extends `Error`. (J1-P23)

- **Catch only the exception types that the code handles, each by name.** Don't catch these types:
  - `Exception`
  - `RuntimeException`
  - `NullPointerException`
  - `Throwable`
  - `Error`

  `NAR142` flags each of these catches. You may write two broad catches:
  - `catch (NoClassDefFoundError)` at the boundary to an optional mod, described in `architecture.md`
  - `catch (RuntimeException)` in a loop that checks each item, records a failure, and goes on to the next item, over
    code from another mod whose exceptions you can't list

  In the second case, write the reason in a comment in the catch block, and ask the user whether to keep the `NAR142`
  finding, by the steps under **noqa** in **Comments in Java**:

  ```java
  for (MTEMultiBlockBase machine : machines) {
      try {
          checkConformance(machine);
      } catch (RuntimeException exception) {
          // GT machines throw undeclared unchecked exceptions
          failures.add(machine.getLocalName() + ": " + exception);
      }
  }
  ```

  (J1-P24, Q19, J1-F04, J1-no-noqa)

- **Catch two exception types in one multi-catch, `catch (A | B exception)`, when you handle the two failures the same
  way.** A shared base class doesn't make the handling the same. Before you merge two catches, check whether the
  handling should differ: a timeout and an unreachable host are different facts, so give them separate catches, each
  with a separate log message. (R8-D24-resolved)

- **Pass the cause to a new exception, and log what failed once, where the exception is thrown:**
  `throw new XException(message, cause)`. `NAR144` flags a rethrow that drops the cause. Route several throw sites
  through a `reject*()` helper that logs and returns the exception. (Q21, Q23, R4-02)

- **Put the expected form in an error message for malformed input:** `bad count 'twelve' in plan.txt (expected a
  whole number such as 12)`. (R10-expected-form)

- **Where code catches a failure, log what the failure means there.** (R4-02)

- **Choose the log level by what an operator can act on.** A pack maker can't act on recipe 4,812, and can act on
  "4,812 of 10,000 recipes rejected". (R4-02)

- **Check a precondition before a call in place of catching an exception from the call.** You know the invariants of
  your code, and you can't list each exception that an implementation can throw. (Q22)

- **Degrade and report.** Process each item, and catch the exception of a bad item in the loop, so the game doesn't
  crash. Log each failed item at DEBUG, and the count of failures at WARN. (J1-P25, Q24, R4-02)

- **Reject a hand-written config at the first bad entry**, in place of **Degrade and report**. When a config is only
  partly valid, the correct behaviour of the mod is unknown. Leave the reset and the log line of the GTNHLib or Forge
  config loader for an out-of-range value as they are. (J1-P26, R8-D25-resolved)
## Static state

- **Give a mutable static field a comment with the reason that the field is static**, above the field or at the end of
  the line of the field, **or make the field an instance field of the object that lives as long as the data in the
  field**, such as the world, the player, or the GUI. A comment without that reason doesn't satisfy the rule. (J1-P27,
  R2b-G1)

  A mutable static field is a non-`final` static field, or a `static final` field that is set to a mutable collection
  or map. These fields are exempt:
  - an `@Mod.Instance` field
  - a `@SidedProxy` field
  - a field of a class with `@Config`, or of a class with a name that ends in `Config` or `Configuration`
  - a logger

  `NAR110` flags a non-`final` static field, and a `static final` field set to a new collection or map, when the field
  isn't exempt and doesn't have a comment above the field or at the end of the line of the field.
## Logging

- **Write a log message as a constant event name with `{}` parameters.** In
  `LOG.warn("merge.rejected rejected={} total={}", rejected, total)`, the event name is `merge.rejected`. Search the
  log for the event name to get each such event. `+` and `String.format` build the message even when the log level of
  the call is disabled. `NAR111` flags a log call with `+` or `String.format` in the message. (J1-P28, Q08)

- **Get the logger of the mod once, with `LogManager.getLogger(MODID)`.** In GTNH, the logger name is the `MODID` of
  the mod, and Minecraft prints the logger name on each `latest.log` line. (J1-P29)
## Configuration

- **Make a value that players or pack makers tune a field of the mod's Config class**, from Forge `Configuration` or
  GTNHLib `@Config`. Don't write the value as a literal, or as a field of another class. (J1-P30)
- **When several implementations of a feature trade time for quality, make all of them read one setting.** For example,
  multiply each solver's budget by one `solverEffort` setting. Give the setting the levels High, Medium, and Low.
  (J1-P30)
- Turn third-party log noise off globally, with a debug setting to turn the noise on. Don't save and
  restore the log level around each call. (J1-P30)
- Don't read an environment variable or a system property for behaviour. (J1-P30, R3a-02)
## Concurrency

**Run file I/O, a solve, or other work that takes a noticeable time on a worker thread, and pass the
result back to the client thread. The client thread must not wait for that work.** Change world and
GUI state only on the thread that uses them. (J1-P31b)

```java
CompletableFuture.supplyAsync(() -> loadSchematic(path))
    .thenAccept(schematic -> Minecraft.getMinecraft().func_152344_a(() -> showPreview(schematic)));
```

`func_152344_a` is the SRG name of the 1.7.10 method that queues a task for the client thread.
## Testing

- **Use a real temp directory with `@TempDir` and a real file.** Don't use Mockito. Use a test double only as a last
  resort for something you cannot run. In the report or the PR body, list each test double and the dependency that the
  test double stands in for. Write the code under test against plain Java types, so the tests run headless without
  Minecraft. (R2-02, Q16)

- **Write a property-based test for each invariant of the code under change**, such as a round-trip, an ordering, a
  conservation, or a numeric range.

  Use jqwik when the project has jqwik. Otherwise use JUnit 5 `@ParameterizedTest` with cases from
  `java.util.Random` and a constant seed, so a failing case is the same on the next run. **Assert a property.**
  `assertEquals("3.12", format(3.12))` repeats the output of the implementation. Don't copy production math into a
  test. (J1-P32, R2-12)
  Give such a test both kinds of case: generated cases, and the boundary values of the invariant, so
  the boundary values are in every run. (J1-P36)

- **Write the property in the test method name.** Leave the `test` prefix off a test name, such as
  `refundedOrderRestoresStock()`, because JUnit 5 uses the `@Test` annotation. (J1-P33)

- **Don't merge a test that fails.** For a test of behaviour that the code doesn't have yet, raise the limit in the
  assert of the test, such as a time limit or a tick limit, or disable the test with `@Disabled`, and say which in
  the PR. (J1-S12)

- **Put each entry point, such as a bootstrap or a loader, in the main source set**, so any source set can import
  the entry point. (J1-S13)

- **No production change for a test.** Read private state from a test through reflection. Add an accessor only when
  other code uses the accessor too. (J1-S14)

- **No test only because a bug was fixed.** Write a regression test when the code under test is likely to break the same
  way again, or when the test checks an invariant of the program. Write the case and the expected result in the test
  name. Use the present tense. (R12-no-changelog-tests)
## GTNH

- **Put each user-facing string in the lang file** (`assets/<modid>/lang/en_US.lang`), and read the string through a
  localization call:
  - `StatCollector.translateToLocal(key)`
  - `StatCollector.translateToLocalFormatted(key, values)`
  - `ChatComponentTranslation`
  - MUI2 `IKey.lang(key)`
  - a wrapper of the mod around one of these calls, such as `NEIClientUtils.translate`

  `NAR113-gtnh` flags literal text in each of these calls:
  - `IKey.str`
  - `new ChatComponentText`
  - `drawString`
  - `add` of a tooltip line in `addInformation`

  Each of these calls puts the string argument on the screen as written, without a lookup in the lang file.
  (J1-S15, J1-P04-keys)

- **Don't join user-facing text with `+`.** Put `%s` placeholders in the lang entry, `%s%s` where two values are
  joined, and pass the values to the localization call. `NAR112-gtnh` flags a `+` in each of these places:
  - the arguments of `IKey.str`, `new ChatComponentText`, `drawString`, or a chat message call
  - the arguments of a localization call
  - after a localization call

  `NAR112-gtnh` checks a method with one of these names as a localization call:
  - `translate*`
  - `localize*`
  - `trans`
  - `tr`
  - `i18n`

  (J1-P04, J1-P04-keys)

  ```
  plan.machines=%s machines at %s
  ```

  ```java
  StatCollector.translateToLocalFormatted("plan.machines", count, tierName)
  ```

- **Start a computed lang key with a literal prefix**, such as `translate("chat.mode." + mode)`. `NAR112-gtnh` allows
  a `+` in the key argument of a localization call when the key starts with a literal that ends in a dot, and a
  literal of the key doesn't have a space. `NAR112-gtnh` flags `translate(name + ".enable")`. (J1-P04-keys)

- **Make deterministic order a property of the field.** Declare `SortedMap`, build a `TreeMap`, and don't sort where the
  map is read. Gson rebuilds a `SortedMap` field as a `TreeMap` on load, and a plain `Map` with keys that are not
  `String` as an insertion-ordered `LinkedTreeMap`. A `TreeMap` may take a comparator that defines a canonical key.
  (J1-S01)

- **Don't write serialized state in a draw or render method.** (J1-S02)

- **Don't allocate in a per-frame or draw method.** Reuse buffers and primitive containers. Cache the result of text
  wrapping or measuring by the identity of the source string, and compute the result again only when a dirty flag on
  the source is set:

  ```java
  if (source == wrappedFor) return;
  ```

  `NAR114-gtnh` flags `new` and `.stream()` in a `draw*` or `render*` method. (J1-S03)

- **Call optional instrumentation through an interface.** When the instrumentation is off, use a no-op
  implementation that doesn't allocate. (J1-S04)

- **Answer a lookup of one element without a scan of the whole collection.** When you can keep an invariant in the code
  that makes the lookup unnecessary, keep the invariant. Otherwise add an index. (J1-S05)

- **Write a simple behaviour plus an invariant, in place of a clever prioritisation policy.** (J1-S06)

- **For a value that a type of the codebase already models, reuse that type.** (J1-S07)

- **Don't hardcode a fix in your mod for a bug in another mod.** Name the bug in the report to the user, so the user can
  report the bug to that mod. (J1-S08)

- **Make each keybind configurable.** Register keybinds through NEI where NEI has a keybind API. (J1-S09)

- **Give NEI lookup and hover only to sprite-like surfaces, such as item stacks and pins, and never to text rows.**
  Players expect them on NEI sprites. (J1-S10)

- **Make colours with the colour API of the GUI library, such as MUI2 `Color`, and not with bit arithmetic or hex
  literals.** (J1-S11)
## Javadoc

**Open the javadoc of each top-level type with a summary sentence about what the whole type does, or what an instance
of the type is.** Give a fact that the name doesn't give, such as the main input or output. Keep the summary sentence
when the members show the same fact. Rewrite an opening with only the words of the name, and an opening about one part
of the behaviour:
- `Invoice printer.` → `Prints invoices from one billing run to a PDF file.`
- `Invoices without a due date are printed last.` → `Prints invoices from one billing run to a PDF file.`
- `The amount is in cents.` on a record `CreditNote` → `A credit note is a refund on one paid invoice.`

In the javadoc of a top-level type, apply the cut rules of **Comments** and **Javadoc rules** only to the sentences
after the summary sentence. How the type works is in the code. Give the javadoc of a type with `main`, such as a dev
tool, a usage example, and each exit code of `main` other than 0. `NAR118` flags a top-level type without a javadoc.
(R16-type-summary, J1-F3, R5-02)

**Write for a professional developer who has the file open.** That reader knows Java, Forge, and the terms of
Minecraft modding, so `API`, `idempotent`, and `NBT` are the right words. Put one idea in each sentence. **Use one
word for one thing, and use the identifier that the code uses as that word.** (R9-09)

The prose rules for comments and javadoc are in **Comments**.
### Samples of output

**Where a class reads or writes concrete text, paste a real sample of that text** in a `<pre>`
block: a tooltip, a chat line, a lang entry, an NEI line, a converted value. **Delete the prose the
sample replaces** rather than keeping both. (R9-08)

**Never invent a sample.** Run the code and paste what it printed. A format that appears nowhere in
the program is a lie in the shape of documentation. **Do not state what you did not observe.**

**Show one line for each kind of line that the method writes**, such as a row with a platform and a row without one.
Re-paste the sample when the output changes, because `verify.py` doesn't check the sample.

```java
/**
 * Format the departures of a stop as station board lines.
 *
 * <pre>
 *     LINE    DESTINATION    DUE       PLATFORM
 *     12      Harbour        3 min     2
 *     N4      Airport        11 min    -
 * </pre>
 */
```

A plain `<pre>` table is unchanged by the GTNH spotless config. In `<pre>{@code …}</pre>`, each tag
is moved to a separate line, and the lines between the tags are unchanged.

Write a conversion as a table of cases:

```java
/**
 * Convert an amount with a unit suffix to a count.
 *
 * <pre>
 *     4096    ->           4096
 *     12K     ->          12000
 *     1.5M    ->        1500000
 * </pre>
 */
```
### Javadoc rules

**Don't give most members a javadoc.** Write a javadoc for a top-level type (`NAR118`), and for a method when a reader
can't learn from the method name and the comments in the method body what the method does. Give any other field,
constant, or method a javadoc only for a fact that the name, type, value, and signature do not show. A javadoc whose
facts are already in the declaration only costs the reader time. Cut such a javadoc whole, except the summary sentence
of a top-level type (R16-type-summary). (J1-F07)

**Review each entry of the `NAR116` review list of `verify.py`.** Write a javadoc on a listed method that fails the
method test of **Don't give most members a javadoc**. Cut a listed javadoc or comment, on a nested type, a field, an
enum constant, or a method, when each fact of the javadoc or the comment is in the name or the code already. In a
listed javadoc of a top-level type, keep the summary sentence, and cut each other sentence whose facts are in the name
or the code already. (J1-P34, Q05, R8-D18-resolved, R12-nar116-review)

**State each fact once**, on the declaration the fact belongs to. Elsewhere, link to that
declaration. (J1-F07)

```java
public static final int MAX_ZOOM = 18;

/** @param zoom from 0 to {@link #MAX_ZOOM} */
public static Tile tileAt(int zoom, int x, int y) {
```

not

```java
/** Highest zoom level that {@link #tileAt} accepts. */
public static final int MAX_ZOOM = 18;

/** @param zoom from 0 to 18 */
public static Tile tileAt(int zoom, int x, int y) {
```

Start each javadoc that you keep with a summary sentence. Most javadocs that you keep should have only the summary
sentence. (R9-09)

**Cut a sentence when any of these is true:**

- **The fact is in the code already.** `final` is on the line above. `@Nullable` is in the signature.
- **Its negation would be a bug, an absurdity, or an implementation that a developer wouldn't ship.** Negate the sentence, and check whether the negation is a bug, an absurdity, or code that a developer wouldn't ship. **Assume the reader expects competent code, and document only the
  departures.**
- **Its subject is a feature of Java.**
- **It can go stale, and `verify.py` doesn't check it.** Keep a sample of the text that the class reads or writes.

**Compress what survives:**

- **Name the property, do not explain it.** `Backups are keyed on host, volume, and date, so runs are idempotent`.
- **State an ordering as its sort key.** `Machines sort by (-count, name)`.
- **List a ranking of three or more groups as bullets.** Put the bullets in rank order. Write a sort by record fields
  as a sort key. `Rank the open orders, then the late orders, then the shipped orders` becomes:
  ```
  - open orders
  - late orders
  - shipped orders
  ```
  (R15-ranking-bullets)
- **In the summary, use the real name of what the code produces.**
- **Stop at the fact.** Write a reason that a reader needs as a `//` comment on the line that the reason is about.

**Write the javadoc body, the text after the summary, only for these:**

- an **ordering or tie-break**, invisible without reading a comparator
- a **unit, a nullability, a provenance, or the meaning of a count** absent from the signature: `Amounts are in
  litres`. Write a `@param` or `@return` tag only for these facts or an ordering. (J1-P34, R8-D28-resolved)
- **where the leftover, default, and failure cases go**
- a **sample** of concrete text the class reads or writes
- a **constraint from outside the program**: `Each line stays under 998 bytes, the line limit of RFC 5322`
- a **guarantee a caller needs**: `` `quote()` only reads the cart and the price list ``
- Where semantics vary by implementation (file moves, copies, path manipulation), **show a concrete
  before and after example** in place of prose. (R3a-11)

Write only facts that are true of the code, and leave out a consequence that an earlier sentence implies. (Q05)

- **`@throws` for every exception absent from the `throws` clause**, in the javadoc of a method. A checked exception
  is in the signature already. `NAR117` flags a `throw new X` with no `@throws X` line. (J1-P34, R8-D28-resolved)

- **Write a javadoc about its class alone.** Do not assert what another class does, do not claim to
  be the only place something happens, and do not count callers. Name another class only where a
  reader of *this* file needs the name to use this file. (R9-02)
## Comments in Java

These rules add to **Comments** in `nar:core`. Each heading below is the name that `nar:core` uses
for the rule. A docstring there is a javadoc here, and a localisation file there is a lang file of
the mod here.

### Identifiers

Write an identifier in javadoc as a link: `{@link #getMachineModes}` or `{@link ExtendedBlockStorage}`. In an IDE, the
reader can jump from the link to the target. When someone renames the target in the IDE, the link changes with the name.
The target of `{@link}` can be a class, a field, a method, or a package. Put a parameter, a local variable, or a value
such as `null` in `{@code}`. In a `//` comment, put the name in backticks. Link to an identifier even when its name is
unclear. (R11-pointer-wording, J1-F10)

### Library facts

Check a fact about vanilla Minecraft, Forge, or another mod against the source of the game or the mod.
(R11-rewrite-from-code)

### Source facts

Write a fact about a value from vanilla Minecraft, Forge, another mod, or an old save, such as a `null` field or a
missing NBT tag, above the code that reads the value (J1-F12):

```java
// worlds saved before 1.2.0 don't have a "tier" tag
final int tier = tag.hasKey("tier") ? tag.getInteger("tier") : 1;
```

### Decoding aids

- `AMOUNT = Pattern.compile(...); // a number, then an optional K, M, or G suffix`
- `// Math.fma() for one rounding in a * b + c`
- a regex, with a string the regex matches and one the regex rejects:
  ```java
  // matches:
  // `search_v2`
  // `db-host`
  // rejects:
  // `x.y`
  private static final Pattern BARE_KEY = Pattern.compile("[A-Za-z0-9_-]+");
  ```

(R10-Q42, R10-Q46, R10-regex-sample, R10-regex-literals)

### Fence

- `// Character.isDigit() accepts non-ASCII digits such as '٣'. Check the range '0' to '9' too` →
  `// Character.isDigit() alone accepts non-ASCII digits such as '٣'`
- the `X would` form in full:
  ```java
  // Files.readString() would throw MalformedInputException on a byte that is not UTF-8
  final byte[] planBytes = Files.readAllBytes(planPath);
  ```

(R10-fence-form, R10-fence-fact, R10-fence-alternative, R15-fence-breaks)

### Depth

```java
// Vendor API returns at most `PAGE_SIZE` rows per page, and doesn't return a total count. After a full last page,
// the next request returns an empty page.
while ((page = fetchPage(cursor)).size() == PAGE_SIZE) {
```

(R10-depth-example)

### FIXME

`verify.py` prints each `FIXME:` as a warning, `NAR119`, and still exits 0. `NAR119` flags a `FIXME:` in any method,
because a mod doesn't have a `main` and each method can run. (J1-F4)

### Return contracts

`NAR120` flags a `// returns …` comment at the top of a method. (R10-return-contract)

### Agent verbs

`NAR017` flags `draws`. Keep `draws` when the drawing is the point of the sentence. For a widget whose drawing is not
the point, write what the widget has or does: `the tooltip draws the fuel level` → `the tooltip has the fuel level`.
(J1-verbs-literal)

### noqa

Never write a `noqa` in Java code. This skill is not used upstream, so each `// noqa` in a PR is a
comment that the upstream maintainer must delete.

`verify.py` doesn't report these findings:
- `NAR104` on a qualified name that clashes with an import or with a type declared in the file
- in a Mixin class:
  - `NAR130` on a member with the prefix `modid$`
  - `NAR106` on the abstract Mixin class
  - `NAR140` on a `@Shadow`, `@Accessor`, or `@Invoker` member and on an injector signature, because
    each type must be the type in the target class

Keep these findings only when the user approves:
- `NAR142` on `catch (RuntimeException)` in a loop that checks each item, records a failure, and goes on to the next
  item
- `NAR130` on a name in the style of upstream names, such as `TT_parallels`
- `NAR112-gtnh` on a call to a method named `translate*`, `localize*`, `trans`, `tr`, or `i18n` that
  does not localize text

Ask the user about each finding of these three kinds. If the user approves, add the finding to the keep-list:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" --keep src/main/java/com/example/Scan.java:57:NAR142 --reason 'GT machine code'
```

The keep-list is `.git/info/narrative-keep`. Files in `.git/info` are not part of any commit. A
kept finding is not printed, and is counted as `kept` in the last line of the output. When the line
of the finding changes, the finding is printed again. (R11-findings, J1-no-noqa)

### Pages

Name each page to `verify.py`, which runs the prose checks only on a page, with no Gradle project:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" README.md docs/report.html
```

When the command line has pages and Java sources, `verify.py` checks both. A run
with pages only doesn't check a Java source, so for a change to code and a page, name both:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" src/main/java README.md
```
(R10-published-prose, J1-F15)

## Procedures

Take these in order. Do **Setup** once per machine. Apply **Writing a comment** to each comment as
you write the comment. Take **Verify** and **Prose review** once the code is written. Apply
**Published prose** to each page you write, such as a README. (R10-procedures) **Writing a
comment**, **Prose review** and **Published prose** are in `nar:core`.
### Setup

The Java skill uses the lint venv and the prose checks of the Python skill. Make one lint venv for
each machine. (R10-setup)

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

The Gradle toolchains of the project provide the JDK of the project (8, 17, or 25), and a JDK 25 for Checkstyle and
PMD. On the first run of `verify.py`, Gradle downloads PMD 7.28.0 and Checkstyle 13.5.0 from Maven Central. The setup
doesn't change a file of the project.
### Verify

Run `verify.py` from the root of the mod, and don't run Spotless, javac, Checkstyle, PMD, or `javachecks.py`
directly.

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" . README.md --since HEAD
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" --since origin/dev
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" src
```

**To check only what changed, pass `--since` with the commit before your edits**, in any repository: `--since HEAD`
for uncommitted edits, or `--since main` on a branch. In a repository with no commits, name the changed files as
paths, and do not filter the output. In a stacked PR, pass `--since` with the branch that you created the PR's branch
from, such as the branch of PR 2 for PR 3. (R11-since-any)

**In a PR to another project, pass `--since` with the base branch.** Upstream code breaks some rules of this skill.
`verify.py` then reports findings only on lines that the diff against `merge-base(HEAD, base)` adds or changes, and on
each line of an untracked file, and the author of the PR must fix only those findings. For each finding, read the line
of the base branch in `git diff`. List each finding whose line on the base branch breaks the rule too under `upstream
findings kept`, and ask the user once whether to fix those findings. (R11-upstream-ask)

**Ask the user before you name an identifier in an upstream convention, when `verify.py` flags the name as
`NAR130`.** For example, GT5's `MultiblockTooltipBuilder` has about 40 `TT_*` fields, such as `TT_machineType`. A new
`TT_parallels` field beside those fields breaks the Java naming convention. If the user approves, add the finding to
the keep-list that **noqa** describes. (J1-F06, J1-no-noqa)

`verify.py` runs one Gradle invocation with the init script `narrative.init.gradle`, at every
level of **Scope**:

1. `spotlessApply` (or `spotlessCheck` under `--no-fix`)
2. `compileJava` with the raw-type and unchecked warnings of javac
3. Checkstyle and PMD with the configs in `lang/java/tools/` beside `verify.py`

`javachecks.py` then reads the comments, runs the prose checks, and merges the three reports into
one list with NAR codes. When Gradle succeeds, `verify.py` writes seven lists to
`.narrative_cache/review-lists.txt`, the input to **Prose review**. Each language of the run has a heading in the file,
and a named page is under `other`, with an eighth list of the sections:

- sentences of comments and javadocs
- every verb whose subject cannot act
- every sentence with a pronoun
- every sentence with a free modifier
- each javadoc and member comment, and each method over 20 body lines (`NAR116`)
- each method and constructor with more than 3 parameters (`NAR131`)
- the refactor candidates of **Prose review** in `nar:core` (R15-refactor-first)

The `NAR116` list comes from the PMD report, and the `NAR131` list from the Checkstyle report, so a run with
`--prose-only` doesn't have these two lists. The file and the number of entries in each list are on the last line of the
output of the language. When Gradle fails, such as on code that does not compile, `verify.py` writes the lists without
`NAR116` and `NAR131`. When `--since` is given, the lists cover only the changed lines of the code and the pages. Otherwise each list
stops after 1000 entries, and the last line of the list has the command or the option for the rest. (J1-F01, J1-F09, J1-F14, J1-F15, J1-F16,
R11-same-workflow)

| exit | meaning |
|---|---|
| 0 | every check passed. Warnings may be printed |
| 1 | at least one finding, or the code does not compile or is not formatted |
| 2 | one of the causes in the list after this table |

`verify.py` exits 2 when:

- the toolchain, `gradle.properties`, `gradlew`, or a report is missing
- `enableModernJavaSyntax` or `forceToolchainVersion` has a value that no level of **Scope** lists
- `--since` doesn't name a commit
- the diff doesn't change a line
- `javachecks.py` stopped before the count line of the findings
- the review lists could not be written

Pass `--max-workers 1` on a busy machine. The job of each tool, the code table, and the tool defaults
that break rules of this skill are in `tooling.md`. Open `tooling.md` before you change a config.

**After an edit of comments or pages only, pass `--prose-only`.** Gradle does not run, so `verify.py` only re-wraps
the comments, runs the prose checks, and writes the five review lists without a Gradle report, in a few seconds.
Make the last run before the report a run without `--prose-only`.

`--since HEAD` covers the uncommitted edits of every language in one run. Name each changed page too, such as
`README.md`. Run `verify.py src` only when the user asks for the whole mod, because the run re-wraps the comments of
each file below `src`.
`--project DIR` makes `verify.py` check the mod in DIR. `--cache-dir DIR` puts `.narrative_cache`
in DIR, for a checkout that the agent may not write to. Pass `-` as a path to make `verify.py` read a page from
stdin, such as a draft that is not in a file yet.

Before the report, for each test that you wrote or changed, name the behaviour under test and whether the cases of
the test come from a generator, from boundary values, or from both. When a test has only one source, add the other.
(J1-P36)
