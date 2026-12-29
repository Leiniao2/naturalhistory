# Zalambdalestes lechei (dossier)

1. **Identity**: *Zalambdalestes lechei* Gregory & Simpson, 1926; Zalambdalestidae, stem eutherian (Eutherian mammal in
   game: correct; had an epipubic bone, so not a crown placental). Look-alike: elephant shrew (Macroscelidea).
2. **Age**: Late Cretaceous (Campanian, ~75-71 Ma), Djadochta Fm., Mongolia. Game Cretaceous OK.
3. **Size**: ~20 cm total, skull ~5 cm (Wikipedia). sizeCm 20 OK. Restoration scale bar (refs/02) gives head-body ~12 cm.
4. **Sexes**: unknown.
5. **Body plan**: long tubular snout (~half skull); hind limbs much longer than forelimbs with fused tibia-fibula and
   long metatarsals (saltatorial, rabbit/elephant-shrew-like, Kielan-Jaworowska 1978; Wikipedia); hindquarters
   higher than shoulders; tail about head-body length; moderate rounded ears.
6. **Surface**: fur (inferred).
7. **Colour**: unknown; restorations sandy/olive above, pale below (refs/02-03) or grey (refs/04). Model sandy brown.
8. **Posture/movement**: quadrupedal bounding/hopping. mapGait Hop, mapLegs 2? (game uses 2 for hop) OK.
9. **Ecology**: insectivore in dunes and scrub.
10. **References** ($S/zalambdalestes_lechei/refs): 02/03 life restoration with 5 cm scale (side, two mirrored); 04 second
    restoration by a different artist (three-quarter crouch); 01 skull and jaw fossil (lateral + ventral). No front
    or top view found; inferred from elephant shrew.
11. **Data problems**: none.

## Model notes (2026-12-13)
r0 stilt legs (belly clearance 0.45 of height), skinny torso, white goggle eye ring, forelimbs as long as hind.
r4: hip 0.36->0.31, chest dropped (hindquarters high), forelimb ratio 1.0->0.62, torso 0.10->0.12 wide, longer hind
feet, larger ears, longer head (0.24->0.26), eye ring removed, tail 0.85->0.78. 11034 -> 10876 tris.

## 5b. Face landmarks
- **Face landmarks (2026-12-14):** Face (restorations 01-04; sengi as look-alike): long narrow snout ending in a small mobile nose with side nostrils; big dark eyes in a pale eye ring; large rounded ears; whiskers.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set eyes with pale eye ring, nose tip + nostrils, lip line, large cupped round ears, whiskers (bead eyes, ball nose, flat ears removed).

## Re-audit 2026-12-28 (model-iterate, 2 rounds)
- References: Wikipedia media list - two life restorations (Zalambdalestes.jpg crouching side; N. Tamura NT_small
  side/three-quarter), skull and jaw (Zalambdalestes_lechei.jpg, dorsal + lateral); Elephantulus myurus photos
  (Commons, side + three-quarter face) and Rhynchocyon (iNaturalist) as the living sengi look-alikes.
- Scores: proportions 2 (long hind legs, rump high, long tapering snout ~0.45 of head-body), silhouette 2, anatomy 2,
  face 1 -> 2 (ears were small discs: length 0.05 -> 0.064, wider 0.022 -> 0.03, as in sengis and the NT
  restoration; eyes with pale ring kept), posture 2.
- Neck slightly slimmer (r 0.07 -> 0.058). LOD0 13.1k -> 10.4k tris (max_tris 7500).
