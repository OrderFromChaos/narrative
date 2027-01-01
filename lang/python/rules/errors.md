## Errors

- For custom exception types, subclass `RuntimeError`. Don't subclass `Exception` directly. (Q20)
- End the name of an exception class in `Error`, such as `RejectedSourceError` for
  `SourceRejected`. Ruff reports a name without the suffix as `N818`.

- Handle each failure mode narrowly and separately. Never one `try` around the whole operation with
  a tuple of unrelated exception types. (Q19)

- **Merge two `except` arms into `except (A, B)` when the two failures get the same handling.** Two
  failures with a shared base class may get different handling. Before you merge two arms into one,
  check that the two failures get the same message. Give different messages to a timeout and to an
  unreachable host. (R8-D24-resolved)

- Raise the new error with `raise NewError(...) from exc`, and log the new error. (Q21)

- **Put the expected form in the error message for malformed input:** `bad --now value
  '2028-11-05' (expected "2028-11-05T08:00:00Z")`. Or give an example of the expected form in the
  docstring of the function that parses the input. (R10-expected-form)

- **Log the generic fact once at the raise site, however you factor that.** Don't give a parser with
  six raise sites six log statements. Route them through a helper that logs and returns the
  exception, then `raise rejectLine(...) from exc`. The helper emits the same records as six inline
  log calls and costs fewer lines. (Q23, R4-02)

- **Where a failure is handled, log what the failure meant there. In a loop that continues past a
  bad item (Q24), log a tally.** Log each item at DEBUG and a tally per file at WARNING. (R4-02)

- **Set the level from what an operator can act on.** An operator cannot act on line 4,812 of one
  file. An operator can act on "4,812 of 10,000 lines rejected". (R4-02)

- Check a condition before the call (LBYL) in place of catching an exception after the call (EAFP),
  because an implementation can raise an undocumented exception. (Q22)

- For a batch, continue past a bad item (Q24):
  - process each item
  - collect the failures
  - log a tally
  - exit nonzero when an item failed

- **Raise on the first malformed config entry, and exit.** (R8-D25-resolved) `Q24` is about the
  batch that a program processes. When a config is half valid, the job that the operator asked
  for is unknown. A program that continues past a malformed entry runs a job that the operator
  didn't ask for.
