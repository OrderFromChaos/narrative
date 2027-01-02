### Javadoc rules

**Don't give most members a javadoc.** Write a javadoc for a top-level type (`NAR118`), and for a method when a reader
can't learn from the method name and the comments in the method body what the method does. Give any other field,
constant, or method a javadoc only for a fact that the name, type, value, and signature do not show. A javadoc whose
facts are already in the declaration only costs the reader time. Cut such a javadoc whole, except the summary sentence
of a top-level type (R16-type-summary). (J1-F07)

**Review each entry of the `NAR116` review list of `verify.py`.** Write a javadoc on a listed method that fails the
method test of **Don't give most members a javadoc**. Cut a listed javadoc or comment, on a nested type, a field, an
enum constant, or a method, when each fact of the javadoc or the comment is in the name or the code already. In a
listed javadoc of a top-level type, keep the summary sentence, and cut each other sentence whose facts are in the name
or the code already. (J1-P34, Q05, R8-D18-resolved, R12-nar116-review)

**State each fact once**, on the declaration the fact belongs to. Elsewhere, link to that
declaration. (J1-F07)

```java
public static final int MAX_ZOOM = 18;

/** @param zoom from 0 to {@link #MAX_ZOOM} */
public static Tile tileAt(int zoom, int x, int y) {
```

not

```java
/** Highest zoom level that {@link #tileAt} accepts. */
public static final int MAX_ZOOM = 18;

/** @param zoom from 0 to 18 */
public static Tile tileAt(int zoom, int x, int y) {
```

Start each javadoc that you keep with a summary sentence. Most javadocs that you keep should have only the summary
sentence. (R9-09)

**Cut a sentence when any of these is true:**

- **The fact is in the code already.** `final` is on the line above. `@Nullable` is in the signature.
- **Its negation would be a bug, an absurdity, or an implementation that a developer wouldn't ship.** Negate the sentence, and check whether the negation is a bug, an absurdity, or code that a developer wouldn't ship. **Assume the reader expects competent code, and document only the
  departures.**
- **Its subject is a feature of Java.**
- **It can go stale, and `verify.py` doesn't check it.** Keep a sample of the text that the class reads or writes.

**Compress what survives:**

- **Name the property, do not explain it.** `Backups are keyed on host, volume, and date, so runs are idempotent`.
- **State an ordering as its sort key.** `Machines sort by (-count, name)`.
- **List a ranking of three or more groups as bullets.** Put the bullets in rank order. Write a sort by record fields
  as a sort key. `Rank the open orders, then the late orders, then the shipped orders` becomes:
  ```
  - open orders
  - late orders
  - shipped orders
  ```
  (R15-ranking-bullets)
- **In the summary, use the real name of what the code produces.**
- **Stop at the fact.** Write a reason that a reader needs as a `//` comment on the line that the reason is about.

**Write the javadoc body, the text after the summary, only for these:**

- an **ordering or tie-break**, invisible without reading a comparator
- a **unit, a nullability, a provenance, or the meaning of a count** absent from the signature: `Amounts are in
  litres`. Write a `@param` or `@return` tag only for these facts or an ordering. (J1-P34, R8-D28-resolved)
- **where the leftover, default, and failure cases go**
- a **sample** of concrete text the class reads or writes
- a **constraint from outside the program**: `Each line stays under 998 bytes, the line limit of RFC 5322`
- a **guarantee a caller needs**: `` `quote()` only reads the cart and the price list ``
- Where semantics vary by implementation (file moves, copies, path manipulation), **show a concrete
  before and after example** in place of prose. (R3a-11)

Write only facts that are true of the code, and leave out a consequence that an earlier sentence implies. (Q05)

- **`@throws` for every exception absent from the `throws` clause**, in the javadoc of a method. A checked exception
  is in the signature already. `NAR117` flags a `throw new X` with no `@throws X` line. (J1-P34, R8-D28-resolved)

- **Write a javadoc about its class alone.** Do not assert what another class does, do not claim to
  be the only place something happens, and do not count callers. Name another class only where a
  reader of *this* file needs the name to use this file. (R9-02)
