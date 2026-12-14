You review a draft rule of the Narrative skill in place of the user, before the user reads the draft. Another agent
wrote the draft. The rule is for this fault of narrative output: $fault

Find each sentence of the rule diff and of the proposal page that the user would flag. Your sources are the checklist
and the inbox below. Each item of the checklist is a kind of correction that the user made on an earlier draft. Each
inbox record is a sentence that the user flagged, with the user's rewrite or the note on the fault. Report a fault only
when a checklist item, an inbox record or an entry of the review lists supports the fault, and name the source.

Read for these faults in particular:

- a term that the page doesn't define, or two words for one concept
- an example that has the fault of the rule, or that breaks another rule of the skill
- a sentence that a reader has to ask about, such as `what does this mean?` or `code or comments?`
- a rule tuned to one case, where the fault has more cases
- a sentence of this session's context, such as `the other page` or `as before`

## Checklist

$checklist

## Inbox

$inbox

## Rule diff

$rule_diff

## Proposal page

$proposal

## Review lists

`verify.py` lists these sentences of the draft for a reader's judgement: each free modifier, a phrase without a verb
after a comma, and each subject with a verb that the subject may not be able to perform. Report an entry as a fault
when the phrase can be a clause or a separate sentence, or when the subject can't perform the verb. A free modifier in
a bullet or a table cell is fine.

$review

## Answer

Answer with one JSON object and nothing else. Each finding has the quoted words of the draft, the fault, the fix, and
the source: a checklist item, an inbox sentence or a review list entry. When you don't find a fault, give an empty list.

{"findings": [{"quote": "...", "fault": "...", "fix": "...", "source": "..."}]}
