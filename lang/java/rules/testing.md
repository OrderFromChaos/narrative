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
