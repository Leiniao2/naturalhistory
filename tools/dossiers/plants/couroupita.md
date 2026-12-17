# Couroupita guianensis (Cannonball tree), plant id `couroupita`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Open, size 1.1, tall 1.15, wide 0.9, tint #B0D890.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("couroupita")

## 1 Identity
- Couroupita guianensis, cannonball tree.

## 3 Size
- 25-35 m; tall narrow crown; flowers and cannonball fruits on the trunk.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/couroupita (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/couroupita_c 03 (trunk flowers/fruit in situ), 01 (flower), 02 (fruit). Changed clumps 18, blob 0.3 only. Scores: proportions 2, silhouette 2, anatomy 0 (no trunk-borne flowers/fruit), colour 1. Needs builder support for cauliflorous trunk fruit/flowers.

Verdict: needs-work after 1 round(s). cannonball tree: tall narrow crown OK (W/H ~0.55), set 18 masses; key anatomy missing: flowers and cannonball fruits hang on long stalks from the TRUNK (cauliflory) - needs a builder feature; tile 28.2k->26.4k
