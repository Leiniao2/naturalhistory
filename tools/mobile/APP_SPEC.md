# Natural History mobile: what both apps do

Two native apps play the same game: iOS in Swift and SwiftUI (`mobile/ios`), Android in Kotlin and
Jetpack Compose (`mobile/android`).

- **Offline first.** Everything is in the bundled pack. Online play comes later, behind an interface.
- **No third-party dependencies** beyond the platform's own UI toolkit (and AndroidX/Compose on
  Android). JSON is parsed with the platform's built-in parser (`org.json` on Android, `Codable` or
  `JSONSerialization` on iOS).
- **Rules:** `RULES.md`. Content: `pack.json` plus `portraits/<id>.jpg` (256 px), copied in by
  `tools/mobile/sync.sh`.
- **Languages:** the main game's 10: English, Simplified Chinese, Japanese, Korean, German,
  Spanish, French, Italian, Portuguese and Russian (`en zh ja ko de es fr it pt ru`). See "Strings".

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
   - **The board:** a 4×5 grid of pointy-top hexes, odd rows shifted right half a hex, sized to the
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
   - Map: the terrain of a random campaign level of that period. Side 0 starts in rows 3–4 (the last two) and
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
   - abilities: the name from `i18n/<lang>.json` in the 8 other languages, the Chinese name from
     `pack.abilities` in zh, and in English the id with underscores turned into spaces and
     capitalised; where the app shows what an ability does, the description comes from the same
     places (none in English);
   - the description in the current language.

## Progress (saved on device)

- Stars per level id; the highest level unlocked.
- The collected species set. It starts with the species of level 1.
- The endless best score.
- Settings: sound (placeholder) and language override: `system` or one of the 10 codes.

## Strings

**The language.** The override (Settings on iOS; the language line under the Home buttons on
Android, which opens a picker) lists System first, then the 10 languages, each in its own name:
English, 简体中文, 日本語, 한국어, Deutsch, Español, Français, Italiano, Português, Русский. System
uses the device's language if it is one of the 10 (any `zh` → zh, `pt-BR` → pt), else English.

**UI strings** are translated in each app: Android `nh/app/Strings.kt` (one table, the text in the
order of the codes above); iOS `Resources/<lang>.lproj/Localizable.strings` (`zh-Hans.lproj` for
zh; every file has the same keys as `en.lproj`). Keep the wording short, as a mobile game would:
German and Russian run long, so check that buttons, chips and segmented controls still fit on a
375 pt / 360 dp screen, and shorten the wording rather than let a button wrap.

**Pack text** (species name, group and description; period names; ability names and descriptions):

- en and zh are in `pack.json` (from `generate.js`);
- the other 8 are in `pack/i18n/<lang>.json`, written by `i18n.js` from the main game's
  translations (`Assets/Resources/Localization/<lang>.json`), looked up by the same English text
  the game passes to `Loc.T` (`commonName`, `group`, `description`; the ability's `name` and
  `description`; the period's `displayName`):

  ```json
  { "lang": "ja",
    "species":   { "<id>": { "name": "…", "group": "…", "desc": "…" } },
    "ages":      { "<age id>": "…" },
    "abilities": { "<id>": { "name": "…", "desc": "…" } } }
  ```

  A field the game has no translation for is left out; the app then shows the English.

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

## The 3D board

The level and sandbox board is a real-time 3D scene, drawn with the platform's own renderer:
OpenGL ES 3 on Android, SceneKit on iOS. No third-party engine. Models and tiles are `.nhm` files
in `pack/models` and `pack/flora` (ASSETS.md).

**World.**
- Y is up. The hex radius (centre to corner) is 1, pointy-top, odd rows shifted right by half a hex.
- Cell `c` sits at `x = √3·(col + 0.5·(row odd) − (W − 0.5)/2)`, `z = 1.5·(row − (H − 1)/2)`.
  Row 0 is at the back (−z), away from the viewer.
- Each tile is a hexagonal prism with its top at the terrain's height:
  - sea and fresh water: 0;
  - plain, savanna, steppe, desert, tundra, wetland, rainforest: 0.12;
  - hill: 0.28;
  - mountain: 0.36.
- The prism's sides go down to −0.4. Its top is the terrain colour from the existing palette, and
  its sides are that colour at 70% brightness. There is a 0.04 gap between tiles: prism radius 0.96.
- Each land tile carries its flora tile, `flora/<age>_<Kind>_<cell % 2>.nhm` (falling back to
  `_0`), at the tile top, scaled by 0.96 across and 0.7 in height (0.3 on a tile an animal stands on, so trees never hide it). Rotate it by `60° × (cell % 6)` about Y so that
  neighbours differ.
- Sea tiles carry `flora/<age>_SaltWater_0.nhm` only when `cell % 3 == 0`.

**Units.**
- Each unit is its species' model at the cell centre, on top of the tile.
- Scale it so its larger horizontal size (`max(size.x, size.z)`) is 1.35, but never so its height
  exceeds 1.9.
- It faces the viewer (+Z), turned 25° towards the board's centre column.
- Under it sits a flat ring (inner radius 0.62, outer 0.74, 0.02 above the tile top) in its side's
  colour: player blue, wild red. The selected unit's ring is gold and 30% thicker.
- A unit that has acted is drawn at 60% brightness.
- When a unit changes cell it slides there over 0.25 s. When it dies it sinks into the tile and
  fades over 0.3 s.

**Marks.** These are flat hex outlines or fills 0.02 above the tile top:
- move: a white fill at 38%;
- breed: a green fill at 30%;
- attack target: a red outline;
- goal cell: a gold outline, gently pulsing.

**HP bars and poison.** These are 2D, drawn over the 3D view at each unit's projected position:
the bar is 0.25 above the model top, and the poison dot sits at the bar's right end.

**Camera and light.**
- A perspective camera with a 35° vertical field of view. It looks at the board centre from 55°
  above the horizon, from the +Z side.
- The view is 1.2 times as tall as it is wide. The camera's distance is chosen so the whole board
  (all prisms) fits the view with 4% margin.
- No orbit by default: taps must stay predictable.
- One directional light from the upper left front (it travels along (0.4, −1, −0.5), normalised) at
  0.85, plus ambient 0.45.
- Flat shading: one normal per triangle. The clear colour is the app background.

**Taps.** A tap casts a ray from the camera. The hit cell is the one whose prism top the ray hits
first; if it hits none, the cell nearest where the ray meets y = 0.12 (within radius 1). A long
press works the same way.

## Animation

The models move as the main game's do: by bending the static mesh in the vertex shader
(Assets/Shaders/MapFeatureFlap.cginc, ported). There are no skeletons. Each species' parameters
are in `pack/models/anim.json` (from `tools/mobile/anim.js`; see there for how they're derived):
`style` (Ground, Swim, Drift, Float, Soar, Swarm), `gait`, legs (`hip`, `legs`, `stride`, and
optionally `legRear`, `legFront`, `legBand`), `wave` (`amp`, `waves`, `grow`, `idle`, `vertical`),
`attack`, `defense`, `backward`.

**In the shader.** The mesh is in model space: feet at y = 0, snout towards +z.
- **Legs**, when `legs` is set (`ApplyStride`, the hip-height path, not the marked-legs one):
  - `_StrideLegs = (hipY, hipY − minY, minZ, maxZ)` with `hipY = minY + hip × sizeY`;
  - `_StrideMode = (legs, hop ? 1 : 0, 0, duty)`, with duty 0.55 for walkers and 0 for hoppers;
  - `_StrideLegPos = (legRear, legFront, legBand, 1)` when those are set, else 0;
  - `_Stride = stride × w`, where w eases 0 → 1 over 0.15 s when the unit starts moving and back
    when it stops.
  - `_StridePhase` advances `2π × cadence` per second while moving. Cadence is 2.2 steps a second,
    halved for hoppers so each hop takes longer.
- **Body wave**, when `wave` is set: `ApplyUndulate` with no coil (`_Coil.x = 0`):
  - `_Undulate = amp × (0.35 when idle, 1 when moving)`;
  - `_UndulateBody = (minZ, maxZ, waves, grow)`, and `vertical` swaps x and y;
  - the phase advances `2π × idle` per second when idle, and 2.5 times as fast when moving.
- Normals are recomputed per triangle after bending. Use derivatives in the fragment shader:
  normal = `normalize(cross(dFdx(p), dFdy(p)))` of the world position. This also keeps the flat look.

**Whole-body motion.** Applied to the model's transform:
- **Idle:**
  - Ground: breathe, scale y 1 ± 0.012 at 0.4 Hz;
  - Swim and Float: bob y ± 0.03 at 0.5 Hz, 0.06 above the tile top;
  - Drift: bob ± 0.05 at 0.6 Hz, 0.15 up, slowly tumbling about y at 20°/s;
  - Soar and Swarm: hover 0.45 up, bob ± 0.06 at 0.8 Hz.

  Each unit's phase is offset by its id, so units don't move in step.
- **Facing:** a unit turns (yaw eases over 0.18 s) towards where it moves or strikes, and keeps
  that heading afterwards. New units face +Z, turned 25° towards the centre column as before.
  `backward` species (cephalopods) face away from where they go.

**Playback.** After every player action, and after End turn, the app takes `game.events` (RULES.md
"Events") and plays them one after another. The board shows the state as it was until each event
plays:
- **move:**
  - turn first, then travel in a straight line at 2.4 units/s (at least 0.3 s), legs or wave
    moving;
  - Soar and Swarm units stay hovering, Drift units glide.
- **strike:** turn towards the target, then play the attacker's `attack` pose over 0.7 s. The
  poses are as in ColonyGroup.Combat.cs `StrikePose`, with s = 1 and "forward" = towards the
  target, scaled so that a reach of 0.42 means 42% of the way to the target's centre:
  - Charge: rush 0.42 of the way and back;
  - Bite: close 0.3 of the way, then three jabs of 0.12 with a 10° nod;
  - Pounce: leap 0.35 and 0.18 up, pitching −25°…+25°;
  - Strike: dart 0.32 in the first quarter, then slow recoil;
  - Dive: forward 0.15 and down to the tile, pitching 35°;
  - Sting: forward 0.2 with a fast jitter of 0.03;
  - Ram: 0.38 head-first;
  - Shock: 0.06 with white-blue flashes;
  - Snap: 0.15 and swell 10%;
  - Engulf: 0.08 and swell 35%;
  - Lash: lean 25° towards the target in place.

  At 45% of the pose the blow lands. The target plays its `defense` (ColonyGroup.Combat.cs
  `DefensePose`) for 0.8 s, facing the attacker, and flashes red for 0.25 s:
  - Brace: lean 8° and give 0.03;
  - Rear: −28° pitch;
  - Scatter: dash 0.22 away and back;
  - Coil and Tighten: squash 15%;
  - Hide: scale y 0.55, xz 1.1;
  - Ink: jet 0.3 away and back, with a dark tint;
  - Mob: rise 0.15;
  - Puff: swell 35%.

  The HP bars change at that moment. Then:
  - `eat`: the target shrinks to nothing towards the attacker over 0.3 s;
  - `killed`: the target sinks and fades over 0.4 s;
  - `died`: the attacker sinks and fades.
- **evolve:** the unit flashes gold-white and pulses 1 → 1.25 → 1; the model swaps at the peak.
  This takes 0.8 s.
- **breed:** the young grows from 0 to full size at its cell over 0.4 s, bouncing once.
- **wither:** sink and fade over 0.5 s.

When the queue is empty, the board shows exactly the game's state, which repairs any drift. While
events play, taps on the board are ignored. The level's result dialog waits until the queue is
empty.

**HP bars** follow the shown positions. Draw them with the 3D view, not as a separate overlay
that only knows the final cells.
