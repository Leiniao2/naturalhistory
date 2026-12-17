# Taeniopteris (form genus), plant id `taeniopteris`

## 1 Identity
- Form genus for simple, entire, strap-shaped leaves with a strong midrib and dense parallel lateral veins at ~80-90 deg to it. Borne by several seed-plant groups: early cycads (Bjuvia simplex leaves = T. gigantea; Permian Crossozamia-type short shoots), bennettitaleans (Nilssoniopteris), possibly others. Not one plant.
- Closest living look-alike for the whole plant: a low cycad (Macrozamia/Zamia habit) but with undivided leaves (cf. Stangeria, Bowenia only loosely).
- Sources: en.wikipedia.org/wiki/Taeniopteris; Taylor, Taylor & Krings 2009 Paleobotany ch. 15.

## 2 Age
- PBDB Taeniopteris (genus): Bashkirian (323.4-304.8 Ma, Pennsylvanian) - Turonian (~90 Ma), 892 occurrences.
- Game firstAge Permian -> **fixed to Carboniferous** (AGE RULE, genus-level entry). lastAge Cretaceous correct. Description already says "late Carboniferous and Permian through ... Cretaceous": no text change.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Leaf length | ~5-40 cm typical; T. gigantea (Bjuvia) to ~1 m | Wikipedia; Florin 1933 |
| Leaf width | ~1-8 cm; length:width ~5-10 | fossil slabs refs a/01-02 (T. multinervia ~6:1) |
| Plant | low cycadophyte, ~0.5-1.5 m (inferred; Bjuvia larger, 2-3 m) | inferred |
- plants.json size 0.9 (ground): ok for the low form drawn.

## 4 Sexes
- Cycad bearers dioecious (Bjuvia: loose megasporophylls, Crossozamia seeds); drawn the female with a small loose tuft of seed-bearing sporophylls (orange seeds) sometimes.

## 5 Body plan
- Squat stem with leaf-base armour; rosette of simple strap leaves, parallel sides, blunt/rounded apex, tapering short base, keeled at midrib, ascending then arching.

## 6 Surface
- Smooth lamina; dense lateral veins (normal-map level); midrib shown as a keel crease.

## 7 Colour
- Inferred: mid to dark green, young leaves lighter; trunk brown. Seeds orange (fruit #E09A3C).

## 8 Posture
- Stiff, no wind bend (Cycad form flex 0).

## 9 Ecology
- Wet to seasonally dry lowland floras worldwide; terrains FernPrairie/Rainforest/Hill ok.

## 10 References
- refs/taeniopteris_a/01, 02 T. multinervia slabs (Commons, kz) - leaf outline, top view of leaf.
- refs/taeniopteris_a/03, 04 T. jejunata; 05 T. nilssoniana (Commons).
- refs/taeniopteris_b/01 Macrozamia riedlei, living cycad habit (side/3-4).
- No whole-plant fossil view; habit inferred from Bjuvia restoration (see bjuvia.md) and living cycads.

## 11 Data problems
- firstAge Permian -> Carboniferous (fixed, PBDB). lookBasis "inferred" correct.

## Model
- Own shape AddTaeniopteris: CushionTrunk + 10-16 strap leaves (W3Lance strap=1, keeled), optional seed tuft. 844 tris/plant, tile 10.1k.
