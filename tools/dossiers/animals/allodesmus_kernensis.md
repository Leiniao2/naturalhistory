# Allodesmus kernensis - dossier

## 1. Identity
- *Allodesmus kernensis* Kellogg 1922 (incl. "A. gracilis"), Desmatophocidae, Pinnipedia (Carnivora).
- A large, sea-lion-like Miocene pinniped from the Sharktooth Hill Bonebed (Kern County, California).
- Closest living look-alike: Steller / California sea lion (otariids); skull with elephant-seal-like prenarial shelf.

## 2. Age
- Sharktooth Hill Bonebed, Round Mountain Silt: Middle Miocene (Langhian, ~15.9-15.2 Ma).
- Genus in PBDB: Chattian-Messinian (27.3-5.3 Ma, broad because of poorly dated referred material); Japanese species ~16-12 Ma.
- Game: firstAge/lastAge Neogene/Neogene - correct.

## 3. Size
- Wikipedia: ~2.4 m, ~360 kg.
- Boessenecker (Coastal Paleo blog, 2014, "the best known fossil pinniped" parts 1-3): Sharktooth Hill specimens up to 3.35 m;
  largest A. kernensis/gracilis specimen LACM 9723 ~3.8 m (estimate); A. packardi 2.2 m, A. sadoensis 2.1 m.
- Game sizeCm 250: OK for an average adult (Wikipedia figure); large bulls were bigger (open question, not changed).

## 4. Sexes and life stages
- Strongly dimorphic (males much larger, big canines, harem-defending, periodic fasting per growth layers).
  Modelled: adult, generic sea-lion-like proportions (no proboscis; Mitchell 1966 proposed a short proboscis, Berta & Adam 2001 doubted it).

## 5. Body plan and proportions (LACM mount side/oblique, NSM Tokyo mount side, Fukui mount front-quarter, skeleton on white)
- Standard length : max body depth ~ 4.3-4.5 (sea lion-like spindle); model 1.5 : 0.35 = 4.3.
- Skull long and low, elongate narrow rostrum, ENORMOUS orbits; head ~0.16 of standard length (model 0.24/1.5 = 0.16).
- Neck long (cervicals in all three mounts ~= skull length); model neck taper -0.56..-0.32.
- Fore-limb long, otariid-like, long manus digits -> broad long fore-flipper (~0.28-0.35 SL). Model span ~0.46 incl. root, chord 0.17.
- Hind limb long, otariid-like ankle (could rotate forward on land), long pes -> fan-shaped hind flipper ~0.25 SL. Model ~0.42 from hip, toe lobes.
- Tail a short stub. Ears: unknown, inferred tiny pinnae/stubs.
- Swimming: debated hind- (Berta & Adam 2001) vs fore-limb-dominated (Bebej 2009: closest to otariids). Model in otariid "flying" pose.

## 6. Surface
- Probably short fur or sparse hair with thick blubber (inferred, Mitchell 1966). Smooth skin, normal-map only ("skin").

## 7. Colour (inferred from sea lions)
- Dark brown back, warmer brown flanks, tan belly; flippers near-black; dark muzzle; black eyes.

## 8. Posture and movement
- Swims with fore-flipper strokes, hind flippers trailing as rudder; hauled out in groups on beaches (bonebed abundance).
- Game: mapStyle Swim, colonySize 2 - OK.

## 9. Physiology / ecology
- Fish and cephalopods; large eyes suggest deep or dim-light diving. Bulbous, simple cheek teeth.

## 10. References
- refs_main/05 "Skeleton of Allodesmus (white background)" (Commons) - side/oblique skeleton (best side view).
- refs_main/02 "Allodesmus gracilis LACM" (Commons) - three-quarter from above, mount with flipper outlines in mesh.
- refs_nsm DSC06931/06932 (NSM Tokyo, Commons) - side of mount, skull lateral.
- refs_nsm "Fukui Prefectural Dinosaur Museum 20210504 32" (Commons) - front-quarter mount, second angle.
- refs_main/01 "Allodesmus.JPG" - skull lateral (long rostrum, big orbit).
- Living analog: Commons Zalophus californianus underwater photos (side: Guadalupe Island 14917375665, La Paz DD 54;
  head-on: "Sea Lion 1 1.jpg"; near-dorsal: 96596511).
- No top/dorsal view of Allodesmus found (Commons search "Allodesmus", Coastal Paleo blog, SDNHM field guide);
  inferred from LACM oblique-from-above mount + sea lion dorsal photo.
- https://en.wikipedia.org/wiki/Allodesmus ; https://coastalpaleo.blogspot.com/2014/06/the-best-known-fossil-pinniped-part-3.html ;
  https://coastalpaleo.blogspot.com/2014/05/the-best-known-fossil-pinniped-part-1.html ;
  https://paleobiodb.org/data1.2/taxa/single.json?name=Allodesmus&show=app

## 11. Data problems
- sizeCm 250 / description "males reaching about 2.5 m": matches Wikipedia (2.4 m) but Boessenecker reports Sharktooth Hill
  specimens up to 3.35 m. Disputed (species lumping, dimorphism) - left unchanged, flagged to user.
- Otherwise none.

## Model log
- 2026-12-13: rebuilt from tube/ellipsoid primitives (short muzzle, faceted trunk, stick hind flippers, narrow fore-flippers)
  to a lofted egg-section body (36 sides) with long low rostrum, big eyes, longer neck, NACA-section tapered fore-flippers
  with rounded tips, fan-shaped hind flippers with toe lobes. 10312 -> 10660 tris.

## Face
- References: front = Steller sea lion face (Commons "The face of a Steller sea lion"), side = California sea lion underwater
  (La Paz DD 54); skull lateral LACM/NSM Allodesmus (long low rostrum, huge orbit), A. uraiporensis holotype skull.
- 2026-12-14 face rework (6 rounds): old head had goggle eyes on 0.04-radius sockets with a flat lid hood, cone ear
  stubs, a ball nose and a weasel-like straight profile. Now: sea-lion head lofted with face relief (stop and domed
  forehead, brow ridge, eye sockets, swollen whisker pads, cheek/zygoma, chin, nostril dents), a large all-dark glossy
  eye (r 0.023 = ~9% head length) sunk in its socket looking forward-out, rolled otariid ear pinnae pointing back,
  nose pad with ray-cast nostril slits, curved mouth line, 3x5 long whiskers per side. Fused at voxel 0.0052
  (was 0.0075) with the decimation sparing the head (vertex group). Body unchanged. 10660 -> 19072 tris.

## Re-audit 2026-12-28 (b20, 1 round)
- Refs: Wikipedia media list (LACM A. gracilis mount three-quarter from above; Allodesmus skull lateral; NSM mount
  side) + iNaturalist Mirounga angustirostris for skin/face tone. Proportions (SL : depth 4.3, head 0.16 SL, long
  otariid fore-flippers, trailing fan hind flippers) still match the mounts.
- Only change: rostrum narrowed to match the long, narrow skull (muzzle half-width 0.043-0.049 -> 0.038-0.044,
  slightly lower bridge), so the head-on face is less round-ball. 19072 tris unchanged. Face soft tissue inferred from
  sea lions (proboscis doubtful, not modelled). Unverified in-game.
