# Basilosaurus cetoides

## 1. Identity
- Basilosaurus cetoides (Owen 1839), "king lizard"; Basilosauridae, Archaeoceti (early whales).
  A huge, elongate, fully marine predatory whale. Look-alikes: B. isis (Egypt), Dorudon (shorter,
  dolphin-shaped); living: none close (toothed whales for skin/colour).

## 2. Age
- Late Eocene, Bartonian-Priabonian, ~41.3-33.9 Ma (Wikipedia). Game Paleogene-Paleogene: OK.

## 3. Size
- B. cetoides 17-20 m, B. isis 15-18 m (Wikipedia; U. Michigan Museum of Paleontology "15-18 m").
  Mass up to ~15 t (2025 estimate, Wikipedia). Skull ~1.5 m. Game sizeCm 1700: OK.

## 4. Sexes and life stages
- Unknown dimorphism. Model: adult.

## 5. Body plan and proportions (Gidley 1913 skeletal; B. isis mounts; life restorations)
- 70 vertebrae: 7 cervical, 18 thoracic, 20 lumbar+sacral, 25 caudal; thoracic to anterior caudal
  centra elongated -> anguilliform (eel-like) body (Wikipedia; UMMP "snake or eel-like body").
- Head ~0.085 of length; long, narrow rostrum with large triangular shearing cheek teeth and
  conical front teeth; eye mid-side above the back of the tooth row.
- Trunk deepest at the thorax (~0.2-0.3 back), depth ~0.08-0.09 of length, then a very long,
  slowly tapering lumbar-caudal region; tail stock narrow.
- Small paddle-like pectoral flippers (elbow still flexible); tiny hind limbs ~35 cm on a 16 m
  B. isis (~0.02 of length) near the start of the tail; probably a small fluke.
- No dorsal fin evidence (none modelled).
- **Face landmarks (2026-12-14):** Face (B. isis/cetoides skulls; restorations): long toothed rostrum; nares about a third back on top; eyes high on the side behind the rostrum under a broad supraorbital shelf, just above the end of the gape; deep lower jaw; no external ears.

## 6. Surface
- Smooth whale skin (inferred). Geometry: body, jaw, teeth, flippers, hind limbs, fluke.

## 7. Colour
- Unknown: dark grey above, pale belly (countershading inferred from whales).

## 8. Posture and movement
- Swam by undulating the long body (anguilliform), fluke aiding vertical motion. mapStyle Swim,
  mapUndulate true: OK.

## 9. Physiology and ecology
- Apex predator; stomach contents fish and sharks; bite marks on juvenile Dorudon skulls.

## 10. References
- refs_rec/01 Basilosaurus_cetoides_recon (side life restoration; best side profile)
- refs_skel/02 Gidley 1913 skeleton reconstruction (skeleton lateral)
- refs/01 Basilosaurus_cetoides.png (side restoration, second artist)
- refs_isis/04 Basilosaurid sizes chart (side, size vs human)
- refs_isis/01 Nantes B. isis mount (skeleton, anterior three-quarter: shows narrow skull, deep
  thorax); refs_skel/04 museum mount (oblique)
- refs_isis/02 B. isis and cetoides skulls compared (skull lateral)
- No top view and no head-on photo found: width inferred from mounts (ribcage narrower than
  deep, flat ~0.85).
- https://en.wikipedia.org/wiki/Basilosaurus
- https://prod.lsa.umich.edu/paleontology/resources/beyond-exhibits/basilosaurus-isis.html

## 11. Data problems
- None found (size, age, habitat, map fields, description agree).

## Model log
- 2026-12-12: smooth profile, 32 sides x 100 rings (nh_pal_whale opt-ins), head 0.075 -> 0.085
  with a narrower rostrum, thorax deepest at 0.3 (height/length 0.077 -> 0.084), 8 larger teeth.
  Verdict improved, 2 rounds.

- 2026-12-14 face rework (tools/blender/nh_face_post.py via the species script): eyes raised under a supraorbital shelf with lids, forehead/rostrum/jaw sculpt, dorsal slit nostrils, long lip line.

## 2026-12-28 re-audit (batch 23), 2 rounds
- Refs (Commons via en/de Wikipedia media lists): Basilosaurus_SIZE_01.png (side silhouettes, B. cetoides and B. isis), Basilosaurus
  cetoides.png (life restoration, three-quarter from below), B. cetoides skeleton mount (Datei_Basilosaurus_cetoides_skeleton.JPG,
  side/three-quarter), B. isis mount (Nantes, front three-quarter), B. isis / cetoides skulls compared and B. isis muscle figure
  (skull lateral, dorsal); Knight's 1901 painting. No top view of a body: inferred from the mounts.
- Old: a comb of 8 equal fangs per side hanging outside the lip, 16 cm teeth (tooth_len 0.024 of 2.6 = 0.9 % of length), an eye of
  r 0.011 (~14 cm across at 17 m), hammered "skin" bake on an archaeocete. Body profile already matched (depth 0.084 of length).
- New: species-local heterodont_teeth() (also used by dorudon_atrox.py etc.): 3 slender spaced procumbent front teeth then 5
  broad-based triangular cheek teeth growing toward the back, upper and lower interlocking (skulls), size 0.016; eye r 0.011 -> 0.0075;
  quality.json detail skin -> none (smooth whale skin). 18587 -> 19007 tris. Left: flippers painted belly-pale by nh_pal_whale.
