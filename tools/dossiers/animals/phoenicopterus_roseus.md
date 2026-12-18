# Greater flamingo (Phoenicopterus roseus)

Model: `tools/blender/phoenicopterus_roseus.py` -> `Models/Species/GreaterFlamingo` and `GreaterFlamingoFlight`.

## Reference
Wikimedia Commons (refs 01-08 and 4 flight photos). Adult: whitish-pink body; coral-pink coverts and black flight feathers show as a black line on the folded wing; long S-neck; small head. The bill is deep, pale pink at the base, sharply bent, and black from the bend to the tip. Long pink legs with the backward "knee" (ankle) and webbed feet. In flight the neck is stretched forward and the legs trail behind; the coverts are coral and the flight feathers black. The sexes look alike (male larger). Juveniles are grey-brown but are not modelled as a form: the adult colony is what reads on the map.

## Comparison (r1)
- Head was a ball ellipsoid stuck on the neck, with separate eye spheres.
- The black on the bill was only a small tip (from 0.135 from the head centre); in photos it covers everything past the bend.
- Body, wings, neck and head were separate primitives with visible seams.

## Rounds
- **r2**: the head is now a lofted wedge (`head_loft`, 5 stations) with a flat forehead running into the bill base. The perched model fuses the body, folded wings, scapulars, S-neck and head into one shell (voxel 0.0055), coloured by position (coral wing panel, pale scapulars). Flight model: body, neck and head fused the same way. Bill: a 14-sided tube with a deeper base (0.028), black from the bend (0.112). Eye: `nh.eye` (yellow iris, no lid). Tris 5068 -> 10818 (flight 3308 -> 10082). Remaining: a slight step where the bill meets the face. Unverified in-game.
