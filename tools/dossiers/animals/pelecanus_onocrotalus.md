# Great white pelican (Pelecanus onocrotalus)

Model: `tools/blender/pelecanus_onocrotalus.py` -> `Models/Species/WhitePelican` (swimming) and `WhitePelicanFlight`.

## Reference
Wikimedia Commons (refs 01-08, 4 flight photos). Adult: pinkish-white body. On the folded wing the black flight feathers show only at the rear. Short shaggy nape crest. Small head with a flat forehead whose feathering runs to a point on the bill base. Bare pink face round a dark eye. Very long bill with a grey-pink ridge and a red nail. A **bright yellow** throat pouch. In flight the head is pulled back onto the shoulders; the flight feathers are black and the coverts white. The sexes look alike (male larger); juveniles are brownish and not modelled as a form.

## Comparison (r1)
- Head: an ellipsoid ball plus a forehead blob.
- Eye: hidden in the face patch (read as a closed lid).
- Pouch: ochre-orange, but the photos show lemon yellow.

## Rounds
- **r2-r3**:
  - The head is now a lofted wedge (`head_loft`, 6 stations): flat crown, forehead sloping straight onto the bill. It is fused with the neck and body, and the flight model uses the same loft.
  - Eye moved outward (x 0.058 -> 0.066) so it reads.
  - Pouch is now yellow: (1.0, 0.84, 0.24) and deep (0.96, 0.70, 0.16).
  - Tris 14734 (unchanged); flight 11720.
  - Remaining: the neck S is a little lumpy.
  - Unverified in-game.
