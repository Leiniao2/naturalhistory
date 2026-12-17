# Joint pine (Ephedra), plant id `ephedra`

## 1 Identity
- Genus Ephedra (Ephedraceae, Gnetales), ~50-70 spp. Model target: a typical shrubby species, E. distachya (Eurasia) / E. nevadensis (N America).
- Look-alike: horsetail-like or broom-like leafless shrubs (Spanish broom, Equisetum).
- Sources: en.wikipedia.org/wiki/Ephedra_(plant); en.wikipedia.org/wiki/Ephedra_distachya; Flora of North America vol. 2 (Ephedra).

## 2 Age
- PBDB Ephedra: Barremian (125.8-121.4 Ma) - Recent, 115 occ. Early Cretaceous seeds/shoots from Yixian (China) and Portugal (Rydin et al. 2006). Game Cretaceous-: correct.

## 3 Size
| Part | Value | Source |
|---|---|---|
| Height | E. distachya 0.2-0.5(1) m; E. nevadensis 0.3-1.3 m | en.wiki; FNA |
| Stems | 1-3 mm thick, internodes 1.5-6 cm, finely grooved | FNA |
| Seed cones (female) | 6-10 mm, fleshy red bracts round 1-2 seeds | en.wiki E. distachya; refs 01-02 |
| Pollen cones | 4-8 mm, yellow, clustered at nodes | FNA; ref w3_ephedra2/01 |
- plants.json size 0.8 (Shrub): ok.

## 4 Sexes
- Dioecious. Female with red "berries" (most recognisable, drawn 60%), male with small yellow-orange pollen cones (40%).

## 5 Body plan
- Short woody grey base; many slender, upright to spreading green stems, jointed; at nodes opposite (2) or whorled (3) branches that run up nearly parallel to the stem (broom); leaves reduced to 2-3 tiny scale sheaths at nodes. Cones in pairs/clusters at nodes.

## 6 Surface
- Stems grooved (normal map); nodes dark bands (Rod jointed on main stems).

## 7 Colour (known)
- Stems yellow-green to grey-green (glaucous in N American spp.), old base grey-brown. Seed cones bright red (fruit #D04030), pollen cones yellow.

## 8 Posture
- Stiff, little wind motion; low mound or broom.

## 9 Ecology
- Deserts, steppes, dry rocky slopes, dunes; terrains Desert/Hill/Steppe ok.

## 10 References
- refs/w3_ephedra/02 E. distachya plant with cones, 3/4 from above (Commons) - best habit view.
- refs/w3_ephedra/01 red seed-cone close-up; 03 E. distachya on dune, top-ish.
- refs/w3_ephedra2/02 E. nevadensis shrub, side (kz, CC BY-SA 4.0); 01 pollen cones; 03 stems.

## 11 Data problems
- None. (looks.json pose Upswept, wide 0.95 kept; real clumps often a little wider than tall, the shape splays its outer stems instead.)

## Model
- AddEphedra/EphedraStem: 10-14 stems splaying from a woody base, 5 jointed internodes, paired upright twigs, paired cones at joints (red female / yellow male). 3846 tris/plant (with cones), tile 11.3k.
