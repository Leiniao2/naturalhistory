# Carcharodon hastalis (broad-toothed mako) - dossier

## 1. Identity
- *Carcharodon hastalis* (syn. *Cosmopolitodus hastalis*, *Isurus hastalis*), Lamnidae, mackerel shark.
- A large mako-like lamnid of Miocene-Pliocene seas; probable direct ancestor of the great white (via *C. hubbelli*).
- Closest living look-alikes: great white (*Carcharodon carcharias*) for build, shortfin mako (*Isurus oxyrinchus*) for snout/colour.

## 2. Age
- Wikipedia: Late Oligocene - Early Pleistocene (~30-1.07 Ma); core record Miocene-Pliocene.
- PBDB (txn:80595, 244 occurrences): Thanetian-Chibanian extremes (likely includes misidentified teeth).
- Game: Neogene-Neogene. Broadly right; strictly the range edges spill into the Paleogene (late Oligocene) and
  Quaternary (early Pleistocene). Left unchanged (uncertain; listed for the user).

## 3. Size
- Adults 5-7 m (Wikipedia); a 2025 Chilean study up to 8.2 m; juveniles 1.8-4.6 m. Teeth up to 7.5 cm.
- Game sizeCm 600: fine.

## 4. Sexes and life stages
- Like lamnids, females larger; no visible ornament. Modelled the generic adult.

## 5. Body plan and proportions (inferred from great white and mako; only teeth, vertebrae and a Pisco juvenile known)
- TL:depth ~5.5 (mako ~6, great white ~4.7, measured on refs_mako/02 and refs_gw/01 side photos). Model: 2.39 / 0.43 = 5.5.
- Max width ~0.17 TL, cross-section egg-shaped, slightly deeper than wide (front photo refs_gw/06, refs_front/01).
- Conical pointed snout, mouth set back under it; jaw hinge ~0.14 TL; eye ~0.08 TL behind tip over the mouth front.
- Five long gill slits ending in front of the pectoral origin.
- Pectorals long, falcate, ~0.19 TL, swept back with pointed tip (dorsal view refs_top/01, refs_gw/03).
- First dorsal ~0.09 TL tall, origin over pectoral rear; tiny 2nd dorsal and anal; small pelvics.
- Lunate caudal ~0.29 TL span, lobes nearly equal; lateral keels on the peduncle.
- Teeth: upper broad, flat, smooth-edged (unserrated) triangles; lowers narrower (refs/*, tooth photos).

## 6. Surface
- Smooth dermal-denticle skin; geometry: gill slits as shallow grooves; fine grain in geometry noise. No normal-map detail needed (detail none).

## 7. Colour (inferred)
- Counter-shaded: dark blue-slate back, blue-grey flanks, sharp white belly (mako/great white). Black eye. Darker fin tips.

## 8. Posture and movement
- Thunniform-ish lamnid cruising swimmer, solitary. mapStyle Swim, colonySize 1: fine.

## 9. Physiology and ecology
- Partially endothermic (inferred from lamnids). Ate fish and marine mammals; bite marks on whale/dolphin bones,
  stomach contents with sardines (Pisco juvenile, 2017).

## 10. References
- Side: Commons File:Isurus_oxyrinchus_by_mark_conlin2.JPG (mako, side/below); File:White_shark.jpg (great white, side-quarter).
- Front: File:Great_white_shark_south_africa.jpg; File:Guadalupe_Island_Great_White_Shark_Face_On.jpg.
- Top/three-quarter dorsal: File:White_shark_with_PSAT.jpg (oblique dorsal side); File:Great_White_Shark_(Carcharodon_carcharias)_(32872319266).jpg (dorsal quarter). No true top view of C. hastalis or mako found; inferred from great white.
- Skeleton: File:Carcharodon_carcharias_skeleton_(flipped).jpg (great white, lateral). No C. hastalis skeletal diagram found.
- Teeth: File:Carcharodon_hastalis.jpg, File:Cosmopolitodus_hastalis_FLMNH.jpg, File:Carcharodon_hastalis_bvf.jpg.
- https://en.wikipedia.org/wiki/Carcharodon_hastalis ; https://paleobiodb.org (txn:80595).

## 11. Data problems
- Ages: real range ~late Oligocene to early Pleistocene vs game Neogene-Neogene (uncertain, left).
- sizeCm, map fields, description: consistent. No changes.
- 2026-12-14 (r6-r9): the remaining refinement defect (sawtooth on the thin fin trailing edges)
  fixed: pectorals rebuilt as smooth aerofoil lofts (nh_foil.foil: convex swept leading edge,
  falcate trailing edge, rounded tip, 0.50 span, root chord 0.19, droop 24 deg) added after
  the body fuse with the root sunk into the flank; body remesh voxel 0.021 -> 0.013 and decimated
  to 15.5k (finer edges on the dorsal, caudal and pelvic fins); no skin grain on the fins. LOD0
  19.1k -> 20.7k tris (hero). good; caudal trailing edge has a faint jag only at close range.
