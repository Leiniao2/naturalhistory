# Pinus pinea (Stone pine), plant id `pinus_pinea`

Game data: group Conifer, Neogene-extant, layer canopy, form Conifer / shape Umbrella, size 1.0, tall 0.95, wide 1.2, tint #B0C890.
Builder: AddConiferTree (PlantShapesSpecies.cs), ConSpecFor("pinus_pinea")

## 1 Identity
- Pinus pinea, stone pine.

## 2 Age
- Neogene-extant. Game OK.

## 3 Size
- 12-25 m; mature crown a flat umbrella, ~1x as wide as tall, on a bare bole.

## 5 Body plan and proportions
- Ascending limbs, tufted needles, orange-red plated bark.

## 10 References
- refs/pinus_pinea (Commons photos, where found); extinct species: inferred from living relatives, no species picture.

## 11 Data problems
- See Age where flagged; no clear-cut errors changed.

## Model log
- Old: generic tiers/blobs (shared form shape).
- New: ConSpec profile/foliage per species (see PlantShapesSpecies.cs).

## Photo comparison (2026-12-14)

Refs: refs/pinus_pinea 01 (Palatine Hill, side), 02 (Borghese group), 03 (Pompeii, side). Photo: clear bole, dense flat-bottomed umbrella dome, W/H ~1.0, crown 0.65-1.0H. Changed density 1.0->1.5, blunt, droop 0.25, crownAt 0.62->0.6, width 1.0->1.15, tiers 4. Tried foliage 0 (V-shaped, worse). Scores: proportions 2, silhouette 1-2 (dome thin from the side, good from quarter/top), anatomy 2, colour 2.

Verdict: improved after 4 round(s). photos Roman stone pines: tall bare trunk, flat umbrella W/H~1 in top 0.35H; old was a fir-like pole of tiny tiers -> 4 tiers x 6, density 1.5, blunt, droop 0.25, width 1.15: W/H 1.11, crown 0.62-1.0H; tile 11.1k->27.0k. Side view crown still thinner than the photo's dome (builder profile 2)
