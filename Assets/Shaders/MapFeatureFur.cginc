// Fur for MapFeature.shader; needs _Fur declared first: x amount (0 = none, up to 1.25 for woolly
// coats), y strands per object-space unit, z feathers (0 = none, 1 = plain-coloured birds),
// w feather rows per object-space unit (World/AnimalFur sets them per renderer).
// Feathers (FeatherShade): overlapping rows of rounded feathers from head to tail, each with a
// darker trailing edge, a pale shaft and its own shade, so a plain-coloured bird isn't a smooth
// painted shape.
//
// The models have no UVs, so the coat is procedural, in object space (it stays put as the animal
// walks): fine strands combed down and back along the surface (the models face +Z), varying in
// shade, over coarser tufts. Each scale fades out where it would be finer than a pixel, so on the
// map, far away, only the tufts and the lighting remain. FurLight replaces Lambert's hard terminator
// with light that wraps round the body and a sheen at the silhouette, the way hair scatters it.
#ifndef MAP_FEATURE_FUR_INCLUDED
#define MAP_FEATURE_FUR_INCLUDED

float FurHash(float3 p)
{
    p = frac(p * 0.3183099 + 0.1);
    p *= 17.0;
    return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float FurNoise(float3 p)
{
    float3 i = floor(p), f = frac(p);
    float3 u = f * f * (3.0 - 2.0 * f);
    return lerp(lerp(lerp(FurHash(i),                   FurHash(i + float3(1, 0, 0)), u.x),
                     lerp(FurHash(i + float3(0, 1, 0)), FurHash(i + float3(1, 1, 0)), u.x), u.y),
                lerp(lerp(FurHash(i + float3(0, 0, 1)), FurHash(i + float3(1, 0, 1)), u.x),
                     lerp(FurHash(i + float3(0, 1, 1)), FurHash(i + float3(1, 1, 1)), u.x), u.y), u.z);
}

// One layer of feathers: rows across `along` (head to tail), feathers side by side across
// `lateral`, each row shifted half a feather like brickwork. Returns a shade around 1.
float FeatherRows(float along, float lateral)
{
    float row = floor(along);
    lateral += row * 0.5;
    float col = floor(lateral);
    float fl = frac(lateral) - 0.5;
    float f = frac(along) + fl * fl * 1.4;            // rounded tips: the edge curves back at the sides
    // no drawn edges (thin dark lines round every feather read as stitching): each feather has
    // its own tone and is a little darker where it tucks under the row in front
    float tuck = smoothstep(0.0, 0.45, f) * (1.0 - smoothstep(0.7, 1.15, f));
    float tone = (FurHash(float3(row, col, 3.7)) - 0.5) * 0.12;
    return 0.97 + tone + 0.05 * tuck;
}

// Shade multiplier (around 1) for feathers at object-space posOS (models face +Z: tips point back).
// bare = 1 where the model marks a bare part (beak, scaly legs: vertex alpha 0.3, nh_pal_bird).
// The rows sweep back from the midline in chevrons and wander (a bird's feather tracts), rather
// than running round the body in straight hoops, which made it look knitted. Bare legs: on ground
// walkers (_StrideLegs.x, the hips, set) the feathers end at the top of the shank.
float FeatherShade(float3 posOS, float3 normalOS, float bareMark)
{
    float3 p = posOS * _Fur.w;
    float3 n = normalize(normalOS);
    float wander = (FurNoise(p * 0.18 + 5.3) - 0.5) * 2.2;
    float along = -p.z + p.y * 0.25 + abs(p.x) * 0.55 + wander; // toward the tail, a little down, back from the midline
    float seen = saturate(1.6 - length(fwidth(float2(along, p.x + p.y))) * 2.4); // (derivatives before the branch)
    if (_Fur.z <= 0.0) return 1.0;
    // two lateral directions blended by the surface's facing: sides use height, back and belly width
    float side = FeatherRows(along, p.y * 1.1);
    float top  = FeatherRows(along, p.x * 1.1);
    float w = saturate(abs(n.x) * 1.4 - 0.2);
    float shade = lerp(top, side, w);
    float hip = _StrideLegs.x;
    float bare = hip > 0 ? 1.0 - smoothstep(hip - _StrideLegs.y * 0.45, hip - _StrideLegs.y * 0.3, posOS.y) : 0.0;
    return lerp(1.0, shade, seen * saturate(_Fur.z) * (1.0 - max(bare, bareMark)));
}

// Horn and ivory (tools/blender nh_model.HORN_ALPHA, IVORY_ALPHA): vertex alpha 0.08..0.2 marks
// horns, tusks, ossicones and the like, which take no coat and have their own sheen (HornLight).
// 0 = not horn, 1 = keratin horn (alpha below 0.14: glossy), 2 = ivory and bone (a softer sheen).
float HornKind(float alpha)
{
    return alpha > 0.08 && alpha < 0.2 ? (alpha < 0.14 ? 1.0 : 2.0) : 0.0;
}

// Shade multiplier (around 1) on horn: fine growth streaks and a little mottling, fading out
// where they would be finer than a pixel
float HornShade(float3 posOS, float kind)
{
    float3 p = posOS * 70.0;
    float seen = saturate(1.6 - length(fwidth(p)) * 2.2);
    float streak = FurNoise(p * float3(1.0, 0.35, 1.0)) * 0.6 + FurNoise(p * 2.7 + 4.1) * 0.4;
    float mottle = FurNoise(posOS * 9.0 + 2.3);
    if (kind <= 0.0) return 1.0;
    return lerp(1.0, 0.9 + 0.2 * streak, seen) * (0.94 + 0.12 * mottle);
}

// Highlight on horn (added to the direct light): tight and bright on keratin, broad on ivory
half3 HornLight(half3 n, half3 lightDir, half3 viewDir, float kind)
{
    if (kind <= 0.0) return 0;
    half3 h = normalize(lightDir + viewDir);
    half power = kind < 1.5 ? 56.0 : 20.0;
    half amount = kind < 1.5 ? 0.38 : 0.2;
    return pow(saturate(dot(n, h)), power) * amount * saturate(dot(n, lightDir) * 4.0);
}

// Shade multiplier (around 1) for the coat at object-space point posOS with normal normalOS
float FurShade(float3 posOS, float3 normalOS, float alpha)
{
    float horn = HornKind(alpha);
    float bareMark = (alpha > 0.2 && alpha < 0.4) || horn > 0.0 ? 1.0 : 0.0; // bare parts (nh_pal_bird.mark_bare), horn
    float feathers = FeatherShade(posOS, normalOS, bareMark); // birds (no fur): their feathers instead
    float amount = saturate(_Fur.x);
    float3 p = posOS * _Fur.y;
    float3 n = normalize(normalOS);

    // the comb direction in the surface: back and down, straight down where the surface faces back
    float3 comb = float3(0, -0.55, -1);
    float3 dir = comb - n * dot(comb, n);
    dir = dot(dir, dir) > 1e-4 ? normalize(dir) : float3(0, -1, 0);

    // squash the noise along the strands, more for longer coats, so it draws streaks
    float squash = lerp(0.8, 0.92, saturate(_Fur.x - 0.25));
    float3 q = p - dir * dot(p, dir) * squash;

    float3 qt = q * 0.16 + 3.7;
    float strandsSeen = saturate(1.6 - length(fwidth(q)) * 2.2);  // (derivatives before the branch)
    float tuftsSeen   = saturate(1.6 - length(fwidth(qt)) * 2.2);
    float hornShade = HornShade(posOS, horn);
    if (horn > 0.0) return hornShade;   // horn and ivory: no coat
    if (amount <= 0.0) return feathers; // every other prop on the map: no coat (1 unless feathered)
    float strand = FurNoise(q) * 0.6 + FurNoise(q * 2.3 + 7.1) * 0.4;
    float tuft = FurNoise(qt);

    float shade = lerp(1.0, 0.74 + 0.46 * strand, strandsSeen) * lerp(1.0, 0.84 + 0.3 * tuft, tuftsSeen);
    return lerp(1.0, shade, amount);
}

// Direct light on fur: wrapped diffuse plus a sheen toward the silhouette on the lit side
// (amount 0 gives plain Lambert: albedo * ndotl)
half3 FurLight(half3 albedo, half3 n, half3 lightDir, half3 viewDir, half amount)
{
    half ndl  = dot(n, lightDir);
    half w    = 0.45 * saturate(amount);
    half diff = saturate((ndl + w) / (1.0 + w));
    half rim  = pow(1.0 - saturate(dot(n, viewDir)), 3.0) * saturate(ndl + 0.6) * 0.35 * saturate(amount);
    return albedo * diff + lerp(albedo, half3(1, 1, 1), 0.35) * rim;
}

#endif
