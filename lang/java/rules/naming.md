## Naming

- Use the standard Java case:
  - camelCase for methods, fields, locals, and parameters
  - PascalCase for types
  - UPPER_SNAKE for constants

  A local compile-time constant may be UPPER_SNAKE too (under **Constants**). `NAR130` checks the case with
  Checkstyle, and allows SRG and MCP names (`func_…`, `field_…`, `p_…`) in an override of a Minecraft method.
  (J1-P01)

- Spell names out. No `cfg`, `idx`, `tmp`. (Q11)

- **A method name starts with a verb. For a method that returns a value other than a boolean, the object of the
  verb names the returned value:** `parsePlan`, `readManifest`, `computeDeletionCutoff`. `planFrom` and `cutoffFor`
  break the rule. Record accessors and `@Override` methods of the platform are exempt. (R9-03)

- **Write in the name of a static method what the method does, without help from the class name:**
  `Plans.parse` → `parsePlan`. Overload a method only for one operation over different argument types. Interface
  implementations are exempt. (J1-P07, R9-03, R7-B06)

  Where the clear name is longer, write the longer name.

- **Start a predicate name with `is`, `has`, or `can`:** `isReady()`, `hasPower()`, `canExtract()`. Forge, Minecraft,
  GT, and Lombok `@Getter` use these names, so a call of a predicate has the same form as the calls of Forge, Minecraft,
  and GT predicates beside the call. (J1-F1) The name of a guard for a step or a defect may also start with another
  verb, such as `needs` or `exceeds` (R15-guard-names).

- **Do not restate a domain type in a parameter name:** `RebinConfig rebinConfig` →
  `RebinConfig config`. (Q11)

- **When the type of a parameter is `Path`, `String`, `int`, `Object`, or another type that constrains only the
  shape of a value, name the thing in the parameter name:** `Path path` → `Path policyJsonPath`, and
  `String text` → `String manifestText`.

- **Raw and parsed forms get different names.** Prefix the raw form with `raw`: `String rawAt` from
  the file, `Instant at` once parsed. Don't name the raw value `at` beside the parsed value `parsed.at()`.
  (R10-raw-names)

- **No fully-qualified name in code.** Import the type. Call a static method through its class
  when the class name is part of the meaning: `Math.max`, `Objects.requireNonNull`.
  Static-import test assertions, and members used on most lines of a file. `NAR104` flags a
  qualified name outside the imports. Where two types with one simple name are used in one file,
  import the more frequent type, and write the full name of the other type. `NAR104` skips a qualified name that
  clashes with an import or with a type declared in the file. (J1-P08, R3a-08, J1-no-noqa)
