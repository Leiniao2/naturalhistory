# Peacock's tail, plant id `padina`

Game data: group Brown alga, Paleogene-present, under, form Fan, size 1.0, tint #B8A070. Terrain Seabed.
Builder: AddPadina (UnderFlora.cs, existing per-id branch) - unchanged.

## 1 Identity
- Padina pavonica (Dictyotaceae, Dictyotales, Phaeophyceae) (https://en.wikipedia.org/wiki/Padina_pavonica). Group correct.
## 2 Age
- No PBDB records; game Paleogene kept (open question).
## 3 Size
- Fans/funnels 3-10 cm, concentric hair bands, lightly calcified (aragonite) upper surface, in-rolled margin.
## 5 Body plan
- Short stalk; funnel of split fan lobes with concentric banding.
## 6/7 Colour
- Tan to olive with whitish lime bands. Known.
## 11 Data problems
- None.
## Model log
- r1 passes: banded tan funnels/fans on stalks, reads as Padina at specimen and map size. Specimen 2570, tile 26492. Verdict good.
- B re-score vs photos: the earlier "good" (shared AddPadina) does not hold against photos: fans were few-facet wedge lobes (802 tris per plant), split into petals, angular, darker olive; photos show smooth, upright ear/funnel-shaped fans, nearly circular with one slit, rim rolled in, pale buff-white with crisp concentric lime bands. Scores before: silhouette 1, anatomy 1, colour 1, refinement 0. C round (3 sub-rounds): new UWPadina (PlantShapesUnder.cs, case "padina"): each fan a smooth two-sided funnel sheet (20x13 close, 8x4 map) standing up with its hollow facing out, sweep 230-330 deg with the slit at the stalk, ear-shaped asymmetry, wavy and slightly inrolled rim, alternating lime/buff rows with darker hair lines. After: silhouette 2, anatomy 2, colour 2 (render darker than photos, flat-lit), refinement 2. Specimen 2570 -> 9234 (3 plants), tile 26492 -> 16090. Verdict improved (was good).

## 10 References
- Photo re-score (2026-12-14), iNaturalist research-grade P. pavonica (Commons rate-limited): obs 178607231 (Ionian Is., CC BY-NC; tuft of upright ear-shaped banded fans from above; top/quarter), 120867111 (Algarve, CC BY-NC; one fan face-on, concentric white lime bands, rolled rim; front), 155663251 (Saint-Raphaël, CC BY-SA; banded funnel fans, side/quarter), 56363000 (Pessegueiro PT, CC BY-NC; group of curled fans on rock, side). 16 fetched in $S/ph_padina (P. pavonica + Padina spp.).
