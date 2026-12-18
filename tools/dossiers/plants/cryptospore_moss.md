# Cryptospore plant (cryptospore-producing embryophytes), plant id `cryptospore_moss`

## 1 Identity
- Not a single taxon: the early embryophytes known from cryptospores (spores in permanent tetrads, dyads or monads, with sporopollenin walls);
  probably liverwort-like (wall ultrastructure; Wellman 2003). Closest living look-alike: small thalloid liverworts.

## 2 Age
- Middle Ordovician (~470 Ma, Dapingian-Darriwilian) to Silurian, with cryptophyte fragments into the Early Devonian (Lochkovian, Shropshire). Game Ord-Sil: fine.

## 3 Size
- Cryptophyte sporophytes (Edwards et al. 2014): axes 0.1-0.5 mm wide, a few mm tall; sporangia 0.2-1 mm. Gametophyte unknown (inferred thalloid crust).
  Game Moss form; drawn at map-legible scale as all mosses.

## 4 Sexes / stages
- Gametophyte (crust, inferred) carrying sporophytes; both shown.

## 5 Body plan
- kind 0: crust plus 5-7 axes 0.7-1.0 r tall forking once, each branch ending in an ovoid sac (Partitatheca-like).

## 7 Colour
- Inferred: pale yellow-green crust (tint kept), sporangia brown-ochre (plants.py fruit colour).

## 6 Surface
- Smooth; no geometry-level texture known.

## 8 Posture
- Prostrate crust; sporophyte axes upright, millimetres tall.

## 9 Ecology
- Damp ground near water on Ordovician-Silurian shores and floodplains; terrains Mossland/Barren/Wetland fine.

## 10 References
- Spores only on Commons ($S/w_ground/refs_crypto2: 01 "Trilete spores and cryptospores" (SEM plate), 03 "Dyade" (a dyad)).
  No Commons image of a cryptophyte plant ("Partitatheca": 0 images). Plant form from Edwards, Morris, Richardson & Kenrick 2014,
  New Phytologist 202: 50-78 ("Cryptospores and cryptophytes reveal hidden diversity in early land floras": minute dichotomising axes
  < 1 mm wide with terminal sporangia, e.g. Partitatheca, Cymbohilarium, Grisellatheca, Lochkovian of Shropshire) and Wellman, Osterloff & Mohiuddin 2003,
  Nature 425: 282-285 (Oman Darriwilian sporangia and cuticle). No side/top photos possible: the plants are known as fragments.

## Model (mi-g, 2026-12-17)
- r1 generic Moss/Capsule: a fat dark-green moss dome (L(Moss), ignoring the pale tint) with tall stalked capsules: a moss look,
  not a crust. Scores: proportions 1, silhouette 1, anatomy 1, colour 0.
- r3 shared own shape AddCryptophyte(kind) in PlantShapesGround.cs: a flat, pale liverwort-like crust of 4-6 broad forking lobes
  (tint, some patches darkened toward CrustDark) and minute leafless sporophyte axes with terminal spore sacs (species colour); variant by kind below.
  Listed in GroundDrawsOwn (no generic fruit on top). Scores 2/2/2 (as far as the evidence goes), colour 2. Unverified in-game.

- Variant: kind 0: crust plus 5-7 axes 0.7-1.0 r tall forking once, each branch ending in an ovoid sac (Partitatheca-like).
- Tile tris: generic ~8.4k -> 21.3k

## 11 Data problems
- None found.
