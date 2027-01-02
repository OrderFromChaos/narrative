### Setup

Once per machine, make one lint venv and reuse the venv across projects. A venv per project means
a separate install of about 430 MB in each. (R10-setup)

Linux and macOS:

```bash
uv venv --python 3.11 ~/.local/share/narrative/lintenv
uv pip install --python ~/.local/share/narrative/lintenv/bin/python -r "${CLAUDE_PLUGIN_ROOT}/core/tools/requirements-lock.txt"
```

Windows (PowerShell):

```powershell
uv venv --python 3.11 $env:LOCALAPPDATA\narrative\lintenv
uv pip install --python $env:LOCALAPPDATA\narrative\lintenv\Scripts\python.exe -r "${CLAUDE_PLUGIN_ROOT}/core/tools/requirements-lock.txt"
```

When `requirements-lock.txt` changes in a skill update, run the `uv pip install` line again.
`install.sh` and the plugin installer copy `requirements-lock.txt` and leave the venv unchanged.
`verify.py` uses this venv by default, and when the venv is missing, `verify.py` prints the `uv venv`
command and the `uv pip install` command for the current platform. Pass `--venv` for a venv at another path. On
Windows, run scripts with `py` or `python` wherever `python3` appears in this document.

Once per project, merge `${CLAUDE_PLUGIN_ROOT}/lang/python/tools/pyproject-snippet.toml` into the project's
`pyproject.toml`, or copy `pyproject-snippet.toml` as the `pyproject.toml` of a new project. The file must be named
`pyproject.toml`. Ruff reads a config file with any other name as a `ruff.toml`, where the keys are at
the top level and not under `[tool.ruff]`. `verify.py` checks the name, and exits 2 for any other name.

