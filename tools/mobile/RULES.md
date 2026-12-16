# Natural History mobile: the rules (v1)

The mobile game is a set of small, deterministic puzzles built from the main game's animals,
evolution links and abilities. Three implementations must play them identically:

- `tools/mobile/engine.js`: the reference, used by the level generator and solver;
- `mobile/android` (Kotlin);
- `mobile/ios` (Swift).

`pack/vectors.json` holds recorded games (level, actions, the state after each step). Both apps'
unit tests replay them and must match every state. **There is no randomness in the rules.**

If you change a rule, change all three, regenerate the pack and run the tests on both apps.

## Board

- 4 columns × 5 rows of hexes (20 cells), pointy tops. Odd rows are shifted right ("odd-r").
- Cell index = `row * 4 + col`.
- The neighbours of (c, r):
  - even r: (c−1,r−1) (c,r−1) (c−1,r) (c+1,r) (c−1,r+1) (c,r+1)
  - odd r: (c,r−1) (c+1,r−1) (c−1,r) (c+1,r) (c,r+1) (c+1,r+1)
  - Neighbours are listed in exactly that order, and only those on the board are kept.
- Terrain kinds: `SaltWater FreshWater Plain Wetland Rainforest Savanna Steppe Hill Desert Tundra Mountain`.
- A species may only stand on terrain kinds in its `habitats`.

## Species (pack `species`)

- Stats:
  - `atk`, `def`, `hp`, and `mv` (1–3);
  - `size` (cm), `diet`, `habitats`;
  - `ab`: a list of ability ids.
- Abilities with a rule (all others are only text):
  - `shell_retreat`: takes half damage, rounded up, and can't be eaten.
  - `spines`: can't be eaten; an attacker that strikes it loses 1 HP.
  - `roll_up`: can't be eaten.
  - `venom`: a strike that doesn't kill poisons the target for 3 turns.
  - `ambush`: no counterattack when the attacker didn't move this action.
  - `camouflage`: wild animals never target it unless they have `echolocation` or `electroreception`.
  - `sprint`: +1 move.
  - `swarm`: may fight animals up to any size larger than itself.
- `eats` is a list of [hunter, prey] pairs, given per level by the pack, so that prey-token
  matching is done once, offline.

## State

- `turn`: starts at 1.
- `ep`; `eaten` (prey eaten by the player); `kills` (wild units killed by the player).
- `units`, each with:
  - `id` (increasing from 1 in the level's order), `s` (species), `side` (0 = player, 1 = wild or opponent), `cell`;
  - `hp`, `poison`, `hunger`;
  - `acted`, `rested`, `cool` (the first turn it may breed).
- `result`: `null`, `"won"` or `"lost"`; `wonTurn`.

All arithmetic is in integers:

- `rdiv(x, y) = floor((2x + y) / (2y))`, which rounds half up.
- `ceilDiv(x, y) = floor((x + y − 1) / y)`.

## The player's turn

Each player unit that hasn't `acted` may take one action, in any order:

- **Move.** Go to a cell reachable in at most `mv` steps (+1 with `sprint`). Each step goes to a
  neighbour that is empty and is the unit's habitat. Breadth-first search; the start cell isn't a
  destination.
- **Attack** `{from, target}`. `from` is the unit's cell, or a move destination (it moves there
  first, and this counts as having moved). `target` is a neighbour of `from` holding a unit of the
  other side that it `canFight` (see below).
- **Evolve** `{to}`. Uses a level link `[from, to, cost]` with `from` = the unit's species. Needs
  `ep ≥ cost` and the unit's cell must be `to`'s habitat. The species changes, `hp` = the new max,
  and `poison` and `hunger` go back to 0.
- **Breed** `{cell}`. Needs `turn ≥ cool` and `ep ≥ ceilDiv(atk+def+hp+mv, 3)`. `cell` must be an
  empty neighbour that is the species' habitat. The young is a new unit (the next id) with full HP,
  `acted = true` and `cool = turn + 3`. The parent's `cool` also becomes `turn + 3`.
- **Rest.** It heals at the end of the turn.

Every action sets `acted = true` (rest also sets `rested`).

**canFight(a, b):**

- a `eats` b; or
- the size ratio max/min is ≤ 10; or
- a has `swarm` and is the smaller.

**Strike(a, d)**, given whether a `moved`:

- If a `eats` d and d has none of `shell_retreat` `spines` `roll_up`:
  - d is removed;
  - `a.hp = min(max, a.hp + ceilDiv(max, 2))` and `a.hunger = 0`;
  - if a is the player's, `eaten += 1`.
- Otherwise:
  - `dmg = max(1, rdiv(3·a.atk, d.def))`; if d has `shell_retreat`, `dmg = ceilDiv(dmg, 2)`;
  - `d.hp −= dmg`; if d has `spines`, `a.hp −= 1`;
  - if `d.hp ≤ 0`: d is removed, and `kills += 1` if a is the player's;
  - else:
    - if a has `venom`, `d.poison = 3`;
    - unless a has `ambush` and didn't move, `a.hp −= max(1, rdiv(2·d.atk, a.def))`.
  - If `a.hp ≤ 0`, a is removed.

## End of turn

1. **Wild phase.** Units of side 1, in increasing id, as they stand at the start of the phase.
   Units removed meanwhile are skipped. A wild unit's options are attacks from its cell or from
   one of its move destinations, onto a neighbouring player unit that:
   - it can fight;
   - and that isn't camouflaged (unless it has `echolocation` or `electroreception`).

   Each option is scored:
   - `1000` if it would eat the target;
   - else `2·min(dmg, target hp) − back`, using the predicted damage and the attacker's predicted
     loss (the counterattack, 0 if the target dies or with ambush unmoved; plus 1 for `spines`).

   Hunters (diet `Carnivore` or `Omnivore`) take the best option with a score > 0. Others take
   only options from their own cell, again with a score > 0. Ties go to the lower target id, then
   the lower `from` cell. Otherwise the unit stays.
2. **Upkeep**, every unit in increasing id:
   - if `poison > 0`: `hp −= 1`, `poison −= 1`;
   - outside versus, a player `Carnivore`'s `hunger += 1`; if `hunger > 3`, `hp −= ceilDiv(max, 4)`;
   - if `rested`: `hp = min(max, hp + max(1, floor(max / 10)))`;
   - units with `hp ≤ 0` are removed.
3. `ep += income`, `turn += 1`, and every unit's `acted` and `rested` are reset.

## Goals

The goal is checked after every action and after the end of the turn:

- `evolve {species}`: a player unit of that species;
- `eat {count}`: `eaten ≥ count`;
- `clear`: no side-1 unit is left;
- `spread {count}`: at least `count` player units;
- `reach {cell}`: a player unit on that cell;
- `survive {turns}`: checked at the end of the turn, once `turn > turns`, with a player unit alive.

The player loses at the end of a turn if no player unit is left, or if `turn > limit` and the goal
isn't met. `wonTurn` = the turn in which the goal was met. A check at the end of a turn counts for the turn
just ended.

**Stars:** 3 if `wonTurn ≤ par`, 2 if `≤ par + 2`, else 1.

## Versus (sandbox)

Both sides are players and take turns. Only the units of `state.side` act. `endTurn` on side 0
only hands over to side 1. `endTurn` on side 1 runs the upkeep for all units, adds the income,
advances the turn, resets `acted` and gives the turn back to side 0. The goal is `clear` for each side
against the other. An offline AI opponent plays side 1 with the wild-phase logic, treating every
unit as a hunter.

## State key (for the recorded games)

`key()` is the string the tests compare after every step:

```
turn|ep|eaten|kills|<unit>,<unit>,...
<unit> = s@cell:side:hp:poison:hunger:acted(0/1):rested(0/1):cool
```

The units are listed in the current list order:

- new units are appended;
- removed ones are taken out, and the order of the rest is kept.

`actions(u)` lists actions in this fixed order, which the recorded games rely on:

1. attacks, for each `from` in [own cell, then the move destinations in breadth-first order], then
   each neighbour of `from` in neighbour order;
2. moves, in breadth-first order;
3. evolves, in link order;
4. breeds, in neighbour order;
5. rest.

Breadth-first order: a queue starting at the unit's cell, visiting neighbours in neighbour order.

## The pack (`pack.json`)

- **`species[id]`:**
  - names and text: `name {en, zh}`, `sci`, `group {en, zh}`, `desc {en, zh}`;
  - `age`, `size`, `diet`, `habitats[]`;
  - `atk`, `def`, `hp`, `mv`;
  - `ab[]` (abilities with a rule) and `abText[]` (all of its abilities).
- **`levels[]` (campaign, 100) and `endless[]`:**
  - `id`, `n`, `age`;
  - `terrain[30]`, `units[{s, side, cell}]`;
  - `ep`, `income`;
  - `evolve[[from, to, cost]]`, `eats[[hunter, prey]]`;
  - `goal {type, species?, count?, cell?, turns?}`;
  - `limit`, `par`, `difficulty` (0–1), `species[]` (ids used).
- **`roster[age]`:** the species ids offered in the sandbox for that period.
- **`rosterEats[age]`:** `[[hunter, prey]]` among that roster, used as the sandbox level's `eats`.
- **`ages[]`:** `{id, zh, index}`.
- **`abilities[id]`:** `{zh, zhDesc}`.

## Events (for animation only)

A game keeps a list `events` of what happened, in order, so the apps can play it back one step at a
time: the player's action, then each wild animal's, then the upkeep. Events are not part of the
state: `key()` ignores them, `clone()` starts with an empty list, and the solver never reads them.
The app takes the list after each `act` / `endTurn` / `aiPhase` and clears it.

| event | when | fields |
|---|---|---|
| `move` | a move, or the move part of an attack from another cell | unit id, species, from cell, to cell |
| `strike` | every attack (player's or AI's) | attacker id and species, its cell when striking, target id and species, target cell, `eat` (the target was eaten whole), damage dealt, damage taken back (incl. spines), `killed` (target removed), `died` (attacker removed) |
| `evolve` | an evolve action | unit id, old species, new species |
| `breed` | a breed action | parent id, young id, young's cell |
| `wither` | a unit removed in upkeep (poison, hunger) | unit id, species, cell |

An AI attack from another cell gives a `move` then a `strike`.
