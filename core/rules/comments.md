## Comments

**Before you keep a comment, name the information that is in the comment and not in the code, and the code change that
could put the information in the code.** (R10-Q25, R15-refactor-first)

<!-- cut: hunt -->The rules of **Comments** cover docstrings, error messages, and `--help` text too. `verify.py` lists comments and
docstrings only, so check error messages and `--help` text by hand. Text for players in a localisation file, such as a
tooltip, is outside these rules. (R10-docstrings, R10-message-scope)

**Comments are not thinking traces.** The edge cases, alternatives, and spec gaps that you weigh while you write are a
thinking trace. Put the thinking trace in your report to the user, and leave the thinking trace out of the code.
(R10-stance)<!-- end cut -->

**Cut a comment whose content a smart reader would get from the code below the comment (including
variable names), no matter how the comment is phrased or which comment kind the comment seems to
fit.** (R10-restatement-gate)

<!-- cut: hunt -->Before writing or rewording a comment, follow **Writing a comment** in this skill.

**When you replace an existing comment, rewrite it from the code.** (R11-rewrite-from-code)

1. List the facts in the existing comment.
2. Check each fact against its source where you can: the code for a fact about the code, and the
   documentation of the language or library, a spec, or a vendor's documentation for a fact from
   outside the code. You can't check the source of some facts, such as a business decision. Keep
   those facts.
3. Drop a fact when you find the fact false, when you can put the fact in the code, or when the fact fails the comment
   kinds. (R15-drop-fact) When you find the fact false, and at the same source you find the correct answer to the same
   question, keep the correct answer in place of the false fact. When the code reads the config on each request,
   replace `the config is read once, at startup` with `the config is read on each request`. (J1-F11)
4. Write a new comment from the facts you kept, by the steps of **Writing a comment**.

Don't reorder or trim the existing comment's sentences in place of a rewrite. Don't use the existing comment's terms,
framing and sentence order as reference material. (R10-cleanup-rewrite)<!-- end cut -->

