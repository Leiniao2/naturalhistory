# Agave, plant id `agave`

## 1 Identity
- Genus Agave (Asparagaceae, Agavoideae), ~200 spp., Americas (centre Mexico). Model target A. americana (century plant), the familiar large glaucous rosette; compact A. parryi-type species as a second photo source. Look-alikes: Aloe (softer, candelabra racemes), Yucca (woody stems, thin leaves).
- Sources: en.wikipedia.org/wiki/Agave ; en.wikipedia.org/wiki/Agave_americana ; Flora of North America vol. 26 (Agave).

## 2 Age
- Agavoideae crown Miocene; Agave radiation ~8-10 Ma (Good-Avila et al. 2006, PNAS). Game Neogene: correct.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Rosette (A. americana) | 1-2 m tall, 2-3 (4) m across | en.wiki; FNA |
| Leaves | 1-2 m x 15-25 cm, margins toothed, terminal spine 3-5 cm | FNA |
| Inflorescence | 5-8 (9) m, paniculate, 15-35 lateral branches with umbels of yellow flowers | FNA |
- plants.json size 0.9, tall 0.95, wide 1.2: rosette fine; the mast is drawn ~2.7x leaf length (shortened from the real ~4x so it does not tower over the map).

## 4 Sexes / stages
- Monocarpic: flowers once after 10-30 years then dies; drawn in flower 12% of plants.

## 5 Body plan
- Stemless dense spiral rosette of 20-25 drawn leaves (real 20-40): inner erect cone, outer spreading 30-40 deg and recurving at the tip; leaves broad lanceolate, channelled, toothed, terminal spine; mast with horizontal arms bearing flat yellow flower clusters (candelabra).

## 6 Surface
- Thick waxy leaves with bud imprints (normal map); teeth and spine in geometry.

## 7 Colour (known)
- Leaves glaucous blue-grey (tint #A8C8C0; drawn paler), teeth and spine dark brown; flowers yellow (blossom #E8D060); mast olive-green.

## 8 Posture
- Rigid; no sway.

## 9 Ecology
- Deserts, dry grassland and rocky slopes; CAM; bat-pollinated (Leptonycteris). Terrains Desert/Steppe/Hill ok.

## 10 References
- refs/agave_d/01 (= b/02) A. americana 'Marginata' rosette, side (Commons) - best side view (variegated cultivar; shape only).
- refs/agave_d/02 three Agave masts in flower, side (second photographer); d/03, d/04 A. americana plants/flowers; b/03 dead rosette after flowering.
- refs/agave_c/01 A. parryi rosette, top view; c/02 A. parryi close-up, 3/4.
- refs/agave_b/01 botanical plate of A. coetocapnia (Manfreda-like, not used).

## 11 Data problems
- None.

## Model
- AddAgave (PlantShapesGround.cs): 20-25 broad channelled W3Lance leaves with dark teeth and terminal spine (Rod), inner erect / outer spreading-recurved; 12% with a mast of 8-11 horizontal arms ending in yellow flower clumps. ~1.1k tris (1.7k in flower), tile 5.4k.
