---
name: tree-iterate
description: Iteratively tune the Functions (morphology.json) and Behaviors (ethology.json) tree items - simulate real games from chosen periods to find items whose tasks are too hard to get (marked with species and period), rethink those tasks from natural history without making them more complex, then check every card's text in all 10 languages fits the tree card (no block over 3 lines) and shorten what doesn't; repeat until clean. Use when items are "hard to get", tasks need balancing, or tree card text overflows.
---

# Tree iterate: play, fix tasks, fit the text

Every Functions / Behaviors item is acquired by living through its task (Progression/TreeTasks.cs):
`"task": {"kind": "escape", "count": 3, "at": "water"}`. Tasks come from the table `T` in
`tools/trees/tasks.py`, which writes them into `Assets/Resources/Data/morphology.json` and
`ethology.json`. This skill is a loop of three steps; go round it until step 1 finds no item that
is hard for a reason that can be fixed and step 3 finds no card too long. Usually 2-4 rounds.

Repo: `/Users/bytedance/repoE/naturalhistory` (shared with other sessions: never stash/reset; don't
commit unless asked, and then only your own hunks). Use your scratchpad as `$S`. Keep a log in
`$S/tree_log.md`: each round's hard list, what you changed and why, and the text fixes.

## 0. The editor in Play mode

Both tools are Editor hooks that run while the **Game scene is playing** in the Unity Editor
(`Assets/Editor/TreeSimOnRequest.cs`, `Assets/Editor/TreeTextCheckOnRequest.cs`); you drive them with
files in `Temp/`. If no editor is open (`pgrep -fl Unity.app`), ask the user to open the project,
open the Game scene and press Play (or `unity command editor.playmode start --project-path .` if
the Pipeline package answers). Batch-mode compiling is impossible while the editor is open: the
editor recompiles itself when scripts change (wait for it before sending a request).

## 1. Simulate games and mark the hard items

A run starts a new game in a period on a Huge map (16 seats: 15 AI players and an idle human seat)
and lets the AI players play it, by the human's rules: their species earn items by their tasks.

```sh
echo '{"age":"Cambrian","turns":30,"mapSize":"Huge","seed":1}' > Temp/nh_treesim.request
# progress: Temp/nh_treesim.txt ("turn 12/30 (Cambrian) species 21", then "done");
# Temp/nh_treesim.stop ends a run early and still writes the report
cp Temp/nh_treesim.json $S/sim_Cambrian_1.json
```

Wait for "done" with a background until-loop on `Temp/nh_treesim.txt` (a run is minutes, not
seconds), never by sleeping in the foreground. Cover the game: one run per starting period the
items need (Ediacaran, Cambrian, Ordovician, Silurian, Devonian, Carboniferous, Permian, Triassic,
Jurassic, Cretaceous, Paleogene, Neogene), 25-40 turns each; a second seed for periods with few
species. Then:

```sh
python3 -I .claude/skills/tree-iterate/analyze.py $S/round1.md $S/sim_*.json
```

The report lists, per item, how many species-runs could work at it (prerequisites not blocking),
how many got it and how soon, and for the rest the task each species actually had (after
fallbacks: `kind@at have/need`). **Hard**: got by under a third of the species that could work at
it, or by none. Read each hard item and mark it in the log with the species and period it was
hard for and *why*, from the numbers:

- the moment never happens for that animal in play (a filter feeder never "eats prey"; a sessile
  sponge never "escapes"; "cross" for animals that never leave the water): wrong moment;
- the moment happens but not where the task asks (`@cold` for tropical Cambrian seas, a place or
  plant group that doesn't exist yet in that period): wrong context;
- it happens, slowly: have/need well above half but the count too big (rare);
- it is locked behind items that are themselves hard: fix the earlier item first.

Also look at the "No species could work at" list: those need runs in other periods before you can
judge them. When an AI behaviour, not the task, is the reason (AI never uses special actions,
never builds bioworks), note it and treat that item's task on what a human player would do.

## 2. Rethink the hard items

Edit the item's entry in `T` in `tools/trees/tasks.py`, then `python3 tools/trees/tasks.py` and
check with `git diff` that only those items' tasks changed in the two JSON files.

The fix must **not** make the task more complicated. No new kinds, contexts or code; no longer
`what` lists; no stacking conditions. Instead, rethink it from the natural history: what moment
in a real animal's life would have driven this organ or behaviour to evolve, that the animals who
can have this item meet *in the game, in its period*? Good fixes:

- a different moment that is as true to the biology and happens to these animals (illustrations,
  not verdicts - decide from the run): an item that sessile animals can have, asked as `escape`
  (they can't run), could come from `defend` instead; if `lungs` (`famine@fresh`) proved rare,
  `cross` would be as true - early tetrapods gulped air as they crossed the shore;
- a context its animals meet: `@cold` -> `@water` for marine Cambrian items; a place that exists in
  the period (no `Grass` before the Paleogene); `@crowd` for colonial animals;
- an `item`/`use` link when the item is really born from another one the species gets;
- only when the moment is right but rare: drop the context or let the count shrink (lower the
  per-cost factor in `KIND` only if a whole kind is too stingy, never for one item).

Keep the comment beside the entry saying why, in a few words, as the table already does. A new
place or plant name shown in the goal text needs its translation in all 9 files (step 3). Then
simulate again the periods where those items were hard and compare; an item stays hard only with a
reason written in the log (the animal can't do anything else that fits; an AI limit).

## 3. Check the card text in every language

```sh
touch Temp/nh_treetext.request   # Temp/nh_treetext.json appears in a few seconds
```

Each card shows three blocks: the item's name, how to get it ("To get it: first <items before
it>; <task> 0/n"), and what it gives (effects, brief). The tool lays them out on a hidden card
with the game's own style sheet and fonts, in all 10 languages, and lists the cards where any
block takes **more than 3 lines** or all of them together are taller than the card, with the
lines per block, the height and the text per language.

Fix by shortening, in the language(s) that overflow, the part that is long:

- a translation (`Assets/Resources/Localization/<lang>.json`, key = the English text): a shorter
  rendering of the same meaning; keep terms consistent with the rest of that file;
- an effect line used by many cards (`World/TraitBonuses.EffectLines` brief texts): fixing it once
  fixes them all; change the English and all 9 translations together;
- an English name that is long everywhere: rename the `displayName` in the JSON *and* the key in
  all 9 localization files (and anything else that uses that name as a key: grep for it);
- a task label from TreeTasks Kinds/Contexts or a place name: shorten its English and translations
  together.

Localization files: `{"entries":[{"k","v"}]}`, written with
`json.dumps(d, ensure_ascii=False, indent=1) + '\n'`, keeping the entry order. Then request the
check again; go on until the list is empty.

## 4. Finish

- `python3 tools/trees/tasks.py` leaves the JSON unchanged (your table and the files agree), and
  the editor compiled with no errors (`Editor.log`, or a batch compile with the editor closed).
- Report to the user: the items changed (old task -> new task, and the biology behind it), how
  their get-rate changed between rounds, items left hard and why, and the text fixes per language.
  Keep the run reports and the log in `$S` and name their full paths.
