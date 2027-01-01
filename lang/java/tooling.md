# Tooling

Every check here was tested against two fixtures, one that breaks the rule and one that does not, in
`tests/java/fixtures/` of the narrative repository:
`python3 tests/java/run_fixtures.py --gradle <gradle>`. The fixture project of each level is a
separate Gradle build: `tests/java/` for Java 25, `tests/java/java8/`, and `tests/java/jabel/`. The projects of Java 8
and jabel have separate fixtures for the rules that differ by level. The sources of each also include the
files of `tests/java/fixtures/` named in the project's `shared-fixtures.txt`.
**Enabling a rule does not make it fire. Test it.**

Tested with JDK 25, with javac of JDK 8, and with javac of JDK 17 and Jabel 1.0.2-GTNH, Gradle
9.4.0, PMD 7.28.0, Checkstyle 13.5.0, spotless 8.3.0 with Eclipse 4.19 and the GTNH formatter
config, and the shared lint venv (Python 3.11, spaCy 3.8.16 with `en_core_web_md` 3.8.0). End to end on PlanNH `origin/dev` under GTNHGradle and RFG.

## Environments

Use **uv** for the lint venv. Every language skill has the same `requirements-lock.txt`, so the Java
and Python skills run in one venv. (R10-uv)

`wording.py`, `agentverbs.py`, `prose.py`, `words.json`, and `requirements-lock.txt` are in `core/tools/`
of the narrative repository, and `build_skills.py` copies them into `skills/gtnh/`. Change them in
`core/tools/`, then run `python3 build_skills.py`. `build_skills.py --check` exits 1 when a file in
`skills/` differs from the source.

## The split

| Layer | Job |
|---|---|
| spotless | all whitespace and line breaking, with the GTNH Eclipse config of the project |
| javac `-Xlint:rawtypes,unchecked` | raw types and unchecked operations (`NAR121`) |
| Checkstyle | naming (`NAR130`) and the `NAR131` review list of methods with more than 3 parameters, with `checkstyle.xml` |
| PMD | the structural checks, as XPath rules in `pmd-ruleset.xml`, plus four built-in rules |
| `javachecks.py` | comments and javadoc with a lexer, the prose checks, the checks on comments (`NAR118` to `NAR120`, `NAR125`), the comment and javadoc lookups of `NAR110`, `NAR116`, and `NAR117`, then noqa, the keep-list, and `--since` over every finding. When `--rewrap` is given, `javachecks.py` re-wraps comments in place instead. `verify.py` runs the re-wrap before Gradle unless `--no-fix` is given |
| `codeprose.py` | the lexer that reads Java comments and javadoc into passages for the prose checks, and into blocks of lines for the re-wrap |
| `rewrap.py` | the re-wrap of every language: the paragraphs of a block of comment lines, filled up to column 120 |
| `wording.py`, `agentverbs.py`, `prose.py` | the prose checks of every language: `NAR012` to `NAR018`, and `NAR020` to `NAR022` |
| `narrative.init.gradle` | the Checkstyle and PMD tasks and the javac flags, added to the build with no project file change |
| `verify.py` | the gate, one Gradle run, then `javachecks.py`, with the toolchain guards |

The run order is spotless, then compileJava, then Checkstyle and PMD, then `javachecks.py`. `verify.py`
runs them in that order, so use `verify.py` rather than reproducing the sequence.

A Markdown, HTML or plain text file named to `verify.py` gets the prose checks only, also when
named beside Java sources. `javachecks.py` runs those checks. In a page, `<!-- noqa: NAR017 -->`
silences a code on the same line.

## The codes

| Code | Rule | Check |
|---|---|---|
| `NAR012` to `NAR016`, `NAR018` | wording in comments and javadoc | `checks.py` |
| `NAR017`, `NAR020`, `NAR021`, `NAR022` | an agent verb on a subject that cannot act, a clause with no subject before `, so`, a clause joined by `as` or `, where`, and `it` or `its` after two or more singular nouns in one sentence | `agentverbs.py` |
| `NAR101` | a method above its first caller in the class (J1-P02). Under `--since`, a method that the diff adds | PMD |
| `NAR102` | two or more `null` arguments (J1-P03-revised) | PMD |
| `NAR103` | a stream inside a stream lambda (J1-P06) | PMD |
| `NAR104` | a fully-qualified name outside the imports (J1-P08) | PMD |
| `NAR105` | `ordinal()` in NBT, packet, or Gson code (J1-P17) | PMD |
| `NAR106` | an abstract class that is not sealed (J1-P18, J1-F05) | PMD |
| `NAR107` | a `default` arm in a switch over an enum or a sealed type of the project (J1-P19) | PMD |
| `NAR108` | an array component in a record (J1-P22) | PMD |
| `NAR109` | an exception class whose name does not end in `Exception`, or any `Error` subclass (J1-P23) | PMD |
| `NAR110` | a mutable static field with no comment for the reason (J1-P27) | PMD, then `javachecks.py` |
| `NAR111` | `+` or `format()` in a log message (J1-P28) | PMD |
| `NAR112-gtnh` | `+` in user-facing text, or in a lang key other than a literal prefix that ends in a dot, joined to values (J1-P04, J1-P04-keys) | PMD |
| `NAR113-gtnh` | literal user-facing text in a text call (J1-S15) | PMD |
| `NAR114-gtnh` | `new` or `.stream()` in a `draw*` or `render*` method (J1-S03) | PMD |
| `NAR115` | a `java.io.File` operation (J1-P14) | PMD |
| `NAR116` | a review list of each type, field, enum constant, and method with a javadoc or a comment, and each method over 20 body lines. A method with a body of one line is `NAR023` (J1-P34, R12-nar116-review) | PMD, then `javachecks.py` |
| `NAR117` | a `throw new X` without a `@throws X` line in the javadoc of a method on the `NAR116` list (J1-P34) | `javachecks.py` |
| `NAR118` | a top-level type with no javadoc (J1-F3) | `javachecks.py` |
| `NAR119` | a FIXME, as a warning (J1-F4) | `javachecks.py` |
| `NAR120` | a return contract in a `//` comment at the top of a method | `javachecks.py` |
| `NAR121` | a raw-type or unchecked warning of javac (J1-P10) | javac |
| `NAR122` | a type with more than 4 names below the outermost one (NAR005) | PMD |
| `NAR123` | `&&` inside `\|\|` without parentheses (R2b-B4) | PMD |
| `NAR125` | a paragraph of a javadoc or a whole-line `//` comment that is not filled up to column 120. `javachecks.py --rewrap` fills the paragraph with `rewrap.py` (R11-rewrap-fill) | `javachecks.py` |
| `NAR130` | a name outside the Java convention (J1-P01) | Checkstyle |
| `NAR131` | a review list of each method and constructor with more than 3 parameters, not a finding (J1-P03-revised) | Checkstyle |
| `NAR140` | a concrete collection type in a signature, a field or a local, except `EnumMap` and `EnumSet` (J1-P11, J1-F03) | PMD LooseCoupling, `allowedTypes` |
| `NAR141` | a field that could be `final` (J1-P21) | PMD ImmutableField |
| `NAR142` | a catch of `Exception`, `RuntimeException`, `NullPointerException`, `Throwable`, or `Error` (J1-P24, J1-F04) | PMD AvoidCatchingGenericException |
| `NAR144` | a rethrow that drops the cause (Q21) | PMD PreserveStackTrace |

A code with `-gtnh` is a rule of the GTNH environment, such as the lang file or the draw loop. A new
rule of Java itself, with no Python form, must get `-java`. Each `-gtnh` code had a bare code before
the suffix. A keep-list entry or a `noqa` comment with the bare code, such as `// noqa: NAR113`,
also matches the finding.

A PMD rule or a Checkstyle check with no entry in `PMD_CODES` or `CHECKSTYLE_CODES` of
`javachecks.py` is exit 2, so a finding of a new rule is never printed without a code.

## The configs

`pmd-ruleset.xml` and `checkstyle.xml` are the configs. Open the files for the settings themselves.
Below is *why* each non-obvious setting is there.

- **SRG and MCP names.** An override of a Minecraft method has names such as `func_145825_b`,
  `field_70170_p`, and `p_145827_0_`. They are allowed in the Checkstyle patterns, and ParameterName
  has `ignoreOverridden`.
- **ParameterNumber** has `max = 3` and `ignoreOverriddenMethods`, because the signature of an
  override comes from the platform. `javachecks.py` puts each hit on the `NAR131` review list, not in
  the findings.
- The **LocalFinalVariableName** pattern has UPPER_SNAKE too, for the local compile-time constants of
  **Constants** in `SKILL.md`.
- **NAR107** has the XPath comment `(: SEALED_TYPES :)`. `verify.py` replaces it with one
  `pmd-java:typeIs()` test per sealed type found in the sources, because XPath doesn't have a test for a
  sealed type. The name of a nested sealed type is the file name, a dot, and the type name, so a
  sealed type nested two levels deep is not tested.
- **NAR112** doesn't test the type of a wrapper. NAR112 tests the method names `translate*`, `localize*`,
  `trans`, `tr`, and `i18n`. A method of another kind with one of those names and a `+` in a `String`
  argument is a finding too. Ask the user whether to keep that finding (the rule is under **noqa**
  in `SKILL.md`). The key-prefix exception is for the first argument of a localization call only, and
  not for a text call such as `drawString`.
- **NAR110** has exemptions for `@Mod.Instance`, `@SidedProxy`, loggers, and the fields of a class that is
  annotated `@Config` or whose name ends in `Config` or `Configuration`.
- A type-pattern switch over a type that is not sealed, such as an NEI handler object, needs a
  `default` arm, and `NAR107` leaves the switch alone.

## Caches

Everything below is in `build/narrative/` of the project, and a repeat run skips the covered work.

- `prose-cache.json`: the spaCy results of each comment passage, keyed by the passage text. It is
  discarded when `agentverbs.py`, `words.json`, spaCy, or the spaCy model changes. spaCy is loaded
  only for a passage that is not in `prose-cache.json`.
- `checkstyle.cache`, and the incremental cache of the PMD task: the files with no change since the
  last run are not analysed again.
- `javac.log`: the output of the last compile.
- The reports themselves. A Checkstyle or PMD task with no changed input is up to date, and the
  task's report stays valid.

When `--since` is given, only the passages on changed lines go to spaCy, Checkstyle and PMD read only the
changed files, and an empty diff is exit 2 before Gradle starts.

## Gotchas

**tree-sitter-java 0.23.5 cannot parse current GTNH code.** Record patterns
(`instanceof Settlement.Stalled(Note reason)`), unnamed variables (`case Foo _, Bar _ ->`) and
annotated varargs (`Object @NotNull... names`) are `ERROR` nodes, in 13 of 221 PlanNH files. Its
last grammar commit was in December 2024. So comments come from a lexer in `javachecks.py`, and the
syntax checks are PMD rules.

**The default PMD of the Gradle pmd plugin is too old.** Gradle 9.4 has PMD 7.13.0, and the first PMD
with Java 25 is 7.16.0. PMD 7.28.0 is set in the init script.

**The Checkstyle and PMD tasks of Gradle run on the toolchain of the project by default**, and
Checkstyle 13 does not start on a JDK older than 21. In the init script, both tasks have a JDK 25
launcher. `compileJava` keeps the toolchain of the project.

**The Gradle PMD plugin doesn't pass a Java version to PMD 7**, so PMD parses every project at the
default Java version of PMD, at every level. The XPath rules are the same at each level. The
rules that differ by level are in **Scope** of `SKILL.md`. The NAR107 message of the level comes
from `verify.py`, which replaces `NAR107_MESSAGE` in `pmd-ruleset.xml`.

**A PMD violation of a method is at the method name.** A violation on a `MethodDeclaration` has the
line of the name as both the first and the last line. `javachecks.py` finds the body of a `NAR116`
method by brace matching, with comments and literals blanked, for the length of the body, for `NAR117` and for `--since`.

**In PMD 7.28, a parenthesised union with predicates doesn't match.**
`//(MethodCall[@MethodName = 'str'] | ConstructorCall[...])/ArgumentList/StringLiteral` doesn't
match, and each branch alone matches. Write a flat union of full paths, `//A[...]/B | //C[...]/B`.

**In a rule message, `{}` is read by PMD as a MessageFormat argument**, and every match of the rule
is then an exception in the PMD log. No braces in a message.

**`AvoidCatchingThrowable` is deprecated in PMD 7.28**, for removal in PMD 8. In PMD 7.28,
`AvoidCatchingGenericException` covers `Throwable` and `Error`, by exact type, so `catch (NoClassDefFoundError)` passes.

**javac with `-XDrawDiagnostics` prints the file name only**, and not the directory, so a warning
is ambiguous in a project with two `Flagged.java` files. The init script uses the standard format, which has the full path.

**compileJava prints no warning when it is up to date.** Incremental compilation is off in the init
script, so a compile covers every file. `verify.py` keeps the output of the last compile as
`javac.log` and reads `javac.log` again while compileJava is up to date.

**In GTNHGradle, the Checkstyle extension is set after an `allprojects` block runs**
(`CodeStyleModule.java`), so a value set there is overwritten. Separate tasks are registered in the
init script, inside `gradle.projectsEvaluated`. A `Checkstyle` task of Gradle has to have `configDirectory`
set.

**The configuration cache is on in GTNH projects.** `verify.py` passes `--no-configuration-cache`.

**spotless wraps a `//` comment over 120 columns**, and a trailing `// noqa: NARxxx` moves to the next
line as `// // noqa: NARxxx`. So the scope of a `noqa` comment is every line of the comment block,
and the code line after a whole-line block. The same syntax applies to a finding from any tool. (J1-P35)

**The keep-list is `.git/info/narrative-keep`.** The file is the same in every worktree of the
repository, and is not part of any commit. Each line has three tab-separated fields, the path from
the top of the working tree, the code, and the text of the line. The reason is on a `#` line above
the entry. To add an entry, run `verify.py --keep FILE:LINE:CODE --reason TEXT`. An entry is matched
by the text of the line, so an entry matches the finding at any line number. Kept findings are counted in the last line of the output, for example
`4 findings, 0 warnings, 1 kept over 226 files`.

**In `<pre>{@code …}</pre>`, spotless moves each tag to a separate line.** A plain `<pre>` block and
consecutive `//` lines keep their alignment.

**A warning about the JDK `jrt-fs.jar` on the aux classpath is in the PMD output. It is harmless.**
