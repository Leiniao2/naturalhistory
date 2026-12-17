# Winged kelp, plant id `alaria`

Game data: group Brown alga, Neogene-present, under, form Ribbon, size 1.1, tint #8A8040. Terrain Seabed.
Builder: UWAlaria (PlantShapesUnder.cs), with UWHaptera.

## 1 Identity
- Alaria esculenta (Alariaceae, Laminariales): N Atlantic/Arctic kelp, brown alga (https://en.wikipedia.org/wiki/Alaria_esculenta).
## 2 Age
- PBDB "Alaria" is a gastropod homonym (Jurassic-Eocene). No alga fossils; game Neogene kept.
## 3 Size
- Blade to 2-4 m, 7-25 cm wide, with a firm midrib and thin wavy margins; stipe short; sporophylls 5-20 club-shaped leaflets on the stipe (Wikipedia; Seaweeds of the British Isles).
## 5 Body plan
- Holdfast -> short stipe with two rows of sporophylls -> one long midribbed blade with frilled, tattered margins.
## 6/7 Colour
- Olive to yellowish brown, midrib paler. Known.
## 10 References
- Photo re-score (2026-12-14), iNaturalist research-grade (Commons was rate-limited): obs 81867082 (A. esculenta, Bjarkøy NO, CC BY-SA; underwater from above: long narrow midribbed blades streaming; top), 45247883 (Kamchatka, CC BY-NC; holdfast, sporophylls and blades at low tide; quarter), 68468567 (Iceland, CC BY-NC; whole plant lying on cobbles, midrib and haptera; side), plus A. marginata obs (i2/02: stipe with two rows of paddle sporophylls; close side; i2/03 backlit blade; i2/05 herbarium sheet). Copies in $S/alaria/photos; all fetched in $S/ph_alaria.
- Commons fetch rate-limited; text sources.
## 11 Data problems
- None.
## Model log
- Before: shared Ribbon form, specimen 2598, tile 22956.
- After (r3): stipe with sporophyll tongues, one long frilled blade with midrib and ragged tip, streaming. Specimen 4086, tile 8316.
- B re-score vs photos: blade width/length ~0.11-0.15 matches A. esculenta (0.08-0.15; A. marginata broader); midrib, haptera, two sporophyll rows present. Off: sporophylls drawn as thin slivers (photos: paddles ~1/3 blade width), blade stood up stiffly (photos: limp, streams/drapes on the bed), map blades flat sticks. Scores: proportions 2, silhouette 1, anatomy 1-2, posture 1, colour 2. C round: sporophyll half-width 0.011h -> 0.02h, blade direction/bend lower (drapes), map ruffle 0 -> 0.35. After: silhouette 2 (close-up), anatomy 2, posture 1-2; map tile still reads as straight straps. Specimen 4086, tile 8316 (unchanged counts). Verdict improved.
