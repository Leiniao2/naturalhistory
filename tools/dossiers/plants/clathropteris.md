# Clathropteris (Clathropteris meniscioides), plant id `clathropteris`

## 1 Identity
- Extinct fern, family Dipteridaceae (umbrella ferns). Known from sterile and fertile frond compressions.
- Closest living look-alike: *Dipteris conjugata* / *D. lobbiana* (SE Asia), same family; the habit is inferred from them.
- Sources: Choo & Escapa 2018 (Dipteridaceae review, ri.conicet.gov.ar/handle/11336/46552); Elgorriaga et al. 2021, Acta Palaeont. Pol. 66 (app.pan.pl app008642020).

## 2 Age
- Genus (PBDB taxa/single?name=Clathropteris): Ladinian (241.5 Ma) - Berriasian (~137 Ma), 302 occurrences.
- Species C. meniscioides: Rhaetian (latest Triassic) - Early Jurassic (Liassic), Europe, Greenland, E Asia, Patagonia.
- Game Triassic-Jurassic: correct for the species. No change.

## 3 Size (fronds; whole plant inferred from Dipteris)
| Part | Value | Source |
|---|---|---|
| Frond lamina | palmate, ~20-50 cm across | fossil slabs (refs fos2/02: lamina ~30 cm); Harris 1931 Greenland |
| Pinnae | 5-12+, broad lanceolate, joined at base; fragments 58 x 28 mm (Carnian sp.) | plazi treatment (Kustatscher) |
| Stipe | long, bare (inferred ~ lamina diameter or more) | Dipteris: stipe 0.3-1 m |
| Plant height | ~0.6-1.5 m thicket of fronds from a creeping rhizome (inferred) | Dipteris conjugata habit photos |
- plants.json size 1.3, tall 1.05, wide 1.25: plausible for a frond thicket, kept.

## 4 Sexes and life stages
- Homosporous fern, no sexes. Fertile pinnae carry small round sori scattered underneath (8-15 sporangia each, Elgorriaga 2021) - not visible at map size.

## 5 Body plan
- Creeping rhizome; fronds single, spaced along it. Each frond: long stiff stipe, then a palmate fan of broad lance pinnae radiating from the stipe apex, fused by a basal web, margins coarsely toothed (teeth larger toward the tip). Fan held tilted/umbrella-like, pinnae arching down (Dipteris photos 01, 04).
- Venation: strong midrib per pinna, secondary veins at right angles, square meshes ("clathro" = lattice) - normal-map level.

## 6 Surface
- Thin smooth lamina; teeth in geometry (silhouette), lattice venation not modelled.

## 7 Colour
- Inferred from Dipteris: bright mid-green above, paler below; young fronds red-bronze. Stipe brown. Tint #A8D890 ok.

## 8 Posture
- Stiff stipes, fans move a little in wind. Grows as dense colonies/thickets on river banks and swamp margins.

## 9 Ecology
- Wet lowland, river banks, post-extinction (Hettangian) recovery floras; terrains FernPrairie/Wetland/Hill ok.

## 10 References
- refs/clathropteris_dip/01 Dipteris conjugata thicket, 3/4 from above (Commons, CC BY-SA 2.0) - best habit view.
- refs/clathropteris_dip/04 D. conjugata fan, front/3-4 (CC BY 2.0); 02, 03 side views of fans.
- refs/clathropteris_fos2/02 C. meniscioides frond, NMNS Japan (CC BY 4.0) - top of lamina, toothed pinnae.
- refs/clathropteris_fos2/01 fossil with lattice venation (CC BY-SA 4.0); 03 1906 plate.
- No true side/top view of a whole Clathropteris plant exists (fossil leaves only); inferred from Dipteris.

## 11 Data problems
- None found. lookBasis "inferred" correct.

## Model
- Own shape AddClathropteris (PlantShapesGround.cs): 2-3 fronds along a rhizome line, stipe 0.45-0.7 s, fan of 6-11 toothed lance pinnae (W3Lance) over 210-260 deg, tilted, arms dipping. 1134 tris/plant, tile 22.5k.
