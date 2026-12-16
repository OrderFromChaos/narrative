---
name: code
description: "Write or review code in the Narrative house style in a repository with more than one language, such as a GTNH mod with Python scripts. Loads the rules of each language the repository has: Python, and Java in a GTNH build. Use when a change spans languages; for one language, $nar:python or $nar:gtnh load less. For C, C++, JavaScript, TypeScript, or Verilog files, $nar:code also loads $nar:repo and names the verify.py of $nar:core."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" code --codex
```

Load each skill the detector names, in the order printed.
