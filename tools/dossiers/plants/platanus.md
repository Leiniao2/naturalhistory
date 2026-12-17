# Platanus (Sycamore), plant id `platanus`

Game data: group Flowering plant, Cretaceous-extant, layer canopy, form Broadleaf / shape Mottled, size 1.05, tall 1.05, wide 1.1, tint #E0F8B0.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("platanus")

## 1 Identity
- Platanus (plane/sycamore).

## 3 Size
- 30-40 m; broad irregular crown, mottled peeling bark.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/platanus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/platanus 04 (old plane, Opole, trunk+lower crown), refs/platanus_b 02/04 (Alameda de Santiago, avenue planes)

Photo: open-grown plane crown W/H ~1.0, crown base ~0.25-0.3H, massive pale mottled bole (H:D ~10-12), big spreading limbs. Model before (current builder, old line): W/H 1.05, crown 0.32H up, slim bole (slender 16), few large blobs. Changed slender 16->11, crownBase 0.3->0.28, width 0.95->1.0, limbs 6, clumps 15, blob 0.35, leafC slightly brighter. Scores: proportions 2, silhouette 1 (crown still reads as a cluster of rounded masses, photo crown more ragged/open), anatomy 1 (limbs visible but stubby), colour 2, refinement 1. Builder limitation: rounded blob clumps.

Verdict: improved after 3 round(s). W/H 1.05->1.05, crown base 0.32->0.17-0.28H, bole H:D 16->11, more limbs/clumps; tile 9385->17821 (single 1579->2457)
