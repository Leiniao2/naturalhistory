# Natural History mobile: what both apps do

Two native apps play the same game: iOS in Swift and SwiftUI (`mobile/ios`), Android in Kotlin and
Jetpack Compose (`mobile/android`).

- **Offline first.** Everything is in the bundled pack. Online play comes later, behind an interface.
- **No third-party dependencies** beyond the platform's own UI toolkit (and AndroidX/Compose on
  Android). JSON is parsed with the platform's built-in parser (`org.json` on Android, `Codable` or
  `JSONSerialization` on iOS).
- **Rules:** `RULES.md`. Content: `pack.json` plus `portraits/<id>.jpg` (256 px), copied in by
  `tools/mobile/sync.sh`.
- **Languages:** English and Simplified Chinese. Use Chinese when the device language starts with `zh`.
  The pack has both; UI strings live in each platform's string resources.

## Rules core

A pure module with no UI:

- Kotlin package `nh.core`; Swift package target `NHCore`.
- It ports `engine.js` class by class: `Game` with `actions(unit)`, `act(id, action)`, `endTurn()`,
  `aiPhase(side, allHunters)`, `key()`, `stars()`, `predict(a, d, moved)`, `reach(u)` and
  `clone()`, plus the pack model.
- Unit tests replay `vectors.json`. For every step they apply the action, compare `key()` and
  `result`, and on `end` steps also compare `wonTurn`. Every vector must pass.

## Screens

1. **Home.** The title "Natural History" / "自然史". Four big buttons: Campaign, Endless,
   Sandbox, Encyclopedia. Below them, the total stars and species collected.
2. **Campaign.** The 100 levels, grouped by period (a header per period with its name). Each level
   is a tile with its number and 0–3 stars.
   - Level n+1 unlocks when level n is won.
   - Each period header shows a banner: the portrait of that period's first level's player species.
3. **Level (the board).**
   - **Top bar:**
     - the goal, as one line built from the goal type (strings below);
     - `Turn t/limit`, `EP x (+income)`, and a back button.
   - **The board:** a 5×6 grid of pointy-top hexes, odd rows shifted right half a hex, sized to the
     screen width.
     - Each hex is filled with its terrain colour (table below).
     - The `reach` goal cell has a gold ring.
   - **Units:**
     - a circular portrait with a ring in the side colour (player `#3B82F6`, wild/opponent
       `#EF4444`);
     - a small HP bar under it;
     - a dimmed look once it has `acted`;
     - a tiny purple dot when poisoned.
   - **Tap one of your units to select it.**
     - Move destinations are highlighted in light blue.
     - Attack targets are outlined in red. A target can be attacked from several cells; for now
       the app picks the `from` with the fewest steps (the first in action order).
     - A panel shows the unit's name, stats and abilities, plus buttons:
       - `Evolve` lists `to` species with portrait and cost;
       - `Breed` highlights the cells in green, then tap one;
       - `Rest`.
     - Tapping a highlighted cell acts.
     - Long-pressing a foe shows the predicted strike (`predict`: damage, counter, "eats").
   - **`End turn`** at the bottom. The wild phase then runs, and the app shows attacks with a short
     animation (about 0.25 s per strike) where it can. A plain re-render is acceptable for v1.
   - **When won:** a dialog with the stars (`stars()`) and the species unlocked (every species in
     `level.species`) → Next / Levels. **When lost:** Retry / Levels.
   - **Tapping any unit's portrait** opens its encyclopedia card.
4. **Endless.**
   - Plays `endless[]` in order of `difficulty`, starting from the first.
   - 3 lives: a loss costs a life and moves on to the next level.
   - Score = levels won. The best score is saved. The top bar shows lives and score.
5. **Sandbox (versus).**
   - Choose a period, then pick up to 3 species for each side from `roster[age]` among the
     species the player has collected. All of a period's roster is allowed in pass-and-play.
   - Map: the terrain of a random campaign level of that period. Side 0 starts in rows 4–5 and
     side 1 in rows 0–1, each unit on a cell of its own habitat. If no cell fits, place it on the
     nearest cell that does.
   - Modes:
     - `Vs computer`: side 1 plays by `aiPhase(1, true)` and then `endTurn()`;
     - `Pass and play`: both sides are human, with a hand-over screen between halves.
   - `Online`: shown, disabled, labelled "Coming soon". The code has a `MatchTransport` interface
     (send action / receive action / connect) and a local loopback implementation, so online play
     can be added later.
6. **Encyclopedia.** A grid of collected species (portrait and name); locked ones show as
   silhouettes or "?". Its card shows:
   - the portrait (large), name, scientific name, group, period, diet and size;
   - attack, defense, HP and moves;
   - abilities (the Chinese ability name from `pack.abilities` in zh; in English, the id with
     underscores turned into spaces and capitalised);
   - the description in the current language.

## Progress (saved on device)

- Stars per level id; the highest level unlocked.
- The collected species set. It starts with the species of level 1.
- The endless best score.
- Settings: sound (placeholder) and language override (system / en / zh).

## Strings

Goal lines (`{x}` = species name, `{n}` = number):

- evolve: "Evolve into {x}" / "进化为{x}"
- eat: "Eat {n} prey" / "捕食{n}只猎物"
- clear: "Drive off every wild animal" / "清除所有野生动物"
- spread: "Have {n} groups" / "繁衍到{n}个群体"
- reach: "Reach the marked tile" / "抵达标记的格子"
- survive: "Survive {n} turns" / "坚持{n}回合"

## Terrain colours

| Terrain | Colour |
|---|---|
| SaltWater | `#1E4FA8` |
| FreshWater | `#3B82C4` |
| Plain | `#9BBF5A` |
| Wetland | `#5E8C61` |
| Rainforest | `#2F6B3A` |
| Savanna | `#C9B458` |
| Steppe | `#B7B77A` |
| Hill | `#8C7A55` |
| Desert | `#E0C78A` |
| Tundra | `#C9D3D6` |
| Mountain | `#6B6B6B` |

## Look

- A dark natural-history theme: background `#14110E`, cards `#221D17`, gold accents `#D4A64A`,
  and serif titles.
- Simple and legible.
- Portrait-orientation phone first; the board fills the width.
