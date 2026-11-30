# Tooling

Every claim here was tested by running the tool against a fixture that breaks the rule. **Enabling a
rule does not make it fire. Test it.**

Tested with ruff 0.16.3, pylint 4.0.7, mypy 2.3.1 and vermin 1.8.0, against the 3.11 floor.

## Environments

Use **uv** for environments and packages, such as `uv venv`, `uv add`, and `uv run`. Don't use pip or
virtualenv directly. (R10-uv)

`requirements-lock.txt` pins the tools below, plus `hypothesis` and `pendulum`, which the style
requires, and spaCy with spaCy's `en_core_web_md` model for `agentverbs.py`.

## The split

| Layer | Job |
|---|---|
| `ruff format` | all whitespace, line breaking, quote normalisation |
| `ruff check` | imports, annotations presence, bugbear, quotes, banned APIs, bare except |
| `pylint` (naming only) | `mixedCase` functions. **The other linters can't require this** |
| `mypy --strict` | type correctness |
| `checks.py` | the residual rules no tool implements. It uses only the standard library, so it runs alone with any `python3` at 3.11 or later: `python3 checks.py src/ --select NAR001`. `checks.py --summaries` and `--refactor-candidates` print the sixth and the seventh review list |
| `agentverbs.py` | `NAR017`, an agent verb on a subject that cannot act, `NAR020`, a clause with no subject before `, so`, `NAR021`, a clause joined by `as` or `, where`, and `NAR022`, `it` or `its` after two or more singular nouns in one sentence, from a spaCy parse. `agentverbs.py --review` and `--pronouns` print a review list instead |
| `prose.py` | the passages of a Markdown, HTML, or plain text file, for `checks.py` and `agentverbs.py` |
| `rewrap.py` | the re-wrap of every language: the paragraphs of a comment or docstring, filled up to column 120. `checks.py --rewrap` runs it, and `NAR125` flags a paragraph that the re-wrap would change |
| `verify.py` | running all of the above correctly, with the toolchain and config guards |

Run order matters: `checks.py --rewrap`, `ruff check --fix`, then `ruff format`, then `pylint`,
`mypy`, `checks.py`, `vermin`, `agentverbs.py`.
`verify.py` runs them in that order, so use `verify.py` rather than reproducing the sequence.

A Markdown, HTML or plain text file named to `verify.py` gets the wording checks of `checks.py` and
`agentverbs.py` only. A directory expands to its Python files. In a page, `<!-- noqa: NAR017 -->`
silences a code on the same line.

## The config

**`pyproject-snippet.toml` is the config. Read the file rather than this section for the settings
themselves**, because a second copy of them drifts. Below is *why* each non-obvious
setting is there.

`disallow_any_explicit` is not part of `strict`, so a false value is the default. It is in the
snippet to record the decision.

**`global-statement` (W0603) must stay disabled.** `NAR001` *requires* a `global` declaration on
mutation and W0603 *complains* about every `global`, so conformant code could never be pylint-clean
and the gate would be unusable. If you want an inventory of module-state touch points,
`grep -rn '^\s*global '` gives that inventory without breaking the gate.

## Mutation without `global`

The `global` rule (R2b-G1) is about **mutation**, and a read of the name doesn't count. `global XYZ` at the top of a
function is a warning sign. The function has side effects on module state. Read-only access is
exempt.

Python already enforces half of this. A module name cannot be *rebound* without `global`, because
without `global`, Python silently binds a local instead.

The tools don't enforce the other half:

```python
SAMPLE_CONFIG: dict[str, int] = {}


def loadConfig(data: dict[str, int]) -> None:
    SAMPLE_CONFIG.clear()        # module state changed
    SAMPLE_CONFIG.update(data)   # module state changed
    SAMPLE_CONFIG['x'] = 1       # module state changed
```

The sample mutates module state without a `global`, and Python doesn't raise an error. Verified: **neither `ruff check --select ALL` nor
`pylint --enable=all` has a finding for the undeclared mutation.** Both have findings for other
things in the file, such as a missing docstring and a non-conforming function name. That gap is
`NAR001`, and `NAR001` is the highest-value check in the set.

`NAR006` covers the adjacent bug. A bare `NAME = x` that shadows a module-level name creates a
local, so the module value silently never changes.

## Verified firing

| Rule | Tool | Code | Confirmed |
|---|---|---|---|
| `mixedCase` function/method names | pylint | `C0103` | `snake_case_function` fails |
| PascalCase classes | pylint | `C0103` / ruff `N801` | `scanSession` fails |
| snake_case locals and args | pylint / ruff | `C0103` / `N806` | `reallyLongLocal` fails |
| Attribute assigned outside `__init__` | pylint | `W0201` | `self.frame_buffer` fails |
| Relative imports | ruff | `TID252` | `from . import sibling` fails |
| Import grouping and order | ruff | `I001` | fires |
| Missing annotations | ruff + mypy | `ANN001/201/204`, `no-untyped-def` | both fire |
| Double quotes | ruff | `Q000` | fires |
| Bare `except:` | ruff | `E722` | fires |
| Mutable default arg | ruff | `B006` | fires |
| `pydantic` import | ruff | `TID251` | fires with the custom message |
| Trailing comma on a split construct | ruff | `COM812` | fires, autofixable |

## Gotchas

**`ruff format` collapses a 4-arg signature back onto one line** unless the signature ends with a
magic trailing comma. When the comma is there, the signature stays exploded. When the comma is missing, `ruff
format` joins the signature onto one line.

So the ">3 args goes multiline" rule in `SKILL.md` survives only because of the trailing comma.
`COM812` is therefore *enabled*, against the general ruff advice to disable `COM812` alongside the
formatter. Here `COM812` is the mechanism that makes the rule stick.

**The tools don't force the split in the first place.** Neither `ruff check` nor `ruff format` touches a
4-arg signature written on one line under 120 columns. That is `NAR003` in `checks.py`.

**`multiline-quotes = 'single'` conflicts with the formatter.** Ruff prints a warning, and the
formatter writes double quotes regardless. Set it to `'double'`. The change doesn't cost anything. The style
doesn't use `"""` for data strings anyway (implicit concatenation in parens instead, Q03), so multiline quotes
only ever appear in docstrings.

**`ruff format` deletes the blank line between `class X:` and the first method**, and collapses two
blank lines between methods to one. Take the formatter defaults: 2 blank
lines between top-level definitions, 1 between methods, none after the `class` statement.

**`ruff format` strips the common leading indent from a docstring body.** A docstring whose body is
*entirely* an indented block therefore loses the indent, and a pasted table, log line or conversion
sample loses alignment:

```python
"""Summary line.          -->    """Summary line.

    TEAM      USED                TEAM      USED
    platform  800G                platform  800G
"""                             """
```

When one line of the body is at the docstring's column, the block is left alone.
`NAR011` checks this, with the same result as `ruff format` on every form tested. The forms are a module docstring
whose body is all indented, a function docstring whose body is indented past the `def`, and an
anchored block that ruff leaves alone (R9-08).

A second trap comes with pasting a real file. A blank line inside the sample becomes a
whitespace-only line once the block is indented, and ruff reports that line as `W293`. Strip the
trailing space.

**mypy reports `import-not-found` for banned libraries** before ruff gets to say why. Read the ruff
message first.

**Two blank lines after the import block is an isort setting.** The count isn't a formatter setting. This one
is backwards from expectation. `ruff format` *preserves* two blank lines quite happily.

The autofix of `I001` in `ruff check` deletes the second one, because the isort setting
`lines-after-imports` defaults to 1 before a statement. When `lines-after-imports = 2` is
missing, `ruff check --fix` silently undoes the rule every time (R3a-14).

**Moving a constant inside a function takes two escapes.** An `ALL_CAPS` name on a function-local
constant (R3a-12) trips ruff `N806` and pylint `C0103`, once per constant. The count reaches double
figures in any file that follows the placement rule. Hence `N806` in the ignore list, and on the
pylint side:

```toml
variable-rgx = '^([a-z_][a-z0-9_]*|[A-Z][A-Z0-9_]*)$'
```

Use `variable-rgx`, and leave `good-names-rgxs` unset. `variable-rgx` relaxes only *locals*, so a mixedCase local, a
mixedCase argument, and a mixedCase attribute still fail pylint.

When `N806` is ignored, mixedCase locals pass ruff but still fail pylint, so coverage survives
(R3a-13).

**The `SIM114` autofix makes code worse, so the config disables `SIM114`.** Applied to two adjacent
`elif` branches with the same body, it produced:

```python
elif (
    isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
    and node is not func
    or isinstance(node, ast.ExceptHandler)
    and node.name
):
```

The result is semantically correct, because `and` binds tighter than `or`. But the reader now has to
apply operator precedence to recover two cases that were plainly separate before. That is the rote
parsing the no-diffing principle (R2b-P0) exists to eliminate.

Explicit parentheses fix the readability and **lose type narrowing**. That is the stronger
objection. **The loss happens only when the merged branches narrow the same attribute access to
different types.** Here `node.name` is `str` on an `ast.FunctionDef` and
`str | None` on an `ast.ExceptHandler`, so merging widens `node` back to a union and the attribute
with `node`:

```
error: Argument 1 to "add" of "set" has incompatible type "str | None"; expected "str"
```

Two separate `elif` branches each narrow `node` to one type, so `node.name` is `str`. Merge only
where mypy narrows the merged branch the same way. Where it does not, narrowing wins (R2b-B5).
`NAR007` enforces the parentheses for the cases where merging is fine.

**`ruff format` puts one item per line in any collection literal that does not fit on one line**,
with or without a trailing comma.

The only escape is a `# fmt: off` / `# fmt: on` fence. Keep that fence for word-list-shaped
literals where packing reads better (R2b-B2).
