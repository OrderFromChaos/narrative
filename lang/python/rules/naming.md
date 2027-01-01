## Naming

- Module filenames `snake_case`. Functions and methods `mixedCase`. Classes and types `PascalCase`. Variables and
  parameters `snake_case`. Module constants `ALL_CAPS`. **In a PR to another project, match the naming of the project.**
  Check the names of the project before you write a name.

- Spell names out. No `img_arr`, `cfg`, `idx`. (Q11)

- **Start a function name with a verb. In a function that returns a value, make the object of the verb the returned
  value.** `parsePolicy`, `readManifest`, `extractPackagesFromLockfileText`, `computeDeletionCutoff`. A predicate is
  the exception (see the predicate bullet). Rename a name built from a preposition: `policyIn(manifest)` →
  `parsePolicy(manifest)`. (R9-03)

- **Write a name that is clear without its module**, and do not count the module qualifier toward the name.
  `requirements_lock.packagesIn` is clear at the call site and unclear at the definition, and neither ruff nor mypy
  flags a second `packagesIn` in a second module. **Use each function name once among the module-level functions of a
  package.** (R9-03, R7-B06)

  Write the clear name, also when the clear name is the longer one.

- A predicate returns a bool. Name a predicate with an adjective and no verb: `isReadyForScan` → `readyForScan`, and
  `checkBelowMinimum` → `belowMinimum`. (Q12) Keep the name that Python gives a dunder or protocol method.

- **Do not restate a domain type in a parameter name**: `rebin_config: RebinConfig` →
  `config: RebinConfig`. (Q11)

- **When the type of a parameter constrains only the shape of the value, such as `Path` or `str`, name the value in
  the parameter name.** `path: Path` → `policy_json_path: Path`, and `text: str` → `manifest_text: str`. Keep a
  prefix with the name of the value. Q11 cuts only a prefix with the name of the type.

- **Give raw and parsed forms different names.** Prefix the raw form with `raw_`: `raw_at: str` from
  the file, `at: DateTime` once parsed. (R10-raw-names)

- **Restate the type where the bare name would shadow an import.** After `import store`, `store: Store` →
  `results_store: Store`. (R8-B06-Q11)

- Import a class by name: `pathlib.Path` → `from pathlib import Path`. Call a function through its module, such as
  `json.loads` or `struct.unpack`. (R3a-08)
