# Setup and development

## Team install

To roll the plugin out to a whole team, a Claude Code admin can add this to managed settings:

```json
{
  "extraKnownMarketplaces": {
    "narrative": {
      "source": { "source": "github", "repo": "OrderFromChaos/narrative" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": { "nar@narrative": true }
}
```

## Earlier plugin name

If you installed the plugin under its earlier name, run
`/plugin uninstall narrative-python@narrative-python` and `/plugin marketplace remove narrative-python`
before you install `nar`.

## Lint environment

The first time Claude runs the checks, Claude sets up the shared lint venv in
`~/.local/share/narrative/lintenv` (`%LOCALAPPDATA%\narrative\lintenv` on Windows), with `uv`.
After that, every project uses the same venv.

## Skill map

- Python: `/nar:python`
- GTNH Java: `/nar:gtnh`
- C, C++, JavaScript/TypeScript, Verilog, or CSS: `/nar:repo`, then the `verify.py` of `nar:core`
- Mixed languages: `/nar:code`
- A README or a doc in a code repository: the skill of the language, which loads `nar:repo`
- A page outside a code repository: `/nar:page`, or the skill of the kind of page: `/nar:proposal`,
  `/nar:brief` or `/nar:runbook`

Each arrow points from a skill to a skill that the first skill loads.

```mermaid
flowchart LR
    subgraph codeSkills [Code]
        code["<b>nar:code</b><br/>repos with several languages"]
        python["<b>nar:python</b>"]
        gtnh["<b>nar:gtnh</b><br/>Java in GTNH mods"]
        repo["<b>nar:repo</b>"]
    end
    subgraph pageSkills [Pages]
        proposal["<b>nar:proposal</b><br/>recommendations to a decision-maker"]
        brief["<b>nar:brief</b><br/>investigations and RCA"]
        runbook["<b>nar:runbook</b><br/>step-by-step manuals"]
        page["<b>nar:page</b><br/>base rules for pages"]
    end
    subgraph narrativeSkills [Improving Narrative]
        critic["<b>nar:rule-critic</b><br/>critic passes on a draft rule"]
        flag["<b>nar:flag</b><br/>reports of bad agent output"]
    end
    core["<b>nar:core</b><br/>comments and sentences<br/>verify.py for C, C++, JS/TS, Verilog, CSS"]
    code --> python
    code --> gtnh
    code --> repo
    python --> repo
    gtnh --> repo
    repo --> core
    proposal --> page
    brief --> page
    runbook --> page
    page --> core
    critic --> page
    classDef code fill:#dbeafe,stroke:#1d4ed8,color:#1e3a8a
    classDef page fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef core fill:#e5e7eb,stroke:#374151,color:#111827
    classDef narrative fill:#ede9fe,stroke:#6d28d9,color:#4c1d95
    class code,python,gtnh,repo code
    class proposal,brief,runbook,page page
    class core core
    class critic,flag narrative
```

## Changing the skills

`skills/` is generated. The rules shared by every language are in `core/`, the rules and tools of
each language are in `lang/python/` and `lang/java/`, and `skills.toml` lists the modules of each
skill. After a change to `core/`, `lang/` or `skills.toml`, run `python3 build_skills.py`.

## License

Apache-2.0. See [LICENSE](../LICENSE). `core/tools/words.json` has word lists derived from WordNet 3.0 and VerbNet
3, under their licenses. The text of both licenses is in the `license` field of `core/tools/words.json`.
