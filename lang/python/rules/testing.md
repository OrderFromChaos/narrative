## Testing

- **Real dependencies.** Use a real socket on loopback, a real temp SQLite file, and a real temp
  directory. Use a test double only as a last resort for something you cannot run. Flag each one as
  a known gap. When the transport is fake, tests pass while production fails. (R2-02, Q16)

- **Write a hypothesis property test for each invariant**, such as:
  - a round trip
  - an ordering
  - a conserved total
  - a numeric range

  A very slow stateful property test, such as one over real I/O, may be opt-in for developers and stay out of CI.
  (R2-12)

- **Name a test function in `mixedCase` with a `test` prefix**, such as `testHeaderRoundTrips`. pylint's naming
  check, with the `mixedCase` setting of the skill, flags `test_parse_header_roundtrips`. pylint accepts
  `testHeaderRoundTrips`, and pytest collects the function under the default setting `python_functions = test*` of
  pytest.

- **Put tests in a module apart from the program file.** An import used only by tests, such as
  `from hypothesis import given`, raises `ModuleNotFoundError` at module scope on a machine without the library.

  Where a single file is required, put tests behind `### tests` before the
  `### vocabulary` divider and import hypothesis lazily.

- **No test only because a bug was fixed.** Write a regression test when the code under test is
  likely to break the same way again, or when the test checks an invariant of the program. Write the
  case and the expected result in the name of the test. Use the present tense.
  (R12-no-changelog-tests)
