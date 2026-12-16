---
name: cleanup
description: "Clean up the comments and the code of a package, a folder or a codebase in the Narrative house style. A lead subagent runs the cleanup, so this session's context stays small. Only the user can run this command."
---

Use the absolute directory containing this SKILL.md for `<skill-dir>` in commands. First run the following command in the consumer repository, substituting that directory. It activates verification hooks when trusted and lists the skills this task requires. Read each required sibling SKILL.md and follow its instructions.

```sh
python3 "<skill-dir>/../../assemble.py" cleanup --codex
```

The user asked for a cleanup of code with the scope written after the skill mention.

When the request is empty, ask the user which files or which package to clean up, and wait for the answer.

Start one fresh subagent with this brief. Let the lead open the source files and load the cleanup skills.

`Load $nar:cleanup-lead by reading the installed skill instructions, and take the steps of $nar:cleanup-lead for this user's request: REQUEST.
The user's limits: LIMITS.`

Replace REQUEST with the user's request. Replace LIMITS with each limit on files and commands in this session in the
user's words, or with `none`. Give the user the subagent's report as the subagent wrote the report.
