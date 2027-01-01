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
