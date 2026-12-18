# Elkinsia polymorpha, plant id `elkinsia`

## 1 Identity
- Elkinsia polymorpha Rothwell, Scheckler & Gillespie 1989 (Botanical Gazette 150: 170-189); the oldest known seed plant, a lyginopterid-grade seed fern.
  Whole-plant concept: Serbet & Rothwell 1992 (Int. J. Plant Sci. 153: 602-621). Look-alike: none living; habit like a small fern clump.

## 2 Age
- Hampshire Formation, near Elkins, West Virginia: latest Devonian, Famennian (~365 Ma). Game Dev-Dev: fine.

## 3 Size
- Ovules ~4-7 mm, in cupules ~ 6-8 mm on dichotomising fertile axes; fronds Sphenopteris/Sphenopteridium-like, dichotomously forked rachis
  with small lobed pinnules. Overall height unknown (inferred < 1 m, fern-sized). Game GroundFern size 1.1.

## 4 Sexes / stages
- Ovule-bearing (fertile) and sterile fronds; pollen organs (Hydrasperma-type) not modelled.

## 5 Body plan
- Clump of fronds whose rachis forks mid-frond into two bipinnate arms with small wedge-shaped pinnules; fertile fronds are naked axes forking
  dichotomously, each terminal unit a cupule of a few lobes around ovules whose integument is still lobed (preovule).

## 6 Surface / 7 Colour
- Inferred: mid-green foliage (tint #90C070), ochre cupules (plants.py fruit #D88A30), pale ovules.

## 8 Posture / 9 Ecology
- Upright fern-like clump in Famennian floodplain/delta vegetation. Terrains Mossland/Wetland: fine.

## 10 References
- $S/w_ground/refs_elkinsia/01 Elkinsia polymorpha slab (museum, top/flat compression of axes with cupules). Only one Commons image;
  no whole-plant restoration found on Commons: no reference image of the whole plant. Form from the papers above.

## 11 Data problems
- None found.

## Model log (mi-g, 2026-12-17)
- r1 generic GroundFern/Lacy: a tiny low rosette of plain fronds, no cupules; tile 53670 tris. Scores: proportions 1, silhouette 1, anatomy 0 (no seed organs).
- r3 own shape AddElkinsia: reuses the early-seed-fern frond of AddSphenopteridium (mid-frond fork into two lacy bipinnate arms) and adds 1-2 fertile
  fronds forking twice with 4-lobed ochre cupules around pale ovules; in GroundDrawsOwn. Scores 2/2/2 so far as known, colour 2.
  Tile 53670 -> 32854 tris. Unverified in-game.
