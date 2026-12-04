### Samples of output

**Where a module reads or writes concrete text, paste a real sample of that text.** A rendered
table, a log line, a report, a converted value, an input format. **Delete the prose the sample
replaces** rather than keeping both. (R9-08)

**Run the program and paste what the program printed, or paste the `repr` of what the function returned.** A reader
can't tell an invented sample from a real one. For a module that returns records, paste the `repr` of the records.

**Show one line of each shape of the output.** One team row, one over-quota line, one file
outcome, and no repeats. The reader needs each shape the module can emit, once.

**A sample goes stale, and `verify.py` doesn't check the sample.** Paste the sample again when the output changes.

**Expect a sample to cost lines.** The sample is there for exactness. A reader learns the column order, the units, and
the alignment from three rows of a table, and can't learn the three from a sentence about the columns of the table. When
the net word count stays above zero because of a sample, name the sample as the reason in the report.

```python
"""Format departures from one stop as a table for a terminal.

    LINE  DESTINATION   DUE     DELAY
    42    Harbour       14:05  +6 min
    7     Old Town      14:08  +2 min
    15    Airport       14:10       -

Late buses come first, latest first. A bus on time has `-` as its delay.
"""
```

**Keep at least one line of the docstring body at column 0**, such as `Late buses come first` in the example. `ruff
format` strips the common leading indent from a docstring body, so a docstring whose body is *entirely* indented gets
flattened and the sample loses alignment. When one line is at column 0, `ruff format` keeps the indent. `NAR011` checks
for a docstring body that is entirely indented (see `tooling.md`).

Avoid the same table as prose:

```python
"""Format departures from one stop as a table for a terminal.

The table has one row for each bus, with the line, the destination, the due time, and the delay in
minutes. Late buses come first, latest first. A bus on time has no delay.
"""
```

For a conversion, paste a table of cases in place of a sentence for each case:

```python
"""Convert a size with a unit suffix to a count of bytes, and back.

    4096   ->          4096
    12K    ->         12288
    1.5G   ->    1610612736
    2T     -> 2199023255552

A unit is a power of 1024. A number with no suffix is a count of bytes.
"""
```
