# Rattus norvegicus (brown rat), model BrownRat

1. **Identity**: Muridae; the common brown / Norway rat. Look-alike: black rat (slimmer, bigger ears, longer tail).
2. **Age**: Rattus norvegicus known from the Late Pleistocene of N China; spread worldwide in historic times. Game: Quaternary-present. OK.
3. **Size**: head-body 20-28 cm, tail 18-25 cm (shorter than head-body), 250-500 g (Wikipedia, ADW). sizeCm 40 (incl. part of tail) OK.
4. **Sexes / stages**: males larger, same look. Pups naked/pink only in the nest (not seen on the map). No form needed.
5. **Body plan** (refs2/01 side-three-quarter; refs2/04 climbing, side/back): heavy body, length:height ~4.5:1 walking, blunt muzzle, small eyes, small furry ears (~1/6 head length, much smaller than black rat), scaly tail thick at base, plantigrade long hind feet, 4 fingers + 5 toes.
6. **Surface**: coarse fur (normal map), ringed tail scales.
7. **Colour** (refs2/01, 04): grizzled brown back with dark guard hairs, greyer flanks, pale grey belly; ears grey-brown with pinkish inner; feet and tail pinkish-grey. Known.
8. **Posture/movement**: quadrupedal scurry, back arched; colonial. mapStyle Ground, mapHip 0.3 OK.
9. **Ecology**: omnivore, burrows, commensal with people.
10. **References** (Commons): refs2/01 Brown Rat at a fence (side/three-quarter); refs2/04 Brown Rat climbing (side/back, second photographer is same series); refs2/02 rat in a hawk's talons (useless). The scientific-name search returned nothing (Commons busy); no front or top photo found, inferred from body width.
11. **Data**: none wrong.

Model review 2026-12-17 (w_vert2), 2 rounds: coat rendered pale beige-grey -> grizzled brown (FUR 0.42/0.34/0.25 -> 0.27/0.19/0.12, belly darker grey), ears smaller (0.019 -> 0.016) and grey-brown instead of big pink discs. Geometry otherwise unchanged; 6324 tris. Unverified in-game.

Round 2026-12-28 (batch re-audit, 4 rounds). Refs: iNaturalist research-grade photos (b21 scratch refs/rat_inat):
obs 109501963 (walking on snow, side: best side profile), 140083510 (front face), 106878608 (side face on a branch),
35935742 (front 3/4), 19196174. Measured on obs 109501963: nose-rump / height ~2.4, belly ~0.2 of height off the
ground, ears ~1/3 head height, large bulging eyes.
- Bug: at voxel 0.0145 the 1-2 cm legs were thinner than a voxel and vanished, so the hands/feet and toes floated
  under a legless body: fused at voxel 0.0065 (decimated to ~7k), legs now visible.
- Body stretched up 15% (ZK): nose-rump / height 2.9 -> 2.5, belly clearance ~0.2.
- Eyes larger (r 0.0085 -> 0.0105), ears larger (0.016 -> 0.0185) and pinker, cheeks narrower (pointed face),
  coat a little lighter/greyer, roughness 0.6 -> 0.8.
- LOD0 6324 -> 9604 tris. sizeCm 40 = nose to tail tip: head-body ~21.5 cm, tail ~18.5 cm at that size (OK).
