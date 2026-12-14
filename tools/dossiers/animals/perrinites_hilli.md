# Perrinites hilli (perrinites_hilli)

## 1. Identity
- *Perrinites hilli* (Smith 1903, as *Waagenoceras hilli*); family Perrinitidae, Cyclolobaceae, order Goniatitida (an ammonoid, not a true Ammonitida ammonite). Game group "Ammonite" is the game's ammonoid group (Agoniatites, Ceratites use it too).
- Closest living look-alike for the soft body: *Nautilus* (external shell) / coleoids; the soft body is entirely INFERRED (no ammonoid soft parts preserved apart from jaws/radula in other taxa).

## 2. Age
- Early Permian (Leonardian = Artinskian-Kungurian, ~283-273 Ma); Perrinites Zone, Glass Mountains (Texas), Coahuila (Mexico), also California McCloud Limestone (J. Paleontol. note). Game Permian-Permian: OK.

## 3. Size
- Type (Smith 1903 pl. XXVII) roughly 9-10 cm diameter; Perrinitidae shells commonly 5-12 cm. sizeCm 10 (shell diameter): OK.

## 4. Sexes and life stages
- Ammonoid macro/microconch dimorphism not documented for P. hilli. Model the adult shell.

## 5. Body plan and proportions (Smith 1903 pl. XXVII fig. 1 lateral, fig. 2 cross-section; Leonova 2019 Perrinitidae review)
- Shell pachyconic (thickly discoidal), strongly involute: last whorl hides almost all earlier whorls, umbilicus small (~0.08-0.12 D).
- Whorl section ovate, higher than wide (W/H ~0.6), widest low on the flank near a rounded umbilical shoulder, flanks converging to a broadly rounded venter; deep impressed dorsal zone.
- Whorl expansion fast (~3 per whorl). Smooth apart from fine growth lines.
- Suture highly frilled (ammonitic) with many lobes - visible only on internal moulds, not on the living shell.

## 6. Surface
- Smooth shell with fine sinuous growth lines (normal-map/vertex-colour level). No ribs or nodes.

## 7. Colour
- Unknown (inferred): cream-buff shell, faint growth-line shading, darker zig-zag flank bands as in some ammonoids with preserved colour; dark living chamber; reddish-brown soft body (inferred from Nautilus/coleoids).

## 8. Posture and movement
- Planktonic/nektobenthic slow swimmer, aperture down, swims backward by jet: mapStyle Swim, mapBackward true OK.

## 9. Physiology and ecology
- Carnivore/microphage of small prey; open shelf seas. Diet Carnivore acceptable.

## 10. References
- Smith 1903, The Carboniferous ammonoids of America, pl. XXVII (Commons File:The_Carboniferous_ammonoids_of_America_(Plate_XXVII)_BHL13768455.jpg) - fig.1 side (holotype), fig.2 cross-section (front view), fig.3 suture. Best side view.
- Leonova 2019, Paleontological Journal 53 (Perrinitidae) - shell pachyconic, involute.
- "Perrinites in the Lower Permian of California", J. Paleontology note (Cambridge).
- No top (ventral) photo and no three-quarter photo found; inferred from the cross-section (fig. 2). Second independent source for proportions: Leonova 2019 text description.
- Comparison models: ceratites_nodosus.py, agoniatites_vanuxemi.py.

## 11. Data problems
- None found: sizeCm 10, ages Permian, SaltWater, Swim OK. Description fine.

## Model log (2026-12-13)
- r0: shell section a thin ellipse (hw 0.48 hh), inner whorls visible (looked evolute), flat end cap, 16-point section, 6648 tris.
- r2: ovate pachyconic section widest near the umbilical shoulder (HW 0.62), OVERLAP 0.55->0.30 (umbilicus ~0.08 D), 36-pt section, open aperture with inward-turned rim and dark living chamber, sinuous growth-line colour, soft body hh*0.62 (inferred). 13528 tris.
