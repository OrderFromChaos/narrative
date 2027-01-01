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

1. Clone your fork into a folder with the name `nar`.
   - Claude Code names the plugin after the folder.
   - When the folder has another name, your test session loads the released rules.
2. Make the change, and run `python3 build_skills.py`, which writes `skills/`.
3. For a rule or a review question, run one prompt in two new sessions:
   - one with the released plugin
   - one with `claude --plugin-dir /path/to/nar`
4. Run `python3 verify_docs.py` and `python3 hooks/tests/run_hooks.py`.
5. Open a PR with the same passages before and after the change.

## Agent edits

An agent may draft a rule. You must approve each changed sentence - agent taste is still imperfect (hence the code skill).

You may check [MANIFESTO.md](MANIFESTO.md) for common pathological agent habits and rule failure modes.

You may also use `/nar:rule-critic` to improve common failure modes in rules. The rule critic is best applied once or twice - too many uses will lead to brittle rules.

