# Drepanophycus spinaeformis, plant id `drepanophycus`

## 1 Identity
- Drepanophycus spinaeformis Göppert 1852; early lycopsid (Drepanophycaceae). Look-alike: a coarse creeping firmoss/clubmoss (Huperzia, Lycopodium).
- Sources: en.wikipedia.org/wiki/Drepanophycus; Stubblefield & Banks 1978 (Am. J. Bot.); Li & Edwards 1995 (Chinese material); Kräusel & Weyland reconstructions.

## 2 Age
- Early to Late Devonian (Pragian-Frasnian, ~410-375 Ma), worldwide. Game Dev-Dev: fine.

## 3 Size
- Creeping rhizomes and upright axes 0.5-3.5 cm wide (without leaves), upright stems tens of cm (to ~50 cm inferred). Leaves stiff, spine-like,
  sickle-shaped (falcate), 0.5-2 cm long, single vein, rather sparse, in irregular helices. Game size 1.2 (Clubmoss).

## 4 Sexes / stages
- Homosporous; kidney-shaped sporangia on the upper (adaxial) side of some leaves or on the stem just above them, in the upper part of stems.

## 5 Body plan
- Thick creeping, rooting rhizome on the ground; upright stems rise from it in a row, mostly unbranched, occasionally forking once (dichotomous).
  Fossils (01-03) show stout axes with scattered spine leaves / leaf bases.

## 6 Surface
- Leaf bases leave small cushions on the stem (normal-map scale). Spine leaves are geometry.

## 7 Colour
- Inferred: mid green (tint #90B860); sporangia ochre (fruit colour).

## 8 Posture
- Upright stems from a creeping rhizome, forming patches.

## 9 Ecology
- Floodplains and lake margins; Mossland/Hill terrains: fine.

## 10 References ($S/w_ground/refs_drepanophycus, Wikimedia Commons)
- 01 Drepanophycus sp. slab (several parallel leafy axes, side), 02 Drepanophycus BMNHC (stout axes with leaf bases), 03 D. spinaeformis slabs,
  04 Consthum II (locality). No life restoration on Commons; whole-plant form from the papers above. No top view: inferred (a creeping rhizome with a row of uprights).

## 11 Data problems
- None found.

## Model log (mi-g, 2026-12-17)
- r1 generic Clubmoss/Creeping: dark, blob-like cactus clumps; tile 51151 tris (very high). Scores: proportions 1, silhouette 0, anatomy 0, colour 1.
- r3 own shape AddDrepanophycus (PlantShapesGround.cs): a thick bent rhizome on the ground, 2-4 upright stems (30% forking once), helical rows of 3
  sickle spine leaves (two pieces, curving up), kidney sporangia on leaves in the upper half; tint colour; listed in GroundDrawsOwn.
  r2 was 96k tris on the tile; cut rows (1.5w), leaves (3/row) and pieces. Scores 2/2/2, colour 2, refinement 1 (spines thin at map size).
  Tile 51151 -> 24288 tris. Unverified in-game.
