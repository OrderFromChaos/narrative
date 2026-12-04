## Python 3.11 floor

`ruff` targets `py311`. Check the code against the floor with `vermin -t=3.11- --violations`.
(R7-E07-floor)

Run tasks in an `asyncio.TaskGroup` when an exception in one task should cancel the others. With
`asyncio.gather()`, an exception in one task leaves the other tasks running. Run each independent
handler, such as the handler of one client connection, in a separate task outside the `TaskGroup`,
because the group cancels the other tasks of the group when one task of the group raises.
(R7-E07-floor, R10-taskgroup-scope)

- **`except TimeoutError` is correct** around `asyncio.wait_for`. At 3.11 `asyncio.TimeoutError`
  *is* the builtin, so the two are one class. (R3a-06)

- Use only features of 3.11 and earlier. The `type` statement and PEP 695 generics are features of
  3.12.

- In a comment on a guard for a Python version above the floor, name the version:
  `# wait_closed() waits for open connections from 3.12.1 on`. (R10-version-guard)
