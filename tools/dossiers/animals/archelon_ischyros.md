# Archelon ischyros

## 1. Identity
- Archelon ischyros Wieland 1896; Protostegidae, Chelonioidea. The largest known turtle, a
  marine turtle with a leathery rib-frame carapace. Living look-alike: leatherback
  (Dermochelys), skin and shell texture; sea turtles for flipper form.

## 2. Age
- Campanian, 80.2-74.2 Ma; Pierre Shale, South Dakota (Wikipedia). Game Cretaceous: OK.

## 3. Size
- Up to 4.6 m long, flipper span 4.0 m, skull up to 1.0 m; 2.2-3.2 t (Wikipedia; Wieland
  1896/1909). Game sizeCm 460: OK.

## 4. Sexes and life stages
- Unknown. Model: adult.

## 5. Body plan and proportions (Wieland 1909 dorsal skeleton "Water reptiles of the past and present" p.248; YPM mount dorsal + ventral photos)
- Flipper span : length ~0.87-0.95 (4.0 / 4.6 m). Carapace ~0.6 of length, broad oval,
  slightly heart-shaped, low dome with longitudinal ridges 2.5-5 cm high.
- Head large: skull up to 1 m (~0.2 of length), deep, with a strongly hooked beak
  (Archelon head mount photo, skull drawing p.245).
- Fore flippers: long, swept-back ellipses with a thick rounded leading edge, widest about a
  quarter out, tip swept back (sea-turtle aerofoil). Hind flippers short broad rounded paddles.
- Short tail.

## 6. Surface
- Leathery skin over thin bony carapace plates (leatherback-like, inferred); keels as geometry.

## 7. Colour
- Unknown: dark slate shell with paler ridges, grey spotted skin, pale belly (leatherback, inferred).

## 8. Posture and movement
- Underwater flight with the fore flippers (sea-turtle stroke); slow cruiser.
  mapStyle Swim, wingBeat 0.5: OK.

## 9. Physiology and ecology
- Carnivore: molluscs incl. ammonites, squid, jellyfish, crustaceans.

## 10. References
- side: File:Archelon_ischyros_reconstruction.jpg (museum life model, side/three-quarter)
- three-quarter: File:Archelon_ischyros_Wieland_1896.jpg (period painting); File:Archelon_ischyros.png (beached restoration)
- front: File:Archelon_ischyros_(dorsal_view).JPG (YPM mount seen head-on from above)
- top: Wieland 1909 dorsal skeleton (Water reptiles p.248, p.249), ventral mount photo
- skull: File:Archelon_ischyros_-_head.jpg; Water reptiles p.245
- text: https://en.wikipedia.org/wiki/Archelon ; Wieland 1896 Am. J. Sci.

## 11. Data problems
- None in data. Model width was the problem (see log).

## Model log (2026-12-13)
- r0: fore flippers straight sticks (constant width) and 1.5x the length in span (width/length
  1.56 vs ~0.9; the game scales the mesh by its longest side, so the body drew too small);
  small shallow head.
- r1-r4: aerofoil-section flipper lofts (NACA-like section, elliptic chord, swept tip) for fore
  and hind; span width/length 1.56 -> 0.98; deeper head (hh 0.065 -> 0.092) and bigger
  hooked beak. tris 11230 -> 14030.
