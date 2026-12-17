# Greater knapweed, plant id `centaurea_scabiosa`

## 1 Identity
- Centaurea scabiosa L. (Asteraceae, Cardueae). Perennial herb of dry calcareous grassland, Europe to Siberia. Look-alikes: C. jacea / C. nigra (no enlarged ray florets in nigra), thistles (spiny).
- Sources: en.wikipedia.org/wiki/Centaurea_scabiosa ; Plantlife / Wildflowers of Britain; Flora of Northern Europe; de.wikipedia Skabiosen-Flockenblume.

## 2 Age
- Centaurea pollen/achenes from the Miocene onward; species-level not fossil-dated. Game Neogene: acceptable.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | 30-100 (120) cm | en.wiki; de.wiki |
| Head | 3-5 cm across incl. the outer florets; involucre 1.5-2.5 cm, globose | en.wiki; de.wiki |
| Leaves | basal to 25 cm, pinnately divided, lobes lanceolate, rough | de.wiki |
- plants.json size 0.9, tall 1.1: fine.

## 4 Sexes / stages
- Hermaphrodite disc florets, sterile enlarged outer florets. Drawn ~68% heads in flower, 20% buds, 12% gone over.

## 5 Body plan
- Basal rosette of pinnatifid leaves; 2-3 stiff stems, sparsely leafy below, branching above into long bare ascending peduncles each with one head; involucre a globose cone of appressed bracts with black-brown fringed appendages; disc tuft magenta; outer florets deeply slit, spreading to 2-3x involucre radius.

## 6 Surface
- Leaves/stems rough-hairy (normal map); bract fringes as a darker band.

## 7 Colour (known)
- Florets magenta-purple (blossom #B040A0); involucre greenish-buff with dark-brown/black bract tips; leaves dark grey-green.

## 8 Posture
- Erect, stiff; heads nod little.

## 9 Ecology
- Dry chalk/limestone grassland, steppe, roadsides; bumblebees, butterflies, goldfinches. Terrains Plain/Steppe/Hill ok.

## 10 References
- refs/centaurea_c/02 plant with two heads and buds, side (Commons) - best side view.
- 05 meadow full of plants, side (habit, second photographer); 03 head from above (top view); 04 head with bee + old head, 3/4; 01, 06 head close-ups.
- refs/centaurea_d/ greater knapweed common-name set (heads, 3/4).

## 11 Data problems
- None.

## Model
- AddKnapweed + KnapweedHead (PlantShapesGround.cs): pinnatifid rosette (GPinna), 2-3 stems forking into 2-3 long peduncles, heads with a buff bract ball + dark fringe band, magenta disc tuft, 15 slit outer florets spreading up/out, 7 short upright ones; buds and spent heads. ~1.6-2.1k tris/plant, tile 9.6k.
