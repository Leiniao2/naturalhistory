# Pan troglodytes — chimpanzee

1. **Identity**: common chimpanzee (Hominidae), in the forests and savanna woodland of west and central Africa. Look-alike: the bonobo (P. paniscus), which is slimmer with a dark face, pink lips and a side-parted crown.
2. **Age**: Pan lineage from the late Miocene; Pan troglodytes fossils from the Middle Pleistocene of Kenya. firstAge Quaternary fits.
3. **Size** (Wikipedia, ADW): head-body 63-94 cm; males 40-60 kg, females 27-50 kg. sizeCm 85 is right.
4. **Sexes and stages**:
   - Males are larger, with bigger canines, but the same shape and coat, so they are not a strongly different form.
   - Infants have a pale face and a white tail tuft, but cling to their mothers rather than walking as separate members.
   - No extra forms.
5. **Body plan** (refs 01 sitting front three-quarter, 02 side in a fig tree, 04 sitting front):
   - knuckle-walks with long arms, so the shoulders sit above the hips;
   - short bent legs and grasping feet;
   - head with a heavy brow ridge, deep-set eyes and a protruding muzzle with a long upper lip;
   - big ears standing out.
   - **Face (mammal faces)**:
     - eyes in deep sockets under the brow, about one eye-width apart;
     - nostrils on a flat nose;
     - the mouth line spans the wide muzzle;
     - the ears stand level with the eyes and are large and round.
6. **Surface**: coarse black hair, sparse on the chest; bare face, ears, hands and feet.
7. **Colour** (known):
   - coat black;
   - face tan-brown to dark grey, darkening with age, darker around the eyes;
   - ears flesh to brown;
   - eyes brown.
8. **Movement**: quadrupedal knuckle-walking; climbs; lives in groups. mapStyle fits.
9. **Ecology**: omnivore, mostly fruit, and it hunts monkeys. Uses tools.
10. **References** (Commons, scratch refs):
    - 02: side, in a fig tree;
    - 01: sitting, three-quarter;
    - 04: sitting, front;
    - 03: mother with infant;
    - 05-08: other.
    - No clean knuckle-walking side photo in the set; noted.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (11,406 tris): the body plan, posture and head structure were right. The face failed the face check: linear SKIN (0.80,0.62,0.52) displayed as a pale pink mask, and the eyes were sunk to thin slits.
- **r2** (11,406 tris):
  - SKIN (0.36,0.25,0.19), SKIN_DARK (0.13,0.09,0.07), with the brow and eye area 0.6 dark;
  - eyes 0.019 × 0.013 × 0.016, sunk less (0.002);
  - FUR_SHEEN 0.15 → 0.08 so the coat reads black.
- Unverified in-game.

## Re-audit 2026-12-28 (face)
- New refs (iNaturalist, captive allowed, research/any grade): obs 106972358 (face three-quarter), 148628537 (face
  head-on), 232791533 (knuckle-walking front), 112823136 (walking side/rear).
- Before: face fused with the body at voxel 0.0115 - a flat round brown disc, eyes as raised bumps (lids) instead of
  sunk under the brow, big black nostril blobs, a smiling mouth groove; face 0-1.
- Fix: the face is built and fused on its own (build_head, voxel 0.0045, ~4.2k tris; body 11000 -> 8500 with only a
  cranium inside the head): continuous brow shelf, cheekbones round the sockets, nose bridge, short flat nose high on
  a protruding muzzle with a long upper lip, chin, cheek hair fringe, ears 0.050 tall; eyeballs set back in the
  sockets with amber iris and dark sclera; small nostrils; straight mouth line; face paint dark grey-brown
  (0.20,0.16,0.135) with paler muzzle and dark sockets. body_parts(head=) and paint(face=) are new opt-in params;
  nh_ape_variants keeps the old behaviour.
- Left: side profile still a little lumpy (cheek/ear masses); body coat blobby. 11406 -> 13818 tris.
