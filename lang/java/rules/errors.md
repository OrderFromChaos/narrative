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
  finding<!-- cut: hunt -->, by the steps under **noqa** in **Comments in Java**<!-- end cut -->:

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
