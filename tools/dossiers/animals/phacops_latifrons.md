# Phacops latifrons (phacops_latifrons)

Model-iterate 2026-12-13 (Devonian batch). Script: `tools/blender/phacops_latifrons.py` (local Body subclass + local build on `nh_dev_trilobite`; builder untouched). Model `PhacopsLatifrons`, detail `shell`.

## 1. Identity
- *Phacops latifrons* (Bronn 1825), type species of *Phacops*; Phacopida, Phacopidae. Game group "Trilobite": correct.
- Classic phacopid: inflated, forward-widening tuberculate glabella, schizochroal eyes, 11 thoracic segments, small rounded pygidium, rounded genal angles (no spines), commonly enrolled.
- Look-alikes: *Eldredgeops rana* (ex *Phacops rana*, N America), *Reedops*, Moroccan "Phacops" spp.; enrolling habit like a pill-bug (isopod).

## 2. Age
- Genus (PBDB, txn:21701): Darriwilian/Ordovician 469 Ma ... Tournaisian 354 Ma (Wikipedia: Late Ordovician to end Devonian). *P. latifrons*: Eifelian-Givetian, Middle Devonian (~393-383 Ma), Eifel (Germany), Spain, Morocco, Bolivia. Game Devonian-Devonian: OK.

## 3. Size
- Typical adult 4-6 cm long (common Eifel specimens; script note and description). sizeCm 5: OK.
- Width/length ~0.55-0.6 (dorsal photo of *E. rana* specimen and Wikimedia reconstruction plate); model 0.61 incl. eyes.

## 4. Sexes and life stages
- No known dimorphism. Adult outstretched animal modelled (map form); enrolled pose not modelled.

## 5. Body plan and proportions (measured on refs 01, 02, 04)
- Cephalon ~0.36 of length, thorax 11 segments ~0.49, pygidium ~0.15.
- Glabella: pear-shaped, widening forward to ~half cephalon width, the highest point of the animal, front bluntly rounded and overhanging the anterior border; occipital ring narrow.
- Eyes: large, kidney-shaped, posterolateral beside the rear of the glabella, length ~0.4 of cephalon length; visual surface faces outward, top (palpebral lobe) below the glabellar crest; lenses large, separate, in vertical files of up to ~6 (ref 03 close-up shows ~15 files x ~6).
- Vaulting: strongly convex; outstretched height/length ~0.3 (side photos are partly enrolled, so higher).
- Thorax: raised axis ~1/3 of width, pleurae with pleural furrow, bending steeply down at the sides. Pygidium small, semicircular, with ~6 axial rings.
- Genal angles rounded; legs/antennae not preserved in P. latifrons (generic trilobite biramous legs inferred).

## 6. Surface
- Glabella and cheeks densely tuberculate/granulate (geometry too fine at map scale: colour speckle + baked normal map). Thoracic rings and pleural furrows as geometry.

## 7. Colour (inferred)
- Fossils are black/dark grey (pyritised or dark limestone). Living colour unknown: model dark grey-brown, warmer granulated glabella, dark lenses.

## 8. Posture and movement
- Benthic walker/shallow burrower; enrolls for defence. Game: mapStyle Swim (like other trilobites), mapDefense Hide: OK.

## 9. Physiology and ecology
- Predator/scavenger of small soft prey on muddy shelf bottoms (game diet Carnivore: OK). Schizochroal eyes with doublet lenses giving sharp vision.

## 10. References
- refs/02_Phacops_s_jpg.jpg (Commons "Phacops_s.jpg", Morocco, Eifelian): side, best side profile.
- refs/04_Phacops_sp_jpg.jpg (Commons): three-quarter/side.
- refs/Enrolled_phacops.jpg (Commons): oblique front of an enrolled specimen (no true front view of an outstretched animal found; front inferred from the dorsal and side views).
- refs/01_Phacops_rana_jpg.jpg (Commons, *E. rana*): dorsal (top) view.
- refs/Phacops_plate.png (Commons, Wikipedia reconstruction): dorsal life restoration (second source for top view).
- refs/03_Phacops_eye_jpg.jpg (Commons): close-up of schizochroal eye lenses.
- refs/Phacops_latifrons_43.jpg, _452.jpg (Commons Category:Phacops latifrons): P. latifrons specimens (dorsal, enrolled).
- https://en.wikipedia.org/wiki/Phacops ; https://en.wikipedia.org/wiki/Eldredgeops_rana ; PBDB taxa Phacops.

## 11. Data problems
- None found: sizeCm 5, ages, group Trilobite, description all consistent.

## Model log
- r0 (6018 tris): flat slab (h/L 0.195), eyes = 3 stacked rings of beads on stalks, glabella small, cephalon step. Scores 1/1/1/2/1/1/1/2.
- r5 (10394 tris): vaulted shell h/L 0.27 (body ~0.29), big overhanging glabella, kidney eyes with 13 files of domed lenses (~55/eye) on an outward visual surface with palpebral lobe, pleural furrows, pygidial rings, rounded genal angles. Scores 2/2/2/2/1/1/2/2.
