## Structure inside a method

- Return early from a method when a guard fails, and leave the rest of the method unnested. (Q06)

- **Write a skip guard as the negation of what a valid item is.**
  `if (!matchesName || Files.isSymbolicLink(path) || !Files.isRegularFile(path)) continue;` →
  `if (!(matchesName && Files.isRegularFile(path) && !Files.isSymbolicLink(path))) continue;`
  (R10-positive-guard)

- **When a stream lambda would have another stream inside the lambda, write a loop.** Write a loop in place of a
  stream in a per-frame or draw method too. `NAR103` flags a stream inside a stream lambda. (J1-P06, Q07)

- **Extract a block when you can foresee a second caller of the block, or a separate test of the block.** Don't take a
  name for the block as a reason to extract the block. Inline a one-line helper that has one caller. (R2-09, R2b-E1,
  R2b-E2)

- When an extracted method would have 5 or more parameters, the values lack an owner. Move the values to an owner, and
  don't leave the code inline. Use a **class** when the program can have two sets of the values at once, and a final
  utility class with a private constructor and static methods otherwise. Use a record only for a group of values without
  methods. When you can't find a general name for all the values, the values aren't a real group. Keep the values as
  separate parameters. (R7-C05-resolved, R7-C05-naming)

- **Merge copies of code that have drifted apart into one method, even when the merged method takes an extra parameter
  for the difference.** One method puts the difference in one place. (R2b-E4)

- In an expression with both `&&` and `||`, put each `&&` group in parentheses: `(a && b) || (c && d)` in place of
  `a && b || c && d`. `NAR123` flags the form without parentheses. (R2b-B4)
