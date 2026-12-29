# Palaeochiropteryx tupaiodon

## 1. Identity
- Palaeochiropteryx tupaiodon Revilliod 1917; Palaeochiropterygidae, stem Chiroptera. Messel
  bat. Look-alike: a small broad-winged vespertilionid / Myotis.

## 2. Age
- Messel pit, Germany, middle Eocene (Lutetian, ~47 Ma); also Geiseltal. Game Paleogene: OK.

## 3. Size
- Wingspan 25-30 cm, mass 7-13 g, forearm 39-49 mm (Wikipedia; Habersetzer & Storch).
  Head-body+tail ~9-10 cm. Game sizeCm 9: OK. Span/length ~2.6-3.

## 4. Sexes and life stages
- Unknown; adult.

## 5. Body plan and proportions
- Short, broad wings (low aspect ratio) for slow manoeuvring flight under the canopy.
- Claw on the index finger as well as the thumb (primitive).
- Tail moderate, enclosed in a tail membrane; enlarged cochlea (echolocation).
- Top view: Messel fossils (dorsal/ventral, wings partly spread). Side/front: inferred from
  living vespertilionids.
- **Face landmarks (2026-12-14):** Face (Messel fossils and restorations; Myotis as look-alike): as Icaronycteris: simple pointed muzzle, dark bare nose, small eyes, tall oval ears with tragus.

## 6. Surface
- Fur on body; naked membranes. Geometry: body, ears, membrane, finger bones.

## 7. Colour
- Reddish-brown (phaeomelanin melanosomes; Colleary et al. 2015). Known.

## 8. Posture and movement
- Flapping flight low over the lake and under trees; mapStyle Swarm, wingBeat 8 OK.

## 9. Physiology and ecology
- Moths and caddisflies (gut contents).

## 10. References
- https://en.wikipedia.org/wiki/Palaeochiropteryx (Vienna and Brussels Messel fossils).
- refs/ (Commons "Palaeochiropteryx"): Messel fossil slabs = top view.
- No side/front/three-quarter photo (extinct); inferred from living bats.

## 11. Data problems
- None.

## Model log
- r0: span/length 2.07 (real ~2.6-3), no index claw.
- r1: half-span 0.8->1.06, chord 0.46->0.52 (stays short and broad), index_claw=True
  (opt-in in nh_pal_bat). Span/length 2.55. Tris 10452->10500.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set eyes, muzzle blended into the brow, lip glands, dark nose + nostrils, lip line, tall cupped ears with tragus (builder cone ears shrunk away, bead eyes removed).
- 2026-12-28 re-audit (b24). Refs: Wikipedia article images (Palaeochiropteryx_in_Vienna and
  Palaeochiropteryx_tupaiodon Messel slabs = dorsal/ventral fossils; Palaeochiropteryx_NT
  restoration by N. Tamura = three-quarter flight view; scale_comparison silhouette = top view
  with short broad wings and the tail inside a V-edged uropatagium); iNaturalist Myotis
  lucifugus obs for the face (side, three-quarter, ventral). r0 scored silhouette 1 (flat
  slab wings), face 1 (long rat snout, seam at the neck). Rebuilt on pteropus_vampyrus.build_bat
  with icaronycteris_index.myotis_extra (tragus): short muzzle 0.026 with lip glands, small eyes
  by the ear base, rounded ears 0.044 + tragus, wing half-span 0.80 with a deep chord (span /
  head-body ~4.4), index claw, tail in the uropatagium, reddish-brown fur; detail skin -> fur.
  Tris 13187 -> 12480. Same in-game span caveat as Icaronycteris (longest side = span x body
  share 0.82 = sizeCm 9, so the span draws ~11 cm, not 25-30 cm). Unverified in-game.
