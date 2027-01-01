---
name: flag
description: Report agent text that the user corrected in this session, as one filled-in GitHub issue for the maintainers of Narrative. Use when the user types /nar:flag, or asks to flag or report agent text, such as `report that one`. Don't load this skill when the user doesn't ask for a report.
argument-hint: "[which texts, such as: the docstring]"
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/session_messages.py *), Bash(python3 ${CLAUDE_SKILL_DIR}/flag_link.py *)
---

The user wants to report agent text that failed the user's review. The user's scope, often empty: "$ARGUMENTS"

1. Run this command, and open the whole output:

   ```bash
   python3 ${CLAUDE_SKILL_DIR}/session_messages.py ${CLAUDE_SESSION_ID}
   ```

   When a scope is given, take only the messages about the scope.
2. Judge each message. Flag the agent text when the user:
   - corrected, rejected, or rewrote the text
   - couldn't follow the text
   - had to ask for a check of a claim

   Don't flag:
   - a new requirement
   - a question about the subject
   - text that the user didn't comment on
3. Collect these fields for each flag, and leave out an empty field:
   - the bad text, word for word. When the text is in a file or a plan, take the text from the edit before the message.
     The transcript has the edit
   - the user's message, word for word
   - the wanted text, only from a rewrite that the user wrote
   - the likely fault, as your guess, with one short bullet per fault
   - the Narrative skills and the version from the line `Narrative:` of the message
   - the lines around the text, only when the source is public
4. Check whether a CLAUDE.md in the context of this session has the path of an inbox for flags. Don't search the disk
   for a CLAUDE.md. When you find an inbox:
   - Write the flags to the inbox by the instructions beside the path.
   - Skip each flag that the inbox has.
   - Go to step 6.
5. When you don't find an inbox, write the flags as JSON to a file in the scratchpad or the temporary folder.
   - Use the field names of this sample.
   - Write `null` for an empty `scope`, `wanted`, `context`, or `narrative`.
   - Write `public` for `visibility` only when you know that anyone can read the source, such as when
     `gh repo view --json visibility` prints `PUBLIC`. Write `private` for a private repository, and `unknown` when you
     can't tell.
   - List in `private_data` each name or fact in the flags that an outsider shouldn't learn, such as a customer, an
     internal project, or an unreleased feature.
   - Write `comment`, `docstring`, `javadoc`, `page`, `pr-body`, `chat`, or `code` for `kind`.

   ```json
   {
       "title": "1 flag from a late fee plan",
       "source": "plan of a late fee in a public billing tool",
       "visibility": "public",
       "private_data": [],
       "model": "claude-opus-5-5",
       "scope": null,
       "judged": "2 of 2 messages",
       "flags": [
           {
               "agent_wrote": "Send the invoice before it is due.",
               "user_said": "what is due?",
               "wanted": null,
               "faults": ["`it` can stand for the invoice or for the payment."],
               "context": null,
               "kind": "comment",
               "language": "python",
               "narrative": "nar:python 53dfbe05b3ad"
           }
       ]
   }
   ```

   Then run this command with the path of the file:

   ```bash
   python3 ${CLAUDE_SKILL_DIR}/flag_link.py < FILE
   ```

   When the output has `NO LINK YET`, show the user the whole issue and each privacy risk. Then ask the user to choose:
   - share the issue as written
   - replace the private parts first
   - stop

   Wait for the answer. NEVER pass `--approved` before the user has seen the risks of this issue and agreed to share, even
   when the user asked for a link earlier. After the user agrees, run the command with `--approved` before `<`.

   Show the user the whole issue and the link that the script prints. Don't open the link, and don't submit the issue.
6. Say how many messages you judged, and how many flags you found with and without Narrative.

Put each field and each fact on a separate line. Don't ask the user to repeat anything.
