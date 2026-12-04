// Sea and lake surface on the map (SaltWater / FreshWater terrain materials, URP). The water of
// one tile runs on into its neighbours' instead of being a flat plate per hex:
//  - Colour: each tile's depth tint (HexGrid.TileTint, _BaseTint) fades linearly from its centre to
//    the shared edges, where it meets the neighbour's (_EdgeTint), so the sea is one smooth field of
//    shallows, shelves and deeps.
//  - Waves: the terrain's painted wave texture, twice, at two sizes and angles drifting different
//    ways, so it never shows a repeat and the surface moves; its shading as a normal map gives the
//    light and the sun's glints something to catch.
//  - Shallows show the bottom (_Seabed) through the water, fading out with depth.
//  - Along the shore (edges whose neighbour is land: _EdgeTint.a < 0) a band of foam laps in.
//  - The hex grid stays readable as a faint line instead of a groove between plates.
// Highlights (move targets, selection) arrive in _Color on top of _BaseTint (HexCell.ApplyColor).
Shader "NaturalHistory/Water"
{
    Properties
    {
        _BaseMap      ("Wave texture", 2D) = "white" {}
        _Tiling       ("Wave texture repeats per unit", Float) = 0.35
        _Color        ("Tint (set per cell)", Color) = (1, 1, 1, 1)
        _Seabed       ("Bottom seen through the shallows", 2D) = "gray" {}
        _SeabedTiling ("Bottom repeats per unit", Float) = 0.3
        _Clarity      ("How deep the bottom stays visible (0..1 of the depth range)", Range(0, 1)) = 0.45
        _WaveSpeed    ("Wave drift (units per second)", Float) = 0.025
        _WaveNormal   ("Wave relief", Range(0, 4)) = 1.4
        _Gloss        ("Sun glint sharpness", Range(8, 512)) = 90
        _Glint        ("Sun glint strength", Range(0, 2)) = 0.55
        _Foam         ("Shore foam strength", Range(0, 1)) = 0.9
        _FoamWidth    ("Shore foam width (fraction of the tile)", Range(0.02, 0.6)) = 0.28
        _GridLine     ("Hex line darkness", Range(0, 0.5)) = 0.1
        [HideInInspector] _BaseTint  ("Depth tint without highlights (set per cell)", Color) = (1, 1, 1, 1)
        [HideInInspector] _WrapShift ("Map wrap shift (set per cell)", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            float4 _BaseMap_TexelSize;
            float  _Tiling;
            half4  _Color;
            half4  _BaseTint;
            float  _SeabedTiling;
            half   _Clarity;
            float  _WaveSpeed;
            half   _WaveNormal;
            half   _Gloss;
            half   _Glint;
            half   _Foam;
            half   _FoamWidth;
            half   _GridLine;
            float  _WrapShift;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fog

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "NHLighting.hlsl"

            TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap);
            TEXTURE2D(_Seabed);  SAMPLER(sampler_Seabed);

            // Per cell (HexGrid.UpdateEdgeBlendsSteps): the neighbour across each edge. rgb its depth
            // tint, a = 1 water, a = -1 land, a = 0 nothing (map edge, or a lake next to the sea).
            float4 _EdgeTint[6];
            float  _HexApothem;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float  fogFactor  : TEXCOORD2;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS   = TransformObjectToWorldNormal(v.normalOS);
                o.fogFactor  = ComputeFogFactor(pos.positionCS.z);
                return o;
            }

            // Distance from the tile's edge e (facing 60e + 30 degrees clockwise from +Z) toward the centre
            float EdgeDist(int e, float2 local)
            {
                float a = radians(60.0 * e + 30.0);
                return _HexApothem - dot(local, float2(sin(a), cos(a)));
            }

            // The wave texture's shading as a height: slope per world unit along x and z
            float2 WaveSlope(float2 uv, float uvPerUnit)
            {
                float step = 2.0 * _BaseMap_TexelSize.x;
                half h0 = NHLum(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv).rgb);
                half hx = NHLum(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv + float2(step, 0)).rgb);
                half hz = NHLum(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uv + float2(0, step)).rgb);
                return float2(hx - h0, hz - h0) / step * uvPerUnit;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float3 n0 = normalize(i.normalWS);
                bool   top = n0.y > 0.5;
                float2 wp  = (i.positionWS - float3(_WrapShift, 0, 0)).xz;
                float  t   = _Time.y * _WaveSpeed;

                // --- Depth tint: a smooth field over the tiles ---
                // Every water neighbour weighs 1 at the shared edge down to 0 at this tile's centre.
                // On an edge the two tiles weigh the same four tiles the same way (each other at 1,
                // the two at the edge's ends by distance), so they agree there and the field is smooth.
                float2 local  = i.positionWS.xz - UNITY_MATRIX_M._m03_m23;
                half3  tintSum = _BaseTint.rgb;
                half   wSum    = 1.0;
                float  landD   = 1e3; // distance to the nearest edge with land across it
                float  waterD  = 1e3; // … with water across it
                [unroll] for (int e = 0; e < 6; e++)
                {
                    float  d  = EdgeDist(e, local);
                    float4 nb = _EdgeTint[e];
                    if (nb.a > 0.5)
                    {
                        half w = saturate(1.0 - d / _HexApothem);
                        tintSum += nb.rgb * w;
                        wSum    += w;
                        waterD = min(waterD, d);
                    }
                    else if (nb.a < -0.5) landD = min(landD, d);
                }
                half3  tint   = tintSum / wSum;
                half3  highlight = _Color.rgb - _BaseTint.rgb; // move targets, selection… (HexCell.ApplyColor)
                // how deep: the depth tints run from bright shallows (~1.4) to dark deeps (~0.5)
                half   deep   = saturate((1.35 - NHLum(tint)) / 0.85);

                // --- Waves: the painted texture twice, drifting ---
                float  uvPerUnit = _Tiling * _BaseMap_ST.x;
                float2 uvA = wp * uvPerUnit + float2(t, t * 0.35);
                float2 rot = float2(wp.x * 0.809 - wp.y * 0.588, wp.x * 0.588 + wp.y * 0.809); // turned 36°
                float2 uvB = rot * uvPerUnit * 0.62 + float2(-t * 0.7, t * 0.55) + 0.31;
                half3  texA = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uvA).rgb;
                half3  texB = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, uvB).rgb;
                half3  waveMean = SAMPLE_TEXTURE2D_LOD(_BaseMap, sampler_BaseMap, 0.5, 12).rgb;
                half3  waves = max(waveMean + ((texA + texB) * 0.5 - waveMean) * 1.7, 0); // averaging halves the strokes' contrast: restore it
                half3  albedo = waves * (tint + highlight);

                float2 slope = (WaveSlope(uvA, uvPerUnit) + WaveSlope(uvB, uvPerUnit * 0.62)) * 0.5 * _WaveNormal * 0.02;
                float3 n = top ? normalize(float3(-slope.x, 1.0, -slope.y)) : n0;

                // --- The bottom through the shallows (bent a little by the waves) ---
                half   seen   = top ? (1.0 - smoothstep(0.0, _Clarity, deep)) * 0.4 : 0.0;
                half3  bottom = SAMPLE_TEXTURE2D(_Seabed, sampler_Seabed, wp * _SeabedTiling + slope * 0.6).rgb;
                bottom *= half3(0.62, 0.92, 1.0) * (NHLum(tint) * 0.9 + highlight); // seen through clear water: blue-green, as bright as the water
                albedo = lerp(albedo, bottom, seen);

                // --- Shore foam: lapping lines along edges that meet land ---
                half   band  = 1.0 - smoothstep(0.0, _FoamWidth * _HexApothem, landD);
                half   grain = NHLum(texB) * 2.0;
                half   lap   = saturate(sin(landD / _HexApothem * 38.0 - _Time.y * 1.3 + grain * 2.5) * 2.0 - 0.6);
                half   foam  = top ? saturate(band * band * (0.55 * lap + 0.45 * (1.0 - smoothstep(0.0, 0.035, landD))) * _Foam) : 0.0;
                albedo = lerp(albedo, half3(0.92, 0.96, 0.98), foam);

                // --- Faint hex line where two water tiles meet ---
                albedo *= 1.0 - _GridLine * (1.0 - smoothstep(0.0, 0.012, abs(waterD))) * (top ? 1.0 : 0.0);

                // --- Light: diffuse as the terrain, plus the sun's glints on the waves ---
                half2  ao    = NHOcclusion(i.positionCS);
                half3  color = albedo * NHLambertLight(i.positionWS, n, ao);
                Light  main  = NHMainLight(i.positionWS);
                half3  view  = GetWorldSpaceNormalizeViewDir(i.positionWS);
                half3  hv    = normalize(main.direction + view);
                half   glint = pow(saturate(dot(n, hv)), _Gloss) * _Glint * (1.0 - foam);
                color += glint * main.color * main.shadowAttenuation;
                // a little sky in the deeper water, more at a glancing angle
                half   fres  = pow(1.0 - saturate(dot(n, view)), 4.0) * (1.0 - seen);
                color = lerp(color, SampleSH(reflect(-view, n)) * 1.1, fres * 0.5);

                return half4(MixFog(color, i.fogFactor), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 vert(float4 positionOS : POSITION) : SV_POSITION { return TransformObjectToHClip(positionOS.xyz); }
            half4 frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
