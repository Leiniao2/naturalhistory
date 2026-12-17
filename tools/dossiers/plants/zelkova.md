# Zelkova (Zelkova), plant id `zelkova`

Game data: group Flowering plant, Paleogene-extant, layer canopy, form Broadleaf / shape Round, size 1.0, tall 1.05, wide 1.0, tint #D8F0A0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("zelkova")

## 1 Identity
- Zelkova (keaki), Ulmaceae.

## 3 Size
- 20-30 m; vase-shaped crown of ascending limbs.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/zelkova (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/zelkova 01-04 (old village trees in Korea, side, autumn/leafless; trunk base). Photo: thick short bole forking at ~0.2H into many ascending limbs, broad vase W/H ~1.3+. Changed slender 18->12, fork 0.25->0.22, width 0.85->1.45, clumps 22, blob 0.28 (shape 2 kept). Measured W/H 1.04, still narrower than these ancient trees but typical for younger ones. Scores: proportions 1-2, silhouette 2, anatomy 1, colour 2.

Verdict: improved after 3 round(s). photos old Korean zelkovas: massive short trunk, low fork, very broad vase W/H~1.3-1.4; narrow vase W/H~0.7 -> slender 12, fork 0.22, width 1.45, 22 masses: W/H 1.04; tile 4.1k->19.1k
