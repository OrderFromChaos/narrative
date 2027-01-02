# Narrative

Claude Code skills that make LLMs write code and comments like a careful human. 60% of the code comments that Opus 5.5
writes have at least one of eight faults. Narrative cuts the rate to 5%. ([Results](docs/results.md))

![Real Opus 5.5 comments with 12 kinds of fault highlighted, such as semicolons, sentences without a verb, and verbs that the subject can't do, and the rate of each fault with and without the skill](tests/benchmark/fault_image/opus-5.5-no-skill.png)

## Install

In Claude Code:

```
/plugin marketplace add OrderFromChaos/narrative
/plugin install nar@narrative
```

To get updates, open `/plugin`, go to **Marketplaces**, select `narrative`, and select **Enable auto-update**.

## Usage

| Task | Command |
|---|---|
| Python | `/nar:python` |
| Java for GTNH mods | `/nar:gtnh` |
| several languages in one repository | `/nar:code` |
| C, C++, JavaScript, TypeScript, Verilog, or CSS | `/nar:repo` |
| plan or proposal | `/nar:proposal` |
| report, findings brief, or runbook | `/nar:page`, `/nar:brief`, or `/nar:runbook` |
| GTNH pull request | `/nar:pr` |
| cleanup of existing code | `/nar:cleanup` and the files |
| report of bad agent output | `/nar:flag` |

⚠️ Narrative puts `main()` first, then the steps in call order, then the types. Your PR may look different from the
rest of your codebase. **Narrative won't migrate the rest of your codebase unless you ask.**

## Code

![A Python function before and after Narrative, with 11 faults highlighted in the version before, such as abbreviated names, the story of a bug, and a tuple in place of a named record](tests/benchmark/fault_image/before-after.png)

An LLM wrote the **Before** version, in
[gtnh-determinism](https://github.com/OrderedSet86/gtnh-determinism/blob/6d12e3e/seedsearch/multi-criteria.py#L102-L117).

![Python example with 15 faults highlighted, such as module state changed without global, a type that needs a name, and a fallback arm in a match over an enum](tests/benchmark/fault_image/python-example.png)

![Java example with 16 faults highlighted, such as an allocation in a draw method, default in a switch over an enum, and an exception without the cause](tests/benchmark/fault_image/java-example.png)

## Pages and plans

![Report example with 16 faults highlighted, such as promotional words, a question before the answer, a coined term, and a closing summary](tests/benchmark/fault_image/page-example.png)

In plan mode, Claude draws each workflow that the plan changes. For a plan to add a cache to a billing API:

**Before**

```mermaid
sequenceDiagram
    participant P as Invoice page
    participant A as Billing API
    participant D as Database
    P->>A: GET /invoices
    A->>D: query invoices
    D-->>A: rows
    A-->>P: invoices
```

**After**

```mermaid
sequenceDiagram
    participant P as Invoice page
    participant A as Billing API
    participant C as Cache
    participant D as Database
    P->>A: GET /invoices
    A->>C: get invoices
    alt cache has the invoices
        C-->>A: invoices
    else cache is empty
        A->>D: query invoices
        D-->>A: rows
        A->>C: store invoices
    end
    A-->>P: invoices
```

## How??

- I rated hundreds of A/B examples of Python design over a few weekends, and turned the ratings into rules. The
  ratings are in [`tests/benchmark/`](tests/benchmark/README.md).
- LLMs love to write things like "*the manifest knows errors*". What does it mean to "know" an error? NLP
  (natural-language processing) lints for an inanimate subject with a human verb. **I cannot overstate** how much this
  deslops LLM comments.
- A comment must pass technical criteria to exist.
- Claude must run the linter and check the result before the end of a turn. Even frontier models miss a few rules on
  the first pass.

## More

- [Lint rules](docs/lint-rules.md)
- [Results](docs/results.md)
- [Hooks and options](docs/hooks.md)
- [Team install, skill map, and development](docs/development.md)
- [Design manifesto](MANIFESTO.md)
- [Contribution guide](CONTRIBUTING.md)

Apache-2.0. `core/tools/words.json` has word lists from WordNet 3.0 and VerbNet 3, under their licenses.
