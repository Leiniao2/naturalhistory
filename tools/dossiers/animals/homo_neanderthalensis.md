# Homo neanderthalensis (Neanderthal), models HomoNeanderthalensis (male) + HomoNeanderthalensisFemale

1. **Identity**: Hominidae, Homo; sister lineage of H. sapiens. Look-alikes: H. heidelbergensis, H. sapiens.
2. **Age**: ~430 ka (Sima de los Huesos proto-Neanderthals) to ~40 ka (Higham et al. 2014). Game: Quaternary OK.
3. **Size**: males ~165 cm, 65-80 kg; females ~155 cm, 55-65 kg (Helmuth 1998; Froehle & Churchill 2009). sizeCm 165 OK.
4. **Sexes / stages**: moderate dimorphism (females ~7 % shorter, lighter build, smaller brow ridge); main model = male, femaleModel = female (stature x0.93, bulk x0.88, wider hips, brow x0.7, no beard, longer hair). Children (refs_head/03-04) not a form.
5. **Body plan** (refs/04 Mr N NHM Vienna face-front, refs/01-02 Vienna full figure, refs/06 standing, refs2/01 Mettmann, refs2/05-06 skulls): barrel chest, broad shoulders, short forearms and shins, robust muscular limbs; long low skull with an occipital bun, double-arched brow ridge, big projecting midface and broad nose, no chin, large eye orbits.
6. **Surface**: skin and hair; hair colour partly red/light (MC1R variant, Lalueza-Fox et al. 2007) - inferred.
7. **Colour**: light to medium skin (ancient DNA suggests variable, often pale), brown to reddish hair; inferred.
8. **Posture/movement**: fully upright walker. mapHip 0.49 OK.
9. **Ecology**: hunter of large game, Mousterian tools, fire.
10. **References** (Commons): refs/04 Homo sapiens neanderthalensis Mr N (face, three-quarter, best); refs/01-02 NHM Vienna 2021 (full figure front/side); refs/06 stand; refs/08 Neanderthal woman reconstruction; refs_head/01-02 woman model; refs2/05 Forbes Quarry skull; refs2/06 Neanderthal 1 skullcap.
11. **Data**: added femaleModel.

Model review 2026-12-17 (w_vert2), 5 rounds (shared builder nh_neo_hominin, new opt-in `human_face` path): ape snout head -> human face with no chin, projecting midface, broad nose, double brow, sunk eyes with sclera/iris/lids, occipital bun, painted hairline, beard; muscled deltoids/pectorals/buttocks; new female form. 25200 -> 24520 tris each. Left: body still a mannequin of tubes with mitten hands and blob feet; long hair barely visible; face crude (score 1-2). Unverified in-game.

## Body review 2026-12-17 (w_vert3), 10 rounds (with homo_sapiens, same builder path)
References (Commons): w_vert2 refs/04 "Mr N", Neanderthal Museum Mettmann (front-quarter, upper body), refs/01-02 Natural History Museum Vienna (front, crouching full body), w_vert3 refs/nea_nhm/01 "Neanderthal man reconstruction, Natural History Museum London" (Kennis, face three-quarter), refs/07 Silesian Zoo figures (full body). No strict side photo; side proportions from the skeleton literature: brachial index ~0.72-0.74 vs sapiens ~0.78, crural ~0.78-0.80 vs ~0.85, barrel chest, wide pelvis.
Changes: the new `human_body` path with forearm 0.71, shin 0.88, wider shoulders (0.16), hips (0.125) and a deeper barrel chest (chest 0.12 -> trunk depth x1.2), bulk 1.3 -> 1.15 (it made box shoulders in the new body), head 0.078 -> 0.067 (head height was 0.16 S). Reddish locks, full beard; female: breasts, long hair, no beard.
Data: mapHip 0.49 -> 0.46 (the hip joint is at 0.46 of the height in the model, short legs).
Tris 22013 (female 22018). Scores: proportions 2, silhouette 2 (stocky, short limbs read against sapiens), anatomy 2, face 1-2 (brow, big nose, midface, no chin read; eyes crude), posture 2, surface 1, colour 2. Unverified in-game.

## Re-audit 2026-12-28 (face rework)
- Refs: Neanderthal Museum "Homo sapiens neanderthalensis - Jäger" reconstruction (three-quarter face, long hair,
  full beard), Brno "Neanderthal Mother" diorama (side profile, long hair), AMNH Neanderthal skeleton (front body);
  Wikipedia "Neanderthal" article images.
- Changed: uses homo_sapiens.py's modelled metaball head with this Spec (brow .8 -> heavy double-arched torus over each
  orbit, midface 1 -> nose and cheeks 1.2 cm forward, nose 1.35 -> broad projecting nose, vault .65 -> long low skull
  with a sloping forehead, chin 0 -> receding, beard 1), fitted hair cap with the long locks; eyes set in sockets under
  the brow. All four models re-exported (walker, female, and both seated knapping Rest poses; the posed head follows
  head_rot). Body budget 6500 -> 5000, hands/feet 4000 -> 3400: LOD0 22013 -> 22400 (F 22394, Rest 22553, FRest 22560).
- Left: shared-builder body crudeness (boxy torso, shoulder posts) as for H. sapiens.
