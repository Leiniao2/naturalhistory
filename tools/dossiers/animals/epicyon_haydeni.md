# Epicyon haydeni (Epicyon)

## 1. Identity
- Epicyon haydeni Leidy 1858; Canidae, Borophaginae ("bone-crushing dogs"). Largest canid known.
- A heavy, deep-chested, wolf-shaped dog with a big, lion-/hyena-like head. Closest living look-alikes:
  grey wolf (body), spotted hyena (head, bone-cracking build).

## 2. Age
- PBDB (taxa/single, E. haydeni): fea 16.3 / lla 4.7 Ma (Burdigalian-Zanclean range of occurrences);
  Wikipedia: genus Clarendonian-Hemphillian 12-5 Ma, E. haydeni 10-5 Ma. Game: Neogene-Neogene. OK.

## 3. Size
- Shoulder height ~90 cm (Wikipedia); total length ~2.4 m incl. tail (Wikipedia; Guinness 2024 "eight-foot");
  mass ~100-125 kg typical, largest ~170 kg (Wang, Tedford & Taylor 1999 via Wikipedia).
- Head-body ~1.6-1.8 m. sizeCm 170 (head-body scale, compare wolf 150, dire wolf 170) is acceptable; not changed.

## 4. Sexes and life stages
- No known dimorphism in the fossils; a generic adult is modelled.

## 5. Body plan and proportions (restoration side view + LACM 7756 mount)
- Nose-to-rump : shoulder height ~1.9 (restoration), wolf ~1.6; model ~1.7 (compromise; less cursorial than a wolf).
- Belly clearance ~0.45 of shoulder height (restoration); model ~0.44 (builder mapHip 0.44).
- Head ~0.20 of nose-to-rump; skull deep, domed forehead, broad zygomata, short deep muzzle (E. saevus UFPH 835
  skull; LACM mount skull). Model head axis 0.37 with depth scale 1.22: depth at cheeks ~0.6 L, muzzle ~0.38 L.
- Back nearly level, withers slightly higher; thick neck holding head at about shoulder level, muzzle slightly down.
- Digitigrade, 4 functional toes per foot, blunt claws; legs moderately long and robust.
- Ears: smallish, rounded-triangular, upright (restoration; inferred). Tail medium (~0.3 body), bushy (inferred).
- Eyes mid-side, forward of the cheek, under the brow.

- Face (2026-12-14 face rework). Photos: restoration side head (Commons Epicyon_haydeni_3.jpg), spotted hyena
  front portrait (Commons Tuepfelhyaene_Crocuta_crocuta_Leipzig_2013_2.jpg), grey/red wolf profile (Commons
  Wolf_Standing_Tall_41830604430), wolf front (Commons Front_view_of_a_resting_Canis_lupus), Borophagus and
  E. saevus skulls. Old face scored 1: bulbous seal/bull-terrier muzzle with no stop, tiny recessed nose, thick
  spike ears, narrow-topped pear-shaped head from the front. New head (custom superellipse lofts in the script):
  domed forehead dropping in a short stop at t~0.55, eyes at the stop (t 0.585, r 0.023) with a dark almond rim,
  straight muzzle tapering in side view to a wide black nose pad (half-width 0.035, ~0.6 of muzzle width) with
  nostrils, rounded-box muzzle section, upper lip overhanging a narrower lower jaw with a receding chin, zygomatic /
  masseter bulge as the widest point (~0.31 m) below the ears, cupped rounded-triangle ears (0.10 m, cream inside)
  set on the top-back corners, cream lower face from below the eye, dark lip line, canine tips over the lower lip.
  Front and side now score 2. Inferred: ear size/shape and facial colour (follow the restoration).

## 6. Surface
- Fur (inferred), short to medium; shaggy displacement + skin normal map. No geometry-level folds needed.

## 7. Colour (inferred, follows the Commons restoration)
- Tawny-brown body with a greyish wash over neck, shoulders and back; cream cheeks, lips, throat and belly;
  dark grey-brown lower legs; black nose.

## 8. Posture and movement
- Walk/trot; mount posed galloping. Map: Ground, mapLegs 2 (pairs), mapHip 0.44 (matches model belly 0.44). OK.
- Social status uncertain (pack hunting vs solitary-social); colonySize 2 fine.

## 9. Physiology and ecology
- Hypercarnivore/bone-cracker (coprolites full of bone); hunted/scavenged horses, camels. Plains/savanna of North
  America (Florida to California, north to Alberta).

## 10. References
- Side (life): https://commons.wikimedia.org/wiki/File:Epicyon_haydeni_3.jpg and File:Epicyon_haydeni.jpg (same
  artist, mirror poses) - side profile, best reference.
- Skeleton side: https://commons.wikimedia.org/wiki/File:Epicyon_haydeni_skeleton_(white_background).jpg (LACM mount).
- Skeleton three-quarter: File:Epicyon_haydeni_skeleton.jpg, File:Epicyon_haydeni_NHMLA.jpg, File:Epicyon_haydeni_LACM.jpg.
- Skull: File:Epicyon_saevus_FLMNH.jpg (lateral), File:Epicyon_haydeni_lower_jaw_right_side_NHMLA.jpg / _top_ (dorsal jaw).
- Second life restoration source (not downloadable): Roman Uchytel / SPL stock images (side, running).
- Front: no Epicyon front view found (Commons + web search); used spotted hyena front photo
  File:Crocuta_crocuta_-_front.jpg as analog (broad head about as wide as the chest).
- Top: no top view found (Commons searches rate-limited / no hits, web search); inferred from skeleton width and wolf/hyena.
- Wikipedia: https://en.wikipedia.org/wiki/Epicyon ; Florida Museum species page; PBDB.

## 11. Data problems
- None clear-cut. Description ("largest dog", ~170 kg, bone-crushing borophagine, horses/camels) is consistent.

## Body rework 2026-12-28 (model-iterate)
Refs re-fetched (Commons thumbnails): Epicyon_haydeni_3 (side restoration), Epicyon_haydeni_skeleton (white
background, side), Epicyon_saevus_FLMNH (skull lateral), Crocuta_crocuta_-_front (front analog).
The head (SKULL/JAW lofts, ears, nose, canines) was already good and is kept. The body was nh_neo_quad's generic
sausage trunk with columnar legs and a separate tube neck (silhouette 1, anatomy 1). Now on the canid kit from
canis_lupus.py (install(P)), scaled to a 0.91 m withers: deep keeled chest (floor 0.45 of the withers, as on the
restoration; was ~0.5 and slab-sided), waist tuck-up, withers a little above the croup, trunk 25% wider than a
wolf's; thick digitigrade limbs (radii x1.35 wolf) with shoulder/triceps, olecranon, carpus, short metapodials
(carpus 0.13 m, hock 0.20 m), toed paws with claws, broad ham and gaskin; thick neck carrying the head at about
shoulder level; medium bushy tail held out and down. Brow tufts disabled (not in the restoration).
LOD0 13854 -> ~12.3k tris. mapHip 0.44 unchanged. Unverified in-game.
