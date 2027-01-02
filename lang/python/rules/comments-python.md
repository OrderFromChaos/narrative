## Comments in Python

These rules add to **Comments** in `nar:core`. Each heading below is the name that `nar:core` uses
for the rule.

### Library facts

Check a fact about a library, in the standard library or a dependency, against the code or the documentation
of the library. (R11-rewrite-from-code)

### Source facts

Write a fact about a value from outside the code above the code that reads the value (J1-F12):

```python
# databases written before 2025-04-03 lack the account_id column
account_id = row['account_id'] if 'account_id' in row.keys() else None
```

### Decoding aids

- `SIZE_PATTERN = re.compile(...)  # number, then an optional binary unit suffix`
- `HEADER = struct.Struct('<HI')  # a little-endian 2-byte count, then a 4-byte offset`
- a regex, with a string the regex matches and one the regex rejects:
  ```python
  # matches:
  # `search_v2`
  # `db-host`
  # rejects:
  # `x.y`
  BARE_KEY = re.compile(r'[A-Za-z0-9_-]+')
  ```

(R10-Q42, R10-Q46, R10-regex-sample, R10-regex-literals)

### Fence

- `# joinpath() drops the base before an absolute part. Strip the leading slash too` →
  `# joinpath() alone drops the base before an absolute part such as '/etc'`
- `# isdigit() admits non-ASCII digits such as '²'. Check isascii() too` →
  `# isdigit() alone admits non-ASCII digits such as '²'`
- the `X would` form in full:
  ```python
  # read_text() would turn \r\n and \r into \n, even inside a quoted CSV field
  csv_bytes = csv_path.read_bytes()
  ```

(R10-fence-form, R10-fence-fact, R10-fence-alternative, R15-fence-breaks)

### Depth

```python
# The vendor API returns at most 100 rows per page, and doesn't return a total count. After a full last page, the next
# request returns an empty page.
while len(page := fetchPage(cursor)) == PAGE_SIZE:
```

(R10-depth-example)

### Placement

Put a comment on an argument above the call that passes the argument, such as above
`pendulum.parse(raw_at, tz=None)`. (R10-argument-placement)

### FIXME

`verify.py` reports a `FIXME:` as `NAR010` when `main()` or code at module level calls the function that has the
`FIXME:`, directly or through other functions. Fix each `NAR010` before the merge. In a function without a caller, a
`FIXME:` is a note for a developer who adds a call to the function. In a module without a `main()` function or an
`if __name__ == '__main__':` block, `verify.py` treats each function as called. (R8-D02)

### noqa

The exceptions to **Never add a `noqa` yourself** of `nar:core` (R11-findings) are the `# ruff: noqa: TID251` lines
of R8-D10 and R7-D04 in **Data at boundaries**.

### Pages

Pass the path of each page to `verify.py`:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" README.md docs/report.html
```

