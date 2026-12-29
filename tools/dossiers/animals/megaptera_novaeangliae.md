# Megaptera novaeangliae (humpback whale)

## 1. Identity
- Megaptera novaeangliae (Borowski 1781); Balaenopteridae (rorquals), Mysticeti. A stocky rorqual
  with very long flippers and knobbly head. Look-alikes: other rorquals (fin, sei, blue whales:
  slimmer, short flippers, no tubercles).

## 2. Age
- Genus from the Late Miocene (~7.5 Ma, Wikipedia taxobox); living. Game Quaternary-present:
  kept (living species placed as representatives; ages not changed).

## 3. Size
- Adults 14-17 m (Wikipedia; other sources 12-16 m), females 1-1.5 m longer; records 17.4 m
  (male) / 18.6 m (female, disputed whaling data). Mass up to ~40 t. Calves ~4.3 m.
- Game sizeCm 1400: OK (typical adult). Description "up to 16 m": within the range given by most
  sources; left as is.

## 4. Sexes and life stages
- Females slightly larger; otherwise alike. Model: adult, either sex.

## 5. Body plan and proportions
Measured on the Scammon (1872) side plate and two underwater side/three-quarter photos (Moorea,
Hawaii):
- Max body depth ~0.21-0.25 of total length, just behind the flippers (plate 0.25 with a
  distended throat; adult photos ~0.22). Much stockier than the blue whale (~0.13).
- Width a little less than depth; cross-section round to egg-shaped.
- Head ~1/3 of length, slim and flat-topped from the side, rounded rostrum tip from above;
  tubercles (knobs 5-10 cm across) in rows on the upper jaw and along the lower jaw, a cluster
  on the chin. Mouth line arches upward.
- 14-35 broad ventral throat grooves to about the navel.
- Flippers ~1/3 of body length, narrow (chord ~1/4-1/5 of length), broadest about a third out,
  tapering to a rounded point; ~10 tubercles scallop the leading edge.
- Small dorsal fin on a low hump about 2/3 back.
- Flukes up to ~1/3 of length in span, swept leading edge, pointed tips, median notch, serrated
  S-curved trailing edge.

## 6. Surface
- Smooth skin; scars and barnacles vary. Geometry: tubercles, throat grooves, flipper
  scallops, fluke serrations. Normal map: none needed (generic "skin" fold bake made the glossy
  black hide look hammered, so quality.json detail -> "none").

## 7. Colour
- Black or dark grey above; belly and throat white to mottled (more white in southern
  populations); flippers white below and often above in North Atlantic animals, darker above
  in North Pacific ones; fluke undersides with individual black-and-white patterns. Known.

## 8. Posture and movement
- Cruises 8-15 km/h, up to 27 km/h; breaches, flipper- and tail-slaps; bubble-net feeding in
  groups. mapStyle Swim, colonySize 1: OK.

## 9. Physiology and ecology
- Filter feeder (krill, herring, small schooling fish); 540-800 black baleen plates.

## 10. References
- Side (best profile): Scammon 1872 plate,
  https://commons.wikimedia.org/wiki/File:Whale_comparison_Public_Domian_photo_by_Charles_Melville_Scammon_for_coast_of_North_America_(1872).jpg
- Three-quarter underwater: https://commons.wikimedia.org/wiki/File:Humpback_whale_(Megaptera_novaeangliae)_calf_Moorea_2.jpg
- Side underwater: https://commons.wikimedia.org/wiki/File:Humpback_Whale_underwater_shot.jpg
- Ventral/three-quarter: https://commons.wikimedia.org/wiki/File:Humpback_Whale_Underwater_(37209287981).jpg
- Top (aerial, with white flipper): https://commons.wikimedia.org/wiki/File:Humpback_Whale,_blowholes.jpg
- Head-on from above: https://commons.wikimedia.org/wiki/File:Humpback_whale_bubble_net_feeding_Christin_Khan_NOAA.jpg
- Fluke underside: https://commons.wikimedia.org/wiki/File:Humpback_whale_(Megaptera_novaeangliae)_Eyjafjordur_diving_20_of_27.jpg
- Breaches (ventral grooves, flippers): Commons "Humpback whale breaching" search.
- Text: https://en.wikipedia.org/wiki/Humpback_whale
- No true straight-on front photo found (searched Commons twice); the bubble-net head-on view
  and the breach photos stand in.

## 11. Data problems
- None changed.

## Model log
- 2026-12-13 (4 rounds): body depth 0.17 -> ~0.22 of length (deeper throat/belly); narrower
  rostrum tip; flippers rebuilt as lofted aerofoils (were voxel slabs with ragged sawtooth
  edges), scalloped leading-edge tubercles; flukes redrawn as a swept crescent with pointed tips
  (were a half-disc/trapezoid); voxel 0.0155 -> 0.008 decimated; socketed eyes; skin bake
  "skin" -> "none" (hammered look removed). LOD0 22704 -> 18398 tris. Unverified in-game.

## Face
Face references: side = underwater adult with calf (Commons "Humpback whale with her calf"), head-on =
lunge-feeding whale (Commons "Humpback whale lunge feeding 01006"), plus spyhop from front-above
("Humpback Whale in antarctica"), rostrum close-up (Commons 16868219296) and a second lunge photo (01019).
Landmarks: a slim, flat-topped rostrum with a low median ridge from the tip to the splash guard; a row
of tubercles each side of the ridge, a row along the upper lip edge, a few between, a row along the
lower jaw under the lip and a knobbly cluster on the chin; the rostrum sits inside the wider,
out-bowed lower jaws (seen head-on); the mouth line runs low at the tip, rises a little, then hooks
down to the gape corner; the small eye sits just above and behind the gape, behind the blowholes
(~0.20 of the length from the tip); a raised splash guard ahead of paired, forward-converging
blowhole slits. Tubercles are low half-sunk knobs, not beads.

2026-12-14 face rework (8 rounds; old face scored 0-1: no mouth line in the geometry, eye in front
of the blowholes at 0.15 of the length, a featureless ball head-on, glossy beads for tubercles, a
stuck-on black disc for the splash guard, a white jagged chin): head-only loft reshaping in the
species script (rostrum 20% narrower above the lip, lip step 0.10 x half-width, lower jaws bowed
out 0.12 x half-width, median ridge, chin jutting 0.012 forward), mouth line hooked down to the
gape (rel. height -0.03 -> -0.38), eye moved y -0.70 -> -0.595 (0.15 -> 0.20 of length) on a fused
low mound, splash guard and eye mounds fused into the skin, 59 half-sunk tubercles placed on the
fused surface by ray cast, paler mottled-slate lower jaw under a dark lip line, dark chin, throat
white/grooves start below the jaws; lighter custom eye. Body, flippers, flukes unchanged.
LOD0 18398 -> 19916 tris (body decimate 12000 -> 11200 to fit). Unverified in-game (editor had not
reimported the FBX).

## Re-audit (2026-12-28, b13)
- References: Commons refs_hump (b13 scratchpad): 01/02 Moorea underwater side (adult and calf), 03 breach
  (front-3q), 04-08 Eyjafjordur dives (back, flukes from behind).
- Differences found: flippers held almost horizontal (droop 16 deg), so from the side they read as thin white sticks,
  where the photos show the long, broad, scalloped blades hanging down and back at ~40-50 deg; tubercles read as
  rivets (bead radius 8.5 mm, half sunk); body near jet black (0.07) where photos show dark grey with paler mottles.
- Changes: flipper droop 16 -> 42 deg, sweep 0.50 -> 0.45; tubercles 28% smaller and sunk deeper (rivet look gone);
  BLACK 0.07 -> 0.12, SLATE 0.16 -> 0.24. 19.9k tris (unchanged). Unverified in-game.
