# Dasornis emuinus

## 1. Identity
- Dasornis emuinus (Bowerbank 1854); Pelagornithidae ("bony-toothed birds"), Odontopterygiformes.
  A giant albatross-like ocean glider with bony pseudo-teeth. Look-alike: wandering albatross.

## 2. Age
- Ypresian London Clay, Isle of Sheppey, England, early Eocene ~51-50 Ma (Wikipedia; Mayr 2008).
  Game Paleogene: OK.

## 3. Size
- Wingspan about 5 m (Mayr 2008 press release / ScienceDaily: "5-metre wingspan"), Wikipedia "in
  excess of 5 m, probably as much as 6 m". Head + bill ~45 cm; orbit 55 mm.
- Game sizeCm 120 (body length; same convention as wandering_albatross 120): OK.
- Description says "spanning perhaps 4-5 m": low end, not clearly wrong (Mayr: giant size =
  span > 4 m); left as is, flagged.

## 4. Sexes and life stages
- Unknown. Adult.

## 5. Body plan and proportions (from pelagornithids: Pelagornis mounts, Ksepka 2014 silhouette)
- Span ~3.5x bill-to-tail length; very narrow wings (mean chord ~1/15 span), long straight arm,
  swept pointed hand; small body; long neck; head+bill ~30% of body length; straight bill with
  a small hook, pseudo-teeth of alternating size (Dasornis: only upper teeth visible when the bill
  is closed, lower ones fit in pits); short rounded tail; webbed feet trailing.
- Dasornis differs from Pelagornis only in skull details (jugal arch, paroccipital processes).

## 6. Surface
- Feathers; wing feather lines in paint, normal map only.

## 7. Colour
- Unknown. Dark grey-brown back and upperwing, pale head and underside, yellowish bill
  (game description; albatross-like restorations).

## 8. Posture and movement
- Dynamic soaring glider; mapStyle Soar, wingBeat 0.5, mapAttack Dive OK.

## 9. Physiology and ecology
- Fish and squid from the surface; very thin-walled bones.

## 10. References
- https://en.wikipedia.org/wiki/Dasornis
- https://www.sciencedaily.com/releases/2008/09/080926143908.htm (Mayr 2008, 5 m span)
- https://palass.org/publications/palaeontology-journal/archive/51/5/article_pp1107-1116
- Model proportions: tools/blender/pelagornis_chilensis.py (sourced from mounts + Ksepka 2014).
- Commons Dasornis emuinus mount photos (two angles, from below), Pelagornis chilensis mount, Pelagornis sandersi skull drawing. No top view of Dasornis found: Ksepka 2014 P. sandersi silhouette.

## 11. Data problems
- None changed. Wingspan in the description (4-5 m) could read "about 5 m".

## Model (2026-12-13)
- r0 (nh_neo_soar): flat-slab rectangular wings with a serrated edge, plank body, 6.5k tris.
- r1: reuses pelagornis_chilensis.py (lofted aerofoil wings, swept pointed hands, toothed bill),
  Dasornis colours; 15k tris.

- 2026-12-13: description wingspan "perhaps 4-5 m" -> "about 5-6 m" (Mayr 2008; Wikipedia) in English and 9 translations.
