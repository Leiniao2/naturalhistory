# Odobenus rosmarus — walrus — dossier

## 1. Identity
- *Odobenus rosmarus* (Linnaeus, 1758), Odobenidae — the only living walrus. Pinniped.
- Huge tusked Arctic pinniped that sucks clams from the sea floor, locating them with a
  mystacial pad of 400-700 stiff whiskers.

## 2. Age
- Pleistocene-Recent (e.g. 28 ka San Francisco Bay; genus from ~0.6-1 Ma). Game: Quaternary-present: OK.

## 3. Size (Wikipedia)
- 2.2-3.5 m; bulls 800-1,700 kg (Pacific) up to >2,000 kg; cows ~2/3 of that. Tusks to 1 m
  (bulls longer and thicker). Game sizeCm 320: OK (bull).

## 4. Sexes, life stages
- Bulls bigger, with thicker tusks, a massive neck covered with knobbly "bosses", often pinker.
  Cows: same body plan, slimmer, thinner/more curved tusks — not a very different form (the game
  normalises size), so no femaleModel. Calves: deep brown, tuskless for the first year (not modelled).

## 5. Body plan and proportions
- Vast spindle deepest at the chest; SL : depth ~3 : 1 (model 1.36 : 0.46 = 2.95).
- Small head on a massive neck; head ~12% of SL.
- Face (wal_head/01 front, the best face reference): broad, bulbous mystacial pad (two lobes,
  midline groove) with 13-15 rows of short stiff cream whiskers; nostrils two large openings on top
  of the muzzle; small, reddish, slightly protruding eyes set high on the sides; no ear pinnae;
  tusks emerge from under the pad, nearly parallel, hanging down and slightly back.
- Fore-flippers short, broad, squarish (used as rudders when swimming); hind flippers trail as a
  fan when swimming (can rotate forward on land).

## 6. Surface
- Thick, deeply wrinkled skin (up to 10 cm on the neck), sparse short hair; bosses on bull's neck
  and shoulders. Geometry: 7 neck/shoulder creases, 18 bosses; fine wrinkles as paint + normal map.

## 7. Colour (known)
- Cinnamon to reddish brown, old bulls nearly pink (blood flushes the skin in warm air); paler
  below; ivory tusks; cream whiskers.

## 8. Posture and movement
- Swims slowly with the hind flippers; hauls out on ice floes and beaches in large herds.
  Game: Swim, colonySize 3, mapDefense Mob: OK.

## 9. Ecology
- Benthic molluscs (clams) by suction, also worms, snails. Game prey list matches.

## 10. References
- front face: Commons "Adult Walrus Resting on Shore" (refs wal_head/01).
- side and top body views: not obtained in this pass (Commons searches rate-limited/empty);
  proportions from Wikipedia measurements and the elephant seal/phocid body photos, plus
  general knowledge of walrus photos. A second fetch ("Walrus") was queued for future checks.
- Text: https://en.wikipedia.org/wiki/Walrus

## 11. Data problems
- None found.

## Model history
- 2026-12-28 (batch b09): rebuilt from the nh_vg_pinniped tube (two ball "pads", tusks splayed
  sideways, a single fringe of long whiskers) on `build_fine` (imagotaria_downsi.py): two-lobed
  mystacial pad with ~180 short bristles, top nostrils, small high eyes, parallel tusks from under
  the pad, neck creases and bosses, wrinkle/pink skin paint, short broad fore-flippers.
  16.1k -> 19.9k tris; quality.json mapSize 1024. 3 rounds.
