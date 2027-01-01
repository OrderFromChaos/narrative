---
name: proposal
description: Write or review a proposal in the Narrative house style: a page that recommends a course of action to a decision-maker, such as a refund policy for a finance director, or a plan of a change for the user's approval. Suggestions, not decisions or prohibitions, no mechanism the rule works without, schedules as guidelines, a diagram of each changed workflow, a weaknesses section, an alternatives section, and an order by the reader's role. Loads nar:page and nar:core.
---
**Before you write or review a page, load the skills `nar:core` and `nar:page` with the Skill
tool**, unless they are loaded already. This skill has the rules for the kind of page in the title
of this skill.

# Narrative: proposals

A proposal is a page with a recommendation to a decision-maker, such as a refund policy for a
finance director, or a plan of a change for the user's approval. The decision-maker may adopt the
page as a written procedure, and an auditor checks the team against a written procedure.

**Write recommendations, and leave decisions and prohibitions to the decision-maker.**
(R13-suggestions) Leave out negotiation tactics and fallback positions, such as a section on what to
do `if a second manager must sign each refund`.

**Describe a practice in use today, and don't prohibit the practice.** (R13-describe-practice) A
recommendation such as `Don't let the refund limit depend only on the customer tier in the CRM`
contradicts a process where the limit does depend on that field.

**State the recommendation, and leave out a mechanism that the recommendation works without.**
(R13-no-mechanism) Each mechanism on the page is one more step for each refund. Leave out a second
signature on each refund, a form version on each request, and a fixed deadline without a reason.
Offer a mechanism to the user as an option in your reply.

**Word a fixed schedule as a guideline.** (R13-schedule-guideline) `Review refunds on the first
Monday of each month` → `Review refunds about monthly`. A team can follow the guideline in a month
with a holiday on the first Monday.

**Show a change to a text as the passage before and the passage after, and mark the changed words.**
(R14-show-diff) A passage is the paragraph, list or table row with the change. Strike through each
deleted word in the passage before with `~~deleted~~`, and put each added word of the passage after
in italics with `*added*`. When a passage replaces a whole passage, strike through all of the
passage before, and put all of the passage after in italics. Strike through all of a withdrawn
passage, and leave out the passage after. Leave a new passage unmarked. Put each passage in a block
quote, because a mark doesn't render in a code block.

> Before: A finance director must approve each refund over ~~£200, and a second manager must sign
> the refund~~.
>
> After: A finance director must approve each refund over *£500*.

**For each workflow that changes under the proposal, draw the workflow before and after the
change.** (R15-workflow-diagram) A workflow is a series of calls between people, agents, programs,
and the parts of a program, such as a request to a manager, the brief of a subagent, or a call
between two stages of a render pipeline. The workflow changes when a call is added, removed, or
moved, or when a call runs a different number of times. A change to the content of a call, such as
one question more or less in a report, doesn't change the workflow. For a proposal to move the
approval of a refund from the finance director to the shop manager, draw a diagram of the refund
request before the move and after the move. For a workflow that starts under the proposal, such as a
trial with several agents, draw one diagram. Leave out of the diagram the calls that a loaded skill
requires for each change, such as a run of the checks of the skill, unless those calls change under
the proposal.

**Add a weaknesses section for the decision-maker.** (R13-weaknesses, R15-weakness-reader) Write each
weakness as a risk to the decision, and give evidence that the decision-maker can check. Put a description of the design
in the design section, and a risk in the weaknesses section:
- design: `The refund form has a field for the order number.`
- weakness: `A customer without the order number can't ask for a refund. In March, 14 of 60 refund
  requests had no order number.`

**Add an alternatives section after the weaknesses section.** (R15-alternatives) List each alternative that the
decision-maker names. List each other alternative that you weighed and that meets each requirement of the request.
Describe each alternative and the part of the recommended approach that the alternative replaces. For each alternative,
give each gain and each loss against the recommended approach that the choice depends on, and evidence that the
decision-maker can check:
- alternative: `Refund requests by email, in place of the refund form.`
- gain: `Customers and the finance director keep the steps that they follow today. In March, 52 of 60 refund requests
  came by email.`
- loss: `The finance director looks up the order for each refund email by hand. In March, the lookups for 60 refund
  emails took 6 hours.`

When the section doesn't have an alternative, write `I didn't weigh an alternative.`

**Order the page by the decision-maker's role.** (R13-proposal-order) Put first the parts that the
decision-maker acts on, such as steps, forms, and the legal basis for a finance director. Put a
divider before the technical detail, and put the technical detail last.

## Verify the page

For a cleanup of a page that exists, follow the steps of **To clean up a page** in `nar:page`
(R14-cleanup-steps) up to the run of `verify.py`.

Run the `verify.py` of `nar:page` on the page, with the command under **Verify a page** in
`nar:page`. The folder of `nar:page` is the base directory on the first line of `nar:page` after the
skill loads. Follow **Prose review** of `nar:core` for each review list in the output of
`verify.py`. Then check the page against the checklist of `nar:page`, and against each rule of this
skill, one rule at a time.

Then check each loss in the alternatives section against the request. (R15-alternatives) Cut each alternative under
which part of the request is missing, such as refunds by phone without the written refund reason that the accountant
needs.
