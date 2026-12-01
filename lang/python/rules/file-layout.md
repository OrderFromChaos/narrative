## File layout

```python
from __future__ import annotations   # types-last needs this import

import struct                        # plain imports, alphabetised
import sys
from pathlib import Path             # then `from` imports, alphabetised
from typing import NewType
                                     # TWO blank lines
                                     
LOG_PATH = Path('jsonl_logs/app.jsonl')     # tunable constants, grouped BY CONCERN
DEFAULT_DB_PATH = Path('app.db')
EXIT_SUCCESS = 0
EXIT_FAILURE = 1
                                     # one blank line
LOG = logging.getLogger(__name__)    # globals baked into the design sit apart


def main() -> int:                   # FIRST. A reader starts here
    ...


def stepOne(...) -> ...:             # workflow functions follow, in first-call order
def stepTwo(...) -> ...:
def leafHelper(...) -> ...:


### vocabulary #########################################################################

ScanId = NewType('ScanId', int)      # types go LAST, after the high-level design
class Outcome(Enum): ...
class ConfigError(RuntimeError): ...
@dataclass(frozen=True)
class ScanHeader: ...
```

- `main()` returns an exit code. Call it as `sys.exit(main())`. All executable code is in
  `main()`. (Q10)

- **Write a new file and a rewrite of a file in first-call order.** A caller goes above the callees. A rewrite is a
  refactor that changes most of the functions of a file. In another change, put a new function below a function that
  calls the new function, and don't move a function only to change the order. (R2-10, R15-order-scope)

- **Code at module level runs at import, so the code calls or subclasses only a name defined above the code.** Check
  for a constant whose value is an Enum member or a class. An annotation is safe, because the future import makes the
  annotation lazy. (R3a-03)

- **A constant whose value is an Enum member is legal in `### vocabulary` right after the Enum**, and nowhere else at
  module level. Don't contort the code around the rule. (R4-03)

- Order constants by concern. Constants a dev would look for at the same moment go together. All
  `_S` durations adjacent, then non-duration limits, then hosts, then wire literals. Type usually
  correlates, and concern decides. No blank lines inside the block. (R3a-16, R3a-15)

- 120 columns. Absolute imports only. Single quotes, and double quotes for docstrings and multiline strings.

- Separate logically self-contained blocks inside a function with **one blank line**. That is its
  only meaning here. Short guards written as a group stay grouped, and two adjacent two-line
  `if ...: raise` checks belong together. No blank line after a docstring. (R3a-01)

  **`verify.py` doesn't check blank lines.**
  Place a blank line by these five rules: (`R8-NAR008`, `R8-NAR008-rule`)

  - **don't put a blank line in a body of 8 lines or under**
  - blanks **recur into nested blocks**, and one loop body can take four
  - **a multi-line statement and the statement that consumes the result are
    one step**, so `executemany` then `commit`, and a constructor then the `return` of the
    constructor's result, stay adjacent
  - a blank precedes a `return` when the phase before the `return` is unrelated, and not when the
    returned value was just built
  - **length is not the trigger**, in either direction. A long statement doesn't get a blank line
    after the statement, and a short group of statements still gets a blank line before the next group

- If a guard grows to three lines because it logs before raising, move the log call into a
  `reject*()` helper that logs and returns the exception. The guards are two lines again and group,
  and the raise-site rule still applies. (R4-05)

- A `def` with >3 **positional** arguments puts each on a separate line with a trailing comma, even
  under 120 columns. **Calls are exempt.** A signature is read once and a call site is read
  everywhere, so the same rule applied to calls costs lines without buying clarity. (R2b-B1)

- **Keyword-only parameters do not count**, so a function may take any number of them. That is also
  the escape hatch at exactly four. Put `*` before the optional ones and they stop counting, and they read as optional in the signature anyway. (R5-06)

- Write a long string as implicit concatenation in parens. Never `"""` for data, because its whitespace
  becomes part of the value. (Q03)

