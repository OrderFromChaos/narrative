# Rule Draft Critic

A critic agent that has not seen the session reads one draft rule or proposal page against the items below, before the user sees the draft. Each item is a fault the user corrected in an earlier session. An item with a rule id is a fault that the Narrative skills already cover, and **Gaps** has the faults that a Narrative rule doesn't cover yet.

## Procedure

1. Read the draft, each example of the draft, and the rules that the draft touches.
2. Apply each item of **Items** and **Gaps** to each sentence and each example of the draft.
3. Report each failure with the item id, the sentence of the draft, and a rewrite. Leave a passing item out of the report. Don't edit the draft.

## Items

### Wording

- **C01. Name a person or a program as the subject of each verb of an act, in the rule and in each example.** (`R12-agentverb-rulings`, `R12-name-the-actor`) "PR N can't 'pass' something" (09b18aec)
- **C02. Cut an article that doesn't change the meaning.** (`R10-terse-narrow`) "what does 'the' add here?" (e06de46e)
- **C03. Put a list of more than two items in bullets.** (`R12-bulleted-list`, `R13-bullets`) "use bullet points instead of a paragraph long sentence" (09b18aec)
- **C04. State each fact once.** (`R13-once`) "I don't understand what this is trying to say, possibly because it repeats itself 3 times" (09b18aec)
- **C05. Write each claim for the cases it covers, and name the cases.** (`R10-case-coverage`) "A non-specific claim like this implies maybe there are other ones" (e06de46e)

### Terms

- **C06. Name the thing that each phrase refers to, so the phrase reads without the session.** (`R10-referent`, `R13-standalone`, `R13-ask-about`) "Each item? Seems unclear out of context." (e06de46e)
- **C07. Give each term one meaning, and each thing one name.** (`R13-one-meaning`) "I just don't like 'type' in general, it implies it's about code types" (0ec3030a)
- **C08. Replace a coined label with the name in the system or a plain description.** (`R13-no-coined`) "what does this mean? You really should make sure these proposals pass /nar:proposal" (6142cdb6)

### Proposal content

- **C09. Leave out what the reader knows, such as a call to action to a reviewer who is reviewing.** (`R13-reader-knows`) "please don't include calls to action like this in general, the maintainers know they are supposed to review the PR already" (e06de46e)
- **C10. Check that each inference follows from the evidence given for the inference.** (`R13-check-claims`, `R13-no-overclaim`) "That doesn't imply that the depot managers are the readers" (0ec3030a)
- **C11. Support each weakness with evidence from a run, and leave out a risk without such evidence.** (`R13-weaknesses`) "agents are trained to try and be helpful, I have not noticed this behavior in practice" (6142cdb6)
- **C12. Show the text before and the text after of each option.** (`R11-options-inline`) "This makes me do rote diffing in my head, just give me the before and after please" (e06de46e)
- **C13. Put withdrawn and decided rules in the footnotes, below the items that wait for a ruling.** (`R13-order`, `R13-proposal-order`) "crossout rules should also go onto the bottom (footnotes area) rather than in the main area" (0ec3030a)
- **C14. Stay on the question of the page.** (`R13-on-question`) "We should stay on topic of /nar:pr" (e06de46e)
- **C15. Leave out a comment or a rule for a risk far outside the task's scale.** (`R10-rating`) "Adding a fence comment for insane user behavior is pathological rule following and therefore bad" (80229450)

### Word-for-word failures

Imagine an agent that follows the draft word for word, and name the action of the agent on each kind of input. (new-narrative-rule, Failure check 2)

- **C16. For each size, count or shortest-fix clause, name the cheapest change that satisfies the clause, and rewrite the clause when that change makes the output worse.** (new-narrative-rule, Failure check 1, `R15-net-loc`) "isn't this telling the agent to reward hack?" (6142cdb6)
- **C17. Check that an agent doesn't create a file or a section that doesn't exist yet.** (new-narrative-rule, Failure check 2) "This will make the agent think, 'ok, I need to make CHANGELOG.md'." (09b18aec)
- **C18. Check that the rule doesn't produce a section or a sentence per case, such as one impact line per kind of reader.** (new-narrative-rule, Failure check 2) "I think this rule leads to a bunch of slop, like explaining the user impacts and the dev impacts separately" (e06de46e)
- **C19. Check that an agent that follows the rule doesn't delete the code that implements the change itself.** (new-narrative-rule, Failure check 2) "an agent could see it as a 'refactor' and nix the ProcessingSpec PR#2 as a result, despite it being the core functionality" (6142cdb6)
- **C20. Check that the work of an agent under the rule has a bound.** (new-narrative-rule, Failure check 2) "I can see this leading to some very pathological cases, like having to handle 100 layers deep of sub library error codes" (6142cdb6)
- **C21. Run the rule on a task that isn't a code change, such as a page or a review without edits.** (new-narrative-rule, Failure check 2) "how does it handle non-standard workflows, such as running nar:core on a doc, or doing review only and no changes?" (09b18aec)
- **C22. Check that the form of a sentence in the rule doesn't fit any sentence.** (new-narrative-rule, Failure check 2) "a vague enough recommended form that it could apply to basically everything in code" (80229450)
- **C23. Check that each condition of the rule is defined for each input.** (new-narrative-rule, Failure check 2) "I guess this isn't really well defined for new functions, it's likely the existing file isn't in first-call order" (80229450)
- **C24. Check the draft against each rule that the draft touches, and name each conflict.** (new-narrative-rule, Failure check 2) "jeez yeah this needs to be removed" (80229450)

### Examples

- **C25. Write each example so that its form is the form to copy, including the first word.** (new-narrative-rule, step 4) "I really really want to avoid giving an example that leads with 'the', agents really like copying what is in the skill examples" (e06de46e)
- **C26. Write each example as output that the user would keep.** (new-narrative-rule, step 4) "these are both terrible examples and I would hope a reasonable agent cuts them" (80229450)
- **C27. Write each example in a domain other than the dataset.** (new-narrative-rule, step 4) "should be transformatively domain shifted away from cleanroom" (e06de46e)
- **C28. Don't take wording, an example or a list entry from the output of a trial.** (new-narrative-rule, step 7) "I think this is overfitting at best and reward hacking at worst" (6142cdb6)

## Gaps

Each gap is a rule candidate for the user to decide. A gap is in no Narrative skill yet.

### Wording gaps

- **G01. Don't use a locational word such as `below` or `above` for something without a location.** "uses 'below' which is a locational adjective for something that doesn't have a location" (09b18aec)
- **G02. Check that backticks pair up and that list numbers run in order.** "misaligned backticks here" (09b18aec)
- **G03. Write the fact in the positive form.** "Explaining things in a negative form is much more confusing." (e06de46e)
- **G04. Write one tense in a section.** "the tenses are wildly inconsistent. Please decide a consistent tense" (e06de46e)
- **G05. Use the short name of a thing in place of a long description when the short name exists.** "this ridiculous over-embellishment is a major AI tell and will turn off the maintainers from merging these PRs" (e06de46e)
- **G06. State a rule as an instruction for the behaviour to take, and leave out a ban on a behaviour that the agent doesn't show.** "it implies the agent would normally do this but now should not" (e06de46e)

### Rule design gaps

- **G07. Write the test of a rule from the text, and leave out facts about the reader.** "The rule should be some kind of universal English criteria rather than requiring reader knowledge" (e06de46e)
- **G08. State the trigger of a rule at the width of the fault.** "Too specific. This applies for obvious bugfixes as well and probably other cases I'm not currently thinking of" (6142cdb6)
- **G09. Ask the user for approval of a significant change only, and ask once.** "I don't want an agent to ask for approval for changing a debug error message, that would be silly" (6142cdb6)
- **G10. Write a ban on gaming in capitals, and name the gaming.** "this should be way stronger. Like in caps and specifically calling the action reward hacking" (6142cdb6)
- **G11. Name the reader in a rule that stops a change for that reader.** "who are 'others'? we have complete ownership over the codebase" (2388d288)
- **G12. Write an assumption that the user must know about in capitals, in the report.** "should be explicitly and loudly mentioned in the session transcript, possibly in all caps" (2388d288)
- **G13. Refer to a rule of another skill by id, and don't restate the rule.** "this can go stale if nar:page updates" (e06de46e)
- **G14. Ban a form only with evidence from several kinds of text, and check that the form is wrong in each of them.** "I am skeptical that this is a good piece of advice in cases outside the training set" (0ec3030a)
- **G15. Write a rule that applies to each language once, in `nar:core`, and give a language only the part that is specific to the language.** "I don't understand why Java and Python have different logic here. This seems language agnostic" (09b18aec)
- **G16. Back a rule that depends on an agent's discipline with a check in a tool or a hook.** "There is no enforcement making the agent do this" (6142cdb6)
- **G17. Keep the wording and the limits that the user gave in the draft.** "why did you change the rule in this way? you should do what I said" (e06de46e)

### Page gaps

- **G18. Show a withdrawn rule struck through. Show a changed rule as the text before struck through and the text after underlined.** "withdrawn rules should be blindingly obvious to the reader, like with a crossout" (0ec3030a)
- **G19. Exempt the summary of a page from the repetition check.** "the summary is completely exempt from any kind of DRY check" (e06de46e)
- **G20. Pair a before with an after about the same property, in one place.** "the before is about the structure checks and the after is about the efficiency" (e06de46e)

### Test design gaps

- **G21. Set the pass mark of a rule fix at 75% of the gap to the human baseline.** "12 -> 9 is not much of a result vs 6 human, it's a 50% effect. The standard around here is at least 75%" (e06de46e)
- **G22. Score only the units that the rule targets.** "Naming 3 to 15 is pointless, it's not part of the change so it's irrelevant" (e06de46e)
- **G23. Find the root cause of a miss before the next run.** "you need to figure out the root cause of these misses before running more times" (e06de46e)
- **G24. Stop a series of runs when the first runs have a null result.** "if the first 4 are null results then it's pointless to continue" (6142cdb6)
- **G25. Approve each wording first, then run one baseline and one test.** "why in order instead of batched? I don't get this" (6142cdb6)
- **G26. Build the gold set the way the reference result was built, and don't ask the user for a row by row review.** "I'm pretty sure loom gold did not have row by row review, I'm confused why you decided to do it in this case" (6142cdb6)
- **G27. List the causes of a result other than the cause in the draft, before removing a rule after one run.** "you should think in a bayesian sense" (6142cdb6)
- **G28. Give the user each unit with its label in a file to review before the first run.** "I wasn't able to review these labels." (e06de46e)

### Example gaps

- **G29. Write the code of each example as code that a reviewer would merge without a change, even where a rule of the skill doesn't cover the problem in the code. For example, a caller that tests several fields of another class fails this item, because the test belongs in that class as a method.** "What is this function implementing? This kind of fails the 'code shouldn't be written like this in the first place' check (which maybe isn't a check yet)" (80229450)

## Footnotes

1. Source: the messages of the user in the main transcripts of the sessions 09b18aec, 19c833a0, 0ec3030a, e06de46e, 2388d288, 6142cdb6, 80229450, f7a55c93 and f99a3262. A session id is the first 8 characters.
2. Each quote is a part of one message. Quotation marks inside a quote are single.
