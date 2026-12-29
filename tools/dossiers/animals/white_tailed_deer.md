# Odocoileus virginianus — white-tailed deer

1. **Identity**: white-tailed deer, a New World deer (Cervidae, Capreolinae) from southern Canada to northern South America. Look-alike: the mule deer.
2. **Age**: Odocoileus from the Pliocene (~4 Ma); O. virginianus in the Pleistocene fossil record. firstAge Quaternary is right.
3. **Size** (Wikipedia; ADW): head-body 1.5-2.0 m (bucks), shoulder height 0.8-1.1 m, tail 10-37 cm, bucks 45-140 kg, does 40-95 kg. sizeCm 180 fits an adult buck.
4. **Sexes**: bucks carry antlers (main beam curving forward with upright unbranched tines), thicker necks in rut; does smaller with no antlers. Modelled: buck; the doe is the --female variant (WhiteTailedDeerFemale).
5. **Body plan** (Commons photos 03-08):
   - slender-legged, unguligrade, 2 hooved toes plus dewclaws; length : shoulder height about 1.7 : 1; leg about 0.55 of shoulder height.
   - head wedge-shaped, broad across the eyes, muzzle tapering to a large black nose; large dark eyes with a white ring.
   - ears large oval (about 0.6 of head length, ~15 cm), held up and out about 40° from vertical; white-furred inside with a dark rim.
   - tail broad, brown above, white below, raised as a "flag" when alarmed.
6. **Surface**: short coat; fur in the normal map.
7. **Colour** (known): summer reddish-tan, winter grey-brown; white throat patch, white band behind the black nose, white chin, white eye rings, white belly and tail underside.
8. **Movement**: walk, trot, bounding gallop; mapStyle Ground, mapHip 0.5 fit.
9. **Ecology**: browsing herbivore of forest edges and fields; small family groups.
10. **References** (Commons, scratch refs): Key deer grazing side view (05, body side); young buck head-on (04, front face); buck three-quarter head (03); buck head side-profile (08); doe face (01). No top view found; inferred from the side and front.
11. **Data problems**: none.

## Model rounds (2026-12-17)
- **r1** (19,904 tris): body and legs good; ears small round white discs (0.17 tall, 0.055 wide, inner nearly white); narrow tube muzzle and small nose; saturated orange coat; goggle eye rings. Face 1.
- **r2**: ears 0.21×0.074 with coat-coloured backs and a dark rim; skull broader (0.072→0.084); muzzle radii +10-25 %; nose pad 0.03→0.037; coat (0.62,0.40,0.22)→(0.60,0.43,0.28).
- **r3/r4** (19,904 tris; doe 18,764): ears longer oval (0.25×0.068, splay 52°→42°), smaller eye ring, larger dark eye, inner ear less white. Remaining: inner ears a little blotchy. Unverified in-game.
- **Fawn form (2026-12-17, "every form" rule)**: fawns look strongly unlike the adults until about 3-4 months. They are reddish-tan with about 300 white spots in rows along the back and scattered on the flanks; their head and ears are big on a short body with long legs, and they have no antlers.
  - References (Commons, Flickr-sourced): "White-tailed deer fawn and doe" (three-quarter, with the doe for scale) and three "White-tailed deer fawn" photos (front three-quarter, standing).
  - Added `--fawn` to white_tailed_deer.py, exporting WhiteTailedDeerFawn. It is built on the doe: no antlers, slim neck. The body is shortened ×0.86 above the legs, and the head and ears are scaled ×1.32. The coat is (0.70,0.47,0.31), with white spots in four back rows and five staggered flank rows. The whole is scaled 0.5 against the buck. 18,764 tris.
  - Added as a species.json `forms` entry: share 0.25, label "fawn", mapHip inherited.
  - The spots are vertex colours, so they are blotchy rather than crisp up close; at map size they read as a spotted coat.

## Rework 2026-12-28 (model-iterate)
References: Commons "White-tailed deer.jpg" (buck, side), "White-tailed Deer, female, Costa Rica" (doe, three-quarter),
"... goudotii male head Chingaza" (head profile), "White-tailed Deer Doe" (face front), "... nelsoni male with cattle
egret" (walking side); iNaturalist research-grade photos (face close-ups, top-ish views).
Measured on the buck side photo: chest-to-rump : withers ~1.05, chest floor ~0.5 of withers. Old model 0.85 and
0.57 (short, shallow barrel on long legs). Changes: barrel and ribcage deepened (belly 0.585 -> 0.535 m) and the
trunk stretched 0.12 m in the middle with legs, neck, head and rump moved out rigidly (lengthen_trunk), so the
legs stay straight (also applies to the doe and fawn forms); the protruding white-disc + black-bead "cartoon"
eyes replaced by sunk glossy dark eyes with a pale ring and lid (nh_neo_quad.set_eye), smaller preorbital gland,
smaller brow bumps and chin, smaller nose pad. LOD0 19904 -> 13224 (buck), 12084 (doe); fawn kept at ~19k for its
spots. mapHip 0.5 unchanged. Left: head still somewhat simplified (tube muzzle), pale lid rim reads a little
strong; fawn spots are soft streaks.
