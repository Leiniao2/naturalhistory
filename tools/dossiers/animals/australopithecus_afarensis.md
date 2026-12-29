# Australopithecus afarensis (Lucy's species)

## 1. Identity
- *Australopithecus afarensis* Johanson, White & Coppens 1978; Hominini. Small, small-brained, habitually bipedal hominin of East Africa; best known from "Lucy" (AL 288-1, Hadar, Ethiopia, 1974), "Selam" (DIK-1-1) and the Laetoli footprints.
- Closest living look-alike: a chimpanzee/bonobo head and fur on a short-legged, upright, wide-hipped body.

## 2. Age
- 3.9-2.9 Ma (Zanclean-Piacenzian, Pliocene) per Wikipedia / PBDB. Game: firstAge Neogene, lastAge Neogene: correct.

## 3. Size
- Lucy (presumed female): ~105-110 cm, 25-37 kg. Males ~150 cm (Kadanuumuu KSD-VP-1/1 est. up to ~165 cm), ~42-45 kg (Wikipedia; McHenry 1992).
- sizeCm 120 = a mid value between female and male stature: kept.

## 4. Sexes and life stages
- Strong size dimorphism (males ~1.4x female height, ~1.5x mass); males with larger canines and sometimes a small sagittal crest. Modelled: a generic adult (Lucy-like proportions, no sex features), as most museum restorations are female (Lucy).

## 5. Body plan and proportions (Lucy skeleton casts, Prague / Senckenberg / Mexico City restorations)
- Hip-joint height / stature ~0.45-0.48 (short legs: femur ~28 cm at ~1.07 m). Model 0.47 (mapHip 0.47).
- Arms long: humerofemoral index ~85 (human ~72, chimp ~100); fingertips reach just above the knee. Model: fingertips at ~0.30 of height (knee ~0.27).
- Trunk: bell/funnel-shaped rib cage, narrow high shoulders sloping steeply into a short neck; very broad, flaring platypelloid pelvis (Lucy biiliac ~27 cm at ~1.07 m, ~0.25 of stature) wider than the shoulders; rounded pot belly.
- Head: large relative to body in restorations; small low cranium (~380-550 cc), strongly prognathic lower face, no chin, light brow ridge, broad flat nose, flaring cheekbones, small ears. Head carried forward on a short neck.
- Legs: valgus knee (bicondylar angle, knees close together), heavy thighs; feet human-like, arched, big toe adducted (in line).
- Hands: long, curved fingers (climbing).

## 6. Surface
- Hair over body (reconstruction choice; all major restorations show dark shaggy fur), bare face, ears, palms/fingers, feet. Fur is shag noise + normal map ("skin" detail); no geometry fur.

## 7. Colour (inferred, from restorations)
- Hair dark brown-black; face/hands/feet skin medium tan-brown, lighter than hair; lips darker; iris dark brown.

## 8. Posture and movement
- Obligate terrestrial biped with some arboreal ability; short stride, walking speed ~0.4-1.0 m/s (Laetoli). Small groups. mapStyle Ground, mapLegs 1 (biped), mapHip 0.47, colonySize 3: all consistent.

## 9. Physiology and ecology
- Omnivore (C3/C4 plants, fruit, possibly termites/insects); wooded savanna / mosaic habitats.

## 10. References (viewpoints)
- Side (head/shoulders profile): https://commons.wikimedia.org/wiki/File:Australopithecus_afarensis_(%E2%80%9ELucy%22)_Rekonstruktion_mit_M%C3%A4dchen.jpg
- Front (full body, standing): https://commons.wikimedia.org/wiki/File:Australopithecus_afarensis_(%E2%80%9ELucy)_Rekonstruktion.jpg
- Three-quarter (full body): https://commons.wikimedia.org/wiki/File:20260307_%E2%80%9ELucy%E2%80%9C_(Australopithecus_afarensis)_Nationalmuseum_Prag_anagoria.jpg ; Lucy, Mexico City museum (Commons "Lucy Mexico.jpg")
- Side-ish pair: https://commons.wikimedia.org/wiki/File:Australopithicus_afarensis_couple.jpg (AMNH Laetoli pair)
- Skeleton mounts (front/three-quarter): Commons "Lucy Skeleton.jpg", "Cast of the skeleton of Lucy at MHNG", "Reconstruction of the fossil skeleton of Lucy"; skulls front: Commons "Australopithecus afarensis skull.jpg", "Australopithecus afarensis - Transparent Background.png"
- Selam model (juvenile, front): Commons "Selam (Australopithecus afarensis) model at California Academy of Sciences.jpg"
- Text: https://en.wikipedia.org/wiki/Australopithecus_afarensis
- No top view found (Commons searches "dorsal"/"from above" and general searches); top inferred from the skeleton: pelvis wider than shoulders, head forward of the chest.

## 11. Data problems
- None found. sizeCm 120, ages, mapHip 0.47, description (3.9-2.9 Ma, 1.1-1.5 m, Laetoli 3.7 Ma, brain ~1/3 of ours) all consistent.

## Face (face rework, 2026-12-14)
- References: front: Lucy forensic facial approximation by Cicero Moraes (Commons "Lucy - Australopithecus afarensis - forensic facial approximation.jpg") and the 3D head "Australopithecus afarensis.png" (Commons); side: Lucy reconstruction, Neanderthal Museum Mettmann (Commons "...Rekonstruktion mit Mädchen.jpg", profile); skulls: MGL 95215 cast (front, three-quarter), Senckenberg composite skull, minicast (front); closest living relative: chimpanzee female, Twycross Zoo (front). No strict lateral skull photo found (Commons rate-limited; Gurche/Smithsonian searches returned nothing usable).
- Landmarks followed: a small low braincase sloping back from a straight, rounded brow bar; deep, forward-facing eyes set about one eye-width apart under the brow; a flat, broad nasal bridge that runs into a flat, wide nose with flared alae and nostrils opening forward and down; a long, convex, prognathic upper lip, with the lips 1-2 cm ahead of the nose tip; a wide mouth with a thin upper lip and a fuller lower lip; no chin; cheekbones that flare wider than the braincase, with a temporal hollow behind the orbit; large oval ears tilted back, set at eye-to-nose level; bare brown face (lighter than the black-brown hair).
- Old head (union of voxel-fused balls): goggle bead eyes, a dog-like bulbous muzzle with no nose, no visible mouth, puffy ball cheeks, small disc ears. Face score 0.
- New head: a separate metaball surface (smoothly blended ellipsoids, with negative elements carving the eye sockets, the mouth slit, the nostrils and the ear bowls), 5200 tris, with its neck sinking into the body's neck. Head scale and height kept (stature 1.162 -> 1.151 m, mapHip 0.47). Body unchanged; the body budget went from 10500 to 7000 tris. Face score 2 (front and side). Residual: the cheeks are slightly fuller than in Moraes' face, and the eyes have no visible sclera.

## Re-audit 2026-12-28 (body refinement)
- Refs: Wikipedia article images - NHM Vienna life model (Modell 1 three-quarter, Modell 2 front), Lucy skeleton
  reconstruction; the dossier's earlier refs for the face.
- Found: the body fused at voxel .0055 and decimated to 7000 tris came out in large flat facets (a dark triangular
  slab over the hips in the quarter view); the arms ran down the flanks and fused into the wide hips like a cape;
  smooth plastic coat; near-black colour (restorations are tawny to dark reddish brown).
- Changed (species script; africanus/nh_hominin_aus override VOXEL, MAX_TRIS, HAIR and build, so they are
  unaffected): VOXEL .0055 -> .0075 and body MAX_TRIS 7000 -> 9000 (round sections, no facets); elbows 4 -> 8.2 cm
  and wrists a further 1.6 cm out so the arms hang clear of the iliac flare; HAIR (0.13,.085,.055) -> (0.17,.11,.068);
  normal map skin -> fur (shaggy hair). Head unchanged (face scored 2 in the 2026-12-14 rework).
  LOD0 13360 -> 15360 tris.
