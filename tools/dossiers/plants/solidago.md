# Goldenrod, plant id `solidago`

## 1 Identity
- Genus Solidago (Asteraceae, Astereae), ~100 spp., mostly North America. Model target the tall plume goldenrods S. canadensis / S. altissima / S. gigantea. Look-alikes: Euthamia (flat-topped), ragweed (green, wind-pollinated).
- Sources: en.wikipedia.org/wiki/Solidago ; Flora of North America vol. 20 (Solidago, Semple & Cook) ; en.wikipedia.org/wiki/Solidago_canadensis.

## 2 Age
- Solidago-type pollen from the Miocene onward; Astereae radiation Oligocene-Miocene. Game Neogene: acceptable.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | 0.5-1.5 (2) m | FNA |
| Leaves | lanceolate, 5-15 cm x 0.5-2 cm, alternate, 3-veined, crowded | FNA |
| Panicle | pyramidal, 10-40 cm, of arching secund racemes, heads 3-5 mm | FNA |
- plants.json size 0.9, tall 1.1: fine.

## 4 Sexes / stages
- Bisexual disc + female ray florets; drawn in flower (late summer-autumn look). Seed heads (refs b/01, fluffy white-brown) not drawn.

## 5 Body plan
- Clonal clumps of 4-6 drawn unbranched leafy stems; leaves ascending, shrinking upward; top ~36% a nodding pyramidal plume of 7-9 arching one-sided racemes, longest at the base.

## 6 Surface
- Stems hairy above (S. canadensis); leaves scabrous; heads as a golden band (geometry strips).

## 7 Colour (known)
- Flowers golden yellow (blossom #F0C418); leaves mid green; stems green to reddish-brown.

## 8 Posture
- Erect stems, nodding plume tips (pose Droop kept).

## 9 Ecology
- Prairies, old fields, roadsides, wet meadows; insect-pollinated; invasive in Europe/East Asia. Terrains Plain/Steppe/Wetland ok.

## 10 References
- refs/solidago_c/01 S. altissima plume, side (Commons) - best side view; c/02 same species second plant, side; c/03 raceme close-up.
- refs/solidago_b/03 S. gigantea colony in woodland, side (second photographer, habit); b/01 seed heads; b/02 secund raceme with scale.
- No top view found; plume from above inferred.

## 11 Data problems
- None.

## Model
- AddGoldenrod + GoldRaceme (PlantShapesGround.cs): clumps of leafy stems (W3Lance leaves), nodding pyramidal plumes of crossed golden strips. ~2.0k tris/plant, tile 19.4k.
