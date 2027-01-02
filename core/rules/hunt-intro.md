# Narrative: hunt for refactors and renames

These rules are the Narrative rules for a Hunt in a cleanup of Java in a GTNH mod. The rules cover comments that a code
change can make unnecessary, names and the words of names, and the rules of the Java code.

Run `verify.py` for the words of a new name:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/verify.py" PACKAGE --words --name NAME... --proposed FILE
```
