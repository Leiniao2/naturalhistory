# Elasmotherium sibiricum (Siberian unicorn)

## 1. Identity
Elasmotheriinae rhinocerotid; giant single-horned steppe rhino. Closest living look-alike: white rhinoceros (grazer, low head, square lip).

## 2. Age
Middle-Late Pleistocene; last records ~39 ka (Kosintsev et al. 2018, Nature Ecol. Evol.). Game: Quaternary-Quaternary. OK.

## 3. Size
Body length ~4.5 m (head-body; to ~5 m with tail), shoulder height ~2-2.5 m, mass 3.5-4.5 t (Wikipedia, Iofrida 2021 skeletal with 1 m scale bar). sizeCm 500: kept (within range).

## 4. Sexes
Not known to differ markedly; adult modelled.

## 5. Body plan (Iofrida 2021 skeletal; Azov Museum mount; Stavropol mount photo)
- Very tall withers (long thoracic spines) over the forelegs, back sloping to a lower rump (rump ~0.8 of withers).
- Legs relatively long for a rhino; belly clearance ~0.28-0.32 of height.
- Skull ~1 m, long, carried low (grazer), huge frontal dome over/between the orbits; nasal bones small.
- Horn inferred from the dome (keratin not preserved): long, roughly straight, angled forward-up ~55-60 deg, very broad base. Some restorations (e.g. 2021 "Elasmotherium_sibiricum.png", hornless) dispute a large horn; we follow the majority reconstruction with a long horn.
- Three-toed feet, small eyes set low, ears at the back of the skull.
Model (R3): height/length 0.61 incl horn, belly clearance 0.30, width/length 0.31, mapHip 0.30.

## 6. Surface
Probably hairy (cold steppe, related to woolly rhino lineage only distantly) - inferred. Coat shown as short shag + hide normal map.

## 7. Colour
Brown coat (inferred), darker legs, pale muzzle; horn grey-brown to dark tip (inferred).

## 8. Posture and movement
Walk/trot quadruped grazer, possibly capable of a gallop (long limbs). mapStyle Ground, mapLegs 2 (as all quadrupeds here), mapAttack Charge OK.

## 9. Ecology
Grazer of dry steppe grasses; hypsodont rootless molars.

## 10. References
- side (skeletal): https://commons.wikimedia.org/wiki/File:Elasmotherium_side_on.jpg (Iofrida 2021, 1 m bar) - best side profile
- side mount (B/W): https://commons.wikimedia.org/wiki/File:Elasmotherium_caucasicum.JPG
- three-quarter restoration: https://commons.wikimedia.org/wiki/File:Elasmotherium_Final.png
- side restoration: https://commons.wikimedia.org/wiki/File:Elasmotherium_sib1225.jpg (Bogdanov)
- hornless side restoration: https://commons.wikimedia.org/wiki/File:Elasmotherium_sibiricum.png
- mount, front-quarter: https://commons.wikimedia.org/wiki/File:Elasmotherium_skeleton,_Azov_Museum_(1).jpg and (2)
- skulls (lateral, several angles): Elasmotherium_skull_compilatio.jpg, Elasmotherium_sibiricum_skull_7.JPG, Elasmotherium_sibiricum_skull.jpg
- no top view found (searched Commons "Elasmotherium" skeleton/skull/reconstruction); dorsal width inferred from the Azov mount front-quarter photo and white rhino proportions.

## 11. Data problems
- mapHip 0.27 -> 0.30 (rebuilt model belly/height).
- Description (2 m tall, up to 4 t, extinct ~39 ka) consistent; no change.

## Face (2026-12-14)
Refs: front face = white rhino head-on (Commons "White Rhino (Ceratotherium simum) making a face 46443114005", closest
living look-alike) and the Elasmotherium park model (Commons "Elasmotherium_model.jpg", front-quarter); side = Bogdanov
restoration (Elasmotherium_sib1225), skull photos (Elasmotherium_sibiricum_skull_7, skull compilation: frontal dome over
the orbit, long nasal region, deep mandible) and white rhino side photos. Old head scored 0-1: a smooth tube, bead eyes,
bead nostrils, a dashed tube for the mouth, small stub ears, and a separate dome ellipsoid sticking out in front of the
horn as a ball.
Rework (species script only; nh_rhino untouched, its face code adapted from teleoceras_major.py): own head loft with
separate upper/lower widths (forehead 0.19-0.195 over the dome, cheeks/jowls 0.25, muzzle 0.155 = trapezoid face from
the front), deeper jaw (bottom 0.27 -> 0.30), deeper blunt lip (tip top/bottom 0.07/0.085 -> 0.10/0.125); the dome is
now a skin swelling sculpted into the fused head (r 0.17, h 0.05) with a raised rim round the horn root instead of the
ball. Skin fused at full resolution, face sculpted (eye socket under a brow, lid bag and wrinkles, oval nostrils with a
rim at the upper muzzle corners, lip line with overhanging upper lip, jaw crease, cheek bulge, nose wrinkles), coat
shag faded out over the face, then decimated in two parts (body 11k, head ~5k). Almond eyes with lids (r 0.022,
t 0.50 -> 0.47, under the front edge of the horn base), tall pointed cupped ears 0.15 -> 0.24 long standing up and out,
softer pale muzzle colour, lighter toe nails. Face now 2 front and side. LOD0 21356 -> 19048 tris.

## Round 2026-12-28 (batch re-audit, 2 rounds)
Refs (via the Wikipedia media list): "Elasmotherium skeletal with dome.png" (side skeletal with outline, best side),
"Elasmotherium side on.jpg" (mount, side), "Elasmotherium skeleton (Azov Museum)", "Elasmotherium 1878.jpg" (head
restoration, side), mandible/teeth; white rhino iNaturalist obs (side, face) for soft tissue.
- Barrel too shallow and legs too long/thin: belly clearance / height (incl. horn) 0.30 -> 0.23 (skeletal outline
  ~0.24 of the withers); belly line lowered ~0.13 along the trunk, half-widths +5%; legs stouter
  (leg_r 0.165/0.11/0.13 -> 0.19/0.125/0.145). mapHip 0.30 -> 0.24 (data fix).
- Skin rim round the horn root tightened (radius 0.19 -> 0.165, lower), it read as a loose collar.
Horn shape/angle kept (inferred; the 1878 head shows a near-vertical horn, the dossier follows forward-up recons).
