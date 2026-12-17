# Theobroma cacao (Cacao), plant id `theobroma`

Game data: group Flowering plant, Neogene-extant, layer canopy, form Broadleaf / shape Bushy, size 0.8, tall 0.85, wide 1.1, tint #90C070.
Builder: AddBroadleafTree (PlantShapesSpecies.cs), LeafSpecFor("theobroma")

## 1 Identity
- Theobroma cacao, cacao.

## 3 Size
- 4-8 m understory tree; trunk forks at a jorquette into fans of branches; large leaves; cauliflorous pods.

## 5 Body plan and proportions
- Crown envelope, branching and foliage set from the size/habit above (see the spec in code).

## 10 References
- refs/theobroma (Commons photos where found); fossil taxa: inferred from living relatives.

## 11 Data problems
- None found.

## Model log
- Old: generic form shape (blob stack / AddSilkTree for 'Oval'/'Tall' species / thin palm).
- New: per-species builder parameters.

## Photo comparison (2026-12-14)

Refs: refs/theobroma_c 01-03 (pods, pod on trunk). Changed width 0.85->0.9, clumps 18, blob 0.3. Scores: proportions 2, silhouette 2, anatomy 0 (no trunk pods), colour 2. Needs builder support for trunk-borne pods.

Verdict: needs-work after 1 round(s). cacao: small understorey tree, crown W/H~0.9 from ~0.25H OK; pods borne directly on trunk and main limbs (cauliflory) are missing - needs a builder feature; tile 23.1k->17.1k
