## File layout

```python
from __future__ import annotations   # an annotation can then name a class defined lower in the file

import logging                       # plain imports, alphabetised
import struct
import sys
from dataclasses import dataclass    # then `from` imports, alphabetised
from enum import Enum
from pathlib import Path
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

- Return an exit code from `main()`. Call it as `sys.exit(main())`. Put all executable code in
  `main()`. (Q10)

- **Write a new file and a rewrite of a file in first-call order.** Put a caller above the callees. A rewrite is a
  refactor that changes most of the functions of a file. In another change, put a new function below a function that
  calls the new function, and don't move a function only to change the order. (R2-10, R15-order-scope)

- **Code at module level runs at import, so call or subclass only a name defined above the call.** An annotation is
  safe, because the future import makes the annotation lazy. (R3a-03)

- **Define a constant whose value is an Enum member or a class right after the Enum or the class in
  `### vocabulary`**, and nowhere else at module level. (R4-03)

- Order constants by concern. Put constants a dev would look for at the same moment together. All
  `_S` durations adjacent, then non-duration limits, then hosts, then wire literals. Type usually
  correlates, and concern must decide. No blank lines inside the block. (R3a-16, R3a-15)

- Keep each line within 120 columns. Use absolute imports only. Use single quotes, and double quotes for docstrings and
  multiline strings.

- Separate self-contained groups of statements inside a function with **one blank line**. Put
  adjacent short guards in one group of statements, such as two adjacent two-line `if ...: raise`
  checks. Don't put a blank line after a docstring. (R3a-01)

  **`verify.py` doesn't check blank lines.**
  Place a blank line by these five rules: (`R8-NAR008`, `R8-NAR008-rule`)

  - **don't put a blank line in a body of 8 lines or under**
  - apply these rules inside each nested body too, so a loop body may have four blank lines
  - **put a multi-line statement and the statement that uses the result in one group of
    statements**, so `executemany` then `commit`, and a constructor then the `return` of the
    constructor's result, stay adjacent
  - put a blank line before a `return` when the statements above the `return` don't build the
    returned value
  - **above 8 lines, ignore the length of a statement**: don't put a blank line after a long
    statement, and put a blank line between two short groups of statements

- If a guard grows to three lines because it logs before raising, move the log call into a
  `reject*()` helper that logs and returns the exception. Each guard is then two lines, and the
  guards form one group of statements. (R4-05, Q23)

- In a `def` with more than 3 **positional** parameters, put each parameter on a separate line, with
  a trailing comma, even under 120 columns. **Calls are exempt.** (R2b-B1)

- **Keyword-only parameters do not count**, so a function may take any number of them. That is also
  the escape hatch at exactly four. Put `*` before the optional ones and they stop counting, and they read as optional in the signature anyway. (R5-06)

- Write a long string as implicit concatenation in parens. Don't write data as a `"""` string,
  because the indentation of the string's lines becomes part of the value. (Q03)
