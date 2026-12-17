# Sacred lotus, plant id `nelumbo`

Game data: group Flowering plant, Cretaceous-present, under, form Lotus, size 1.2, tint #6A9A50. Terrain Lakebed.
Builder: UWLotus (PlantShapesUnder.cs), with UWPad.

## 1 Identity
- Nelumbo nucifera (Nelumbonaceae, Proteales) (https://en.wikipedia.org/wiki/Nelumbo_nucifera).
## 2 Age
- PBDB Nelumbo: Albian (106 Ma) - Holocene. Game Cretaceous: correct.
## 3 Size
- Leaves peltate, round, to 80 cm, held 1-2 m above water; flowers 10-25 cm, pink/white; seed head flat-topped, yellow then brown.
## 10 References
- Photo re-score (2026-12-14), iNaturalist research-grade (Commons rate-limited): N. nucifera obs 27106950 (Winston-Salem NC, CC BY-NC; dense stand of raised glaucous cupped leaves with a pink flower; quarter/top), 385879372 (Kota IN, CC BY-NC; single pink flower on a tall stalk; side), 107318438 (Kanakapura IN, CC BY-NC; white-flowered stand, raised leaves; side); N. lutea obs 52745347 (Mattawoman Creek MD, CC BY-NC; open flower, seed head and stamens; close top). 16 fetched in $S/ph_nelumbo.
- Commons fetch rate-limited for N. nucifera; features from Wikipedia/Flora of China. Photos missing on the sheet.
## 11 Data problems
- None.
## Model log
- Before: shared lotus (flat blobs for leaves; PlantFlowers.LotusFlower whose cup showed dark from above), tile 48880.
- After (r2): peltate, dished leaves with wavy rims and veins (some floating, most raised), pink cupped petals in 2-3 rings round a yellow-green seed head with stamens. Specimen 8294 -> 13498, tile 48880 -> ~4.7k (fewer, larger plants; sparse tile by stature).
- Density (batch 4, coordinator): the tile read sparse; real stands are dense mats of raised leaves. Map clumps now 7-10 leaves spread over 0.3 h (was 3-5 over 0.15 h), pads 12x3 grid, 1-2 flowers each. Specimen unchanged 13498, tile 4674 -> 25460.
- B re-score vs photos: raised peltate dished leaves, emergent flowers with seed head, dense map mat all match in form and proportion (leaf diameter ~0.4 of height, flower ~half a leaf). Off: leaves dark grass-green (photos glaucous blue-green), petals read dark mauve (photos clear light pink), close-up leaves a little faceted. Scores before: proportions 2, silhouette 2, anatomy 2, colour 1, refinement 1. C round: leaf colour toward (0.44,0.62,0.5), pink (1,0.66,0.78), close-up leaf 22x5 -> 32x7. After: colour 2, refinement 2. Specimen 13498 -> 18646 (3), tile 25460 (unchanged). Verdict improved.
