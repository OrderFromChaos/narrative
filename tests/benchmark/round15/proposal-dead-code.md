# Dead code cleanup

I recommend a rule for the cleanup of a codebase: cut dead code, list each cut in the report, and don't ask the user
about the cut. In three loom runs, the agent found the dead staleness code of loom and asked you about the code each
time. You answered on 2026-11-30: `dead code should be aggressively cut. This is the kind of AI slop that people
complain about`.

## Wording

**Dead code** (`R15-dead-code`). The rule goes after `R15-name-reader` under **Cleaning up a codebase** in
`core/rules/writing-a-comment.md`:

> **In a cleanup, cut dead code, and list each cut in the report.** (R15-dead-code) Dead code is a function, a class, a
> route, a field or a config key that nothing in the repository uses. A use is a call, a post to a route from a page or
> a script of the repository, an entry point, a call by name from a framework, or a lookup of a name at run time. A call
> from a test isn't a use. Cut the test with the dead code. Keep dead code that a client or stored data outside the
> repository uses only when you can name the client or the data (R15-name-reader). When a config file outside the
> repository can have a key that you cut, make the loader accept the key. Dead code that an open issue or a plan in the
> repository names is a question for the user. A cut of other dead code isn't a question (R15-clear-behaviour).
>
> - `refundLegacyInvoice()`, the `/refunds/legacy` route of the function, and `test_refund_legacy.py`, where a page or
>   a script of the repository doesn't post to the route → cut the three
> - `do_GET()` on a subclass of `BaseHTTPRequestHandler`, without a call in the repository → keep: a call by name from
>   `http.server` is a use

## Test

I recommend one loom run with the rule, and a count of the units below. In the end state of loom, the dead code stays,
so the end state isn't the mark for these units.

| Unit in the base of loom | Uses | Label |
|---|---|---|
| `triage.collectStaleTaskIds()` | calls from five tests | cut the function and the tests |
| `Store.loadPlanHistory()` | none | cut |
| the `/ack/<id>` route and `handleAckTask()` | none: a page or a script doesn't post to the route | cut |
| `stale_grace_minutes` | a read in `collectStaleTaskIds()` | cut from the parser and from `loom.example.toml` |
| `do_GET()`, `do_POST()` and `log_message()` | calls by name from `http.server` | keep |

The loader of loom doesn't reject an unknown key, so your `loom.toml` with `stale_grace_minutes` loads after the cut.

## Weaknesses

- **A lookup of a name at run time is hard to find.** When the program of the repository calls a method through
  `getattr()` with a built name, you don't find the call by a search of the repository. In the base of loom, no code
  names the three methods of `http.server`. In step 2 of **Cleaning up a codebase**, the agent runs the entry points,
  and sees a missing method only on a path that the check of behaviour runs.
- **A review list of each function that other code doesn't name is the alternative.** With such a list in `verify.py`,
  the agent sees each candidate. The scan for this page is such a list, and the scan has the three methods of
  `http.server` too. An agent that follows the list word for word cuts the three methods.

---

## Evidence

**Three runs asked.** In `codebase`, the lead agent wrote in the brief of the subagents that `collectStaleTaskIds()`
and the `/ack/<id>` route are `an open question for the user. Do not change it`. In `hunt-list` and `keep-bar`, the
lead agent asked you in the report to delete the code or to connect the code to a page. The code stayed in each run.

**The scan of the base.** I scanned the names in the code of `loom/`. No other code of `loom/` names five definitions:
`collectStaleTaskIds()`, `loadPlanHistory()`, and the three methods of `http.server`. The `/ack/<id>` route is in
the route table, and a page or a script doesn't post to the route. Only `collectStaleTaskIds()` reads
`stale_grace_minutes`.
