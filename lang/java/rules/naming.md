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
