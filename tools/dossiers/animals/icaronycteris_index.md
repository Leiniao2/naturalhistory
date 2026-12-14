# Icaronycteris index

## 1. Identity
- Icaronycteris index Jepsen 1966; Icaronycteridae, stem Chiroptera. Early microbat-like bat.
  Look-alike: a vespertilionid (Myotis) with a long free tail.

## 2. Age
- Green River Fm., Wyoming, early Eocene (Ypresian), ~52.2 Ma (Wikipedia). Game Paleogene: OK.

## 3. Size
- ~14 cm long (incl. tail), wingspan 37 cm (Wikipedia; Jepsen 1966). Span/length 2.64.
  Game sizeCm 14: OK.

## 4. Sexes and life stages
- Unknown. Adult.

## 5. Body plan and proportions (fossils NHMLAC, WDC, AMNH, holotype YPM-PU 18150 - all dorsal/ventral)
- Tail very long: ~0.45-0.5 of total length, free of the hind legs ("not connected to the
  hind legs with a skin membrane", Wikipedia; Simmons & Geisler 1998).
- Claw on the index finger (digit II) as well as the thumb (Wikipedia; Jepsen 1966).
- Wings relatively short and broad compared with modern bats; long hind legs; shrew-like teeth.
- Side/front views: no fossil; inferred from living vespertilionids. Top view = the fossils.
- **Face landmarks (2026-12-14):** Face (fossils show a simple-nosed vespertilionid-like skull; Myotis as living look-alike): short pointed muzzle with a bare dark nose and side nostrils; puffy lip glands; small eyes in fur; tall oval ears with a tragus set on the side of the head.

## 6. Surface
- Fur on body, naked membranes. Geometry: body, ears, membrane, finger bones.

## 7. Colour
- Unknown; brown fur, dark brown membranes (inferred).

## 8. Posture and movement
- Powered flapping flight, probably echolocating; roosted hanging by the feet. mapStyle Swarm,
  wingBeat 7 OK.

## 9. Physiology and ecology
- Insectivore; moth scales in the gut. Lakeside forest.

## 10. References
- refs/07_Icaronycteris_index_454.jpg, refs/01 NHMLAC, refs/05 AMNH: complete fossils, dorsal
  view (tail length, finger spread).
- refs/02 WDC display: second fossil.
- https://en.wikipedia.org/wiki/Icaronycteris
- No side/front/three-quarter view exists; inferred from living Myotis.

## 11. Data problems
- None (description "kept a claw on its index finger and a long tail" correct).

## Model log
- r0: span/length 2.29 (real 2.64), tail 0.34 with a 40% tail membrane, no index claw.
- r2: half-span 0.95->1.3 (span/length 2.62), tail 0.34->0.50 (~half the length), tail
  membrane 0.4->0.15 (tail mostly free), index finger with claw (new opt-in
  nh_pal_bat.Spec.index_claw). Tris 9968->10428.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set eyes, muzzle blended into the brow, lip glands, dark nose + nostrils, lip line, tall cupped ears with tragus (builder cone ears shrunk away, bead eyes removed).
