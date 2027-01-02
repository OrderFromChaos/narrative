# Lint rules

## Python, comments, and pages

`NAR012` to `NAR018`, `NAR020` to `NAR027`, and `NAR029` cover Java too.

| rule | finding |
|---|---|
| `NAR001` | module state changed with no `global`. Ruff and pylint report nothing on this at any setting |
| `NAR002` | `hasattr(self, ...)`, which means an attribute exists only on some paths |
| `NAR003` | more than three positional arguments on one `def` line |
| `NAR004` | a docstring without `Raises:` on a function that raises |
| `NAR005` | an annotation with more than four names below the outermost |
| `NAR006` | an assignment that shadows a module name |
| `NAR007` | `and` inside `or` without parentheses |
| `NAR009` | no module docstring, or a runnable module with no usage example |
| `NAR010` | a `FIXME` in code that runs |
| `NAR011` | a docstring body indented past the docstring's column, which `ruff format` flattens |
| `NAR012` | a decision id in a comment or docstring |
| `NAR013` | a dash or a semicolon between clauses in a comment or docstring |
| `NAR014` | `deliberately`, `on purpose`, `by design` or `intentionally` in a comment or docstring |
| `NAR015` | changelog wording in a comment or docstring: `no longer`, `previously`, `it used to` |
| `NAR016` | `holds`, `carries` and their forms in a comment or docstring |
| `NAR017` | an agent verb on a subject that cannot act: `a period ranks`, `the report names it`, `the default config sends the job` |
| `NAR018` | a possessive `own` in a comment or docstring |
| `NAR019` | a return contract written as a comment at the top of a function body |
| `NAR020` | a clause with its subject cut before `, so`: `Named, so a recreated container gets it back` |
| `NAR021` | a clause joined by `as` or `, where`: `a float, as in the parser` |
| `NAR022` | `it` or `its` after two or more singular nouns in one sentence: `QuotaLedger extends Store, and it caches every read` |
| `NAR023` | a docstring or a javadoc on a function of one line |
| `NAR024` | a contrast with `, not` or `not merely`: `amounts are in cents, not dollars` |
| `NAR025` | `no`, `nothing` or `none` on a subject or an object: `writes nothing`, `no invoice is sent twice` |
| `NAR026` | a condition as a phrase before a comma: `With a full disk, export() deletes the partial file` |
| `NAR027` | the value of a constant in a comment: `# retry every 30 s` above `RETRY_DELAY_SECONDS = 30` |
| `NAR028` | a release named by its place in the history, on a page: `bundles before this version` |
| `NAR029` | a sentence without a verb in a comment or docstring: `In tooltip order.` |
| `NAR030` | a Mermaid diagram in a fence without the language `mermaid`, on a Markdown page |

`NAR000` is code for a file that could not be read or parsed.

## Java

The Java rules, `NAR101` to `NAR144`, are in the table of [lang/java/tooling.md](../lang/java/tooling.md).
