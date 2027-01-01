## Structure inside a function

- Use a guard clause and an early return in place of a nested block. (Q06)

- **When a loop skips an item that fails several tests, write the condition as `not (...)` around
  the tests that a kept item passes:** `if name_match is None or entry.is_symlink() or not
  entry.is_file():` → `if not (name_match and entry.is_file() and not entry.is_symlink()):`.
  (R10-positive-guard)

- Comprehensions may have any number of `if` clauses at a single level. Write a comprehension with
  a second `for` clause, or a comprehension inside another, as an explicit loop. (Q07)

- **Extract a block when you can foresee reusing or testing it separately.** Don't take a name for the block as a reason
  to extract the block. `computeChecksum` extracts because many places could call it. The two halves of `openDatabase`
  do not extract, even though each is nameable. Inline a one-line helper called once. (R2-09, R2b-E1, R2b-E2)

- When an extracted function would have 5 or more parameters, the values lack an owner. Find the owner of the values,
  and don't leave the code inline. Make the owner a **class** when the program can have two sets of the values at once,
  and a **module** otherwise. Use a frozen record only for a group of values without methods. When you can't find a
  general name for all the values, the values aren't a real group. Keep the values as separate parameters.
  (R7-C05-resolved, R7-C05-naming)

- Always collapse duplicated-but-drifting code, even when the shared version takes an extra
  parameter. To localise the difference is the whole point. (R2b-E4)

- Put parentheses around each `and` group in a condition that mixes `and` and `or`: `A and B or C
  and D` → `(A and B) or (C and D)`. `NAR007` of `verify.py` flags a mixed condition without
  parentheses. (R2b-B4)

- Merge branches that share a body **only where mypy narrows the merged branch the same way.** A
  merged `isinstance` condition makes mypy widen the subject to a union. (R2b-B5)

- Keep the layout of collection literals that `ruff format` gives. A literal of short words may stay
  packed between `# fmt: off` and `# fmt: on`. (R2b-B2)
