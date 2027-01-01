## Module docstring

**Open every module with a docstring. Give anything runnable a usage example.** A reader meets the
docstring first, before `main()`, so write the docstring about what the program is *for*. How the
program works is in the code. (R5-02, NAR009)

Use the term of the field, such as `API`, `idempotent`, or `tuple`, in place of a longer description of the term.
Write one idea in each sentence. **Use one word for each thing. When the code has an identifier for the thing, use
the identifier.** When a docstring has `unassigned` and the code has `unattributed`, a grep for `unassigned`
returns only the docstring. (R9-09)

**Comments** in `nar:core` has the prose rules for comments and docstrings.

```python
"""Load a CSV file into a new SQLite table.

load_csv.py picks INTEGER, REAL, or TEXT for each column from the column's values, skips a row with a
value of another type, and lists the skipped rows on stderr. When the table exists, load_csv.py exits
with code 2 and doesn't write to the database.

Usage:
    $ python3 load_csv.py readings.csv readings.db measurements
    $ python3 load_csv.py readings.csv readings.db measurements --sample-rows 200

Exit codes:
    0  every row loaded
    1  one or more rows skipped
    2  unreadable file, unwritable database, existing table, or invalid arguments
"""
```

Required:

- what it does
- an example invocation per meaningful mode
- exit codes when there are more than two
- shape of input and output where the shape is not obvious from the arguments

`NAR009` enforces the docstring. For a module with a `__main__` block, `NAR009` also enforces the
example.
