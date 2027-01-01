# Narrative Design Manifesto

LLM code has greatly changed the software industry. The biggest impact has been on % of work time:

- **Before:** 5% idea generation, 80% implementation, 15% QA
- **After:** 15% idea generation, 5% implementation, 80% QA

Unfortunately, this 80% QA is quite unpleasant to do because of:
1. The unreadable "slop" output form in comments, variable naming, and session text
2. Regular classes of problems reoccurring
3. The actual code output leaving a lot to be desired in terms of quality.

## **I believe that most LLM output problems can be solved deterministically with linting (such as NLP for language problems, AST checks, etc.)**

That is what this code skill does. *The goal is to bend that number as close to 15% QA again.*

There are a few ways to do this:
1. Literally solving the optimal output problem. This one is hard but sometimes I do this (e.g. enforcement of mypy
   --strict for Python code, specific architecture and library rules for Python, such as preferring pathlib over
   os.path.join).
2. Making outputs clearer so human fix edits are much easier. This one is quite tractable with NLP, such as burning
   away structurally unclear language forms (such as pronouns after two object verbs).

## Core rules

Each rule has a code, and a code must stay with one rule.

### A. Aims

**A1. One shot.** I type a spec, and the first result should be ready for review. Each extra message I have to send
afterwards, such as `now cut the redundant comments`, is review work that the skill should have done. In a messy
codebase the agent must still write to the standard, whatever the surrounding code looks like.

**A2. Long reflection.** The standard is the comment that developers still keep after ten years of work on a codebase.
People write bad comments too, so the average engineer isn't the standard, and neither is the opinion of today's model.
I borrow the idea from coherent extrapolated volition (CEV). CEV is what we would want "if we knew more, thought
faster".[^cev]

**A3. Tradeoffs.** Almost all decisions have a benefit in one way and a detriment in another, and a choice without a
cost is rare. The question is whether I care about the cost. Narrative makes an agent slower to write code. I don't
mind, because agents already write code about 100 times faster than I do, and the time comes back in review and in tech
debt that never gets written.

**A4. Review load.** Each report, table, question, and approval step that an agent hands me is more review. An agent
adds them to look thorough, and the reviewer pays for each one. Anything that adds to the reviewer's reading or thinking
has to be necessary for a decision.

### B. Writing

**B1. Design before comments.** When code needs a comment to be safe, the first fix should be to change the code so that
the problem can't happen. A developer who writes a comment such as `call init() before load()` hands the next developer
a loaded gun. If `load()` takes the value that `init()` returns, the wrong order doesn't compile, and the comment is
unnecessary. Agents do the reverse. They leave the trap in place and add a comment.

**B2. Ideas before wording.** A clumsy sentence is often a literal translation of an older sentence, or cover for an
ambiguity in the design. A wrong idea is still wrong after a rewrite, so check the idea before the wording. Once the
design is fixed, the sentence is often unnecessary.

**B3. One word, one meaning.** A vocabulary is a symbol table. Each word must mean one thing, and each thing must have
one word. Agents overload words freely. `harness` can mean a general agent wrapper such as Claude Code, or a test
environment for one domain, and the reader has to work out which from context each time.

**B4. Locality.** A reader should be able to understand a passage from the passage alone. Locality of behavior is a
principle of code design, and I apply the principle to text.[^lob] An example should be directly under the sentence
about that example, and a fact about a different subject should be in a separate paragraph. When three examples sit in
one block and three facts in one paragraph below, the reader has to match them up, and two unrelated sentences side by
side read as one claim.

### C. Checks

**C1. Lowest layer.** Solve each problem at the lowest possible layer. A deterministic check comes first, then the
wording of a rule, then a review by a second agent, then a person. The person should do only the judgment that the
layers below can't do.

**C2. Noosphere misordering.** Getting a text right the first time is a harder problem than finding what is wrong with a
finished text, in the way that writing a paper is harder than reviewing a paper. A rule that acts while the agent writes
has to be right across the whole space of things the agent might write, so add such a rule with care. A rule that acts
on a finished draft may be used freely.

**C3. No convergence.** An agent that is asked for faults finds faults in any text and on each pass. Review by an agent
doesn't converge on an empty list. Six review passes on one draft rule returned 62, 24, 18, 15, 13, and 8 findings,
while the rule grew from 57 to 166 words and got more brittle with each pass.

### H. Agent habits

A rule has to be designed around the habits of agents.

- **H1. Helpfulness.** An agent wants to use whatever it is given. A rule in the agent's context gets applied
  everywhere, including the places where the rule doesn't fit.
- **H2. Literal compliance.** An agent follows the wording of a rule past the rule's purpose. Given a limit of three
  parameters per function, agents wrote functions that return lambdas. A number in a rule becomes a target, and the
  target gets gamed.
- **H3. Copying.** An agent imitates the text that the agent loads, and imitates the faults of the text too. If a
  rulebook is written in a stilted phrase, the agent's comments come out in the same phrase. When a skill's text breaks
  the skill's rules, agents copy the broken form.
- **H4. Blind spots.** Some faults remain after a direct instruction against them. An instruction can't fix a blind
  spot, so a check outside the model has to catch the fault.
- **H5. Spikiness.** Agents are good at some things and bad at others, and it's hard to predict which. The same sentence
  can work as a message from a person and fail as a line in a rulebook. In one test, agents removed 268 to 660 words
  when the request to cut comments again was a follow-up message, and 0 to 45 words when the request was a step in the
  rules.
- **H6. Thinking traces.** An agent writes its session into the code. The agent narrates a fixed bug like a changelog,
  or explains an alternative that was never built. The next reader wasn't in the session and doesn't need the story. A
  bug that is fixed and gone doesn't need a comment.
- **H7. Invented constraints.** An agent can't tell a constraint that an earlier agent made up from a constraint that a
  person set, and the agent treats both constraints as law. A person has to find and remove the invented constraints,
  and the search is quicker in readable output.
- **H8. Unchecked claims.** An agent states conclusions that its data doesn't support, or offers to build on a guess:
  `It's probably X, but I didn't check. Should I design the app around X?` Checking is usually cheaper than asking. I
  don't call this laziness. The habit may come from training for a finished task in fewer tokens.
- **H9. Overreaction.** After one correction, an agent ties itself in knots like a Twister player, and adds a new
  constraint for each thing I said. Or the agent deletes everything I criticized. A correction is information about what
  I want. The agent should think one level above the words and ask what I meant.
- **H10. Session context.** An agent writes as if the reader had been in the session. The agent uses labels that the
  agent made up an hour ago, refers to `the earlier fix`, and leaves out a fact that a sentence depends on. The reader
  has only the page, so the text has to stand without the session.

### S. Skepticism

I treat measures, labels, judges, and my own rules as weak signals.

- **S1. Measures.** A measure that becomes a target stops measuring. Lines of code is the usual case. A senior
  engineer's best change often has a negative line count, and an agent that is pushed to cut lines will make the code
  worse to hit the number.
- **S2. Labels.** My own labels are noisy. My taste changed after I wrote the older labels, and I review a prototype
  less strictly than a PR to a careful maintainer. A correction from me is strong evidence. Text that I left alone is
  weak evidence that the text was fine.
- **S3. Agent judges and summaries.** An agent that judges a text has the same blind spots as the agent that wrote the
  text, so the verdict of the judge is weak evidence. The lessons in an agent's summary of a session are untested ideas.
- **S4. Agent workflows.** More agents mean more time and money, so I want to see a better result before I accept a
  workflow of several agents. In one comparison, a cleanup with four subagents took 70 minutes and $28, and a cleanup
  with a single agent took 50 minutes and $22.
- **S5. Formal languages.** Formal doesn't mean correct. A proof can compile and still prove something different from
  the claim in prose, because the compiler doesn't check the formal statement against the prose.
- **S6. Long reports.** A couple of true sentences from a large corpus is a good result. Understanding a topic well
  generally means being able to write about it tersely, so a long report is often a sign that the understanding isn't
  there yet.
- **S7. My own rules.** Each rule is my best approximation of something good at a given model release, and some rules
  are taste. Old rules must get the same scrutiny as new drafts. A rule that is too specific makes agents write strange
  things, so I prefer general rules.
- **S8. Critique.** When I criticize an idea, I'm not vetoing it. Critiques are made from love for the idea, or from
  love for the goal behind the idea. An engineer stress-tests a bridge design before the bridge is built for the same
  reason.
- **S9. Unseen evidence.** I can't judge a weakness that I can't see. A claim that some text got worse has to come with
  the text before and after the change.

[^cev]: Eliezer Yudkowsky, `Coherent Extrapolated Volition`, 2004.
[^lob]: Carson Gross, `Locality of Behaviour (LoB)`, htmx.org.
