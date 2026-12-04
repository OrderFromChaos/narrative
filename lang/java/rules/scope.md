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
