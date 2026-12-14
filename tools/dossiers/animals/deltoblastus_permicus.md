# Deltoblastus permicus (deltoblastus_permicus)

Model not yet through the model-iterate loop; this file holds data notes only.

## Classification note (2026-12-13)
- Group "Echinoderm" -> "Blastoid". Prey lists of contemporaneous predators that took it under the old group were given the new token (prey_tool apply).

## 1. Identity
- *Deltoblastus permicus* (Wanner 1910, as *Schizoblastus permicus*); Blastoidea, Spiraculata, Schizoblastidae. A stalked, extinct echinoderm (blastoid). Group "Blastoid": correct.
- Closest living look-alike: none (stalked crinoids for the stem; Pentremites model for the body plan).

## 2. Age
- Permian (Cisuralian-Guadalupian, mostly Basleo/Bitauni beds of Timor, also Australia, Oman, eastern Russia); blastoids extinct at the end-Permian. Game Permian-Permian: OK.

## 3. Size
- Theca typically 1-2.5 cm high (Timor material; Fig 2 of Rahman/Waters et al. PLoS ONE 10:e0127727 with 1 mm scale bars, thecae ~10-20 mm). sizeCm 4 (whole animal with short stalk and brachiole brush): kept.

## 4. Sexes and life stages
- No known dimorphism. Adults modelled; a group of three of different sizes.

## 5. Body plan and proportions (PLoS ONE 2015 Fig 2 lateral/oral/basal views of three Deltoblastus spp.; Commons photo D. timorensis, three-quarter)
- Theca ellipsoidal to globose, H/W ~1.2-1.3 (D. elevatus more elongate), widest a little above mid-height; base blunt with invaginated (concave) basals and a small stem facet.
- Five ambulacra long, wide, lancet-shaped, running from the summit nearly to the base, in shallow depressions; densely crossed by side plates (fine transverse striations); median food groove.
- Interambulacral areas rounded ridges; long deltoids form a five-rayed pale star around the summit; five spiracles + mouth at the summit.
- Brachioles (soft, not preserved) inferred as two rows of fine upright threads per ambulacrum (as in Pentremites reconstructions). Stem short, of thin columnals (inferred length).

## 6. Surface
- Smooth plates with fine growth lines; striated ambulacra (vertex colour + geometry depression).

## 7. Colour
- Unknown (inferred): muted buff plates, paler deltoid star, browner ambulacra, orange-tan brachioles.

## 8. Posture and movement
- Sessile, attached by a short stalk on the sea floor: mapStyle Fixed, colonySize 4 OK.

## 9. Physiology and ecology
- Suspension feeder (brachioles); hydrospires for respiration (spiracles). Diet Filter feeder OK.

## 10. References
- PLoS ONE 10(6): e0127727 (Three new species of Deltoblastus from the Permian of Timor), Fig 2 - lateral, oral (top), basal views (best side view: Fig 2 bottom row).
- Commons File:Schizoblastidae_-_Deltoblastus_timorensis.JPG - three-quarter photo (independent source).
- No front view needed (radial symmetry; the lateral view serves). No life reconstruction found; brachioles and stem length inferred from Pentremites.

## 11. Data problems
- None beyond the earlier group fix. Description OK.

## Model log (2026-12-13)
- r0: pointed lemon-shaped theca, faint narrow petals, long sparse brachiole sticks, 10140 tris.
- r2: ellipsoidal theca (H/W 1.25, widest above mid-height, invaginated base), 5 wide lancet ambulacra (half-angle up to 25 deg, from summit to t=0.08) in shallow depressions with striated side plates and a median groove, pale deltoid star with 5 spiracles + mouth, 100 brachioles per cup in an upright brush, short ringed stems with rootlets. 16600 tris.
