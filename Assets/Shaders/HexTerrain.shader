// Terrain skin for hex tiles (URP).
// The texture is projected in world space (top: XZ, sides: XY/ZY), so it tiles
// seamlessly across neighbouring hexes instead of repeating per tile.
// _Color is a tint driven per-cell by HexCell's MaterialPropertyBlock (highlight, move targets).
// Also per cell (HexGrid.SetGroundLook): _Recolor repaints the ground texture's shading in another
// colour (white or red sand, dark gravel…), _CliffTint colours its rock faces, _Shore its beach.
// A large-scale pattern sampled from the same texture breaks up the repeats across wide areas.
//
// Ported line for line from the Built-in SubShader the game rendered with until 2026-12-03
// (git history), lit the same way (NHLighting.hlsl).
Shader "NaturalHistory/HexTerrain"
{
    Properties
    {
        _BaseMap      ("Texture", 2D) = "white" {}
        _Color        ("Tint", Color) = (1, 1, 1, 1)
        _Tiling       ("World Tiling (texture repeats per unit)", Float) = 0.35
        _SideDarken   ("Side Darken", Range(0, 1)) = 0.35
        _EdgeDarken   ("Hex Edge Darken", Range(0, 1)) = 0.25
        _CliffTint    ("Cliff Rock Tint", Color) = (1, 0.97, 0.93, 1)
        // A tile whose own swell is a massif (HexGrid.SetGroundLook: a mountain or a hill, both built
        // from World/MapFeatureMeshes.CreateMassif): its cliff face skips the photographic _CliffTex
        // for the same procedural grain the massif itself is shaded with (RockDetail, MapFeatureFlap.cginc),
        // so a wall right under or beside a massif reads as the same rock continuing down, not a
        // different, photo-textured material glued on at the seam.
        [HideInInspector] _Massif ("Massif cliff (procedural rock, no texture)", Float) = 0
        _Land         ("Land (rock faces, surf)", Float) = 1
        [HideInInspector] _Recolor ("Ground recolour (rgb colour, a amount)", Vector) = (1, 1, 1, 0)
        [HideInInspector] _Shore   ("Beach (rgb sand colour, a 1 sand / 0 rock)", Vector) = (0.93, 0.8, 0.55, 0)
        [HideInInspector] _Flood   ("Floodplain wet hollows", Float) = 0
        [HideInInspector] _WrapShift ("Map wrap shift (set per cell)", Float) = 0
        // Across tile edges the textures meet by height (their light and shade, relative to each
        // texture's average): stones and tufts stand over the hollows of the neighbour's ground
        _BlendHeight  ("Edge blend: texture height weight", Range(0, 3)) = 0.7
        _BlendSoft    ("Edge blend: softness", Range(0.01, 0.5)) = 0.15
        // The texture's shading read as a relief this high (world units), so it catches the sun
        _Relief       ("Relief height (world units)", Range(0, 0.1)) = 0.025
        // Neighbour terrain textures, one per edge (set per cell by HexGrid for border blending)
        [HideInInspector] _EdgeTex0 ("Edge 0", 2D) = "white" {}
        [HideInInspector] _EdgeTex1 ("Edge 1", 2D) = "white" {}
        [HideInInspector] _EdgeTex2 ("Edge 2", 2D) = "white" {}
        [HideInInspector] _EdgeTex3 ("Edge 3", 2D) = "white" {}
        [HideInInspector] _EdgeTex4 ("Edge 4", 2D) = "white" {}
        [HideInInspector] _EdgeTex5 ("Edge 5", 2D) = "white" {}
        // Neighbour cliff rock, one per edge (set per cell by HexGrid): a different landform's wall
        // meeting this one's blends toward it near the shared edge instead of cutting straight from
        // one rock to the other.
        [HideInInspector] _CliffEdgeTex0 ("Cliff edge 0", 2D) = "white" {}
        [HideInInspector] _CliffEdgeTex1 ("Cliff edge 1", 2D) = "white" {}
        [HideInInspector] _CliffEdgeTex2 ("Cliff edge 2", 2D) = "white" {}
        [HideInInspector] _CliffEdgeTex3 ("Cliff edge 3", 2D) = "white" {}
        [HideInInspector] _CliffEdgeTex4 ("Cliff edge 4", 2D) = "white" {}
        [HideInInspector] _CliffEdgeTex5 ("Cliff edge 5", 2D) = "white" {}
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            float4 _BaseMap_TexelSize;
            half4  _Color;
            float  _Tiling;
            half   _SideDarken;
            half   _EdgeDarken;
            half4  _CliffTint;
            half   _Massif;
            half   _Land;
            float  _WrapShift;
            float4 _Recolor;
            float4 _Shore;
            half   _Flood;
            half   _BlendHeight;
            half   _BlendSoft;
            float  _Relief;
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
            TEXTURE2D(_CliffTex); SAMPLER(sampler_CliffTex); // rock texture for steep land faces (the Mountain terrain's), set globally by HexGrid

            // Blending into the neighbouring tiles across each edge, on every tile (since 2026-12-03;
            // before, only in the under view and round deserts). HexGrid sets per tile the texture,
            // tint (a = 1: blend) and world tiling (_EdgeScale, 0 = this tile's) of the terrain across
            // each edge: land with land, water with water.
            TEXTURE2D(_EdgeTex0); TEXTURE2D(_EdgeTex1); TEXTURE2D(_EdgeTex2);
            TEXTURE2D(_EdgeTex3); TEXTURE2D(_EdgeTex4); TEXTURE2D(_EdgeTex5);
            float4 _EdgeTint[6];
            float  _EdgeScale[6];
            float4 _EdgeRecolor[6]; // the neighbour's _Recolor (HexCell.GroundRecolor)
            // The neighbour's cliff rock across each edge (HexGrid.SetCliffEdgeBlends): a = 1 where
            // there is one to blend toward (a land neighbour), 0 where there's none (map edge, water).
            TEXTURE2D(_CliffEdgeTex0); TEXTURE2D(_CliffEdgeTex1); TEXTURE2D(_CliffEdgeTex2);
            TEXTURE2D(_CliffEdgeTex3); TEXTURE2D(_CliffEdgeTex4); TEXTURE2D(_CliffEdgeTex5);
            float4 _CliffEdgeTint[6];
            float  _HexApothem;
            float  _HexBlendWidth;
            float  _AntiTile;  // 1 on under-view seabed/lakebed tiles (HexCell.ShowUnder): hide the texture's repetition
            float  _Embers;    // a tile still smouldering after a wildfire (HexCell.SetCharred): the char texture's orange specks glow

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float2 hexUV      : TEXCOORD2;
                float  fogFactor  : TEXCOORD3;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS   = TransformObjectToWorldNormal(v.normalOS);
                o.hexUV      = v.uv;
                o.fogFactor  = ComputeFogFactor(pos.positionCS.z);
                return o;
            }

            // Explicit gradients: the sample sits inside a branch that varies across the tile
            half3 EdgeTex(int e, float2 uv, float2 dx, float2 dy)
            {
                switch (e)
                {
                    case 0:  return SAMPLE_TEXTURE2D_GRAD(_EdgeTex0, sampler_BaseMap, uv, dx, dy).rgb;
                    case 1:  return SAMPLE_TEXTURE2D_GRAD(_EdgeTex1, sampler_BaseMap, uv, dx, dy).rgb;
                    case 2:  return SAMPLE_TEXTURE2D_GRAD(_EdgeTex2, sampler_BaseMap, uv, dx, dy).rgb;
                    case 3:  return SAMPLE_TEXTURE2D_GRAD(_EdgeTex3, sampler_BaseMap, uv, dx, dy).rgb;
                    case 4:  return SAMPLE_TEXTURE2D_GRAD(_EdgeTex4, sampler_BaseMap, uv, dx, dy).rgb;
                    default: return SAMPLE_TEXTURE2D_GRAD(_EdgeTex5, sampler_BaseMap, uv, dx, dy).rgb;
                }
            }

            // The texture's average colour (its smallest mip)
            half3 EdgeTexAverage(int e)
            {
                switch (e)
                {
                    case 0:  return SAMPLE_TEXTURE2D_LOD(_EdgeTex0, sampler_BaseMap, 0.5, 12).rgb;
                    case 1:  return SAMPLE_TEXTURE2D_LOD(_EdgeTex1, sampler_BaseMap, 0.5, 12).rgb;
                    case 2:  return SAMPLE_TEXTURE2D_LOD(_EdgeTex2, sampler_BaseMap, 0.5, 12).rgb;
                    case 3:  return SAMPLE_TEXTURE2D_LOD(_EdgeTex3, sampler_BaseMap, 0.5, 12).rgb;
                    case 4:  return SAMPLE_TEXTURE2D_LOD(_EdgeTex4, sampler_BaseMap, 0.5, 12).rgb;
                    default: return SAMPLE_TEXTURE2D_LOD(_EdgeTex5, sampler_BaseMap, 0.5, 12).rgb;
                }
            }

            // Slope of the ground texture's shading read as a height field (Relief), per world unit
            // along x and z. The step grows with the mip level, so far away it stays smooth.
            float2 ReliefSlope(float2 suv, float2 gx, float2 gy)
            {
                float  step  = max(1.5 * _BaseMap_TexelSize.x, max(length(gx), length(gy)));
                half   h0    = NHLum(SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, suv, gx, gy).rgb);
                half   hx    = NHLum(SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, suv + float2(step, 0), gx, gy).rgb);
                half   hz    = NHLum(SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, suv + float2(0, step), gx, gy).rgb);
                float2 perUV = float2(hx - h0, hz - h0) / step;      // height (0..1) per texture unit
                return perUV * (_Tiling * _BaseMap_ST.xy) * _Relief; // world height per world unit
            }

            // Distance from the tile's edge e (facing 60e + 30 degrees clockwise from +Z) toward the centre
            float EdgeDist(int e, float2 local)
            {
                float a = radians(60.0 * e + 30.0);
                return _HexApothem - dot(local, float2(sin(a), cos(a)));
            }

            half3 CliffEdgeTex(int e, float2 uv)
            {
                switch (e)
                {
                    case 0:  return SAMPLE_TEXTURE2D(_CliffEdgeTex0, sampler_CliffTex, uv).rgb;
                    case 1:  return SAMPLE_TEXTURE2D(_CliffEdgeTex1, sampler_CliffTex, uv).rgb;
                    case 2:  return SAMPLE_TEXTURE2D(_CliffEdgeTex2, sampler_CliffTex, uv).rgb;
                    case 3:  return SAMPLE_TEXTURE2D(_CliffEdgeTex3, sampler_CliffTex, uv).rgb;
                    case 4:  return SAMPLE_TEXTURE2D(_CliffEdgeTex4, sampler_CliffTex, uv).rgb;
                    default: return SAMPLE_TEXTURE2D(_CliffEdgeTex5, sampler_CliffTex, uv).rgb;
                }
            }

            // The same procedural rock grain the massif itself is shaded with up close (World/
            // MapFeatureMeshes.CreateMassif, RockDetail in MapFeatureFlap.cginc), ported in rather than
            // shared, since that file's ApplyFlap/other helpers need properties this shader doesn't
            // declare. World-space, so it lines up seamlessly across neighbouring tiles.
            float MassifHash(float3 p)
            {
                p = frac(p * 0.3183099 + 0.1) * 17.0;
                return frac(p.x * p.y * p.z * (p.x + p.y + p.z));
            }
            float MassifNoise(float3 x)
            {
                float3 i = floor(x), f = frac(x);
                f = f * f * (3.0 - 2.0 * f);
                return lerp(lerp(lerp(MassifHash(i),                   MassifHash(i + float3(1, 0, 0)), f.x),
                                 lerp(MassifHash(i + float3(0, 1, 0)), MassifHash(i + float3(1, 1, 0)), f.x), f.y),
                            lerp(lerp(MassifHash(i + float3(0, 0, 1)), MassifHash(i + float3(1, 0, 1)), f.x),
                                 lerp(MassifHash(i + float3(0, 1, 1)), MassifHash(i + float3(1, 1, 1)), f.x), f.y), f.z);
            }
            float MassifRidge(float3 x) { return 1.0 - abs(2.0 * MassifNoise(x) - 1.0); }

            half3 MassifGrain(float3 positionWS)
            {
                float grain = 0, shown = 0, freq = 22.0;
                [unroll] for (int o = 0; o < 3; o++)
                {
                    float3 p = positionWS * float3(1.0, 1.6, 1.0) * freq + o * 17.0;
                    float fade = saturate((0.6 - length(fwidth(p))) / 0.4); // gone below ~2 pixels a cycle
                    if (fade > 0.001)
                    {
                        grain += (MassifRidge(p) - 0.5) * fade * (o == 2 ? 1.4 : 1.0);
                        shown  = max(shown, fade);
                    }
                    freq *= 2.3;
                }
                // The massif's own rock colour (MapFeatureMeshes.CreateMassif ColorAt) times the tint, a
                // steep face's shade. _CliffTint alone is only that tint (about 1), meant to multiply a
                // rock colour, never to be one: shown bare it came out near white. Mottled by soft
                // noise, not the massif's height bands: on a sheer wall those read as zebra stripes.
                const half3 rockLight = half3(0.46, 0.42, 0.38), rockDark = half3(0.36, 0.33, 0.31);
                float detail = MassifNoise(positionWS * 2.0) * 0.6 + MassifNoise(positionWS * 5.0 + 31.0) * 0.4;
                half3 rock   = lerp(rockLight, rockDark, smoothstep(0.3, 0.7, detail));
                return rock * _CliffTint.rgb * 0.8 * clamp(1.0 + 0.3 * grain * shown, 0.7, 1.2);
            }

            // Bare rock on steep land faces, darker and wet near the waterline. cw1/cw2 (0..1, from
            // _CliffEdgeTint[e].a times how close this point is to edge e1/e2): how much this point's
            // rock leans toward the neighbouring tile's own cliff rock across its nearest edge(s), so
            // two different landforms' walls (a mesa's granite against a Danxia cliff's red sandstone,
            // say) meet in a soft gradient along the shared edge instead of a hard line, matching
            // exactly what the neighbour blends toward on its own side.
            half3 CliffRock(float3 worldPos, float3 p, float3 n, int e1, int e2, half cw1, half cw2)
            {
                float2 uv = n.y > 0.5 ? p.xz : (abs(n.x) > abs(n.z) ? p.zy : p.xy);
                half3 rock = _Massif > 0.5 ? MassifGrain(worldPos)
                           : SAMPLE_TEXTURE2D(_CliffTex, sampler_CliffTex, uv * 1.5).rgb * _CliffTint.rgb;
                half a1 = saturate(_CliffEdgeTint[e1].a) * cw1, a2 = saturate(_CliffEdgeTint[e2].a) * cw2;
                if (a1 + a2 > 0.001)
                {
                    half3 r1 = CliffEdgeTex(e1, uv * 1.5) * _CliffEdgeTint[e1].rgb;
                    half3 r2 = CliffEdgeTex(e2, uv * 1.5) * _CliffEdgeTint[e2].rgb;
                    rock = (rock + r1 * a1 + r2 * a2) / (1.0 + a1 + a2);
                }
                return rock * lerp(0.7, 1.0, saturate((worldPos.y - 0.02) / 0.1));
            }

            // The tile's colour (_Color) multiplies the rock after CliffRock, so on its own it would still
            // cut from one tile's tint to the next along the shared edge even though the rock texture
            // blends. This ratio makes that multiplier lean toward the neighbour's colour (_EdgeTint)
            // by the same weights CliffRock uses, so the product is the blend of both tiles' colours.
            half3 CliffTintRatio(int e1, int e2, half cw1, half cw2)
            {
                half a1 = saturate(_CliffEdgeTint[e1].a) * cw1 * step(0.5, _EdgeTint[e1].a);
                half a2 = saturate(_CliffEdgeTint[e2].a) * cw2 * step(0.5, _EdgeTint[e2].a);
                half3 own = max(_Color.rgb, 0.01);
                half3 mixed = (own + _EdgeTint[e1].rgb * a1 + _EdgeTint[e2].rgb * a2) / (1.0 + a1 + a2);
                return mixed / own;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float3 n   = normalize(i.normalWS);
                float3 p   = (i.positionWS - float3(_WrapShift, 0, 0)) * _Tiling;
                bool   top = n.y > (_Land > 0.5 ? 0.35 : 0.5); // land slopes keep the ground texture; only cliffs are rock

                float2 uv = top ? p.xz : (abs(n.x) > abs(n.z) ? p.zy : p.xy);
                float2 suv = uv * _BaseMap_ST.xy + _BaseMap_ST.zw;
                float2 suvDx = ddx(p.xz * _BaseMap_ST.xy), suvDy = ddy(p.xz * _BaseMap_ST.xy); // the top projection's, for Relief
                half3 albedo = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, suv).rgb;
                // embers: the pure orange-red specks of the char texture (Charred.png), nothing else is that red
                half ember = _Embers > 0 && top ? saturate((albedo.r - albedo.g * 1.8 - 0.08) * 5.0) * _Embers : 0;
                // Anti-tiling: mix in a copy turned 37° and scaled 0.79, the mix wandering over the
                // floor, so a small repeating pattern (mats, stromatolites) shows no rows or stripes
                if (top && _AntiTile > 0.5)
                {
                    float2 ruv = float2(uv.x * 0.799 - uv.y * 0.602, uv.x * 0.602 + uv.y * 0.799) * 0.79 + 0.37;
                    half3 other = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, ruv * _BaseMap_ST.xy).rgb;
                    float wander = sin(p.x * 0.9 + sin(p.z * 0.7) * 1.3) * sin(p.z * 0.8 + sin(p.x * 0.6) * 1.1) * 0.5 + 0.5;
                    albedo = lerp(albedo, other, smoothstep(0.2, 0.8, wander));
                }

                // Repaint in this tile's sand/soil colour (land only), keeping the texture's light and
                // shade relative to its average (the smallest mip)
                half avgLum = NHLum(SAMPLE_TEXTURE2D_LOD(_BaseMap, sampler_BaseMap, uv * _BaseMap_ST.xy, 12).rgb);
                half lum    = NHLum(albedo);
                albedo = lerp(albedo, _Recolor.rgb * (lum / max(avgLum, 0.05)), _Recolor.a * _Land);
                // Large, soft patches: the same texture ~12x larger, at an angle, as a shade around 1
                float2 macroUV = float2(p.x * 0.083 + p.z * 0.047, p.z * 0.083 - p.x * 0.047);
                half macroDev = top ? NHLum(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, macroUV).rgb) - avgLum : 0;
                if (top) albedo *= 1.0 + clamp(macroDev, -0.25, 0.25) * lerp(0.6, 1.1, _Land) * (_AntiTile > 0.5 ? 0.25 : 1.0); // big diagonal bands of a patterned bed: barely
                // Floodplains: dark, wet hollows and pools of standing water where the large-scale
                // pattern dips, a finer pattern breaking up their outlines
                if (top && _Flood > 0.01)
                {
                    half fineDev = NHLum(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, float2(p.z * 0.083 + p.x * 0.047, p.x * 0.083 - p.z * 0.047) * 2.7).rgb) - avgLum;
                    half dip  = -macroDev - fineDev * 0.5;
                    half wet  = smoothstep(0.04, 0.1, dip) * _Flood;
                    half pool = smoothstep(0.11, 0.16, dip) * _Flood;
                    albedo = lerp(albedo, albedo * half3(0.62, 0.7, 0.6), wet * 0.8);
                    albedo = lerp(albedo, half3(0.3, 0.42, 0.45), pool * 0.85);
                }

                // Blend into the neighbours' textures near each edge (nearest edge and, near a corner,
                // the next one), so adjacent tiles meet without a hard line. Each neighbour weighs 1 at
                // the border and 0 at _HexBlendWidth in, against 1 for this tile; then the textures'
                // heights (shading relative to each one's average) decide which shows, so the border
                // follows the stones and tufts instead of a straight fade. Both tiles of an edge weigh
                // the same pair equally at the border, so they agree there.
                float2 wp = (i.positionWS - float3(_WrapShift, 0, 0)).xz;
                float2 dx = ddx(wp), dy = ddy(wp); // outside the branch: derivatives need uniform flow
                half   blendEdge = 0;              // how much of the neighbours the rim shows (no rim line there)
                // Which of the tile's 6 edges this point is nearest (and, close to a corner, the next
                // one too) and how close, 0..1: shared by the ground blend below (top faces only) and
                // the cliff-rock blend (every face, since a wall stands right on its edge)
                float2 local  = i.positionWS.xz - UNITY_MATRIX_M._m03_m23;
                float  angle  = atan2(local.x, local.y);
                float  sector = (angle < 0 ? angle + TWO_PI : angle) / (PI / 3.0);
                int    e1     = (int)floor(sector) % 6;
                int    e2     = frac(sector) < 0.5 ? (e1 + 5) % 6 : (e1 + 1) % 6;
                half   prox1  = 1.0 - smoothstep(0.0, _HexBlendWidth, EdgeDist(e1, local));
                half   prox2  = 1.0 - smoothstep(0.0, _HexBlendWidth, EdgeDist(e2, local));
                [branch] if (top)
                {
                    half   w1     = saturate(_EdgeTint[e1].a) * prox1; // a < 0: land next to water (Water.shader)
                    half   w2     = saturate(_EdgeTint[e2].a) * prox2;
                    blendEdge = max(w1, w2);
                    if (w1 + w2 > 0.001)
                    {
                        float s1 = _EdgeScale[e1] > 0 ? _EdgeScale[e1] : _Tiling;
                        float s2 = _EdgeScale[e2] > 0 ? _EdgeScale[e2] : _Tiling;
                        half3 t1 = EdgeTex(e1, wp * s1, dx * s1, dy * s1);
                        half3 t2 = EdgeTex(e2, wp * s2, dx * s2, dy * s2);
                        half  l1 = NHLum(t1), a1 = NHLum(EdgeTexAverage(e1));
                        half  l2 = NHLum(t2), a2 = NHLum(EdgeTexAverage(e2));
                        // the neighbours' ground recoloured as they show it (Recolor above)
                        t1 = lerp(t1, _EdgeRecolor[e1].rgb * (l1 / max(a1, 0.05)), _EdgeRecolor[e1].a * _Land);
                        t2 = lerp(t2, _EdgeRecolor[e2].rgb * (l2 / max(a2, 0.05)), _EdgeRecolor[e2].a * _Land);
                        half3 n1 = t1 * _EdgeTint[e1].rgb / max(_Color.rgb, 0.01);
                        half3 n2 = t2 * _EdgeTint[e2].rgb / max(_Color.rgb, 0.01);
                        half  tot = 1.0 + w1 + w2;
                        half  h0 = (lum - avgLum) * _BlendHeight + 1.0 / tot;
                        half  h1 = (l1 - a1) * _BlendHeight + w1 / tot;
                        half  h2 = (l2 - a2) * _BlendHeight + w2 / tot;
                        half  floorH = max(h0, max(h1, h2)) - _BlendSoft;
                        half  b0 = max(h0 - floorH, 0), b1 = max(h1 - floorH, 0), b2 = max(h2 - floorH, 0);
                        albedo = (albedo * b0 + n1 * b1 + n2 * b2) / (b0 + b1 + b2);
                    }
                }

                float r = length(i.hexUV - 0.5) * 2.0; // 0 at the centre, 1 at the corners
                if (top)
                {
                    albedo *= 1.0 - _EdgeDarken * smoothstep(0.72, 1.0, r) * (1.0 - blendEdge);
                    // Steep land slopes (a mountain tile's ground falling to a lower neighbour round the
                    // massif's foot, the ledges and caps of a sea cliff) turn to bare rock as they steepen:
                    // the ground texture, projected from above, streaked down them as stretched polygons.
                    // The rock is projected from the side, as on the walls; gentle slopes keep the ground.
                    half steepRock = _Land * (1.0 - smoothstep(0.55, 0.8, n.y));
                    if (steepRock > 0.001) albedo = lerp(albedo, CliffRock(i.positionWS, p, float3(n.x, 0, n.z), e1, e2, prox1, prox2) * lerp(1.0, CliffTintRatio(e1, e2, prox1, prox2), _Land), steepRock);
                }
                else
                {
                    albedo = lerp(albedo * (1.0 - _SideDarken), CliffRock(i.positionWS, p, n, e1, e2, prox1, prox2) * CliffTintRatio(e1, e2, prox1, prox2), _Land);
                }
                albedo *= _Color.rgb;

                // On land: bare rock just above the sea (cliff foot, boulder apron), then a line of surf
                float y = i.positionWS.y;
                // (on steep faces only, the cliffs: a low coast's slope keeps its ground right down to the water)
                half steep = top ? 0.0 : 1.0;
                half rock  = (1.0 - smoothstep(0.035, 0.055, y)) * _Land * steep;
                half surf  = smoothstep(0.012, 0.024, y) * (1.0 - smoothstep(0.034, 0.065, y)) * _Land * steep;
                // Low coasts: a beach of sand (or shingle and rock) on the slope down to the water
                half3 sand     = _Shore.rgb * lerp(0.9, 1.08, saturate(lum / max(avgLum, 0.05) * 0.5));
                half3 shoreCol = lerp(CliffRock(i.positionWS, p, n, e1, e2, prox1, prox2), sand, _Shore.a) * _Color.rgb;
                half  beach    = (1.0 - smoothstep(0.085, 0.115, y)) * _Land * _Shore.a * steep; // no sand band along low coasts: the ground runs into the water
                albedo = lerp(albedo, shoreCol, max(rock, beach));
                albedo = lerp(albedo, half3(0.93, 0.95, 0.97), surf * 0.85);

                // Ambient occlusion on the tile's top only, fading out toward its rim: the groove
                // between tiles and the walls of a height step would otherwise turn into black outlines
                half2 ao    = lerp(half2(1, 1), NHOcclusion(i.positionCS), top ? 1.0 - smoothstep(0.7, 0.9, r) : 0.0);
                // Relief: the ground texture's own shading as a height field on the tile's top
                if (top && _Relief > 0)
                {
                    float2 slope = ReliefSlope(suv, suvDx, suvDy);
                    n = normalize(n + float3(-slope.x, 0, -slope.y));
                }
                half3 color = albedo * NHLambertLight(i.positionWS, n, ao);
                if (ember > 0)
                {
                    float2 q = floor(i.positionWS.xz * 9.0);
                    half seed = frac(sin(dot(q, float2(12.9898, 78.233))) * 43758.5453);
                    half flicker = 0.45 + 0.55 * saturate(sin(_Time.y * (1.5 + 2.5 * seed) + seed * 50.0) * 0.5 + 0.5);
                    color += half3(2.4, 0.6, 0.1) * ember * flicker * (1.0 - blendEdge * 0.8);
                }
                return half4(MixFog(color, i.fogFactor), 1);
            }
            ENDHLSL
        }

        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On
            ColorMask 0

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; };

            float4 vert(Attributes v) : SV_POSITION
            {
                float3 posWS    = TransformObjectToWorld(v.positionOS.xyz);
                float3 normalWS = TransformObjectToWorldNormal(v.normalOS);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 lightDir = normalize(_LightPosition - posWS);
            #else
                float3 lightDir = _LightDirection;
            #endif
                float4 posCS = TransformWorldToHClip(ApplyShadowBias(posWS, normalWS, lightDir));
                return ApplyShadowClamping(posCS);
            }

            half4 frag() : SV_Target { return 0; }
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

            struct Attributes { float4 positionOS : POSITION; };

            float4 vert(Attributes v) : SV_POSITION { return TransformObjectToHClip(v.positionOS.xyz); }
            half4 frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
