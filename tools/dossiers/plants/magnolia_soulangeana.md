# Magnolia × soulangeana (Saucer magnolia), plant id `magnolia_soulangeana`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Oval, size 0.85, tall 0.8, wide 1.2, tint #FFFFFF.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("magnolia_soulangeana")

## 1 Identity
- Magnolia x soulangeana, saucer magnolia.

## 3 Size
- 5-10 m; multi-stemmed broad low tree.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/magnolia_soulangeana (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/magnolia_soulangeana 01 (flower), 03 (bud mass on branches); whole-tree fetch returned nothing. Form from general knowledge: low multi-stem, spreading rounded crown W/H ~1.2. Changed fork 0.2->0.18, crownBase 0.2->0.12, width 1.1->1.15, clumps 18, blob 0.32, squash 0.75. Scores: proportions 2 (unverified), silhouette 1, anatomy 1, colour 2.

Verdict: improved after 2 round(s). saucer magnolia: low multi-stem spreading crown W/H~1.2 from ~0.12H; old was a sparse 3-tuft Y; now 3 stems, 18 bloom masses, crownBase 0.12; tile 132.1k->17.3k (single 17.2k->3.5k). No whole-tree photo (only flower/bud close-ups)
