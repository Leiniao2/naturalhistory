---
name: stat-balance
description: Balance the animals' combat stats (attack, defense, HP, moves) - for every period take an early, a mid and a late snapshot of the animals alive, have nearly all of them duel each other with the game's combat rules (offline simulator, no Unity), write a balance report of what is out of line, then fix it from the animals' real biology (size, armour, weapons, speed, real predators and prey) and prove the fix with a before/after run. Use when the user asks about 攻防/速度/血量/数值平衡, an animal being too strong or too weak, prey beating its predator, balance reports, or "跑一下平衡性".
---

# Stat balance: snapshot, duel everyone, report, fix from real data

Repo: `/Users/bytedance/repoE/naturalhistory`.

- Other sessions edit the repo in parallel. Never stash, reset or checkout. Edit only what you change.
- Don't commit unless asked. When asked, commit only your own hunks (temp index), without waiting for anyone.
- Use the session scratchpad as `$S` (e.g. `$S/bal`) for runs.
- Durable results go in `tools/balance-sim/reports/`.

## How a species' stats come about (read before changing anything)

`Assets/Scripts/World/CombatStats.cs`, ported in `tools/balance-sim/engine.js` (`raw`, `balancedPower`, `statsOf`):

1. **Raw values, before the era factor.**
   - species.json `attack` and `defense` are 1..10, `hp` is 3..15, `moves` is 1..4.
   - A species without them gets them from a formula of diet, size and genes (armor_thickness, carnivory, regeneration, speed genes…).
2. **Era factor.** × 1.2^(index of the species' first period). Survivors keep the factor of the period they *first* appeared in.
3. **Period balancing.**
   - Power = HP × (attack + defense) / 2. It is pulled toward the median power of the species' first period: target = median × (own/median)^0.5.
   - **Lineage floor:** an evolved species gets at least 1.1 × its strongest ancestor's power.
   - Attack, defense and HP are then all scaled by √(target/own) together.

**Consequence: a hand edit to attack/defense/hp mostly changes the *shape*** (attack vs defense vs HP), and only moves the *total* by about the square root of the change. A species held up by the lineage floor doesn't move at all. Example: Hancock's flatworm is hand-set 3/1/4 and plays as 7/2/10, because its ancestors carry it. Pick the lever that fits the problem:

| Problem | Lever |
|---|---|
| Wrong mix: a glass cannon that should be a tank, or the reverse | `attack` / `defense` / `hp` in species.json |
| Too fast or too slow | `moves`, or the speed genes for formula-made species |
| The whole animal too strong or weak, and not on the lineage floor | Bigger hand edits; remember the √ |
| Carried by the lineage floor | The evolution link (`evolution.json`) is the real cause: tell the user, don't fight it with stats |
| Wrong body size, diet, prey list, habitat, map style or period | Fix the data; these are facts, check them against sources |
| An ability decides too many fights (curl into a ball, ink, ambush…) | `abilities.json` or `Combat.cs`: a rule change, below |
| A whole period or every period is off (draws, first strike, survivors buried) | A constant in `CombatStats.cs`/`Combat.cs`: a rule change, below |

Combat itself (`Combat.cs`):

- Damage = attack/defense × the size ratio, scaled so an even blow takes about 30% of HP.
- A counterattack uses defense/attack.
- A hunter swallows prey on its prey list outright.
- Animals more than 10× apart in size can't fight, unless one swallows the other or it is a parasite on its host.
- Abilities modify the blows.

## 0. Set up

```sh
python3 tools/balance-sim/export_data.py         # always: data.js goes stale whenever species/abilities/evolution change
git log -1 --format=%cd tools/balance-sim/engine.js
git log --since="<that date>" --oneline -- Assets/Scripts/World/Combat.cs Assets/Scripts/World/CombatStats.cs \
  Assets/Scripts/World/ColonyGroup.Stats.cs Assets/Scripts/World/ColonyGroup.Combat.cs Assets/Scripts/World/Abilities.cs \
  Assets/Scripts/World/FoodWeb.cs Assets/Scripts/World/Diets.cs Assets/Resources/Data/abilities.json
```

If any combat rule changed since `engine.js` last did, read the diff and port it before trusting any result. Things duels don't use, such as center healing, EP and items, can be skipped; the engine's header lists what it leaves out.

## 1. Snapshot and duel everyone

```sh
mkdir -p $S/bal
node tools/balance-sim/scripts/snapshots.js --out $S/bal/before     # ~3 s, all 13 periods
cp $S/bal/before/snapshots.json $S/bal/base.json
```

**The moments.** Species carry only a first and last period, so a moment inside a period is defined by evolution:

- **Survivors** from earlier periods are there all period.
- Of the period's new animals, **early** has the period's roots (depth 0 in the evolution links among them), **mid** adds depth 1, and **late** has all of them.

This matches play: players start a period with its roots and evolve deeper.

**Who duels.**

- Every pair alive at a moment duels, both strike-first orders. Duels run without hunger or terrain stress, on the best ground both can stand on.
- Sessile animals only defend.
- Parasites are listed apart, since they feed on far bigger hosts by rule.

`--ages Cambrian,Jurassic` limits the run. `--min-fights N` (default 6) sets how many duels an animal needs before it is judged.

## 2. Read the report (`snapshots.md`)

**Overview table, per period and moment.** What to look for in each column:

- **can fight:** low is normal (layers, habitats, the 10× size gap). A sudden drop means a data problem, such as habitats or map style.
- **draws:** above ~10%, fights stall and defense is too high for the period.
- **first strike decides:** above ~25%, the opener wins too often; blows are too big.
- **survivors vs new:**
  - Survivors far below 35% means the era factor buries old lineages.
  - That is a rule question for the user. Living fossils (horseshoe crabs, nautilus, coelacanth…) should hold their own.
- **size↔score:** Spearman correlation of body size with score among hunters. The real-world expectation is clearly positive; under ~0.3, size counts too little.

**Most-flagged table.** Start here. The flags:

- **too-strong:** wins ≥ 80% of its duels.
- **weak-hunter:** a carnivore or omnivore winning ≤ 15%.
- **beats its hunter / loses to its prey:** a pair from a real prey list where the prey wins ≥ 75%.
- **loses to its ancestor:** an evolved animal that loses ≥ 75% to its own ancestor of the same diet. Sessile descendants are skipped.
- **beats far bigger / loses to far smaller:** a hunter at least 5× bigger loses ≥ 75% to an animal with no defensive ability.

**Listed prey 10× or more the hunter's size.** Fix these first; the first run found 824 such pairs.

- Since 2026-12-11 the swallow rule has a size cap (`FoodWeb.MaxPreySize`). The biggest prey a hunter can take, by length, is its own length times:
  - a share by the prey's kind: mammals 1.5, other tetrapods 1, fish 0.5, worms 2, everything else 1;
  - a reach for the hunter: swarm 10, pack hunting or web 2, venom, stinging cells or constriction 1.5, or species.json `preyReach` for a real specialist.

  Sessile prey is grazed whatever its size.
- Too-broad lists still matter: they decide which fights happen, and with `preyReach` or swarms they can still reach absurd prey.
- Before the cap (the first run), a too-broad prey token let a small hunter eat a giant outright:
  - "Ungulate" takes in whales;
  - "Insect" takes in Meganeura;
  - "Marine arthropod" takes in Anomalocaris.
- These swallows also cause most of the too-strong and prey-beats-hunter flags.
- Fix the lists from real diets with `tools/foodweb/prey_tool.py` (`check-file`, then `apply`). For many hunters, split them by period among parallel agents. Each agent writes a `{id: [tokens]}` file plus notes with sources, and you apply them.
- Then re-run before touching any stats.

**Per-moment sections.** Top and bottom six, with stats as played (A/D/HP/M after era and balancing). ⟲ marks a survivor. Then the pair checks.

Not every flag is wrong. Check each against reality:

- Pufferfish do deter sharks.
- An enrolled trilobite did resist an anomalocaridid.
- A swarm of army ants can beat a far larger animal.

Real biology is the judge, not the score. Herbivores, detritivores and filter feeders scoring low is fine.

## 3. Real data: what is the animal really like?

For each animal you might change, and its opponents in the flagged pairs, collect:

- body length and mass;
- armour (shell, scutes, plates, spines);
- weapons (bite force, teeth, claws, stings, venom, tail weapons);
- speed and agility;
- group size and whether it hunts in packs;
- documented predators and prey, and how fights between them actually go.

Sources:

- Wikipedia and the papers it cites, PBDB (paleobiodb.org) for fossils, and museum pages.
- Use WebSearch. For many animals at once, spawn `web-fetch` or `general-purpose` agents in parallel, one batch of animals each. Brief each agent with the animals, the facts wanted and "cite a URL for each number".
- Use only what a source states; mark estimates as estimates.

Check the **data** first, since the stats are built on it: `sizeCm` (typical adult length), `diet`, `prey`, `habitats`, `mapStyle`, `firstAge`/`lastAge`, and the genes. A wrong size or prey list is a fact to fix, and often explains the whole flag. Fix prey lists with `tools/foodweb/prey_tool.py`.

Then map the facts to raw values, comparing with animals of the **same period**:

| Raw value | 1–2 | 3–4 | 5–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| attack | no weapon, filter or deposit feeder | grazer's bite, small pincers | a hunter of its size class | large apex predator, strong bite | among the strongest weapons of its time |
| defense | soft body | thin shell or skin, can hide | tough hide, shell, spines, a group | heavy armour (placoderm, ankylosaur, turtle) | nearly impregnable |

- **hp** (3..15): mostly mass. 3–4 for mm–cm, 6–8 for ~10 cm–1 m, 9–11 for 1–5 m, 12–15 for giants, with a little more for regeneration or blubber.
- **moves** (1..4): 1 sessile, drifting or slow; 2 ordinary; 3 fast swimmers, runners and fliers; 4 exceptional sprinters.

Keep every number traceable: write the facts and URLs in the evidence part of the final report.

## 4. Try before writing

Put the candidate raw values in a file and run against the base:

```sh
cat > $S/bal/try.json <<'EOF'
{"pterygotus_anglicus": {"attack": 8, "defense": 3, "hp": 9, "moves": 2}}
EOF
node tools/balance-sim/scripts/snapshots.js --out $S/bal/try --try $S/bal/try.json --base $S/bal/base.json
```

The new report ends with **Change from the base run**: flags per moment, and the biggest score changes (≥ 10 points). Accept a set of edits when:

- the flags you targeted are gone or explained;
- no moment gained flags;
- the overview columns didn't get worse;
- nothing unrelated moved, beyond what its real biology supports.

To see why one animal wins or loses, run `node tools/balance-sim/scripts/probe.js <id> [Period] [N]`. It shows the animal's stats as played and where they come from, then its N worst duels, marking prey and hunters. Prefix it with `TRY=try.json` to test edits.

Causes found in the first run (2026-12-11, `reports/balance-2026-12-11.md`) that stats can't fix:

- **Era factor by first period.** It buries survivors and inflates late-appearing tiny animals. `--survivors-now` runs the alternative rule as an experiment.
- **Lineage floor.** It inflates small descendants, such as snails, scorpions and amoebas.
- **Ink cloud.** An inker dodges every blow from a hunter without echolocation or electroreception.
- **Size is length.** A squid's tentacles, an octopus's arm span or a ribbon worm's length overstate its bulk.

Report these instead of forcing stats.

A species barely moving after an edit means the lineage floor or the median pull holds it (see the levers above). To see the maths for one species or one duel, blow by blow, use `scripts/report.js`. To click through fights, open `tools/balance-sim/index.html`.

**Rule changes** (constants, abilities, combat formulas) are bigger:

1. Change `engine.js`'s `DEFAULTS` or the ported code, run the snapshots and compare.
2. Make the same change in the C#.
3. Compile-check: open the project in Unity, or run Unity's Roslyn `csc.dll` (under the editor's `Contents/Resources/Scripting/DotNetSdk`) with a response file that references the project's `Library/ScriptAssemblies` and Unity's managed DLLs.
4. Update the loading-screen tips and their 9 translations if a tip states the rule, and the encyclopedia's game-concept text if it describes it.

Ask the user before changing a rule. Stat and data fixes don't need asking.

## 5. Apply and report

```sh
python3 tools/balance-sim/apply_stats.py $S/bal/try.json --dry   # check
python3 tools/balance-sim/apply_stats.py $S/bal/try.json         # rewrites only those stat lines of species.json
python3 tools/balance-sim/export_data.py
node tools/balance-sim/scripts/snapshots.js --out $S/bal/after --base $S/bal/base.json
git diff --stat Assets/Resources/Data/species.json                # only your lines
```

Write `tools/balance-sim/reports/balance-YYYY-MM-DD.md`, in Chinese for the user, with:

1. **Summary:** what was out of line, what changed, and the before/after overview (flags per moment, survivors, size↔score).
2. **Each changed animal:**
   - its old → new raw values and the stats as played;
   - the flags before and after;
   - the evidence (facts with URLs) and why the numbers follow from them.
3. **Left alone on purpose:** flags that real biology supports.
4. **Open questions for the user:**
   - rule-level findings, such as survivors, draws and first strike;
   - lineage-floor cases;
   - data you couldn't verify.

Tell the user the headline in chat and point to the report. Nothing here is seen in Unity, but stats are plain data, so nothing needs compiling unless a rule changed.
