# Giant water lily, plant id `victoria`

Game data: group Flowering plant, Neogene-present, under, form Lotus, size 1.6, tint #4A8A30. Terrain Lakebed.
Builder: UWVictoria, UWLilyPad (PlantShapesUnder.cs).

## 1 Identity
- Victoria amazonica (Nymphaeaceae, Nymphaeales) (https://en.wikipedia.org/wiki/Victoria_amazonica).
## 2 Age
- PBDB: fossil seeds Victoria sheppyensis/najadum, Ypresian London Clay (genus-level, extinct species). The game entry is the living species; Neogene kept (open question whether the genus entry should start in the Paleogene).
## 3 Size
- Leaves to ~3 m across, rim upturned 5-15 cm with two notches, underside red-purple with spiny ribs; petioles to 7-8 m; flowers to 40 cm, white the first night, pink the second (Wikipedia; Kew).
## 5 Body plan
- Rhizome -> long prickly stalks -> flat floating rimmed pads + floating flowers.
## 6/7 Colour
- Top green, quilted; rim and underside red-purple. Known.
## 10 References
- Photo re-score (2026-12-14), iNaturalist research-grade (Commons rate-limited): V. amazonica obs 42986245 (Uakari Lodge AM, CC0; pad from above-quarter, spiny red rim outside; quarter/top), 38505780 (Tapajós, CC BY-NC; pad with tall ribbed rim and 2nd-night purple-pink flower; side); V. cruziana obs 82916820 (Santa Fe AR, CC BY-NC; bed of rimmed pads; side) and 77819987 (Chaco AR, CC BY-NC; rims and a pink-white flower; close side). 16 fetched in $S/ph_victoria.
- Commons fetch rate-limited; text sources.
## 11 Data problems
- None.
## Model log
- Before: shared Lotus form (raised dished lotus leaves - wrong plant), specimen 8294, tile 59880.
- After (r5): 1-3 flat round pads afloat at one level with upturned rims (two notches), red rim and underside, ribs beneath (close-up), white or pink many-petalled floating flower. Specimen 20850, tile 11300.
- B re-score vs photos: pads, two notches, red rim/underside, ribs and floating flower all right; the rim was too low (0.1-0.14 R, ~5-7% of width; photos ~10-14% of width, the rim the most recognisable feature from the side). Scores before: proportions 1 (rim), silhouette 2, anatomy 2, colour 2 (pad a little dark/flat vs yellow-green). C round: rimH 0.1-0.14R -> 0.2-0.28R. After: proportions 2. Tri counts unchanged (specimen 20850, tile 11300). Verdict improved (surface quilting only in vertex colour; spines not modelled).
