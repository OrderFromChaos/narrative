### Samples of output

**Where a class reads or writes concrete text, paste a real sample of that text** in a `<pre>`
block: a tooltip, a chat line, a lang entry, an NEI line, a converted value. **Delete the prose the
sample replaces** rather than keeping both. (R9-08)

**Never invent a sample.** Run the code and paste what it printed. A format that appears nowhere in
the program is a lie in the shape of documentation. **Do not state what you did not observe.**

**Show one line for each kind of line that the method writes**, such as a row with a platform and a row without one.
Re-paste the sample when the output changes, because `verify.py` doesn't check the sample.

```java
/**
 * Format the departures of a stop as station board lines.
 *
 * <pre>
 *     LINE    DESTINATION    DUE       PLATFORM
 *     12      Harbour        3 min     2
 *     N4      Airport        11 min    -
 * </pre>
 */
```

A plain `<pre>` table is unchanged by the GTNH spotless config. In `<pre>{@code …}</pre>`, each tag
is moved to a separate line, and the lines between the tags are unchanged.

Write a conversion as a table of cases:

```java
/**
 * Convert an amount with a unit suffix to a count.
 *
 * <pre>
 *     4096    ->           4096
 *     12K     ->          12000
 *     1.5M    ->        1500000
 * </pre>
 */
```
