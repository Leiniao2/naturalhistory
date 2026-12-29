# Antilocapra americana (pronghorn), models AntilocapraAmericana (buck) + AntilocapraAmericanaFemale

1. **Identity**: Antilocapridae, sole survivor; fastest runner of the Americas. Look-alikes: gazelles, saiga (unrelated).
2. **Age**: Antilocapra from the Pleistocene (~1.8 Ma, PBDB); antilocaprids from the Miocene. Game: Quaternary-present OK.
3. **Size**: head-body 1.3-1.5 m, shoulder 81-104 cm, 40-65 kg (bucks), does ~10 % smaller (ADW). sizeCm 140 OK.
4. **Sexes / stages**: bucks: tall black forked horn sheaths (to ~25 cm, longer than the ears), lyre-shaped with tips hooked back/in and a forward prong; black face mask and black cheek patch below the ear. Does: horns short spikes (< ear length, often absent), no prong, no black cheek patch, brown face. Main model = buck, femaleModel = doe. Fawns are greyish and plain (refs/06-07) but share the body plan; not modelled as a form (would be a third model; noted).
5. **Body plan** (refs/01-02 buck front-quarter, refs/04 doe front-quarter, refs/05 buck side walking, refs/03 skull): slender, deep chest, long thin legs, no dewclaws, medium neck, large eyes set high, pointed ears, short tail.
6. **Surface**: short coarse hollow hair.
7. **Colour**: cinnamon-tan back; white lower flanks, belly, big rump disc, two throat bands, white cheeks; black/dark mask on bucks. Known.
8. **Posture/movement**: trot/gallop to 88 km/h; herds. mapStyle Ground, mapGait Run, mapHip 0.5 OK.
9. **Ecology**: grassland/sagebrush browser and grazer.
10. **References** (Commons): refs/02 buck (three-quarter front, best for horns); refs/01 buck (front-quarter); refs/05 Wyoming female (front-quarter, doe horns); refs/04 (side walking); refs/06 adult male and female YNP; refs/07-08 fawns; refs/03 skull. No top view; width from front photos.
11. **Data**: added femaleModel.

Model review 2026-12-17 (w_vert2), 2 rounds: buck horns swept back like a gazelle's with prongs floating beside them -> erect horns hooking back only at the top (bend 1.0 -> 0.55 back), prongs moved onto the horn front; new doe (--female) with 7 cm spikes and a brown mask. Left: horns from the front run parallel (real lyre spreads then hooks in), no black cheek patch, fawn form not modelled. Unverified in-game.

## Round 2026-12-28 (batch re-audit, 8 rounds)
Refs: iNaturalist research-grade photos (b21 scratch refs/pronghorn_inat): obs 18386792 (buck side, best
side profile), 51024796 (buck side), 7902613 (buck front-quarter), 349434636 (buck front face), 29226829
(buck side face), 219883900 (doe side). Measured on obs 18386792: body (chest-rump) / shoulder ~0.83,
belly clearance / shoulder ~0.56, body depth / shoulder ~0.44, ear tips ~1.34 x shoulder.
Old model: lumpy post legs (builder legs plus a second set of tubes and knobs), long tubular trunk
(0.91 of shoulder), horns thin straight spikes with the prong floating behind/beside them, white only a thin
band on the flank, 30.4k tris.
Changes (antilocapra_americana.py only; the shared nh_neo_quad untouched, its leg_front/leg_hind/set_eye
replaced at run time inside this script):
- New slim runner's legs: arm and thigh masses inside the body line, forearm/gaskin tapering into flat knee
  and pointed hock, thin cannons (r 0.018 vs forearm 0.040), fetlock, short pastern, small black hoof.
- Body: length 0.66 -> 0.58, girth (0.155, 0.215) -> (0.165, 0.232), leg_f/leg_h 0.62/0.65 -> 0.60/0.63:
  chest-rump / shoulder ~0.84, depth / shoulder ~0.44; rib-cage fill so the barrel is widest mid-body from above.
- Neck angle 52 -> 42 deg, thicker neck base; head wider (head_r 0.07 -> 0.08, snout 0.034 -> 0.040).
- Horns drawn as explicit curves rooted on the skull roof above the eyes, in front of the ears: nearly upright
  for 2/3, diverging to the ear spacing, top hooked back and in; flattened sideways; broad forward prong ~35% up.
- White flank raised to ~half the flank depth, bigger rump disc, wider throat bands; darker black-brown mask
  stripe; big near-black eyes in a dark ring; ears 0.13 -> 0.155.
- LOD0 30384 -> 17384 tris (max_tris 6000 x builder factor). Doe rebuilt with the same body/legs (17072 tris).
Left: ears are narrower and more upright than the photos' broad, outward-angled ears (builder ear shape);
eyes still slightly goggle-like. Height (horn tips) 1.50 vs nose-tail length 1.29 in this head-up pose: the
game sizes by the height, so at sizeCm 140 the shoulder is ~99 cm (real 81-104) and body ~120 cm (real 130-150).
