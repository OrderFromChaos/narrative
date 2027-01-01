# Pre-FPLG and Post-FPLG Outputs

Each table has the 20 sampled gold units of one set. One session with the Pre-FPLG skill and one session with the
Post-FPLG skill got the same files, with the request to review the comments and docstrings and fix them in place.
Pre-FPLG is the skill of commit `4482372`. Post-FPLG is the skill of the worktree, with `R16-requirement-form` and the
303 rewritten sentences. Each diff file has each change of one session, with the changes outside the 20 units too.

The pages of the two other smoke tests are here:

- handbook section from notes: [Pre-FPLG](part3-base.md), [Post-FPLG](part3-changed.md), [the notes](part3-notes.md)
- review of `lang/python/architecture.md`: [Pre-FPLG](part2-pre-fplg.md), [Post-FPLG](part2-post-fplg.md),
  [the labelled sentences side by side](part2-sentences.md)

## Pages

Full diffs: [pre-fplg diff](part1-pages-pre-fplg.diff), [post-fplg diff](part1-pages-post-fplg.diff)

| After a session with the Pre-FPLG skill | After a session with the Post-FPLG skill |
|---|---|
| • **A snapshot in the prompt hook.** The prompt hook takes the new snapshot, and the snapshot of a large repository can take longer than the limit of 8 seconds. When the snapshot times out, the next `--cleanup` run measures against `HEAD` and prints the cause. `verify.py` measures against `HEAD` after a timeout of the first snapshot too.<br>• **A new kind of table in `skills.toml`.** `skills.toml` has two kinds of table at commit 4fce69b: a skill of rule modules, and a skill that combines other skills. `build_skills.py` writes each file of `skills/`, and `build_skills.py --check` exits 1 when a file of `skills/` doesn't come from the build. So `skills.toml` gets a third kind of table for the command, and `build_skills.py` copies the SKILL.md of a table of the third kind as written. The command is the one skill of the third kind. Alternatively, a command in the `commands/` folder of the plugin works without a change of `build_skills.py`. Claude Code loads `commands/`, and in the Claude Code docs[^plugins], `skills/` is the recommended folder for a new plugin. | • **The new snapshot runs in the prompt hook.** The snapshot of a large repository can run past the 8-second limit of the snapshot. Then the next `--cleanup` run measures against `HEAD` and prints the cause. `verify.py` measures against `HEAD` after a timeout of the first snapshot too.<br>• **A new kind of table in `skills.toml`.** `build_skills.py` writes each file of `skills/`. When `skills/` has a file that the build doesn't write, `build_skills.py --check` exits 1. So `skills.toml` gets a third kind of table. `build_skills.py` copies the SKILL.md of such a table as written, and one skill has the new kind. The two kinds of table at commit 4fce69b are a skill of rule modules and a skill that combines other skills. A command in the `commands/` folder of a plugin works without a change of the generator. In the Claude Code docs[^plugins], `commands/` still loads, and `skills/` is the recommended folder for a new plugin. |
| (left as written) | • **Check the comments nearby.** Before you write a comment or a docstring, search the docstring of the class or the module, and the comments of the fields and functions next to the new text, for the fact. Don't write a fact a second time. When the docstring of `OrderQueue` has `push() and pop() are thread-safe`, the docstring of `push()` must not repeat the sentence. |
| (left as written) | (left as written) |
| (cut) | (cut) |
| (left as written) | (left as written) |
| (left as written) | (left as written) |
| • a negation is on the verb: `doesn't`, `isn't`, `can't`, `never`. Don't put `no`, `nothing`, or | • put a negation on the verb, such as `doesn't`, `isn't`, `can't`, or `never`. Don't put `no`, `nothing` or |
| changes for a built structure, a world, a config, or code of another project in one statement. Ping | (left as written) |
| (left as written) | (left as written) |
| (left as written) | (left as written) |
| (left as written) | (left as written) |
| (left as written) | (left as written) |
| I recommend tracking the vocabulary file in git. Move `vocabulary.md` from `.narrative_cache/` to a tracked path, such as `docs/vocabulary.md`. A new worktree then has the vocabulary file of the worktree's base commit, git merges the vocabulary file with the code, and an agent doesn't copy the vocabulary file from another checkout. | I recommend tracking the vocabulary file in git. Move the vocabulary file out of `.narrative_cache/` to a tracked path, such as `docs/vocabulary.md`. A worktree then gets the file from the base commit of the worktree, the file merges with the code, and the agent doesn't have to copy the file from another checkout. |
| The superclasses of EoH are `TTMultiblockBase`, `MTEExtendedPowerMultiBlockBase`, `MTEEnhancedMultiBlockBase`, and `MTETooltipMultiBlockBase`. The list starts at the direct superclass of EoH. | The superclass chain of EoH has `TTMultiblockBase`, `MTEExtendedPowerMultiBlockBase`, `MTEEnhancedMultiBlockBase`, and `MTETooltipMultiBlockBase`. |
| Each base class between the machine and `MTEMultiBlockBase` passes the argument up to the superclass. To pass the argument, each base class gets two more constructors. One constructor is for the prototype, and one is for each copy. | Each base class between the machine and `MTEMultiBlockBase` passes the argument up. Each of these base classes has one more constructor for the prototype and one more for each copy. |
| `processRecipe()` of the B branch reads the input bus, takes EU from the wireless network, and empties the fluid storage. The 103 lines of `processRecipe()` aren't on this page. | `processRecipe()` of the B branch reads the input bus, takes the EU from the wireless network, and empties the fluid storage. The 103 lines of `processRecipe()` aren't on this page. |
| `checkStartRequirements()` runs the four `.requires(...)` checks of the B code below in the order of the B code. | `checkStartRequirements()` runs the four `.requires(...)` checks of the B code below in the same order. |
| The builder has methods that are specific to EoH. | The builder has methods that only EoH uses. |
| A standard machine runs the recipe check in `ProcessingLogic`. | A standard machine runs the recipe check in `ProcessingLogic`. |
| When you run `/nar:rule-critic`, Claude lints a draft rule with `verify.py`, checks the draft against `critic.md` and the Claudish inbox in one fresh `claude -p` call for each pass, fixes each correct finding, and shows you each fix before and after. | (left as written) |

## Python comments and docstrings

Full diffs: [pre-fplg diff](part1-python-pre-fplg.diff), [post-fplg diff](part1-python-post-fplg.diff)

| After a session with the Pre-FPLG skill | After a session with the Post-FPLG skill |
|---|---|
| (cut) | an operator can act on the tally, so logLoadTally() logs each skipped row at DEBUG |
| the piece before not_before stays free for other tasks | (left as written) |
| (left as written) | (left as written) |
| (cut) | (cut) |
| An ignored team runs a separate billing, so the billing lines of an ignored team are left out of the report too. A billing line doesn't have a team. The team of a billing line is the team of the scanned resource with the same resource_id. | An ignored team pays for its resources separately, so the billing lines of the team are dropped too. A billing line doesn't have a team. The team of a billing line is the team of the scanned resource with the same resource_id. |
| str(Path(...)) would drop the trailing slash of 'inputs/' as typed | a Path would turn the argument ./inputs/ into inputs |
| isinstance(grace_cents, int) alone passes JSON `true` | (left as written) |
| NEVER write inside the input directory | NEVER write inside the input directory |
| MUTATING_PREFIXES doesn't have 'write' or 'load'. A 'write' prefix would match `LOG_PATH.write_text(...)`, and write_text() writes a file without a change to the Path. | A configuration call changes module state too. LOG.addHandler(...) changes where each later record of LOG goes. If MUTATING_PREFIXES had 'write', checks.py would report NAR001 for LOG_PATH.write_text(...), and that call writes a file without a change of module state. |
| a mutation of a name that the function assigns changes a local. The NAR006 finding below is for the assignment | a mutation of a local that shares a name with a module variable leaves module state unchanged |
| each rejected record is logged at DEBUG, and DEBUG records are printed under --verbose | (cut) |
| isinstance(grace_cents, int) alone passes JSON `true` | (left as written) |
| read_text() would turn \r\n and \r into \n, even inside a quoted CSV field | (cut) |
| isinstance(grace_cents, int) alone passes JSON `true` | json.loads() returns True for JSON true, and bool is a subclass of int |
| an isinstance() check for int alone admits JSON `true` | (left as written) |
| logging.lastResort prints the package's warnings to stderr when the program doesn't configure logging | when a program doesn't configure logging, logging.lastResort prints LOG's warnings to stderr unless LOG has a handler |
| readRules() before this call would raise the error of a missing rules file for a missing input_dir | if readRules() ran first, a missing input_dir would raise the error for a missing rules file |
| (cut) | (cut) |
| when the rules file or the input directory is unusable, the run doesn't write the report or the database | when the rules file or the input directory is unusable, the run stops before the report or the database is written |
| a field that the finding doesn't have is null in the report | each record has each key, and a value that the finding doesn't have is null |

## Java comments and javadocs

Full diffs: [pre-fplg diff](part1-java-pre-fplg.diff), [post-fplg diff](part1-java-post-fplg.diff)

| After a session with the Pre-FPLG skill | After a session with the Post-FPLG skill |
|---|---|
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| `RenderBlocks` makes 13 to 20 queries per block, and a query of `pending` allocates a `BlockVector` and makes three virtual calls in `BlockVector.equals()`. Queries of `pending` alone would allocate over half a million times in a bake of a large sphere, so `grid` has the changes unpacked into their bounding box. `grid` is null when the box has more than `MAX_GRID_CELLS` cells. | `grid` has the changes unpacked into the bounding box of the changes, or is null when the box has more than `MAX_GRID_CELLS` cells. `RenderBlocks` makes 13 to 20 queries per block. A lookup in `pending` allocates a `BlockVector`, and `BlockVector.equals()` makes three virtual calls. An index into `grid` doesn't allocate. |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| (cut) | (cut) |
| `Balancer` runs the chain of a `BalanceMode` on a chart, and returns the balanced point or the reason that the chart can't be balanced. | `Balancer` runs the chain of a `BalanceMode` on a chart, and returns the balanced point or the reason that the chart can't be balanced. |
