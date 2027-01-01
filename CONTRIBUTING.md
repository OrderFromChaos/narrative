# Contribution Guide

Changes which benefit the goals in [MANIFESTO.md](MANIFESTO.md) are welcome!

This can mean:
- contributing human -> agent session feedback using /nar:flag
- code changes that reduce human QA effort
- code changes that improve on (base model + nar skill) output
- code changes that improve usability, such as support for new harnesses, fewer skills, etc.

## Contributing session feedback

1. Correct the agent as you normally would.
2. Type `/nar:flag` at the end of the session. (NOTE: /nar:flag will warn you if you are in a private repo or potentially submitting sensitive information)
3. Open the link to the filled-in GitHub issue.
4. Take out anything you don't want, and submit the issue.

To report only some session texts, say which ones, such as `/nar:flag the user-facing UI text`.

## Code changes

Use the first kind of fix that works:

1. a check and a test case in `core/` or `lang/`
2. a review question in `core/tools/verifycore.py`, which an agent gets after the draft
3. a rule in `core/rules/`, `lang/*/rules/`, `page/`, or `repo/rules/`

Write rules as imperative, FPLG-compliant blocks, and add a short example of rule compliant edits.

Federal Plain Language Guideline (FPLG) compliance means:
- Using "must" for an obligation
- Using "must not" for a prohibition
- Using "may" for a discretionary action
- Using "should" for a recommendation

Then take these steps:

1. Make the change, and run `python3 build_skills.py`, which writes `skills/`.
2. For a rule or a review question, compare the released rules with your rules. You don't have to install your version.
   Paste this prompt into a session in your checkout, with your task and the skill that you changed:

   ```text
   Start two subagents with this task: TASK
   Tell each subagent to open its rule files in full first, and not to load a nar: skill.
   - Subagent 1: the SKILL.md files of core, repo, and python in the installed nar plugin
   - Subagent 2: the SKILL.md files of core, repo, and python in skills/ of this checkout
   Don't tell the subagents what the change is. Show me the two results side by side.
   ```

   Alternatively, run `./install.sh python` to install your version as a separate skill, `/narrative-python`. The
   released `/nar:python` stays as it is. Run `./install.sh python` again after each change.

3. Run `python3 verify_docs.py` and `python3 hooks/tests/run_hooks.py`.
4. Open a PR with the same passages before and after the change.

## Agent edits

An agent may draft a rule. You must approve each changed sentence - agent taste is still imperfect (hence the code skill).

You may check [MANIFESTO.md](MANIFESTO.md) for common pathological agent habits and rule failure modes.

You may also use `/nar:rule-critic` to improve common failure modes in rules. The rule critic is best applied once or twice - too many uses will lead to brittle rules.

