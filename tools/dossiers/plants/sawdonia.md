# Sawdonia ornata, plant id `sawdonia`

## 1 Identity
- Sawdonia ornata (Dawson) Hueber 1971, Zosterophyllopsida (Sawdoniales); spiny leafless zosterophyll. Look-alike: none living; habit like a
  bramble of bare prickly shoots.

## 2 Age
- Early-Middle Devonian (Pragian-Eifelian), Gaspé (Québec), Wales, Scotland, Germany. Game Dev-Dev: fine.

## 3 Size
- Axes 2-4 mm wide, densely covered in multicellular spines to ~1-3 mm; plants ~30 cm tall; pseudomonopodial and K/H branching from a
  creeping base; circinate (fiddlehead) tips; reniform sporangia ~2 mm on short stalks scattered laterally (Hueber 1971; Rayner 1983;
  Wikipedia). Game Clubmoss size 1.2: fine.

## 4 Sexes / stages
- Homosporous sporophyte; gametophyte unknown.

## 5 Body plan
- Upright, mostly near-parallel spiny axes forking unequally 2-3 times; sterile tips coiled; fertile tips with lateral stalked kidney sporangia.

## 6 Surface / 7 Colour
- Spines are geometry (silhouette); inferred olive-green axes, ochre sporangia (plants.py fruit #E09A2C).

## 8 Posture / 9 Ecology
- Dense stands on Devonian floodplains and coastal plains. Terrains fine.

## 10 References
- refs_sawdonia/03 NMNH reconstruction-style display of axes with spines and coiled tips (side), 02 slab, Gaspé (top/flat), 01 CosmoCaixa
  slab, 04 slab. Two museums. No top view of a living stand (extinct): inferred.

## 11 Data problems
- None.

## Model log (mi-g2, 2026-12-17)
- r1 shared Clubmoss/Spiny: 4-6 thick straight green sticks, few stubby spines, no branching, no sporangia; tile 35520 tris.
  Scores: proportions 1 (axes 3x too thick), silhouette 1, anatomy 0 (no forking, no sporangia), colour 2.
- r4 own AddMiSpinyZoster (kind 0): creeping base, 2-3 slender axes forking unequally twice, ~7 spines per segment all round, coiled sterile
  tips, 3-5 stalked kidney sporangia on fertile tips. Scores 2/2/2, refinement 1 (coil drawn as 3-segment crook). Specimen 3358, tile 29950.
  The same shape also draws crenaticaulis, serrulacaulis and discalis (kinds 1-3). Unverified in-game.
