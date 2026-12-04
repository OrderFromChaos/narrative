## Module state

- Declare `global` when a function mutates module state. A read is exempt. (R2b-G1)

- Ruff and pylint don't flag these mutations of module state, and `NAR001` does:
  - `CONFIG.clear()`
  - `CONFIG['k'] = v`
  - `CONFIG.attr = v`

- `NAR001` also flags a call to a method of a module name when the method name matches one of two
  lists of `checks.py` (V-03):
  - `MUTATING_METHODS`, the mutating methods of a list, a dict, and a set, such as `append`,
    `update`, and `clear`
  - `MUTATING_PREFIXES`, such as `set`, `add`, `register`, and `close`, alone or before a capital
    letter: `addHandler` matches, and `address` doesn't

  Declare `global LOG` in a function that calls `LOG.addHandler(...)`, even when the function
  doesn't rebind `LOG`.

- Declare each attribute in `__init__`, and don't test an attribute with `hasattr(self, ...)`. (Q04)
