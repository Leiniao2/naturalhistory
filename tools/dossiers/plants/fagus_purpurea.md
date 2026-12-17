# Fagus sylvatica f. purpurea (Copper beech), plant id `fagus_purpurea`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Dome, size 1.1, tall 0.95, wide 1.15, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("fagus_purpurea")

## 1 Identity
- Fagus sylvatica f. purpurea, copper beech.

## 3 Size
- As beech, with dark purple leaves; broad dome.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/fagus_purpurea (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/fagus_purpurea 02, 04 (open-grown, side), 03 (autumn). Same habit fixes as fagus (fork 0.22, crownBase 0.02, width 1.0, clumps 22, blob 0.36). Colour: a purple leafC bypasses PaintCrown and rendered near-black; leafC set green so the plants.json crown colour #5A2A48 paints it plum, matching the photos. Scores: proportions 2, silhouette 1, anatomy 1, colour 2.

Verdict: improved after 4 round(s). copper beech photos: dense dome W/H~1.0, foliage to ~0.1H; as fagus: crownBase 0.15->0.02, 22 masses, W/H ~1.1; leafC set green so PaintCrown applies the plum crown colour (purple leafC rendered near-black); tile 15.7k->22.3k
