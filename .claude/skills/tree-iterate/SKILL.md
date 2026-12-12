---
name: tree-iterate
description: Iteratively tune the Functions (morphology.json) and Behaviors (ethology.json) tree items by theory, not by playing - export who can have each item and the task each species really has (the game's own rules, batch mode, no UI), estimate how many turns each task takes for each species in its period and mark the hard items with species and period, keep every Behaviors item free of any particular animal (names, descriptions, tasks), rethink those tasks from natural history without making them more complex and keeping each branch's tasks varied (not all the same moment), then check every card's text in all 10 languages fits the card (no block over 3 lines) from font metrics and shorten what doesn't; repeat until clean. Use when items are "hard to get", tasks need balancing, or tree card text overflows.
---

# Tree iterate: estimate, fix tasks, fit the text

Every Functions / Behaviors item is acquired by living through its task (Progression/TreeTasks.cs):
`"task": {"kind": "escape", "count": 3, "at": "water"}`. Tasks come from the table `T` in
`tools/trees/tasks.py`, which writes them into `Assets/Resources/Data/morphology.json` and
`ethology.json`. This is a loop of three steps, all worked out on paper: no game is played and
no UI is drawn. Go round until step 1 leaves only hard items with a written reason and step 3
finds no card too long. Usually 2-4 rounds.

Repo: `/Users/bytedance/repoE/naturalhistory` (shared with other sessions: never stash/reset; don't
commit unless asked, and then only your own hunks). Use your scratchpad as `$S`. Keep a log in
`$S/tree_log.md`: each round's hard list, what you changed and why, and the text fixes.

## 0. Export from the game's rules (batch mode, ~1 minute)

```sh
U=/Applications/Unity/Hub/Editor/6000.5.10f1/Unity.app/Contents/MacOS/Unity
$U -batchmode -quit -nographics -projectPath . -logFile $S/export.log \
   -executeMethod NaturalHistory.EditorTools.TreeTheoryExport.Run -treeOut $S/round1
```

`Assets/Editor/TreeTheoryExport.cs` writes `tree_theory.json` (every playable species: periods,
diet, habitats, map style, size; and for each item it can ever acquire, per
`EvolutionData.CanAcquire`, the task it really has after the game's fallbacks and the items before
it that block it) and `tree_cards.json` (each card's name / how to get it / what it gives, in every
language). It can't run while an editor has the project open (close it or ask the user), nor while
the project doesn't compile (another session's half-done work: wait and retry).

## 1. Estimate and mark the hard items

```sh
python3 -I .claude/skills/tree-iterate/theory.py $S/round1/tree_theory.json $S/round1/theory.md --json $S/round1/theory.json
```

For each item and each species that can have it: turns = need / (rate of the moment for that kind
of animal x the share of its life spent where the task asks), plus the slowest blocking item before
it; compared with `HARD_TURNS` (25) and with how many turns the species lives in the game. The rates
and shares at the top of `theory.py` are assumptions about a typical game; keep them unless they
are clearly wrong for a whole kind, and judge by the ranking more than the exact numbers.

**Hard**: the median species takes over 25 turns, or more than half are too slow for their span.
The report names, per hard item, its worst species with their period, turns, own task and why:

- `never: kind@at`: the task as these animals have it can't happen to them (a place they don't go,
  a plant not alive in their periods): wrong context or moment;
- `place rare (at x%)`: they are seldom where the task asks: a context they meet more fits better;
- `count n`: the moment fits but the count is high for how rarely it happens;
- `moment rare (kind)`: these animals seldom live through that moment (close calls, poisonings);
- `items before it slow`: fix the earlier item first;
- `item it can't get`: an `item` task naming items none of these species can have.

Write each hard item into the log with its species, periods and reason. "No playable species can
have it" items are a rules matter (trait_rules / life needs), not a task one: list them for the user.

## 2. Rethink the hard items

Edit the item's entry in `T` in `tools/trees/tasks.py`, then `python3 tools/trees/tasks.py` and
check with `git diff` that only those items' tasks changed in the two JSON files.

The fix must **not** make the task more complicated. No new kinds, contexts or code; no longer
`what` lists; no stacked conditions. Rethink it from natural history: what moment in a real
animal's life drove this organ or behaviour to evolve, that the animals who can have the item
*in the game, in its period* actually meet? Kinds of fix (illustrations, decide from the report):

- a different moment just as true to the biology that happens to these animals: an item sessile
  animals can have, asked as `escape`, could come from `defend`; a breathing organ asked as a
  rare `famine@fresh` could come from `cross` (crossing the shore is when air matters);
- a context its animals meet: `@water` instead of `@cold` for tropical seas; a place or plant
  group alive in the item's period; `@crowd` for colonial animals;
- an `item`/`use` link when the item really grows out of another one these species get;
- only when the moment is right but rare: drop the context or let the count shrink. Change a whole
  kind's factor in `KIND` only if the kind is too stingy everywhere, never for one item.

**Balance and diversity together.** Balance alone drives every task toward the few moments that
happen most (rest a wound off, reproduce, get away), and the trees turn into the same task again
and again. So when choosing the new task, look at its branch first and prefer a moment the branch
uses little: the whole set of kinds is there to use (`kin`, `burrow`, `subdue`, `found`, `range`,
`cross`, `climb`, `item`, `use`, `famine`, `rival`... not only `heal`/`reproduce`/`escape`/`defend`).
Avoid the same kind@at as the item before it (both fill from one count and come together) and as
its siblings. After editing:

```sh
python3 -I .claude/skills/tree-iterate/diversity.py $S/roundN/diversity.md --changed F:id,B:id,...
```

It shows each branch's number of kinds, its commonest kind and share, the kind@at pairs used more
than twice, and items asking the same as the item before them. Your changes should raise no flag;
a branch whose theme really is one moment (births in the reproductive organs, building in nests)
may keep it for its core items, but not for all of them. A branch already monotonous before you
came is a candidate too, as long as the new tasks stay as reachable.

Keep the short comment beside the entry saying why (at the end of the line: a `#` in the middle
of a line comments out the entries after it, and `tasks.py` then reports them as having no task). A new place or plant name in a goal needs its
translation in all 9 files (step 3). Export again and re-run `theory.py`: the item should leave the
hard list; one that stays needs a reason in the log.

## 2b. No behaviour tied to an animal

Behaviors are what any lineage can evolve, so no item in the Behaviors tree (ethology.json) may
be about a particular animal. Its name, description and task name the behaviour itself, never a
species, genus or group (deer, ants, cuckoos, pachycephalosaurs...), nor a body part only one
group has (antlers, a dome skull, feathers). No example animals in brackets after the
description either. Examples: "Antler Tournaments / 鹿角角力 / Ritual antler fights (deer)"
became "Trials of Strength / 角力 / Rivals lock horns or heads and shove to test strength";
"Waggle Dance (honeybees)" became "Direction Dance / Dancing the way to food for nestmates";
"Whale Song" became "Long Songs"; "Bowers (bowerbirds)" became "Decorated Displays". The lore
is natural history and may tell of the real animals known for the behaviour. Functions organs
(morphology.json) are anatomy and may name the groups that have them. Check every round:

```sh
python3 -I - <<'EOF'
import json, re
W = r"(?i)\b(antlers?|deer|ants?|bees?|wasps?|apes?|whales?|birds?|fish|chicks?|fry|feathers?|\\w+saurs?)\b"
def walk(o):
    if isinstance(o, dict):
        if "displayName" in o and "tier" in o:
            t = o["displayName"] + " | " + o.get("description", "")
            if re.search(r"[(（]", t) or re.search(W, t):
                print(o["id"], "|", t)
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
walk(json.load(open("Assets/Resources/Data/ethology.json")))
EOF
```

Read each hit. A word can be fine as material or habitat, not the animal doing it ("Anting":
rubbing ants on the body; "Cleaner fish" is not fine). Fix the rest by rewording. Change
`displayName`, `description` (and the lore if it is about one animal) in the JSON, in
`tools/trees/build_trees.py`, in `tools/encyclopedia/lore/input|out` (names also appear in
`needs`), in `tools/trait_icons/prompts.json`, and the keys in all 9 localization files
(`loc.py`, remove the old key). Keep the `id`, because saves and tasks refer to it.

## 3. Fit the card text in every language

```sh
python3 -I .claude/skills/tree-iterate/textfit.py $S/round1/tree_cards.json $S/round1/textfit.md
```

Each card shows three blocks in a 242 px column: the name (17 px), how to get it ("To get it:
first <items before it>; <task> 0/n", 13 px) and what it gives (12 px bold). `textfit.py` wraps
them with real font metrics (Arial = the game's Liberation Sans; CJK/Hangul full-width) and lists
the cards where a block takes **more than 3 lines** or all three are taller than the card, per
language, with the text.

Shorten, in the language(s) that overflow, the part that is long:

- a translation (`Assets/Resources/Localization/<lang>.json`, key = the English text): a shorter
  wording of the same meaning, terms consistent with the rest of that file;
- an effect line many cards share (`World/TraitBonuses.EffectLines` brief texts): one fix covers
  them all; change the English and all 9 translations together;
- an English name long everywhere: rename the `displayName` in the JSON *and* the key in all 9
  localization files (grep for other uses of the name as a key);
- a task label (TreeTasks Kinds/Contexts) or place name: its English and translations together.

Edit them with `.claude/skills/tree-iterate/loc.py` (`Loc().set(lang, key, value)`, `rename(old, new)`,
`save()`): it keeps their format, order and endings. Export again and re-run
until the list is empty (or only cards whose overflow you've judged acceptable, with the reason).

## 4. Finish

- `python3 tools/trees/tasks.py` leaves the JSON unchanged, the batch export compiled cleanly, and
  `diversity.py --changed ...` raises no flag for your items.
- Report to the user: items changed (old task -> new task, the biology behind it, median turns
  before -> after), how each touched branch's variety changed (kinds, commonest share), items left hard and why, items no species can have, and the text fixes per
  language. Name the full paths of the reports in `$S`.
