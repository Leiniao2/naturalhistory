# Sea grapes, plant id `caulerpa_racemosa`

Game data: group Green alga, Paleogene-present, layer under, form Grape, size 1.0, tint #5AA048, terrains Seabed.
Builder: UWCaulerpa(only: 1) - shared with caulerpa (kind picked at random there; its rng sequence is unchanged) (Assets/Scripts/World/PlantShapesUnder.cs, case "caulerpa_racemosa" in UnderWaterSpecies).

## 1 Identity
- Caulerpa racemosa (Caulerpaceae, Bryopsidales, Chlorophyta) - green alga, siphonous single cell. Group correct. https://en.wikipedia.org/wiki/Caulerpa_racemosa
## 2 Age
- No secure fossil record for the species; game Paleogene kept.
## 3 Size
- Stolons to metres; upright branches 2-5 cm with spherical to club-shaped ramuli 2-6 mm (Wikipedia; AlgaeBase).
## 4 Life stages
- Modelled: the mature erect thallus (the form seen on shores and in photos).
## 5 Body plan
- Creeping stolon with rhizoids, upright branches crowded with stalked glossy beads (photos 141881702, 163634006, 6035138).
## 6/7 Surface and colour
- Bright to yellowish green, beads glossy. Known.
## 8/9 Posture, ecology
- Warm shallow seas; umibudo/lato.
## 10 References
- https://en.wikipedia.org/wiki/Caulerpa_racemosa
- Photos: iNaturalist research-grade observations (Commons rate-limited), one photo each, CC licences: 2710416 (cc-by-nc), 252248879 (cc-by-nc), 141881702 (cc-by-nc), 163634006 (cc-by-nc), 6035138 (cc-by-nc), 101898153 (cc-by-nc). Saved in $S/refs7j/caulerpa_racemosa with sources.txt. Views: mixed side/quarter/top in situ; no true lab top view except where noted.
## 11 Data problems
- None found (description correctly notes the invasive Mediterranean form, now C. cylindracea).
## Model log
- Before: Grape form, tile 135k (!). After: UWCaulerpa only=1 - runner with upright stalks of glossy yellow-green beads (bigger, fewer). Map runners read as dotted lines; photos show denser grape clusters. Specimen/tile tris 12074/134720 -> 37044/29660. Verdict: improved. Unverified in-game (preview harness only).
