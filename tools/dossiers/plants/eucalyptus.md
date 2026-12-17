# Eucalyptus (Eucalyptus), plant id `eucalyptus`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Open, size 1.15, tall 1.2, wide 0.9, tint #B8D0B8.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("eucalyptus")

## 1 Identity
- Eucalyptus (gum).

## 3 Size
- Many species 30-60 m+; pale smooth bark, open crown of clumped pendent blue-grey leaves.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/eucalyptus (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/eucalyptus 01 (Crete, open-grown, side), 02 (E. salubris, side), 03 (roadside row)

Photo: tall pale bole, crown from ~0.3H, W/H ~0.6-0.7, clumpy but fairly full grey-green crown. Model before: crown only in top half (0.50H), W/H 0.55, a few small clumps (sparse). Changed crownBase 0.45->0.33, fork 0.5->0.4, width 0.55->0.65, clumps 17, blob 0.2->0.25, limbs 6, slender 24->22, leafC lighter grey-green. Scores: proportions 2, silhouette 1 (still a little more see-through than photo), anatomy 2 (pale bole, open clumped crown), colour 2, refinement 1.

Verdict: improved after 2 round(s). W/H 0.55->0.69, crown base 0.50->0.29H, clumps 12->17; tile 31935->24703 (single 5054->3414)
