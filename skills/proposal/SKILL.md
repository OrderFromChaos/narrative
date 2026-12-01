---
name: proposal
description: Write or review a proposal in the Narrative house style: a page that recommends a course of action to a decision-maker, such as a refund policy for a finance director. Suggestions, not decisions or prohibitions, no mechanism the rule works without, schedules as guidelines, a weaknesses section, and an order by the reader's role. Loads nar:page and nar:core.
---
**Before you write or review the page, load the skills `nar:core` and `nar:page` with the Skill
tool**, unless they are loaded already. `nar:core` has sentence rules, and `nar:page` has rules for
each page. This skill adds rules for one kind of page.

# Narrative: proposals

A proposal is a page with a recommendation to a decision-maker, such as a refund policy for a
finance director. The decision-maker may adopt the page as a written procedure, and an auditor
checks the team against a written procedure.

**Write suggestions, and leave decisions and prohibitions to the reader.** (R13-suggestions)
The decision-maker decides, so write the page as a recommendation. Leave out negotiation tactics and
fallback positions, such as a section on what to do `if a second manager must sign each refund`.

**Describe a practice in use today, and don't prohibit the practice.** (R13-describe-practice) A
rule such as `Don't let the refund limit depend only on the customer tier in the CRM` contradicts a
process where the limit does depend on that field.

**State the rule, and leave out a mechanism the rule works without.** (R13-no-mechanism) Each
mechanism on the page is one more step to follow each time. Leave out a second signature on each
refund, a form version on each request, and a fixed deadline without a reason. Offer a mechanism as
an option in the conversation, and keep the mechanism off the page.

**Word a fixed schedule as a guideline.** (R13-schedule-guideline) The procedure then allows a
missed interval. `Review refunds about monthly`, so a holiday doesn't break the procedure.

**Show a change to a text as the passage before and the passage after, and mark the changed words.**
(R14-show-diff) A passage is the paragraph, list or table row with the change. Strike through each
deleted word in the passage before with `~~deleted~~`, and put each added word of the passage after
in italics with `*added*`. A rule in place of another rule is struck through in whole before, and in
italics in whole after. A new text without a passage before doesn't get a mark. Put each passage in
a block quote, because a mark doesn't render in a code block.

> Before: A finance director approves each refund over ~~£200, and a second manager signs the
> refund~~.
>
> After: A finance director approves each refund over *£500*.

**Add a weaknesses section for the decision-maker.** (R13-weaknesses, R15-weakness-reader) Compare the approach with
the alternatives the reader is looking at, such as the refund features of the shop's payment provider, so the reader
sees the trade-offs. Write each weakness as a risk to the decision, with the evidence that the reader can check. Put a
description of the design, such as the input of a tool or the steps of a person, in the section on the design: `The
refund form has a field for the order number` goes in the section on the form, and `A customer without the order
number can't ask for a refund` is a weakness.

**Order the page by the reader's role.** (R13-proposal-order) For a finance reader, put steps, forms
and the legal basis first, and technical detail last, after a divider.

## Verify the page

For a cleanup, take steps 1 to 4 of **To clean up a page** in `nar:page` before you run `verify.py`.

Run the `verify.py` of `nar:page` on the page, with the command under **Verify a page** in
`nar:page`. The folder of this skill doesn't have a `verify.py`. Take **Prose review** of `nar:core`
on the lists of the run. Then check the page against the checklist of `nar:page`, and against each
rule of this skill, one rule at a time.
