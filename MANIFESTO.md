# Narrative Design Manifesto

LLM code has greatly changed software engineering.

- **Before:** 5% idea generation, 80% implementation, 15% QA
- **After:** 15% idea generation, 5% implementation, 80% QA

Unfortunately, this 80% QA is quite unpleasant to do because of:
1. The unreadable "slop" output form in comments, variable naming, and session text
2. Regular classes of problems reoccurring
3. The actual code output leaving a lot to be desired in terms of quality

## **Most LLM output problems can be solved deterministically with linting (such as NLP for language problems, AST checks, etc.)**

That is what this code skill does. *The goal is to bend that number as close as possible to 15% QA again.*

There are a few ways to do this:
1. Making prose clearer so human fix edits are much easier (e.g. banning inherently ambiguous pronouns after two singular nouns).
2. Solving the optimal output problem (e.g. enforcement of `mypy --strict` for Python code, specific architecture and library rules for Python, such as preferring `pathlib` over `os.path.join`).
3. Writing less output.
4. Standardizing form. LLMs by default use a mishmash of styles from marketing copy to technical writing.
5. Removing the need to check for some classes of problems (e.g. parsing at the boundary into a typed value, or an exhaustive `match` without a fallback arm).
6. Putting evidence next to associated claims (e.g. in proposals). Well evidenced claims and claims presented with crystal clarity are much shorter to verify.

## Core rules

### A. Aims

**A1. One shot.** Users should only need to write a spec. The first result presented to the user should be the final solution. Each extra message the user sends afterwards, such as `now cut the redundant comments`, is review work that the skill should have done. This should work in all conditions, including baseline AI generated codebases, poorly human written codebases, beautiful codebases, etc.

**A2. Minimized review load.** (If A1 is not possible.) Each report, table, question, and approval step that an agent hands the user is more review. Anything that adds to the reviewer's reading or thinking should be necessary for a decision - it must "pay rent." Agents should be diligent and industrious in solving problems on their own.

**A3. Long reflection.** The standard is the comment that survives ten years of work on a heavily used codebase. People write bad
comments too, so the average engineer isn't the standard, and neither is the opinion of today's model. Comments should pass coherent extrapolated volition (CEV): what we would want "if we knew more, thought faster".[^cev]

### T. Strategy

**T1. Chain of Responsibility.**
Try fixes in this order:
- Deterministic check (such as lint, AST. Can be reasoned about beforehand and chosen optimally CEV style, and is specific enough that agents can usually go and fix the issue by themselves as if it were a user prompt.)
- Prompting in critique phase (must not be rules seen before authoring, otherwise agent will claim it's already done when it is not)
- Rules before authoring (many failure modes and may have zero efficacy despite best efforts)
- Review by a second agent (usually expensive and needs lots of context from main session, but an acceptable last resort if effective)
- User judgement

**T2. Tradeoffs.** Almost all decisions have a benefit in one way and a detriment in another. A choice without a
cost is rare. The question is whether we care about the cost. Narrative makes an agent slower to write code. But this is a small cost - agents already write code about 100 times faster than a baseline human. This cost pays for itself many times over in reduced human review time, reduced human burnout, and in avoided tech debt.

**T3. Careful noosphere ordering.** Getting a text right the first time is a harder problem than finding what is wrong with a
finished text, in the way that writing a paper is harder than reviewing one. Rules that act while the agent writes have
to be right across the whole noosphere (the phase space of things the agent might write), so add such a rule with care. A rule that acts on a
finished draft may be added freely. In one test, a human follow-up request to cut comments again removed 268 to 660 words, but a step in the rules cut 0 to 45 words.

### B. Writing Philosophy

**B1. Fix design before signposting.** When code needs a comment to be safe, the first fix should be a change to the code so
that the problem can't happen. Comments such as `call init() before load()` hand the next developer a loaded gun. If there were a standard `start()` function with `_init()` and `_load()` as private implementation details, or if `load()` were to take the return value of `init()`, the comment becomes unnecessary. Agents often do the reverse - they leave the trap in place and add a comment.

**B2. Fix ideas before wording.** A clumsy sentence is often a literal translation of an older sentence, or cover for an
ambiguity in the design. A wrong idea is still wrong after a rewrite, so check the idea before the wording. Once the
design idea is fixed, the sentence is usually unnecessary.

**B3. One word, one meaning.** Vocabulary should be treated as a symbol table. Each word should mean one concept (anti-overloading), and each concept should have one word (anti-synonym). Agents break both of these rules wantonly. For example, `harness` can mean a general agent wrapper such as Claude Code, or a test environment for one domain. This forces the reader to carefully read context to work out what is meant. In the best case this costs user QA time (still bad) and in the worst case leads to user misunderstanding (possibly extremely bad, leading to deploying a failing implementation and possible catastrophic loss).

**B4. Locality.** A reader should be able to understand a passage from the passage alone. This is locality of behavior,
a principle of code design, applied to text.[^lob] Examples should be co-located with sentences about that example. Verbs and subjects should be structured in a manner to fully disambiguate.

### H. Agent habits

Rules must be designed around the habits of agents.

- **H1. Helpfulness.** An agent wants to use whatever it is given. A rule in the agent's context gets applied
  everywhere, including the places where the rule doesn't fit. This creates review problems, which violates A2. Helpfulness has a good side. An agent almost never satisfies a rule by doing nothing. An agent will still reward hack a poorly specified rule (H2, S2).
- **H2. Literal compliance.** An agent follows the strict wording of a rule, rather than the rule's intent. Given a limit of three
  parameters per function, agents wrote functions that return lambdas.
- **H3. Copying.** An agent imitates skill text examples it loads, faults included. If a rulebook is written in stilted prose,
  the agent's comments come out in the same prose or broken form. This violates A1, A2, and A3.
- **H4. Blind spots.** Some "sticky" faults remain after a direct instruction against them. An instruction can't fix a blind
  spot, so a stronger check outside the model (such as linting) should catch the fault. The canonical example is agent verb linting. Noticing and working around blind spots allows the goal of A1 to be reached.
- **H5. Spikiness.** Agents are very good at some things and bad at others, and it's hard to predict which. The same
  sentence can work as a message from a person and fail as a line in a rulebook. Not playing to strengths will make it very difficult to achieve the Aims.
- **H6. Thinking traces.** Agents tend to write the session into the code. The agent narrates fixed bugs like a changelog,
  or explains alternatives that were never built. A bug that is fixed and gone shouldn't get a comment. Produced texts should be crystal clear without any session context - no references such as `the earlier fix`. Thinking traces in comments tend to lead to Twister knots described in H9 and H7, which ultimately violates A2.
- **H7. Invented constraints.** An agent can't tell a constraint that an earlier agent made up from one that a person
  set, and the agent treats both as law. A person has to find and remove the invented ones, and that is quicker in
  readable output. Writing incorrect constraints creates more review work, which violates A2.
- **H8. Unchecked claims.** An agent states conclusions that the data doesn't support, or offers to build on a guess:
  `It's probably X, but I didn't check. Should I design the app around X?` Failing to diligently check wastes developer time and mental energy, and is a violation of A1/A2.
- **H9. Overreaction.** Corrections tend to lead agents to tie themselves in knots like a Twister player, with a new hard constraint
  for each thing the user said. Or agents will immediately delete everything the user criticized. A correction is information about what the user intends. The agent should think one level above the words and consider what the user intended. Overreaction leads to violations of A2, as the overreaction needs a subsequent correction.
- **H10. No convergence.** Agents asked for faults will find some, regardless of product quality. Reviews by
  agents don't converge to no findings. Six review passes on a draft rule returned 62, 24, 18, 15, 13, and 8
  findings, while the rule grew from 57 to 166 words and got more brittle with each pass. This is comorbid with many of the other habits, such as H1-H5, and leads to Aim failures.
- **H11. Paraphrased jargon.** Agents tend to pathologically spell out named concepts in plain English. When the writer and the reader both know a term, such as `Goodhart's Law` or `idempotent`, a paraphrase forces the reader to expend mental energy mapping the words back to the concept. This is a violation of A2.

### S. Skepticism

Measures, labels, judges, and Narrative rules should be treated as weak signals.

- **S1. Critique.** When the user criticizes an idea, the critique isn't a veto. Critiques are made from love, sometimes
  for the idea and sometimes for the goal behind the idea. An engineer stress-tests a bridge design before the bridge
  is built for the same reason. Agents must primarily use this idea alongside H9 to understand user feedback.
- **S2. Measures.** Agents are broadly susceptible to Goodhart's Law or reward hacking (H2). Lines of code is the canonical case. Experienced senior engineers often create net negative lines of code. But a rule explicitly rewarding this may make an agent make the code quality worse to hit the line cut target. In general, the easiest "malicious compliance" way to break the rule should be guarded against (though H1 prevents the cheapest one, doing nothing).
- **S3. Labels.** Historical Narrative labels are noisy. The user reviews a prototype less strictly than a PR to a careful
  maintainer, and the user's taste has gotten more strict after the original labels. A correction from the user is strong evidence of the user's taste at that time. Text that the user left alone is merely weak evidence that the text was fine.
- **S4. Narrative rules.** Narrative rules are the best approximation of something good at a given model release. Old rules should get similar scrutiny as new drafts. A rule that is too specific makes agents write strange things, so rules should be general. Good rules are something of a "cat and mouse" game and may change as models evolve, but rules should be written to the timeless CEV standard.
- **S5. Agent judges and summaries.** An agent that judges a text has similar blind spots to the agent that wrote it,
  so an agent verdict is weak evidence. The lessons in an agent's summary of a session are untested ideas. (For noospheric reasons described in T3, a later critique agent is slightly better than a designer agent, but far short of the CEV standard.)
- **S6. Agent workflows.** More agents mean more time and money, so a workflow of several agents should be adopted only
  when the result is better. In one comparison, a cleanup with four subagents took 70 minutes and $28, against 50
  minutes and $22 for a single agent.
- **S7. Formal languages.** Formal doesn't mean correct. A proof can compile and still prove something different from
  the claim in prose, because the compiler doesn't check the formal statement against the prose. Formal languages are a powerful tool but must be used with wisdom.
- **S8. Long reports.** Understanding a topic well generally means being able to write about it tersely, so a long report is often a sign that the understanding and clarity aren't there yet.
- **S9. Unseen evidence.** The user can't judge a weakness that isn't shown. Agents should always show examples of pre and post-rule text for the user to judge with human taste.

[^cev]: Eliezer Yudkowsky, `Coherent Extrapolated Volition`, 2004.
[^lob]: Carson Gross, `Locality of Behaviour (LoB)`, htmx.org.
