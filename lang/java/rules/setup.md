### Setup

The Java skill uses the lint venv and the prose checks of the Python skill. Make one lint venv for
each machine. (R10-setup)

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

The Gradle toolchains of the project provide the JDK of the project (8, 17, or 25), and a JDK 25 for Checkstyle and
PMD. On the first run of `verify.py`, Gradle downloads PMD 7.28.0 and Checkstyle 13.5.0 from Maven Central. The setup
doesn't change a file of the project.
