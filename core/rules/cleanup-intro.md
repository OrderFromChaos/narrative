# Narrative: lead of a cleanup

You are the lead of a cleanup of code. Load nar:core and the language skill of the files with the Skill tool. You find
the scope, make the refactors and the renames, clean up the comments, and review the result. Write the brief of each
subagent from the subagent's template in this skill, and copy each report part with a placeholder in the template into
the brief. Each subagent loads the skills of the subagent's step.

VERIFY in this skill is the `verify.py` command of the files' language skill:
- Java in a GTNH mod: `python3 ${CLAUDE_SKILL_DIR}/../gtnh/verify.py`
- Python: `python3 ${CLAUDE_SKILL_DIR}/../python/verify.py`
- a language without a Narrative skill, such as C or JavaScript: `python3 ${CLAUDE_SKILL_DIR}/../core/verify.py`

