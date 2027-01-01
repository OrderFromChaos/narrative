# Gold candidates for PR descriptions

**This is a candidate list, not a rule document.** The list has real PR bodies for the `pr-body` units of
the planned `nar:pr` mode (`OPEN_WORK.md` §6). No PR in this list is in `eval/units/` yet, and no
item of the rubric below is a rule.

The target level of detail is [NotEnoughItems #1111](https://github.com/GTNewHorizons/NotEnoughItems/pull/1111):
what changes for the player, each changed default with the reason for the change, where the config is, one
screenshot for each visual claim, and evidence only where a reviewer would worry. NotEnoughItems #1111 has no
class inventory. GTNH means GregTech New Horizons.

## Selection rules

- A PR opened before 2024-06-01, or a PR by a trusted author: UltraProdigy (GTNH staff), slprime,
  RecursivePineapple, C0bra5, Ruling-0, ham-corp, or OrderedSet86 (the project owner).
- No PR by Eldrinn-Elantey. These PRs are written with an LLM.
- A self-merged PR (the author is also the merger) only with an approval from someone else.
- Godot #122849 and Angelica #575 were approved one by one by the project owner.

A polished body is weak evidence of a human writer. Three of the first six picks were
Eldrinn-Elantey's. The PRs from before the cutoff have typos, open task lists and less structure.
A gold PR with a flaw can have a `rewrite` label with the fix, in place of `keep`.

## Draft rubric

1. The title is the change the reader sees, not the class changed.
2. The breaking part or the changed default is in a separate sentence or block, with the reason.
3. The body names who is affected and what they must do: rebuild, re-click, switch a config, rule on
   a balance question, or nothing.
4. Evidence scales with risk: a screenshot for a visual change, numbers for perf or balance, a repro
   for a bug. No evidence that nobody asked for.
5. The scope is stated: "nothing is changed" for the player, "does NOT add …", "only in 0.6".
6. At most one sentence is about internals, unless downstream code must change.

## Gold types

★ marks a PR opened after the cutoff, by a trusted author or with one-off approval. Every other PR
was opened before 2024-06-01. Every PR is merged unless marked open or closed.

| # | Type | GTNH examples | Examples outside GTNH |
|---|---|---|---|
| T1 | New feature, visual | [GT5-Unofficial #2593](https://github.com/GTNewHorizons/GT5-Unofficial/pull/2593): item-holder cover. Who it is for ("steam to EV player"), why 1 item per slot, dependency named. Flaw: open task list. ★ [GT5-Unofficial #7044](https://github.com/GTNewHorizons/GT5-Unofficial/pull/7044) (slprime): Network Analyzer, control first, mode table, known limitations. Flaw: many tables. | none |
| T2 | New option or changed default | [NotEnoughItems #196](https://github.com/GTNewHorizons/NotEnoughItems/pull/196): load timeout. Who (slower hardware), 5000 ms vs 1 ms test, "I left the default value unchanged." ★ [Realistic-World-Gen-2 #3](https://github.com/GTNewHorizons/Realistic-World-Gen-2/pull/3) (ham-corp): biome scale, why 1x stays the default, range. ★ [Angelica #575](https://github.com/GTNewHorizons/Angelica/pull/575) (Cleptomania): default and trade-off, shader before/after. | [ruff #11115](https://github.com/astral-sh/ruff/pull/11115): macOS config path. New default first, old path still read with a warning. |
| T3 | UI rework | [GT5-Unofficial #2270](https://github.com/GTNewHorizons/GT5-Unofficial/pull/2270): drill status and buttons. Gameplay change in a separate paragraph, "does NOT add …". Flaw: long, chatty. | ★ [Godot #122849](https://github.com/godotengine/godot/pull/122849): screenshot table for 3 physics engines, a NOTE for users of a third-party engine. [PrismLauncher #1324](https://github.com/PrismLauncher/PrismLauncher/pull/1324): before/after for each page. Flaw: "got lazy lol". |
| T4 | Balance | ★ [CropsNH #284](https://github.com/GTNewHorizons/CropsNH/pull/284) (C0bra5): who is hurt and why, new stat rules as a table, workaround closed. [GT5-Unofficial #878](https://github.com/GTNewHorizons/GT5-Unofficial/pull/878): fuel values old → new, the setup that feeds one ECE (Extreme Combustion Engine). ★ [GT5-Unofficial #7996](https://github.com/GTNewHorizons/GT5-Unofficial/pull/7996) (UltraProdigy): a buff, with an explicit request for a balance ruling. | none |
| T5 | Breaking (structure or world) | ★ [GT5-Unofficial #3508](https://github.com/GTNewHorizons/GT5-Unofficial/pull/3508) (Ruling-0): old/new formula, "this is the actual breaking change", cost to players. Flaw: the break is in the last paragraph. [Realistic-World-Gen #4](https://github.com/GTNewHorizons/Realistic-World-Gen/pull/4): which worlds get chunk borders and why, a config option or `/rwg_noise` to switch. Flaw: no advice on which value suits which world. [MalisisDoors #9](https://github.com/GTNewHorizons/MalisisDoors/pull/9): "will likely crash" with Malisis Core, so pack builds drop Malisis Core. Flaw: no breaking marker in the title. ★ [GT5-Unofficial #7725](https://github.com/GTNewHorizons/GT5-Unofficial/pull/7725) (UltraProdigy): "[Breaking]" in the title, one sentence, one screenshot. Flaw: does not say players must rebuild. | none |
| T6 | Removal, deprecation or move | ★ [GT5-Unofficial #8322](https://github.com/GTNewHorizons/GT5-Unofficial/pull/8322) (UltraProdigy): deprecate in 2.9, remove in 2.10, "balance is pretty much unchanged", recycling recipes. ★ [GT-New-Horizons-Modpack #27012](https://github.com/GTNewHorizons/GT-New-Horizons-Modpack/pull/27012) (UltraProdigy): lootbag trades move to the Vending Machine at the same cost, a table of unlock quests. [GT5-Unofficial #1699](https://github.com/GTNewHorizons/GT5-Unofficial/pull/1699): old turbine texture names deprecated, "For texture pack makers:" with the new names. Flaw: how-to-draw detail. | [Bevy #12218](https://github.com/bevyengine/bevy/pull/12218): bundles deprecated, reason, 2-line migration. |
| T7 | Bug fix | [Hodgepodge #60](https://github.com/GTNewHorizons/Hodgepodge/pull/60): dark hotbar. Cause, before/after GIFs, link to the faulty code. [GT-New-Horizons-Modpack #26526](https://github.com/GTNewHorizons/GT-New-Horizons-Modpack/pull/26526) (OrderedSet86, open): cause and a dated history. | [ripgrep #2692](https://github.com/BurntSushi/ripgrep/pull/2692): reference cycle, profiler before/after. Flaw: no repro in the body. |
| T8 | Visual bug fix | none | [Sodium #2477](https://github.com/CaffeineMC/sodium/pull/2477): invisible aquifers. Three images: the bug, the bug in game, and the fix ("returns to ground truth"), "only in 0.6". Flaw: title typo. |
| T9 | Performance | [Botania #49](https://github.com/GTNewHorizons/Botania/pull/49): Alf Portal, ~100µs → ~20µs at 100k items, "From the player's point of view, nothing is changed." | [PathOfBuilding #4041](https://github.com/PathOfBuildingCommunity/PathOfBuilding/pull/4041): "freezes … over 20 seconds" → a few hundred ms. |
| T10 | Change other mods must act on | [NotEnoughItems #154](https://github.com/GTNewHorizons/NotEnoughItems/pull/154): custom handler IDs. "backwards-compatible", a ping to the one addon whose event changed. | [Fabric API #3558](https://github.com/FabricMC/fabric-api/pull/3558): names the consumer (Sodium) and why, "relatively harmless". |
| T11 | Library break, short migration | none | Bevy #12218 (in T6), or [Bevy #11741](https://github.com/bevyengine/bevy/pull/11741): one before → after shape. |
| T12 | Diagnostics or error message | [Hodgepodge #351](https://github.com/GTNewHorizons/Hodgepodge/pull/351): a useless NPE (null pointer exception) before, a clear error after, an exact trigger. [TooMuchLoot #4](https://github.com/GTNewHorizons/TooMuchLoot/pull/4) (OrderedSet86, closed): before/after log lines. | none |

## Runners-up

Rated well by a search agent, not read in full: GT5-Unofficial #1946, NotEnoughItems #250,
GT5-Unofficial #856, Galaxy-Space-GTNH #71, GT-New-Horizons-Modpack #10999, CookingForBlockheads #40
(self-merged, approved by mitchej123), lwjgl3ify #14, Godot #79731, ruff #10682, Sodium #489,
PathOfBuilding #6224, Fabric API #1394, ripgrep #954, Hodgepodge #111, GT5-Unofficial #733.
The "roughly a 70% improvement" of lwjgl3ify #14 is wrong: 8.3 s → 4.8 s is 42% less time.

Out because they are self-merged with no outside approval: CubicChunks1710 #91, StructureLib #13,
pydantic #14169.

## After the cutoff, author not vouched for

None of these is self-merged. Each one is a candidate for a gap in the table (T8, T11) or for a second example.

| Author | PR | Slot |
|---|---|---|
| Florexiz | [BloodMagic #126](https://github.com/GTNewHorizons/BloodMagic/pull/126) | T5: old saves show 1 until re-click |
| Armisael5 | [GT5-Unofficial #8493](https://github.com/GTNewHorizons/GT5-Unofficial/pull/8493) | T9: ~800MB → ~50KB |
| bk5115545 | [AE2-Unofficial #1096](https://github.com/GTNewHorizons/Applied-Energistics-2-Unofficial/pull/1096) | T9: 98 s tick, residual cost named |
| hinyb | [OpenComputers #194](https://github.com/GTNewHorizons/OpenComputers/pull/194) | T10: BREAKING block |
| gagnus (2024-06-27) | [Bevy #14048](https://github.com/bevyengine/bevy/pull/14048) | T11: default off, one-line migration |
| SpacEagle17 | [Iris #3389](https://github.com/IrisShaders/Iris/pull/3389) | T8: symptom and F3+T workaround in the title |

ripgrep #3564 and PathOfBuilding #10386 are very polished, by authors nobody has vouched for, and
are left out.

## PRs by OrderedSet86

GT-New-Horizons-Modpack #26526 is in T7, and TooMuchLoot #4 is in T12. Two more fit T4:
[NewHorizonsCoreMod #347](https://github.com/GTNewHorizons/NewHorizonsCoreMod/pull/347) and
[GT-New-Horizons-Modpack #10802](https://github.com/GTNewHorizons/GT-New-Horizons-Modpack/pull/10802).
Two are undecided. [PlanNH #61](https://github.com/GTNewHorizons/PlanNH/pull/61) has an 11-row test
matrix: gold, or an over-detailed contrast? [PlanNH #29](https://github.com/GTNewHorizons/PlanNH/pull/29)
has a 30-line change list.

## Contrast set

Bad examples, for specificity. The date and self-merge rules are not for negatives, because LLM slop is
the point of a negative.

- Class or API inventory: GT5-Unofficial #4072, Sodium #3818, GT5-Unofficial #2345 (a commit list).
- Slop headings and bold labels: AE2-Unofficial #1210, ruff #21980, PathOfBuilding #10385.
- Break buried: GT5-Unofficial #3312, Godot #123411, Helix #15857.
- Too terse: GT5-Unofficial #6153, #6740 and #7812.
- Too much detail: GT5-Unofficial #8221, bat #4122, NotEnoughItems #485 and #719 (a user manual,
  not a review).
- Screenshot walls: AE2-Unofficial #139, NotEnoughItems #240, GT5-Unofficial #7029.
- Known slop: the 5 Angelica PRs in `OPEN_WORK.md` §1, and the PRs by Eldrinn-Elantey
  (GT5-Unofficial #7500 and #8571, Et-Futurum-Requiem #145, GTNHLib #266).
