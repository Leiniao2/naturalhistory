# Juramaia sinensis (juramaia_sinensis)

1. **Identity**: Juramaia sinensis Luo et al. 2011; proposed earliest eutherian (Nature 476:442), but Sweetman et al. 2017 recover it as a stem therian. Shrew/treeshrew-like insectivore. Closest living look-alikes: treeshrews (Tupaia), shrews, small opossums.
2. **Age**: Tiaojishan Formation, Liaoning, ~160 Ma (Oxfordian) per Luo 2011; King & Beck 2020 suggest Early Cretaceous by tip-dating (Wikipedia "Juramaia"). Game Jurassic-Jurassic: kept (original dating; dispute noted).
3. **Size**: 15-17 g (Wikipedia); skull ~22 mm (Luo 2011); head-body ~7-8 cm (inferred from skull and the holotype slab). Game sizeCm 10 (total). No single sourced total length; not changed (open question: with tail likely 12-15 cm).
4. **Sexes**: unknown; adult modelled.
5. **Body plan** (NT restoration, holotype slab, treeshrew photos):
   - low, slightly arched shrew-like body, limbs semi-sprawling; hands with climbing adaptations (Luo 2011).
   - head ~1/4 of head-body; snout a tapering cone ~45-50% of skull length; eyes medium-large, mid-side of the head.
   - ears small, rounded, cupped; whiskers long; pink naked rhinarium.
   - tail long, slender (restorations); holotype tail incomplete.
6. **Surface**: dense short fur (normal map + displacement); naked nose pad and feet.
7. **Colour**: inferred grey-brown back, paler buff flanks and cream belly (as treeshrews/shrews).
8. **Posture/movement**: scurrying/climbing; mapStyle Ground, mapLegs 2, mapHip 0.3, colony 3, defense Scatter: OK.
9. **Ecology**: insectivore (sharp cusped teeth).
10. **References**: side restoration File:Juramaia_NT.jpg / .png (N. Tamura); holotype File:Juramaia_sinensis_Holotype_NNHM.jpg; face/living analogue Tupaia belangeri: File:Tupaia_belangeri_69211397.jpg (side face), _217825829 (three-quarter), _244672319 (top/side on branch), _85959862 (front-ish), File:Common_treeshrew_in_Latpanchar...01.jpg (side). Wikipedia https://en.wikipedia.org/wiki/Juramaia. No skull front view found; no top view of a restoration (inferred from treeshrew).
11. **Data problems**: group "Eutherian mammal" contested (stem therian per Sweetman 2017) - reported, not changed; age possibly Early Cretaceous (King & Beck 2020) - reported, not changed.

## Mammal face
- r0: bead eyes stuck on the skin, a thin tube snout from a narrow skull, disc ears -> face 0-1.
- r2: nh_face_post pass: eyes set in orbits with lids and a soft brow (r 0.0078), conical snout (tip 0.015 shorter, radii 0.027->0.0085) from a broader skull (x 0.034->0.038) and cheeks, pink rhinarium with side nostrils, mouth line, whisker pads + 5 whiskers, cupped round ears. Matches treeshrew side/front faces and the NT restoration: face 2.

## Model log (2026-12-14)
- r0 5.2k tris; r1 face pass 6.8k; r2 snout/skull reshaped 6.8k. Unity OK.

## Re-audit 2026-12-28 (model-iterate, 1 round, no change)
- References: N. Tamura restoration Juramaia_NT (side), holotype slab (NNHM), iNaturalist research-grade Tupaia
  photos (side, three-quarter, face) as the living look-alike.
- Scores: proportions 2 (low, semi-sprawling shrew body as in the NT restoration; tail ~ head-body length as in
  treeshrews), silhouette 2, anatomy 2 (five clawed digits, long pointed snout, small cupped ears), face 2
  (pointed snout with pink rhinarium, side eyes under a soft brow, whiskers - matches Tupaia faces), colour 1-2
  (inferred). Left unchanged; 6.8k tris.
- Note: the longest side includes the tail (~0.95 x model units: body ~0.48 + tail ~0.47), so with sizeCm 10 the
  head-body draws ~5 cm; sizeCm is documented as total length (dossier sec. 3), consistent with that.
