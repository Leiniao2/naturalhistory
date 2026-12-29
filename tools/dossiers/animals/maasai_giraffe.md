# Maasai giraffe (Giraffa tippelskirchi) - dossier

## 1. Identity
- Giraffa tippelskirchi Matschie, 1898, Maasai (Masai) giraffe, Kilimanjaro giraffe. Family Giraffidae (game group Giraffid).
  Raised to full species in 2016 (Fennessy et al., Current Biology) - previously G. camelopardalis tippelskirchi.
- The tallest living animal; closest look-alikes are the other Giraffa species (reticulated, northern, southern).

## 2. Age
- Living; the genus Giraffa from the Pliocene/Pleistocene. Game firstAge Quaternary, lastAge "" - fine (living species: ages not changed).

## 3. Size (Wikipedia "Masai giraffe"; ADW Giraffa camelopardalis)
- Bulls up to 5.8 m tall, ~1.3 t; cows ~4.3-4.6 m. Head-and-body length 3.8-4.7 m, tail 0.8-1 m (ADW, genus).
- Game sizeCm 420 (within head-body length; not total length incl. tail, and well under bull height). Left unchanged (see 11).

## 4. Sexes
- Bulls larger, heavier necks, bald worn ossicone tips and a median frontal boss; cows have hair-tufted ossicones.
  Model: adult bull proportions, tufted ossicones (the look players recognise).

## 5. Body plan and proportions (measured on refs_side/01 Serengeti adult, side; refs_zoo/02 Cleveland zoo young bull, side)
| ratio | Serengeti adult | zoo young | model r1 | model final |
|---|---|---|---|---|
| belly clearance / height | 0.34 | 0.39 (juvenile, long-legged) | 0.46 | 0.38 |
| withers / height | 0.63 | 0.68 | ~0.67 | ~0.62 |
| trunk (chest-rump) / height | 0.44 | 0.47 | ~0.36 | ~0.43 |
| head length / height | ~0.14 | ~0.13 | 0.11 | 0.13 |
| lower-leg (cannon) width / height | ~0.026 | ~0.025 | 0.018 | 0.026 |
- Back slopes steeply from high withers to the low croup; neck ~1/3 of height, carried ~50-60 deg; head nearly horizontal.
- Unguligrade, two-toed cloven hooves; carpal "knee" at ~0.19-0.2 of height. Pacing gait (both legs on one side).
- Ears large, sideways; eyes big, lateral; two ossicones plus a median boss.

## 6. Surface
- Short sleek coat; short upright mane. Geometry: ossicones, ears, mane, knees, hooves, tail tassel. Normal map: hair.

## 7. Colour (known, photos)
- Jagged, star/vine-leaf-shaped chocolate-brown patches on tan-cream; patches smaller on the head and legs, lower legs pale.
  Bull patches darken with age (refs_zoo/06 very dark old bull).

## 8. Posture and movement
- Walks by pacing; gallops with rocking neck. Loose herds. mapStyle Ground, mapHip 0.40 = hip joint height / model height
  (model final hip joint ~0.41) - fine. colonySize 1.

## 9. Ecology
- Browser of Acacia/Vachellia; savanna and open woodland of Kenya, Tanzania, Zambia (Luangwa).

## 10. References (scratch dir nq/maasai_giraffe, all Wikimedia Commons)
- side: refs_side/01 "042 Masai giraffe in the Serengeti" (Giles Laurent) - best adult side; refs_zoo/02 "Masai Giraffe 607495442" (zoo, full side).
- three-quarter / front-ish: refs_side/02 "Masai giraffes Arusha" (two animals, front-quarter); refs_common/02 "Three giraffes".
- head front: refs_side/04 Amboseli DD_02 (head-on portrait); refs_zoo/01, 03, 04 (Cleveland Zoo head front/three-quarter).
- head side: refs_side/03 Amboseli DD_03; refs_zoo/05.
- top: no true top view found (Commons searches "giraffe from above", "giraffes aerial view"; web search for drone views:
  only stock-agency images). Used the high-oblique drone photo refs_aerial/01 "Aerial Picture of a Giraffe" (Rothschild's,
  Uganda) for the narrow top silhouette; rest inferred from front views.

## 11. Data problems
- sizeCm 420: the model's longest side is its height, so the map draws the giraffe ~4.2 m tall, while bulls stand 5.5-5.8 m
  and total length (head-body + tail) is ~4.6-5.7 m. Not changed: whether giraffe size should be total length or height is a
  convention question - open question for the user.
- Description (5.8 m "nearly 6 m", tongue up to 45-50 cm, seven neck vertebrae) - fine.

## Face (face rework, 2026-12-14)
- Photos: front refs_side/04 (Amboseli DD_02, head-on), side refs_side/03 (Amboseli DD_03, profile); second source
  refs_zoo/03-05 (Cleveland Zoo, Flickr; front/three-quarter). Measured on the profile: head length L (poll-nose)
  ~0.135 of standing height, depth at the eye 0.43 L, at the muzzle 0.22 L, face ~32 deg below horizontal; eye at
  ~0.36 L from the poll, a third down from the forehead, length ~0.12 L. Head-on: width at the eyes ~2.2x the muzzle,
  ossicones close at the base and diverging ~15-20 deg each, ~0.4 L long, thick (0.1 L), black tufts; ears out at
  ~20-30 deg above horizontal and back, ~0.35-0.45 L, white rim, dark hair inside; dark skin round large nostrils,
  orange-tan lips; forehead and nasal bridge plain orange-tan, cheeks cream with small spots.
- Old head (score 0): a tube muzzle as wide as the neck, bead eyes stuck on, thin parallel ossicones with flat caps,
  flat disc ears, coarse body-size patches over the whole face, ~1.5k tris.
- New head (score 2 front and side): lofted from measured rows (deep cheeks/jaw angle, falling nasal line, blunt
  bulbous nose with an overhanging upper lip and chin), raised orbits with hooded lids and large almond eyes plus lash
  lines, a median boss, thick fused V ossicones with bristly black tufts, cupped leaf ears, slit nostrils and a mouth
  line snapped to the surface, face colour pattern as above; the head is fused finer (voxel 0.0045) and decimated
  separately (~4.6k tris). Upper neck made 20% narrower sideways (the neck is deeper than wide) where it meets the head.

## Re-audit 2026-12-28
- Refs: iNaturalist research-grade Giraffa tippelskirchi: obs 346591596 (side, walking), 154740030 (three-quarter),
  258700288 (head, side/three-quarter, bull with bald ossicone knobs), 231970488 (heads, three-quarter), 9063880
  (side, browsing). No clean head-on face photo in the batch; front face judged on 231970488 and earlier dossier refs.
- Before: coat blotchy/camouflage (too few, fragmented patches, thick broken lines); ossicones 0.40 L long and thick
  with black bristle balls; eyes 0.14 L black ovals bulging past the head; muzzle a thin tapering tube (depth ~0.26 L);
  big dark nose disc with black nostril balls.
- Fixes: patch scale 10.5 -> 13.5 (~9-10 patches along the trunk as in the photos), finer warp 0.16 -> 0.09, line
  width 0.09 -> 0.11 so the cream network stays connected at the triangle size, less per-patch tone variation, warmer
  cream (0.89,0.75,0.53); ossicones 0.40 -> 0.25 L, base r 0.17 -> 0.13 L, worn dark-brown knob, no bristles;
  orbit/lid pulled in (0.17 -> 0.15 L), eye 0.144 -> 0.112 L long; muzzle rows 0.45-0.995 deepened ~25%
  (depth at 0.85: 0.264 -> 0.328 L), deep chin and straight lower jaw; nostrils slits; dark nose patch smaller;
  ears 0.46 -> 0.37 L, swept further back, coat-coloured backs; mouth line lowered.
- Size: the model's longest side is its HEIGHT (1.88 vs length 1.36), so the game's MeshSpan makes sizeCm 420 the
  standing height (body length ~3.0 m). A bull stands 4.6-5.7 m; sizeCm left for the user (open question).
- Left: per-face painted coat shows triangle jaggies close up; forehead plain orange-tan vs spotted pale face in
  some bulls.
