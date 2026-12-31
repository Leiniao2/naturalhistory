// Wing/fin beat for MapFeature.shader; needs _Flap, _FlapRoot and _FlapSpan declared first.
// Rotates everything outboard of |x| = _FlapRoot about the body's long (z) axis, easing in over the
// first part of the wing so the shoulder doesn't crease, and bending the tips a little further.
// Inside the root the angle is 0, so the body is untouched. _FlapZone (z from, z to, fade, on)
// limits the beat to a stretch of the body (object space z), fading out at its ends: sea
// scorpions' swimming paddles but not the walking legs ahead of them, radiodonts' flaps but not
// their stalked eyes. With on = 2 it limits it to what lies above a height instead (x: object
// space y, z: fade): a mosquito's wings over its back but not the long legs splayed beneath.
#ifndef MAP_FEATURE_FLAP_INCLUDED
#define MAP_FEATURE_FLAP_INCLUDED

void ApplyFlap(inout float3 p, inout float3 n)
{
    float side  = p.x >= 0 ? 1.0 : -1.0;
    float d     = abs(p.x) - _FlapRoot; // distance out along the wing
    float reach = max(_FlapSpan - _FlapRoot, 1e-4);
    float a     = _Flap * (saturate(d / (reach * 0.25)) + 0.35 * saturate(d / reach));
    if (_FlapZone.w > 1.5)
        a *= smoothstep(_FlapZone.x, _FlapZone.x + _FlapZone.z, p.y);
    else if (_FlapZone.w > 0.5)
        a *= smoothstep(_FlapZone.x, _FlapZone.x + _FlapZone.z, p.z) * (1 - smoothstep(_FlapZone.y - _FlapZone.z, _FlapZone.y, p.z));
    float c = cos(a), s = sin(a);

    // rotate (outward, up) by a, so positive angles lift the tips on both sides
    float y = p.y;
    p.x = side * (_FlapRoot + d * c - y * s);
    p.y = d * s + y * c;

    float nOut = n.x * side;
    n.x = side * (nOut * c - n.y * s);
    n.y = nOut * s + n.y * c;
}

// Jaws for MapFeature.shader; needs _Jaw (how far open, radians; 0 = shut) and _JawBounds (the
// mesh's bounds: min y, size y, min z, size z), set per renderer by ColonyGroup.Jaw. The models'
// lower jaws are marked when they are built (tools/blender nh_model.mark_jaw): the vertex colour's
// alpha is 1 - weight / 2 (weight 0..1, how much of the swing it takes) and the first UV map holds
// the hinge as a fraction of the bounds (forward, up). The jaw swings down about the hinge (about
// x, the models face +z); everything else (alpha 1, or a tree crown's < 0.02) stays put.
void ApplyJaw(inout float3 p, inout float3 n, float alpha, float2 hinge)
{
    if (_Jaw == 0 || alpha < 0.45 || alpha > 0.995) return;
    float w  = (1 - alpha) * 2;
    float hz = _JawBounds.z + hinge.x * _JawBounds.w;
    float hy = _JawBounds.x + hinge.y * _JawBounds.y;
    float a  = _Jaw * w;
    float c = cos(a), s = sin(a);
    float f = p.z - hz, u = p.y - hy;
    p.z = hz + f * c + u * s;
    p.y = hy - f * s + u * c;
    float nf = n.z, nu = n.y;
    n.z = nf * c + nu * s;
    n.y = -nf * s + nu * c;
}

// The quiver of a worm that lies still in its host (tapeworms) for MapFeature.shader; needs
// _Ends (amplitude in object space, quivers per second, phase; 0 = still), set per renderer by
// SpeciesColonies. The head and the tail end are marked like a jaw (tools/blender
// nh_tapeworm.mark_ends: vertex alpha 1 - weight / 2), and the game drives no jaw on these worms.
// The marked ends shiver a little from side to side and the head lifts slightly. Each end keeps its
// own rhythm (from where it lies), and the quiver comes and goes.
void ApplyEnds(inout float3 p, float alpha)
{
    if (_Ends.x == 0 || alpha < 0.45 || alpha > 0.995) return;
    float w  = (1 - alpha) * 2;
    w *= w;
    float t  = _Time.y * _Ends.y + _Ends.z + dot(p.xz, float2(3.1, 4.7));
    float on = smoothstep(-0.2, 0.6, sin(_Time.y * _Ends.y * 0.21 + _Ends.z * 1.7 + p.x * 2.3));
    float a  = _Ends.x * w * on;
    p.x += a * sin(t);
    p.z += a * sin(t * 1.31 + 1.7);
    p.y += a * 0.5 * max(0, sin(t * 0.53 + 0.4));
}

// Walking legs for MapFeature.shader; needs _Stride, _StridePhase, _StrideLegs and _StrideMode.
// The models are single static meshes, so everything below the hips (_StrideLegs.x, object space)
// is treated as legs: it swings about the hip line by up to _Stride radians, front/back by z.
// Legs are grouped into _StrideMode.x pairs along z (1 = biped, 2 = quadruped, 3 = insect...).
// Each foot spends _StrideMode.w of its cycle planted, sweeping back at an even pace while the
// body passes over it, and the rest swinging forward, lifted (0 = an even sine swing). Four legs
// walk in a four-beat lateral sequence (left hind, left fore, right hind, right fore, a quarter
// cycle apart, so three feet are down at any time); otherwise neighbouring pairs and the left and
// right legs of a pair step in opposite phase (a tripod gait for six). _StrideMode.y = 1 moves all
// legs together (hoppers). _StrideMode.z blends toward a bounding gallop (running big cats): the
// left and right legs of a pair land together and the hind pair follows the front pair.
// _Stride = 0 leaves the mesh untouched.
// By default the pairs are spaced evenly along the whole length (a quadruped's at 25 % and 75 %).
// _StrideLegPos (hind z, front z as fractions of the z range from the tail, blend half-width, on)
// puts the hindmost and foremost pairs where the model's legs really are, for long necks and tails
// (sauropods: species.json mapLegFront / mapLegRear); what lies behind the hind legs moves with
// them and what lies ahead of the front legs with those. With on = 0 nothing changes.
// With on = 2 the legs are marked one by one in the mesh instead (World/LimbMeshes.ForWalker:
// insects, whose thin legs sprawl out to the sides, the knees above the back, so the hip height
// can't tell them from the body): only the marked legs move, each swinging fore and aft from its
// base as a whole and lifted on the way forward, in the phase the mesh gives it (a tripod); the
// body, head and antennae stay still. The foot sweeps as far as a leg of the hip height would
// (_StrideLegs.y), so the feet keep pace with the ground (ColonyGroup.Locomote).

// Where one leg is in its cycle, `offset` cycles behind the first: x = swing (-1 back .. 1 forward), y = lift
float2 StrideCycle(float offset)
{
    float duty = _StrideMode.w;
    if (duty <= 0 || _StrideMode.y > 0.5)
    {
        // hoppers' legs kick back and trail in the air (the phase is set per jump, see ColonyGroup)
        float ph = _StridePhase + offset * 6.2831853;
        return float2(sin(ph), max(0, cos(ph)));
    }
    float u = frac(_StridePhase / 6.2831853 + offset);
    float air = 1 - duty;
    if (u < air) { float w = u / air; return float2(-cos(w * 3.14159265), sin(w * 3.14159265)); }
    return float2(1 - 2 * (u - air) / duty, 0);
}

// ...one leg of a pair along the body: neighbouring pairs and the two sides out of step (see above)
float2 StrideFoot(float bucket, float side, float pairs)
{
    float walk   = abs(pairs - 2) < 0.5 ? (1 - side) * 0.5 + bucket * 0.25 : fmod(bucket + side, 2) * 0.5;
    float bound  = bucket * 0.35;
    return StrideCycle(_StrideMode.y > 0.5 ? 0 : lerp(walk, bound, saturate(_StrideMode.z)));
}

// Legs marked in the mesh (_StrideLegPos.w = 2): lash = uv3 as LimbMeshes writes it (y 2 = a leg,
// z how far out along it, w its phase)
void ApplyMarkedStride(inout float3 p, float4 lash)
{
    if (lash.y < 1.5 || lash.z <= 0.001) return;
    float2 foot = StrideCycle(_StrideMode.y > 0.5 ? 0 : lash.w / 6.2831853);
    float reach = _StrideLegs.y * tan(min(_Stride, 1.2));
    p.z += reach * foot.x * lash.z;
    p.y += reach * 0.5 * foot.y * lash.z;
}

// The legs are not separate pieces: the belly between them, the crotch and the skin from one pair
// to the next are the same surface. So the left and right legs' motions blend across the midline
// (within _StrideLegs.y * 0.08 of it: the inside of the thighs), and neighbouring pairs' across the
// boundary between them, instead of switching from one vertex to the next, which tore the skin
// open; the middle of the belly, where opposite legs' swings cancel, stays put.
void ApplyStride(inout float3 p, float4 lash)
{
    if (_Stride == 0) return;
    if (_StrideLegPos.w > 1.5) { ApplyMarkedStride(p, lash); return; }
    float hip   = _StrideLegs.x;
    float leg   = max(_StrideLegs.y, 1e-4);
    float below = hip - p.y;
    if (below <= 0) return;

    float pairs = max(_StrideMode.x, 1);
    float zt    = saturate((p.z - _StrideLegs.z) / max(_StrideLegs.w - _StrideLegs.z, 1e-4));
    bool  placed = _StrideLegPos.w > 0.5 && pairs > 1.5;
    float f     = placed ? (zt - _StrideLegPos.x) / max(_StrideLegPos.y - _StrideLegPos.x, 1e-4) * (pairs - 1)
                         : zt * pairs - 0.5;                 // pair centres at whole numbers
    float b0    = clamp(floor(f), 0, pairs - 1);               // 0 = hindmost
    float b1    = min(b0 + 1, pairs - 1);
    float bt    = placed ? smoothstep(0.5 - _StrideLegPos.z, 0.5 + _StrideLegPos.z, saturate(f - b0))
                         : smoothstep(0.3, 0.7, saturate(f - b0));      // across the gap between two pairs
    float lt    = smoothstep(-leg * 0.08, leg * 0.08, -p.x);   // 1 = left

    float2 foot = lerp(lerp(StrideFoot(b0, 0, pairs), StrideFoot(b0, 1, pairs), lt),
                       lerp(StrideFoot(b1, 0, pairs), StrideFoot(b1, 1, pairs), lt), bt);

    float a    = _Stride * foot.x;
    float ease = smoothstep(0, leg * 0.3, below);   // the belly just under the hips barely moves
    float down = saturate(below / leg);
    p.z += below * sin(a) * ease;
    p.y += below * (1 - cos(a)) * ease + leg * 0.14 * foot.y * down * down * (_Stride / 0.5);
}

// Snakes and eels for MapFeature.shader; needs _Undulate, _UndulatePhase, _UndulateBody and _Coil.
// The model is a straight body facing +z (snout at _UndulateBody.y, tail tip at .x). Its centre
// line is re-laid along a curve of the same length, given by the heading of the body at each
// point, and every vertex keeps its offset from the centre line, so the body bends without
// stretching. The heading blends between two shapes by _Coil.x:
//   0: a sideways wave of _UndulateBody.z wavelengths running from the head to the tail as
//      _UndulatePhase grows; _Undulate = its heading amplitude in radians; the head stays nearly
//      straight and the swing grows toward the tail by _UndulateBody.w (0 = even, 1 = eel-like,
//      above 1 = fish: the swing goes as u^w, so the front of the body stays nearly rigid and the
//      tail does the beating);
//   1: a flat resting coil (spiral, inner radius _Coil.y and ring spacing _Coil.z as fractions of
//      the length) with the head held up by _Coil.w lengths above the middle of it; a negative
//      _Coil.w rears the front -_Coil.w of the body straight up instead (cobras: species.json mapRear): a
//      column standing out of the coil, the hood facing forward, the head level on top.
// In between the coil loosens into the wave, so a snake uncoils and sets off continuously.
// _UndulatePlane 1 bends the body up and down instead of side to side (whales and sirenians beat
// their flukes vertically): x and y swap roles, with the centre line through the pivot, which is
// the body centre for swimmers (nh_model.py).
float BodyHeading(float u) // u = 0 at the snout .. 1 at the tail tip
{
    float grow = _UndulateBody.w <= 1 ? 1 - _UndulateBody.w + _UndulateBody.w * u : pow(u, _UndulateBody.w);
    float env  = smoothstep(0, 0.15, u) * grow;
    float wave = _Undulate * env * sin(6.2831853 * _UndulateBody.z * u - _UndulatePhase);

    // neck: carries on curling from the inner end of the spiral, held up over the middle (rise)
    const float neck = 0.15;
    float ri   = max(_Coil.y, 1e-3), d = max(_Coil.z, 1e-3);
    float s    = max(u - neck, 0);
    float coil = 6.2831853 / d * (sqrt(ri * ri + d * s / 3.14159265) - ri)  // Archimedean spiral
               - max(neck - u, 0) / ri;
    return lerp(wave, coil, _Coil.x);
}

void ApplyUndulate(inout float3 p, inout float3 n)
{
    if (_Undulate == 0 && _Coil.x == 0) return;
    bool vertical = _UndulatePlane > 0.5;
    if (vertical) { p.xy = p.yx; n.xy = n.yx; }
    float len = max(_UndulateBody.y - _UndulateBody.x, 1e-4);
    float u   = saturate((_UndulateBody.y - p.z) / len);

    // Reference direction that faces +z: the body's average heading when stretched out, the
    // head's when coiled, so an uncoiling snake points its head the way it goes and the body
    // unwinds behind it instead of the whole coil spinning
    float rear = clamp(-_Coil.w, 0, 0.45) * _Coil.x; // the reared front, as a fraction of the length
    float mean = 0, head = 0;
    [unroll] for (int i = 0; i < 16; i++) mean += BodyHeading((i + 0.5) / 16);
    [unroll] for (int k = 0; k < 4; k++)  head += BodyHeading(rear + (k + 0.5) / 4 * 0.1);
    mean = lerp(mean / 16, head / 4, _Coil.x);

    // reared: the column's part of the body is laid at its foot on the coil (u moved on to it),
    // raised by how far it is up the column; the head (the front RearHead) lies level on top
    const float RearHead = 0.05;
    float up  = clamp(rear - max(u, RearHead), 0, rear);
    float col = rear > 0 ? (1 - smoothstep(rear - 0.02, rear + 0.01, u)) * smoothstep(RearHead - 0.015, RearHead + 0.015, u) : 0;
    u += up;

    // centre line from the middle of the body (which stays at the pivot) to this point
    const int steps = 20;
    float h = (u - 0.5) / steps;
    float2 c = 0; // (x, z)
    [unroll] for (int j = 0; j < steps; j++)
    {
        float a = BodyHeading(0.5 + (j + 0.5) * h) - mean;
        c += float2(sin(a), -cos(a)) * h * len;
    }
    float a  = BodyHeading(u) - mean;
    float2 t = float2(sin(a), -cos(a)); // along the body, toward the tail
    float2 side = float2(cos(a), sin(a));
    // in the column the back faces backward (toward the tail) and the body's length goes up
    float2 q = c + side * p.x + t * p.y * col;
    float rise = rear > 0 ? up * len : _Coil.x * _Coil.w * len * (1 - smoothstep(0.02, 0.15, u));
    p = float3(q.x, p.y * (1 - col) + rise, _UndulateBody.y - 0.5 * len + q.y);

    float3 m = n;
    float3 lying    = float3(m.x * side.x - m.z * t.x, m.y, m.x * side.y - m.z * t.y);
    float3 standing = float3(m.x * side.x + m.y * t.x, m.z, m.x * side.y + m.y * t.y);
    n = normalize(lerp(lying, standing, col));
    if (vertical) { p.xy = p.yx; n.xy = n.yx; }
}

// Flagella and cilia for MapFeature.shader; needs _Lash (beats per second, 0 = still). On the
// parts World/FlagellaMeshes marks: lash.z = how far along from the base on the cell (0..1),
// lash.w a phase per part, side = the way it whips times its reach. A wave runs out from the
// base to the tip, swinging more toward the tip; each animal is out of step with its neighbours.
// The legs and antennae of arthropods and lobopodians (World/LimbMeshes, lash.y = 1 antenna,
// 2 leg) are driven by ColonyGroup.Limbs instead, which keeps the cycle's phase in _Lash so it can
// quicken on the move: an antenna waves like a flagellum, a leg swings fore and aft as a whole
// from its base (side = the swing at the tip), lifted on the way forward and planted on the way back.
void ApplyLash(inout float3 p, float3 side, float4 lash)
{
    if (_Lash == 0 || lash.z <= 0.001) return;
    float f     = lash.z;
    if (lash.y > 1.5)
    {
        float a = lash.w - _Lash;
        p += side * (sin(a) * f);
        p.y += length(side) * 0.45 * max(0, -cos(a)) * f;
        return;
    }
    if (lash.y > 0.5)
    {
        p += side * (sin(6.2831853 * 1.3 * f - _Lash + lash.w) * f * (0.35 + 0.65 * f));
        return;
    }
    float place = frac(sin(dot(float2(unity_ObjectToWorld._m03, unity_ObjectToWorld._m23), float2(12.9898, 78.233))) * 43758.5453) * 6.2831853;
    float wave  = sin(6.2831853 * (1.3 * f - _Time.y * _Lash) + lash.w + place);
    p += side * (wave * f * (0.35 + 0.65 * f));
}

// An amoeba crawling (ColonyGroup.Microbes): the cell never keeps one shape. Blunt pseudopods
// bulge out of its rim, mostly ahead (+z, the way it crawls), swell, and are drawn back in as new
// ones form elsewhere, four at a time out of step; the rear (the uroid) gathers in and the rim
// ripples. Each pseudopod reaches out flat, over the floor, so the bulges are greatest round the
// cell's middle and fade over its top and bottom. _Ooze: amount (share of the cell's radius),
// seed, pseudopods per second, on; _OozeBody: the cell's centre in object space and its radius.
void ApplyOoze(inout float3 p)
{
    if (_Ooze.w < 0.5) return;
    float  r    = max(_OozeBody.w, 1e-5);
    float3 d    = p - _OozeBody.xyz;
    float2 flat = d.xz / r;
    float  reach = length(flat);
    if (reach < 1e-4) return;
    float2 dir  = flat / reach;
    float  t    = _Time.y * _Ooze.z + _Ooze.y;
    float  grow = 0;
    [unroll] for (int k = 0; k < 4; k++)
    {
        float cyc  = t + k * 0.25;
        float c    = floor(cyc), f = cyc - c;
        float h    = frac(sin(c * 12.9898 + k * 78.233 + _Ooze.y * 3.7) * 43758.5453);
        float a    = (h - 0.5) * (k == 0 ? 1.2 : 3.4); // the first straight ahead, the rest anywhere in front and to the sides
        float size = sin(f * 3.14159265);
        float lobe = pow(saturate(dot(dir, float2(sin(a), cos(a)))), 7);
        grow += size * size * lobe * (k == 0 ? 1.0 : 0.7);
    }
    float rim = atan2(dir.x, dir.y);
    grow -= 0.3 * pow(saturate(-dir.y), 3);                     // the uroid drawn in behind
    grow += 0.07 * sin(rim * 3 + t * 2.1) + 0.05 * sin(rim * 5 - t * 1.4);
    float middle = saturate(1 - abs(d.y) / r * 1.4);
    p.xz += dir * (_Ooze.x * grow * middle * reach * r);
    p.y  -= d.y * 0.3 * saturate(grow) * _Ooze.x;               // a pseudopod is thinner than the cell
}

// Sea stars and brittle stars walking on their arms (SpeciesColonies, mapGait "Arms"): each arm
// swings sideways about the disc and lifts a little as it swings forward, then is set down and
// pulled back, the arms out of step round the disc (a wave running round it, so neighbouring arms
// stroke in turn, as brittle stars row and sea stars step). The disc stays still; the swing grows
// along the arm. _Arms: swing at the tips (radians), seed, strokes per second, lift (share of the
// reach); _ArmsBody: the disc's centre in object space and the arms' reach. _Arms.x = 0: still.
void ApplyArms(inout float3 p, inout float3 n)
{
    if (_Arms.x == 0) return;
    float  reach = max(_ArmsBody.w, 1e-5);
    float2 d     = p.xz - _ArmsBody.xz;
    float  r     = length(d);
    float  out_  = saturate(r / reach);
    float  w     = smoothstep(0.15, 1.0, out_);
    if (w <= 0) return;
    float  rim   = atan2(d.x, d.y);
    float  ph    = _Time.y * _Arms.z * 6.2831853 + _Arms.y - rim * 2;
    float  a     = _Arms.x * w * sin(ph);
    float  s = sin(a), c = cos(a);
    float2 q     = float2(d.x * c - d.y * s, d.x * s + d.y * c);
    p.xz = _ArmsBody.xz + q;
    n.xz = float2(n.x * c - n.z * s, n.x * s + n.z * c);
    p.y += _Arms.w * reach * w * w * saturate(cos(ph));          // lifted while it swings forward
}

// Gentle swaying in the water for MapFeature.shader; needs _Sway (amplitude, height of full sway,
// speed, wavelength in world units). Only vertices with flex (uv3.x, set by MapFeatureMeshes on tall,
// slender water plants: kelp, ribbon weeds, seagrass, feathery fronds; 0 at the foot, most at the
// top) move: sideways by amplitude × full-sway height × flex, so low algae, mats and stones stay
// still while tall fronds lean with the swell. The phase drifts across the map so neighbours
// don't move in step.
void ApplySway(inout float3 p, float flex)
{
    if (_Sway.x == 0 || flex <= 0.001) return;
    float  d  = _Sway.x * _Sway.y * flex;
    float3 w  = mul(unity_ObjectToWorld, float4(p, 1)).xyz;
    float  ph = (w.x * 0.8 + w.z * 0.6) / max(_Sway.w, 1e-4) * 6.2831853;
    float  t  = _Time.y * _Sway.z;
    p.x += d * sin(t + ph);
    p.z += d * 0.6 * sin(t * 0.77 + ph * 1.3 + 1.7);
}

// Seabed props following the floor's slope (HexGrid.FitPropsToSeabed, per renderer): the floor's
// height relative to the tile centre as a quadratic in the world offset (x, z) from the object's
// origin, y += A.x + A.y x + A.z z + A.w x² + B.x x z + B.y z². B.z = 1 turns it on. The props
// are only turned about y and unscaled, so the lift goes straight onto object-space y.
#ifndef NH_GROUNDFIT_DECLARED // the Built-in SubShader declares them per instance (MapFeature.shader)
float4 _GroundFitA;
float4 _GroundFitB;
#endif
void ApplyGroundFit(inout float3 p)
{
    if (_GroundFitB.z < 0.5) return;
    float3 w = mul(unity_ObjectToWorld, float4(p, 1)).xyz;
    float2 d = w.xz - float2(unity_ObjectToWorld._m03, unity_ObjectToWorld._m23);
    float delta = _GroundFitA.y * d.x + _GroundFitA.z * d.y + _GroundFitA.w * d.x * d.x
                + _GroundFitB.x * d.x * d.y + _GroundFitB.y * d.y * d.y;
    // The fit (HexGrid.Seabed.FitPropsToSeabed) is only a local quadratic approximation of the
    // true floor, least-squares fit over one tile. That tracked the old smooth, continuous-noise
    // seabed closely enough everywhere; the floor is now terraced (HexCell.UnderElevation), with
    // sharper local curvature right at a terrace's edge than any quadratic can really follow, so
    // the fit can run away well past what the floor actually does nearby. Clamping how far it may
    // move a vertex from the tile's own centre height bounds how badly a prop can be under-tilted
    // near the edge of its tile; A.x itself is already lowered (FitPropsToSeabed) by the fit's own
    // worst overshoot over the same lattice it was measured on, so even a low, flat prop (a
    // microbial mat's crust) that reads any float at all as an obvious bug sits level or a touch
    // into the floor there instead.
    p.y += _GroundFitA.x + clamp(delta, -0.3, 0.3);
}

// Wind on land plants: uv3.x (TEXCOORD3) is how much a vertex bends (0 = stiff, set by
// MapFeatureMeshes on slender plants: grasses, reeds, horsetails, Cooksonia, ferns, the tops most).
// _NHWind is global (Wind.cs): amplitude in world units, speed, gust wavelength in world units.
// The wind blows along world +x with gusts rolling across the map, plus a little side-to-side.
float4 _NHWind;
void ApplyWind(inout float3 p, float flex)
{
    if (flex <= 0.001 || _NHWind.x == 0 || _Sway.x != 0) return; // water plants sway instead
    float3 w  = mul(unity_ObjectToWorld, float4(p, 1)).xyz;
    float  ph = (w.x * 0.9 + w.z * 0.4) / max(_NHWind.z, 1e-4) * 6.2831853;
    float  t  = _Time.y * _NHWind.y;
    float  gust = 0.55 + 0.45 * sin(t * 0.37 - ph * 0.5);              // slow gusts rolling across
    float  d  = _NHWind.x * flex;
    float3 offsetWS = float3(d * gust * (0.6 + 0.4 * sin(t + ph)),       // leaning and bobbing downwind
                             0,
                             d * 0.3 * sin(t * 1.31 + ph * 1.7));        // and a little sideways
    p += mul((float3x3)unity_WorldToObject, offsetWS);
}

#endif

// Banded rock (Danxia rainbow hills, canyon and mesa strata): uv2.x is a band coordinate laid on
// each vertex by LandformMeshes (height plus the tilt of the beds), uv2.y which palette (1 = Danxia,
// 2 = strata; 0 = not banded). The colour is looked up per pixel, so the stripes follow smooth lines
// instead of the triangles, with a narrow soft edge between bands. Palettes are globals set by
// MapFeatureMeshes.SetBandPalettes.
float4 _NHBandsA[8];
float4 _NHBandsB[8];
float4 _NHBandCounts; // x = colours in A, y = colours in B

float3 BandPick(float k, float palette)
{
    float n = palette < 1.5 ? max(_NHBandCounts.x, 1) : max(_NHBandCounts.y, 1);
    int   i = (int)(k - n * floor(k / n));
    return palette < 1.5 ? _NHBandsA[i].rgb : _NHBandsB[i].rgb;
}

float3 BandMean(float palette)
{
    float  n = palette < 1.5 ? max(_NHBandCounts.x, 1) : max(_NHBandCounts.y, 1);
    float3 s = 0;
    [unroll] for (int i = 0; i < 8; i++) if (i < n) s += palette < 1.5 ? _NHBandsA[i].rgb : _NHBandsB[i].rgb;
    return s / n;
}

// Box-filtered over the pixel's footprint: each edge blends across exactly one pixel, centred on
// the edge, and where the bands get thinner than about a pixel (far away) they fade to the
// palette's average instead of sparkling and crawling as the camera moves.
float3 BandColor(float2 band)
{
    float k = floor(band.x);
    float f = band.x - k;
    float w = max(fwidth(band.x), 1e-4);
    float next = saturate((f + 0.5 * w - 1) / w); // share of the pixel past the upper edge
    float prev = saturate((0.5 * w - f) / w);     // share below the lower edge
    float3 c = BandPick(k, band.y) * (1 - next - prev)
             + BandPick(k + 1, band.y) * next
             + BandPick(k - 1, band.y) * prev;
    return lerp(c, BandMean(band.y), saturate((w - 0.35) / 0.5));
}

// Mountain rock up close (World/MapFeatureMeshes.CreateMassif: uv2.y = 3, uv2.x = how bare the
// rock is, 0 under snow, forest or grass). The massif's colours and normals are per vertex, so on
// their own they blur into soft gradients when the camera comes near; this adds what lies between
// the vertices: grain and chips in the colour, and small cracks and knobs bent into the normal
// (a world-space bump, so neighbouring tiles agree). Each octave fades out as it gets finer than
// a few pixels, so far away nothing sparkles or crawls.
float RockHash(float3 p)
{
    p = frac(p * 0.3183099 + 0.1) * 17.0;
    return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float RockNoise(float3 x) // value noise, 0..1
{
    float3 i = floor(x), f = frac(x);
    f = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(lerp(RockHash(i),                    RockHash(i + float3(1, 0, 0)), f.x),
                     lerp(RockHash(i + float3(0, 1, 0)), RockHash(i + float3(1, 1, 0)), f.x), f.y),
                lerp(lerp(RockHash(i + float3(0, 0, 1)), RockHash(i + float3(1, 0, 1)), f.x),
                     lerp(RockHash(i + float3(0, 1, 1)), RockHash(i + float3(1, 1, 1)), f.x), f.y), f.z);
}

// Ridged: sharp cracks where the noise crosses its middle
float RockRidge(float3 x) { return 1.0 - abs(2.0 * RockNoise(x) - 1.0); }

void RockDetail(float3 positionWS, float bare, inout float3 n, inout half3 albedo)
{
    // stretched along the vertical a little, so the cracks run with the slope like joints in rock
    const float3 scale = float3(1.0, 1.6, 1.0);
    float3 bump = 0;
    float  grain = 0, shown = 0;
    float  freq = 22.0, amp = 0.006; // world units (a tile is about 1)
    [unroll] for (int o = 0; o < 3; o++)
    {
        float3 p    = positionWS * scale * freq + o * 17.0;
        float  fade = saturate((0.6 - length(fwidth(p))) / 0.4); // gone below ~2 pixels a cycle
        if (fade > 0.001)
        {
            float h  = RockRidge(p);
            float e  = 0.2;
            float3 g = float3(RockRidge(p + float3(e, 0, 0)), RockRidge(p + float3(0, e, 0)), RockRidge(p + float3(0, 0, e))) - h;
            bump  += g / e * scale * freq * amp * fade;
            grain += (h - 0.5) * fade * (o == 2 ? 1.4 : 1.0);
            shown  = max(shown, fade);
        }
        freq *= 2.3; amp *= 0.45;
    }
    float k = lerp(0.3, 1.0, bare); // snow and forest get a softer version
    bump -= n * dot(bump, n);       // only along the surface
    n = normalize(n - bump * k);
    albedo *= clamp(1.0 + 0.3 * grain * k * shown, 0.7, 1.2);
}
