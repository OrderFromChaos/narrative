# Hunt list

I recommend two changes to **Cleaning up a codebase** (`R15-codebase-cleanup`) in `core/rules/writing-a-comment.md`: the
hunters get review list 7 of the base, and a change of output stops being a reason to leave a refactor out. In the loom
run `codebase` of 2026-11-30, the procedure ran in full and scored 4 of 11 refactors. Five refactors were within
reach of the agent and weren't made.

## Evidence

**List 7 of the base had three of the refactors, and the agents didn't read the list.** The lead agent ran `verify.py`
on the base before the hunt. The run had 63 refactor candidates, and three were checklist refactors:

| Refactor | Entry of list 7 at the base |
|---|---|
| 2 `enforcePositiveInt()` | `config.py:100: same shape as store.py:774 _readPositiveInt()` |
| 7 `copy_of` | `vocabulary.py:108: field comment: the template this task was spawned from` |
| 8 `written_at` | `vocabulary.py:191: field comment: when the entry was written` |

The last line of that run is `Take Prose review from the next run`, because two checks failed. The lead agent didn't
open the lists, and by step 1 the lead agent doesn't give list 7 to the hunters. The hunters named neither field
comment. In the arm `split-rule`, the agent read the lists before the first edit and made refactors 7 and 8.

**The lead agent dropped each item of the hunt that changed an output.** Hunter A gave each refactor a risk. The lead
agent made each item with the risk `none` or `the JSON shape stays the same`, and dropped or only half made the three
items with a change of output:

| Item of hunter A | Risk of hunter A | Refactor | In the copy |
|---|---|---|---|
| 8, `ConfigError` of a form value to `FormError` | some error headings and status codes change | 3 | dropped, and asked as a question |
| 9, shared input checks | error message wording | 2 | the form checks shared, the config and store checks left out |
| 11, duplicated walks and validators | error message wording | | the walk shared, the validators left out |

Hunter B named refactors 2 and 3 too. The brief of the lead agent for its subagents then made the bar a rule: `the
behaviour stays identical: the same HTML, JSON, error messages`. The lead agent wrote the merged list only in its
thinking, so the drops aren't in the report. By step 2, a difference in the output is a change you meant or a
defect. The lead agent took each difference as a defect.

**Refactors 1, 4 and 10 aren't duplication.** One function for two rhythms, a parse at import, and an explicit stack in
place of recursion don't repeat code, so list 7 doesn't have them. Neither hunter named them. This proposal doesn't
cover them.

## Wordings

Step 1, with the new sentence last:

> 1. **Hunt.** Give two subagents with a fresh context the scope and the question of the author of Narrative: `[are
>    there] situations where comments are used as a mitigation measure to avoid doing a code refactor?` Each subagent
>    reads every file, and returns a ranked list of refactors with the files, the comments that each refactor makes
>    unnecessary, and the net LOC. Merge the two lists. **Before the hunt, run `verify.py --cleanup` on the base, and
>    give each subagent review list 7 of the run, even when a check of the run fails.**

Step 3, with the new sentences after the first:

> 3. **Make the refactors of the list in one tree.** **Write the merged list in the report, with each refactor made or
>    left out.** Leave out a refactor only when you find a reason against the refactor during the work, and give the
>    reason in the report. **A change of an output, such as an error message or a status code, isn't a reason. Make
>    the refactor, and list the change of behaviour.** (R15-clear-behaviour)

## Questions

**Enforcement.** Both wordings are rules without a check. A check is possible: the lead agent writes the merged list to
a file, `verify.py --cleanup` prints each entry as a review list, and the Stop hook blocks a turn with an unread
entry, as the hook does for the other lists. I recommend the wordings first, and the check only if the lead
agent ignores the wordings in a run.

**The test.** I recommend one loom run with the two wordings, scored against the 4 of 11 of `codebase`. Refactors 2,
3, 7 and 8 are the test. With the four made, the score is 7 of 11, the pass mark of `checklist.md`, and refactors 1, 4
and 10 are still missing. Loom shaped this proposal, so a pass is evidence that the wordings can work. A test on
another codebase is the test of generalization.

## Weaknesses

- **One run of evidence.** Each finding comes from the transcript of `codebase`. Another run can drop the items for
  another reason.
- **List 7 is mostly field comments.** 58 of the 63 entries of the base are field comments, and most of them pass the
  keep test, such as `1 to 12` on a month. A hunter can skim a long list as it skims a comment.
- **A change of output can be a defect.** By the second wording, the agent makes the refactor and lists the change.
  The user reads each change in the report, and a wrong error message reaches the user only through that list.
