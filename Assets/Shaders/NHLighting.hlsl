// Lighting shared by the game's lit URP shaders (HexTerrain, River, RockMass, MapFeature): what the
// Built-in pipeline's Lambert surface shaders gave them, so moving to URP kept the look. The main
// light with its shadows, point lights (PhenomenonFx) and the sky's ambient (spherical harmonics).
// Plus the renderer's screen-space ambient occlusion (NHOcclusion), which each shader takes in
// itself rather than having it darken the whole image: the hex tiles fade it out at their rims,
// or the grooves between tiles would read as black outlines (HexTerrain).
//
// A pass that includes this needs, besides URP's Lighting.hlsl:
//   #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
//   #pragma multi_compile _ _ADDITIONAL_LIGHTS
//   #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
//   #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
#ifndef NH_LIGHTING_INCLUDED
#define NH_LIGHTING_INCLUDED

// Point lights, Lambert, unshadowed
half3 NHAdditionalLambert(float3 positionWS, half3 normalWS)
{
    half3 sum = 0;
#if defined(_ADDITIONAL_LIGHTS)
    uint count = GetAdditionalLightsCount();
    for (uint li = 0u; li < count; li++)
    {
        Light l = GetAdditionalLight(li, positionWS);
        sum += l.color * (l.distanceAttenuation * saturate(dot(normalWS, l.direction)));
    }
#endif
    return sum;
}

Light NHMainLight(float3 positionWS)
{
    return GetMainLight(TransformWorldToShadowCoord(positionWS));
}

// Ambient occlusion at this pixel (positionCS: the fragment's SV_POSITION): x for direct light,
// y for ambient; 1 where SSAO is off
half2 NHOcclusion(float4 positionCS)
{
#if defined(_SCREEN_SPACE_OCCLUSION)
    AmbientOcclusionFactor ao = GetScreenSpaceAmbientOcclusion(GetNormalizedScreenSpaceUV(positionCS));
    return half2(ao.directAmbientOcclusion, ao.indirectAmbientOcclusion);
#else
    return half2(1, 1);
#endif
}

// Diffuse light falling on a surface: multiply the albedo by it. ao from NHOcclusion.
half3 NHLambertLight(float3 positionWS, half3 normalWS, half2 ao)
{
    Light main = NHMainLight(positionWS);
    return main.color * (saturate(dot(normalWS, main.direction)) * main.shadowAttenuation * ao.x)
         + NHAdditionalLambert(positionWS, normalWS) * ao.x
         + SampleSH(normalWS) * ao.y;
}

// Built-in's Luminance() in Gamma colour space (the project's: Player Settings), so terrain shading
// that compares a texel with the texture's average comes out as it did
half NHLum(half3 c) { return dot(c, half3(0.22, 0.707, 0.071)); }

#endif
