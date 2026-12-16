---
name: cleanup
description: Clean up the comments and the code of a package, a folder or a codebase in the Narrative house style. A lead subagent runs the cleanup, so this session's context stays small. Only the user can run this command.
disable-model-invocation: true
argument-hint: "[the files or the package to clean up]"
---

<!-- cut: codex -->The user asked for a cleanup of code with this request: "$ARGUMENTS"<!-- end cut -->
<!-- cut: claude -->The user asked for a cleanup of code with the scope written after the skill mention.<!-- end cut -->

When the request is empty, ask the user which files or which package to clean up, and wait for the answer.

<!-- cut: codex -->Start one subagent of the type `nar:cleanup-lead` with this brief, and don't load another skill or open a source file for the cleanup:<!-- end cut -->
<!-- cut: claude -->Start one fresh subagent with this brief. Let the lead open the source files and load the cleanup skills.<!-- end cut -->

`Load nar:cleanup-lead with the Skill tool, and take the steps of nar:cleanup-lead for this user's request: REQUEST.
The user's limits: LIMITS.`

Replace REQUEST with the user's request. Replace LIMITS with each limit on files and commands in this session in the
user's words, or with `none`. Give the user the subagent's report as the subagent wrote the report.
