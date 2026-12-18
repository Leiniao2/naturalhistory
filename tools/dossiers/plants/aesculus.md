# Aesculus (Horse chestnut), plant id `aesculus`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Flowering, size 1.05, tall 1.0, wide 1.15, tint #B8E090.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("aesculus")

## 1 Identity
- Aesculus (horse chestnut).

## 3 Size
- 20-30 m; dense ovoid dome, large palmate leaves, upright flower candles.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/aesculus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/aesculus_f 04 (crown from below, autumn), 01-03 (buds, fruit); no whole-tree side photo could be fetched (rate-limited)

Reference form (horse chestnut, from botanical description): broad dense dome W/H ~0.8-0.9, crown low (~0.15-0.2H), stout bole, white flower candles. Model before: all-vertex W/H 0.85, crown from 0.32H, slim bole. Changed slender 18->14, fork 0.28, crownBase 0.2->0.18, width 0.75->0.8, clumps 16, blob 0.36, leafC (0.24,0.44,0.16). Not verified against a side photo.

Verdict: needs-work after 3 round(s). crown base 0.32->0.29H, slender 18->14, clumps 12->16; needs whole-tree photo check; tile 34579->24077 (single 5282->3944)

## Model log (mi-g4, 2026-12-17)
Fetched again ("Aesculus hippocastanum tree", "Horse chestnut tree", "Aesculus hippocastanum"): conkers, buds, leaves, one leafless avenue in fog; no whole-tree leafy photo. No change.
