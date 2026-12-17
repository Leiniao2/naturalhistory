# Tape grass, plant id `vallisneria`

Game data: group Flowering plant, Paleogene-present (was Neogene), under, form Seagrass, size 1.1, tint #88C870. Terrain Lakebed.
Builder: UWTapeGrass (PlantShapesUnder.cs), with UWRhizome, UWStrap, UWSpiralStalk.

## 1 Identity
- Vallisneria (Hydrocharitaceae): freshwater submerged plants, ~14 species (V. spiralis, V. americana...) (https://en.wikipedia.org/wiki/Vallisneria).
## 2 Age
- PBDB: Vallisneria ovalis (fossil seeds), Rupelian-Chattian (33.9-23 Ma) and Chattian; also Serravallian. First appearance is Oligocene, so the game's Neogene start was too late -> fixed to Paleogene.
## 3 Size
- Leaves ribbon-like, to 1-2 m (usually 30-100 cm), 0.3-2.5 cm wide, blunt, minutely toothed near the tip, with a paler central stripe; rosettes joined by stolons; female flower on a long thread-like peduncle that coils after pollination (Wikipedia; Flora of North America).
## 5 Body plan
- Rosettes on runners, leaves rising straight and lying over near the surface.
## 6/7 Colour
- Light, translucent green. Known.
## 10 References
- Photo re-score (2026-12-14), iNaturalist research-grade (Commons rate-limited): V. americana obs 204154796 (Waupaca WI, CC BY-NC; from above, ribbons and the coiled female peduncle at the surface; top), 130021660 (Marion FL, CC BY-NC; clear-water meadow of long streaming ribbons; top/quarter); V. spiralis obs 230297289 (Manatee FL, CC BY; tangle of ribbons lying combed over, top) and 137547484 (Krasnodar RU, CC BY-NC; stranded rosette with roots, ribbon leaves with pale midband; side). 16 fetched in $S/ph_vallisneria.
- Commons fetch rate-limited (refs2_* if present); FNA/Wikipedia text.
## 11 Data problems
- firstAge Neo -> Pal (PBDB Oligocene seeds). Description states no age: no translation change.
## Model log
- Before: shared strap tufts, specimen 1326, tile 10956.
- After (r3): 2-3 rosettes of 6-14 soft ribbons on a pale runner (last a small plantlet), a coiled female flower stalk with a white flower. Specimen 8648, tile 16640.
- B re-score vs photos: rosettes on a runner, ribbon leaves and the coiled flower stalk are right; but leaves stood stiffly upright and short (0.6-1.1h), too few, dull dark green; photos show long limp ribbons arching over and streaming with the current, fresh light green. Scores before: proportions 1, silhouette 1, posture 1, colour 1. C round: leaf length 0.95-1.55h, bend flow 1.6-2.6 and -0.8 down (arch and stream), 14-19 leaves per rosette (close) / 7 (map), lighter green. After: proportions 2, posture 2 (map streaming), silhouette 1-2 (specimen still a modest tuft vs dense meadows), colour 2 (render darker than in game). Specimen 8648 -> 11048 (3), tile 16640 -> 13580. Verdict improved.
