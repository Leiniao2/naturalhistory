# Hoplophoneus primaevus

## 1. Identity
- Hoplophoneus primaevus (Leidy & Owen 1851); Nimravidae (Hoplophoninae), "false sabre-tooth".
  Cat-like carnivore with long flattened upper canines and a bony mandibular flange.
  Look-alikes: clouded leopard / lynx build with sabres.

## 2. Age
- Late Eocene to early Oligocene (Chadronian-Orellan, ~37-31 Ma) (Wikipedia, PBDB). Game
  Paleogene: OK; description "early Oligocene" OK.

## 3. Size
- 15-19.5 kg, 48 cm at the shoulder (Wikipedia, citing mass estimates for H. primaevus; the 65-160 kg
  estimates are for H. occidentalis). Head-body ~0.9 m + tail ~0.3-0.4 m. Game sizeCm 120: OK.
- Description said "leopard-sized" (leopards 30-90 kg): changed to "lynx-sized" (+9 translations,
  portrait prompt).

## 4. Sexes and life stages
- Unknown. Adult.

## 5. Body plan and proportions (mounted skeleton, side; Knight painting, quarter; head restoration)
- Long low body, short robust limbs, plantigrade-ish big paws; long tail (~0.5-0.6 of head-body);
  short skull with long flat blade canines reaching past the chin flange; small ears.
- **Face landmarks (2026-12-14):** Face (Knight painting; H. mentalis head restoration; cougar / clouded leopard as look-alike): cat face, amber eyes set forward in orbits under a brow; moderate pale whisker pads; triangular dark-pink nose leather; low rounded ears; sabres below the lip; deep chin flange.

## 6. Surface
- Short fur (normal map).

## 7. Colour
- Unknown; restorations vary (Knight: striped; modern: spotted tawny). Model: tawny with faint spots.

## 8. Posture and movement
- Stalking ambush predator; mapGait Run, mapAttack Pounce OK; mapHip 0.32 matches the build print.

## 9. Physiology and ecology
- Ambushed early horses, oreodonts and other mammals of the White River plains.

## 10. References
- https://en.wikipedia.org/wiki/Hoplophoneus
- Commons "Hoplophoneus primevus IMG_4443" (skeleton, side), "Hoplophoneus mentalis reconstructed"
  (skull + head, side), "Hoplophoneus by Knight" (three-quarter life), "Dinictis felina by Horsfall"
  (related nimravid, side). No top/front view found: inferred from cats.

## 11. Data problems
- Fixed: "leopard-sized" -> "lynx-sized" (species.json description, 9 translations, portrait prompt).

## Model (2026-12-13)
- r0 passes: long low cat body, short legs, sabres + chin flange, long tail; 20.4k tris. Re-exported
  with --quality only.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): set amber eyes with lids/brow, pads and cheek balls pushed in, nose leather mound + nostrils, cupped ears (bead eyes, ball nose removed; nh_sabretooth untouched).

## Model iterate 2026-12-28 (b27 re-audit)
- Refs: Commons "Hoplophoneus mentalis reconstructed" (skull + head restoration, side), "Hoplophoneus by
  Knight" (three-quarter life), "Hoplophoneus primevus IMG_4443" (mount, side). Front: inferred from
  cats (clouded leopard / cougar).
- r0 face scored 1: the shared nh_sabretooth head had a stepped brow over a short box muzzle, oversized
  bead-like eyes and low round ears.
- r1-r3: species-local head (st.head override): forehead sloping straight into the nasal bridge, muzzle
  +0.03 head units (sabres follow), wider zygomatic arches (x 0.098 -> 0.112), slimmer pads and chin
  flange, nose leather at the muzzle tip, eye r 0.027 -> 0.026 with less sink, upright ears set high and
  wider apart. Checked "fur" bake: too worm-like; kept "skin".
- LOD0 22.3k -> 19.1k tris (max_tris 16000). Body unchanged (long low lynx build matches Knight + mount).
  Unverified in-game.
