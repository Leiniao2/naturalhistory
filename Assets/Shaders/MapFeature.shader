// Flat-shaded props on top of hex tiles (mountain peaks, trees).
// Albedo comes from mesh vertex colors, so every prop shares this one material.
// _Flap bends everything beyond |x| > _FlapRoot (object space) up or down about the body's long
// axis, so a single static mesh can beat its wings or fins; _Stride swings everything below the hips
// back and forth as legs; _Undulate / _Coil bend a straight body into a travelling wave or a
// resting coil (snakes, eels), or beat a fish's tail (whales' flukes: up and down, _UndulatePlane); _Lash whips flagella and cilia (protists); _Ooze reshapes an amoeba as it crawls. ColonyGroup
// drives them per renderer. _Sway rocks tall props gently back and forth, more toward the top
// (water plants on the seabed: HexGrid.Under uses a material with it set). _Fur draws a coat of
// hair on mammals (MapFeatureFur.cginc; World/AnimalFur sets it per renderer). Leaf clumps (vertex
// colour alpha 0) get a procedural leaf texture (MapFeatureLeaves.cginc). _Jaw swings a marked
// lower jaw open about its hinge (ApplyJaw; ColonyGroup.Jaw drives it). Horn and ivory (vertex
// colour alpha 0.08..0.2) take no coat and have their own sheen (MapFeatureFur HornKind). Insect
// wing membranes (vertex colour alpha 0.40..0.445, nh_model.WING_ALPHA) are see-through: the
// shader is opaque, so with MSAA on (_NHMsaa, Core/UserSettings) the colour pass covers only part
// of each pixel's samples (alpha to coverage) and the membrane blends smoothly into what lies
// behind; without MSAA part of its pixels are left out by a noise dither (ClipMembrane), not a
// ruled 4x4 one, which read as a window screen. The solid veins over them stay solid.
Shader "NaturalHistory/MapFeature"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        // A massif's foot (HexGrid.SetMassifGround): the ground texture of its tile and its world tiling, so
        // the grass or sand the foot borrows its colour from shows the same grain as the tile beside it
        [HideInInspector] _GroundTex ("Massif foot ground texture", 2D) = "white" {}
        [HideInInspector] _GroundTiling ("Massif foot ground tiling (0: none)", Float) = 0
        _Flap ("Wing angle (radians)", Float) = 0
        _FlapRoot ("Wing root (half body width)", Float) = 0
        _FlapSpan ("Wing tip (half span)", Float) = 1
        [HideInInspector] _FlapZone ("Wing zone: z from, z to, fade, on (2: above height x)", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Stride ("Leg swing (radians)", Float) = 0
        [HideInInspector] _StridePhase ("Leg cycle phase", Float) = 0
        [HideInInspector] _StrideLegs ("Hip height, leg length, leg z min, leg z max", Vector) = (0, 1, -1, 1)
        [HideInInspector] _StrideMode ("Leg pairs, all legs together, gallop, duty", Vector) = (2, 0, 0, 0)
        [HideInInspector] _StrideLegPos ("Leg positions: hind z, front z (fractions of z range), blend half-width, on", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Undulate ("Body wave amplitude (fraction of length)", Float) = 0
        [HideInInspector] _UndulatePhase ("Body wave phase", Float) = 0
        [HideInInspector] _UndulateBody ("Tail z, snout z, waves along the body, growth toward the tail", Vector) = (-1, 1, 1, 0.5)
        [HideInInspector] _UndulatePlane ("Body wave plane (0 = side to side, 1 = up and down)", Float) = 0
        [HideInInspector] _Coil ("Coiled (0..1), inner radius, ring spacing, head rise", Vector) = (0, 0.06, 0.055, 0.07)
        _Sway ("Sway: amplitude, full-sway height, speed, wavelength", Vector) = (0, 1, 1, 1)
        [HideInInspector] _Creature ("Animal: softer own shadow, mesh has no uv2, no uv3", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Fur ("Fur: amount, strands per unit, feathers, feather rows per unit", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Lash ("Flagella: beats per second (0 = still)", Float) = 0
        [HideInInspector] _Ooze ("Amoeba: amount, seed, pseudopods per second, on", Vector) = (0, 0, 0, 0)
        [HideInInspector] _OozeBody ("Amoeba: cell centre (object space), radius", Vector) = (0, 0, 0, 1)
        [HideInInspector] _Arms ("Sea star: swing (radians), seed, strokes per second, lift", Vector) = (0, 0, 0, 0)
        [HideInInspector] _ArmsBody ("Sea star: disc centre (object space), arm reach", Vector) = (0, 0, 0, 1)
        [HideInInspector] _Jaw ("Jaw open (radians)", Float) = 0
        [HideInInspector] _JawBounds ("Mesh bounds: min y, size y, min z, size z", Vector) = (0, 1, 0, 1)
        [HideInInspector] _Ends ("Worm quiver: amplitude, per second, phase", Vector) = (0, 0, 0, 0)
        [HideInInspector] _StencilRef ("Stencil: 1 for animals, so borders skip them", Int) = 0
        [HideInInspector] [Normal] _DetailNormal ("Detail normal map (species <Model>_N, UV channel 1)", 2D) = "bump" {}
        [HideInInspector] _DetailStrength ("Detail normal strength (0 = off)", Float) = 0
        [HideInInspector] _Burn ("Burnt by a wildfire: charred, embers glowing", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Coat ("Snow or dust left by a storm: colour, amount", Vector) = (0, 0, 0, 0)
        [HideInInspector] _CoatHow ("Storm coat: reach onto faces that don't face up, strongest cover", Vector) = (0, 1, 0, 0)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        // animals write 1 (SpeciesColonies), everything else 0: territory borders skip the 1s
        Stencil { Ref [_StencilRef] Comp Always Pass Replace }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        // GPU instancing: the animals of one species (same mesh, same material) draw in one call even
        // though each has its own pose. Everything ColonyGroup and SpeciesColonies set per renderer
        // through a MaterialPropertyBlock is a per-instance property below; the #defines after the
        // buffer let the shared .cginc code keep using the plain names. The texture (_DetailNormal)
        // can't be per instance, but every member of a species uses the same one. (Per-renderer
        // property blocks keep these draws off the SRP Batcher either way, so there is no
        // UnityPerMaterial buffer.)
        UNITY_INSTANCING_BUFFER_START(NHProps)
            UNITY_DEFINE_INSTANCED_PROP(half4,  _Color)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Flap)
            UNITY_DEFINE_INSTANCED_PROP(float,  _FlapRoot)
            UNITY_DEFINE_INSTANCED_PROP(float,  _FlapSpan)
            UNITY_DEFINE_INSTANCED_PROP(float4, _FlapZone)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Stride)
            UNITY_DEFINE_INSTANCED_PROP(float,  _StridePhase)
            UNITY_DEFINE_INSTANCED_PROP(float4, _StrideLegs)
            UNITY_DEFINE_INSTANCED_PROP(float4, _StrideMode)
            UNITY_DEFINE_INSTANCED_PROP(float4, _StrideLegPos)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Undulate)
            UNITY_DEFINE_INSTANCED_PROP(float,  _UndulatePhase)
            UNITY_DEFINE_INSTANCED_PROP(float4, _UndulateBody)
            UNITY_DEFINE_INSTANCED_PROP(float,  _UndulatePlane)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Coil)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Sway)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Fur)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Lash)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Ooze)
            UNITY_DEFINE_INSTANCED_PROP(float4, _OozeBody)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Arms)
            UNITY_DEFINE_INSTANCED_PROP(float4, _ArmsBody)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Jaw)
            UNITY_DEFINE_INSTANCED_PROP(float4, _JawBounds)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Ends)
            UNITY_DEFINE_INSTANCED_PROP(float,  _DetailStrength)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Creature)   // animals (SpeciesColonies.CreatureFlags): see NHAnimate, frag
            UNITY_DEFINE_INSTANCED_PROP(float4, _GroundFitA) // seabed props (HexGrid.Seabed)
            UNITY_DEFINE_INSTANCED_PROP(float4, _GroundFitB)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Burn)       // burnt plants (HexGrid.SetBurnt): see BurntAway, BurnShade
            UNITY_DEFINE_INSTANCED_PROP(float4, _Coat)       // snow or dust on plants (HexGrid.SetCoat): see CoatShade
            UNITY_DEFINE_INSTANCED_PROP(float4, _CoatHow)
            UNITY_DEFINE_INSTANCED_PROP(float,  _GroundTiling) // massif foot (GroundDetail)
        UNITY_INSTANCING_BUFFER_END(NHProps)
        #define _Color          UNITY_ACCESS_INSTANCED_PROP(NHProps, _Color)
        #define _Flap           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Flap)
        #define _FlapRoot       UNITY_ACCESS_INSTANCED_PROP(NHProps, _FlapRoot)
        #define _FlapSpan       UNITY_ACCESS_INSTANCED_PROP(NHProps, _FlapSpan)
        #define _FlapZone       UNITY_ACCESS_INSTANCED_PROP(NHProps, _FlapZone)
        #define _Stride         UNITY_ACCESS_INSTANCED_PROP(NHProps, _Stride)
        #define _StridePhase    UNITY_ACCESS_INSTANCED_PROP(NHProps, _StridePhase)
        #define _StrideLegs     UNITY_ACCESS_INSTANCED_PROP(NHProps, _StrideLegs)
        #define _StrideMode     UNITY_ACCESS_INSTANCED_PROP(NHProps, _StrideMode)
        #define _StrideLegPos   UNITY_ACCESS_INSTANCED_PROP(NHProps, _StrideLegPos)
        #define _Undulate       UNITY_ACCESS_INSTANCED_PROP(NHProps, _Undulate)
        #define _UndulatePhase  UNITY_ACCESS_INSTANCED_PROP(NHProps, _UndulatePhase)
        #define _UndulateBody   UNITY_ACCESS_INSTANCED_PROP(NHProps, _UndulateBody)
        #define _UndulatePlane  UNITY_ACCESS_INSTANCED_PROP(NHProps, _UndulatePlane)
        #define _Coil           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Coil)
        #define _Sway           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Sway)
        #define _Fur            UNITY_ACCESS_INSTANCED_PROP(NHProps, _Fur)
        #define _Lash           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Lash)
        #define _Ooze           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Ooze)
        #define _OozeBody       UNITY_ACCESS_INSTANCED_PROP(NHProps, _OozeBody)
        #define _Arms           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Arms)
        #define _ArmsBody       UNITY_ACCESS_INSTANCED_PROP(NHProps, _ArmsBody)
        #define _Jaw            UNITY_ACCESS_INSTANCED_PROP(NHProps, _Jaw)
        #define _JawBounds      UNITY_ACCESS_INSTANCED_PROP(NHProps, _JawBounds)
        #define _Ends           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Ends)
        #define _DetailStrength UNITY_ACCESS_INSTANCED_PROP(NHProps, _DetailStrength)
        #define _Creature       UNITY_ACCESS_INSTANCED_PROP(NHProps, _Creature)
        #define _GroundFitA     UNITY_ACCESS_INSTANCED_PROP(NHProps, _GroundFitA)
        #define _GroundFitB     UNITY_ACCESS_INSTANCED_PROP(NHProps, _GroundFitB)
        #define _Burn           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Burn)
        #define _Coat           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Coat)
        #define _CoatHow        UNITY_ACCESS_INSTANCED_PROP(NHProps, _CoatHow)
        #define _GroundTiling   UNITY_ACCESS_INSTANCED_PROP(NHProps, _GroundTiling)
        #define NH_GROUNDFIT_DECLARED // MapFeatureFlap.cginc: don't declare _GroundFitA/B again
        TEXTURE2D(_DetailNormal);
        SAMPLER(sampler_DetailNormal);
        TEXTURE2D(_GroundTex);
        SAMPLER(sampler_GroundTex);

        // A massif's foot where it borrows the neighbouring ground (band.y 3..3.9: World/MapFeatureMeshes
        // CreateMassif): that ground texture's light and shade, relative to its own average, on top of
        // the borrowed colour, projected in world space as the terrain tiles are (HexTerrain.shader)
        void GroundDetail(float3 positionWS, half cover, inout half3 albedo)
        {
            if (cover < 0.001 || _GroundTiling <= 0) return;
            float2 uv = positionWS.xz * _GroundTiling;
            half3 tex = SAMPLE_TEXTURE2D(_GroundTex, sampler_GroundTex, uv).rgb;
            half3 avg = SAMPLE_TEXTURE2D_LOD(_GroundTex, sampler_GroundTex, uv, 12).rgb;
            albedo *= lerp(1.0, clamp(tex / max(avg, 0.03), 0.3, 2.0), cover);
        }

        // Insect wing membranes: keep a share `keep` of their pixels, dropped by interleaved gradient
        // noise (an ordered 4x4 Bayer dither showed as a regular grid: a window screen on the wings)
        float _NHMsaa; // the MSAA samples (Core/UserSettings); 0 or 1: none
        bool IsMembrane(half alpha) { return alpha > 0.40 && alpha < 0.445; }
        void ClipMembrane(half alpha, float2 pixel, float keep)
        {
            if (!IsMembrane(alpha)) return;
            float n = frac(52.9829189 * frac(dot(floor(pixel), float2(0.06711056, 0.00583715))));
            clip(keep - n - 0.0001);
        }
        // The colour pass's coverage (alpha to coverage, AlphaToMask in ForwardLit): with MSAA a
        // membrane covers `keep` of each pixel and blends smoothly; without, it is dithered as above
        half MembraneCover(half alpha, float2 pixel, float keep)
        {
            if (!IsMembrane(alpha)) return 1;
            if (_NHMsaa > 1.5) return max(keep, 0.55); // (a camera without MSAA reads coverage as a 0.5 cut: then the membrane shows solid, not gone)
            ClipMembrane(alpha, pixel, keep);
            return 1;
        }

        #include "MapFeatureFlap.cginc"
        #include "MapFeatureFur.cginc"
        #include "MapFeatureLeaves.cginc"

        // Plants a wildfire has burnt (BurntLand -> HexGrid.SetBurnt; _Burn.x how charred, _Burn.y
        // embers still glowing): most of the leaf clumps are gone, whole clumps at a time (the leaf
        // texture's clump cells, in object space before any bending, so every pass agrees), the
        // rest shrivelled brown-black; trunks, stems and grass are black char with glowing embers.
        bool BurntAway(float3 posOS, half alpha)
        {
            if (_Burn.x <= 0 || alpha >= 0.02) return false;
            float freq = _NHLeafFreq > 0.0 ? _NHLeafFreq : 400.0;
            float clump = LeafCells(posOS * freq * 0.22 + 5.3).z;
            float bits  = LeafCells(posOS * freq * 0.55 + 1.7).z;
            return clump < 0.94 * _Burn.x || bits < 0.5 * _Burn.x;
        }

        void BurnShade(float3 posOS, half alpha, inout half3 albedo, out half3 glow)
        {
            glow = 0;
            if (_Burn.x <= 0) return;
            float freq = _NHLeafFreq > 0.0 ? _NHLeafFreq : 400.0;
            float3 c = LeafCells(posOS * freq * 0.35 + 3.1);
            half lum = dot(albedo, half3(0.3, 0.5, 0.2));
            if (alpha < 0.02) // the leaves left: scorched brown to black
                albedo = lerp(albedo, lerp(half3(0.035, 0.028, 0.024), half3(0.2, 0.1, 0.04), c.z * c.z * c.z) * (0.7 + 0.6 * lum), _Burn.x);
            else              // wood and stems: charcoal, cracked into a grain of darker and greyer bits
                albedo = lerp(albedo, half3(0.045, 0.04, 0.037) * (0.7 + 0.9 * c.z) * (0.85 + 0.3 * saturate(lum)), _Burn.x);
            // embers in a few of the cracks of the charred wood, flickering
            half crack = smoothstep(0.06, 0.0, c.y - c.x) * step(0.82, c.z) * (alpha < 0.02 ? 0.0 : 1.0);
            half flicker = 0.55 + 0.45 * sin(_Time.y * (2.0 + 3.0 * c.z) + c.z * 40.0);
            glow = half3(2.2, 0.55, 0.08) * crack * flicker * _Burn.y;
        }

        // Snow or dust a storm has left on plants (StormTraces -> HexGrid.SetCoat; _Coat.rgb its
        // colour, _Coat.a how much is left; _CoatHow.x how much of it clings to faces that don't face
        // up, .y its strongest cover): snow lies white on the tops, dust coats more evenly but thinner.
        // It lies in drifts (clump cells in object space, as BurntAway), and as it goes the thin
        // places clear first. `shade` (the leaf texture's) keeps a little of the leaves showing through.
        void CoatShade(float3 posOS, float3 normalWS, half shade, inout half3 albedo)
        {
            if (_Coat.a <= 0) return;
            float freq   = _NHLeafFreq > 0.0 ? _NHLeafFreq : 400.0;
            float drift  = LeafCells(posOS * freq * 0.16 + 9.7).z;
            float facing = lerp(_CoatHow.x, 1.0, saturate(normalWS.y * 1.6 - 0.15));
            float left   = saturate((0.6 + 0.6 * drift - (1.0 - _Coat.a)) * 2.0);
            half cover   = saturate(facing * left) * _CoatHow.y;
            albedo = lerp(albedo, _Coat.rgb * lerp(1.0, shade, 0.5) * (0.92 + 0.12 * drift), cover);
        }

        // All the vertex animation, in object space. band.y > 0.5: banded rock, which never bends.
        // A mesh without the uv2 (band) or uv3 (flex) channel doesn't read zeros there on every
        // graphics API: on Metal the species models (which have only uv0 and the detail map's uv1)
        // read their detail UVs as rock bands, which blacked out patches of the animal, and as
        // wind bending. _Creature.y / .z say the channel is missing: ignore it.
        void NHMissingChannels(inout float4 flex, inout float2 band)
        {
            if (_Creature.y > 0.5) band = 0;
            if (_Creature.z > 0.5) flex = 0;
        }

        void NHAnimate(inout float3 positionOS, inout float3 normalOS, half alpha, float3 lashSide, float4 flex, float2 band)
        {
            NHMissingChannels(flex, band);
            ApplyJaw(positionOS, normalOS, alpha, lashSide.xy);
            ApplyEnds(positionOS, alpha);
            ApplyOoze(positionOS);
            ApplyArms(positionOS, normalOS);
            ApplyFlap(positionOS, normalOS);
            ApplyUndulate(positionOS, normalOS);
            ApplyStride(positionOS, flex);
            ApplyLash(positionOS, lashSide, flex);
            ApplyGroundFit(positionOS);
            float bend = band.y > 0.5 ? 0 : flex.x;
            ApplySway(positionOS, bend);
            ApplyWind(positionOS, bend);
        }
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            AlphaToMask On // wing membranes (MembraneCover); everything else returns 1: fully covered

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fog

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            #include "NHLighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
                float3 lashSide   : TEXCOORD0; // flagella (ApplyLash); xy: jaw hinge (ApplyJaw)
                float2 detailUV   : TEXCOORD1; // species detail normal map (nh_quality.py bake)
                float2 band       : TEXCOORD2; // banded rock (BandColor)
                float4 flex       : TEXCOORD3; // bending in the wind (ApplyWind); zw: flagella (ApplyLash)
                float4 tangentOS  : TANGENT;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                half4  color      : COLOR;
                float  fogFactor  : TEXCOORD2;
                float2 band       : TEXCOORD3;
                float3 furPos     : TEXCOORD4; // object space before any bending (MapFeatureFur)
                float3 furNormal  : TEXCOORD5;
                float4 tangentWS  : TEXCOORD6;
                float2 detailUV   : TEXCOORD7;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                UNITY_SETUP_INSTANCE_ID(v);
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                o.furPos    = v.positionOS.xyz;
                o.furNormal = v.normalOS;
                NHAnimate(v.positionOS.xyz, v.normalOS, v.color.a, v.lashSide, v.flex, v.band);
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS   = TransformObjectToWorldNormal(v.normalOS);
                o.color      = v.color;
                o.fogFactor  = ComputeFogFactor(pos.positionCS.z);
                float4 flex  = v.flex;
                float2 band  = v.band;
                NHMissingChannels(flex, band);
                o.band       = band;
                // The bending above turns the normal but not the tangent; frag re-squares them
                o.tangentWS  = float4(TransformObjectToWorldDir(v.tangentOS.xyz), v.tangentOS.w * GetOddNegativeScale());
                o.detailUV   = v.detailUV;
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                half cover = MembraneCover(i.color.a, i.positionCS.xy, 0.45);
                if (BurntAway(i.furPos, i.color.a)) clip(-1);
                float3 n = normalize(i.normalWS);
                if (_DetailStrength > 0)
                {
                    // baked scales, wrinkles, growth lines (World/SpeciesDetail, tools/blender/nh_quality.py)
                    float3 t  = normalize(i.tangentWS.xyz - n * dot(i.tangentWS.xyz, n));
                    float3 b  = cross(n, t) * i.tangentWS.w;
                    half3 dn  = UnpackNormalScale(SAMPLE_TEXTURE2D(_DetailNormal, sampler_DetailNormal, i.detailUV), _DetailStrength);
                    n = normalize(dn.x * t + dn.y * b + dn.z * n);
                }
                half3 albedo = i.color.rgb * _Color.rgb;
                if (i.band.y > 4.5) // landform rock (World/LandformMeshes AddHeightField): its beds if banded, and the mountains' grain
                {
                    float pal = i.band.y - 5.0;
                    if (pal > 0.5) { albedo *= BandColor(float2(i.band.x, pal)); RockDetail(i.positionWS, 1.0, n, albedo); }
                    else RockDetail(i.positionWS, i.band.x, n, albedo);
                }
                else if (i.band.y > 2.5) // mountain rock (MapFeatureFlap), and the foot's borrowed ground
                {
                    RockDetail(i.positionWS, i.band.x, n, albedo);
                    GroundDetail(i.positionWS, saturate((i.band.y - 3.0) / 0.9), albedo);
                }
                else if (i.band.y > 0.5) albedo *= BandColor(i.band);
                albedo *= FurShade(i.furPos, i.furNormal, i.color.a);
                half leafShade = LeafShade(i.furPos, i.furNormal, i.color.a < 0.02 ? 1.0 : 0.0); // tree crowns (MapFeatureLeaves)
                albedo *= leafShade;
                half3 burnGlow;
                BurnShade(i.furPos, i.color.a, albedo, burnGlow);
                CoatShade(i.furPos, n, leafShade, albedo);

                // Lambert, or with _Fur the wrapped light and sheen of a coat (feathers scatter the
                // light much as fur does: a softer version of it)
                Light main   = NHMainLight(i.positionWS);
                half3 view   = GetWorldSpaceNormalizeViewDir(i.positionWS);
                half2 ao     = NHOcclusion(i.positionCS);
                // An animal is a few centimetres on screen and the shadow map's texels are coarse
                // next to it: its own shadow (the body over the legs, the head over the neck) came
                // out as jagged black blots. On animals the shadow takes only part of the sun.
                half  shadow = lerp(main.shadowAttenuation, 1.0, 0.45 * saturate(_Creature.x));
                // horn and ivory (HornKind) take plain light plus their own highlight
                float horn   = HornKind(i.color.a);
                half  coat   = horn > 0.0 ? 0.0 : max(_Fur.x, _Fur.z * 0.6);
                half3 direct = (FurLight(albedo, n, main.direction, view, coat) + HornLight(n, main.direction, view, horn))
                             * main.color * (shadow * ao.x);
                half3 other  = albedo * (NHAdditionalLambert(i.positionWS, n) * ao.x + SampleSH(n) * ao.y);
                return half4(MixFog(direct + other + burnGlow, i.fogFactor), cover);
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
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
                float3 lashSide   : TEXCOORD0;
                float2 band       : TEXCOORD2;
                float4 flex       : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct ShadowVaryings
            {
                float4 positionCS : SV_POSITION;
                half   alpha      : COLOR;
                float3 posOS      : TEXCOORD0; // before bending, for BurntAway
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            ShadowVaryings vert(Attributes v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                ShadowVaryings o;
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                o.posOS = v.positionOS.xyz;
                NHAnimate(v.positionOS.xyz, v.normalOS, v.color.a, v.lashSide, v.flex, v.band);
                float3 posWS    = TransformObjectToWorld(v.positionOS.xyz);
                float3 normalWS = TransformObjectToWorldNormal(v.normalOS);
            #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                float3 lightDir = normalize(_LightPosition - posWS);
            #else
                float3 lightDir = _LightDirection;
            #endif
                float4 posCS = TransformWorldToHClip(ApplyShadowBias(posWS, normalWS, lightDir));
                o.positionCS = ApplyShadowClamping(posCS);
                o.alpha      = v.color.a;
                return o;
            }

            half4 frag(ShadowVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                ClipMembrane(i.alpha, i.positionCS.xy, 0.3); // a membrane casts a faint shadow
                if (BurntAway(i.posOS, i.alpha)) clip(-1);
                return 0;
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
            #pragma multi_compile_instancing

            struct Attributes
            {
                float4 positionOS : POSITION;
                half4  color      : COLOR;
                float3 lashSide   : TEXCOORD0;
                float2 band       : TEXCOORD2;
                float4 flex       : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct DepthVaryings
            {
                float4 positionCS : SV_POSITION;
                half   alpha      : COLOR;
                float3 posOS      : TEXCOORD0; // before bending, for BurntAway
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            DepthVaryings vert(Attributes v)
            {
                UNITY_SETUP_INSTANCE_ID(v);
                float3 normalOS = float3(0, 1, 0);
                DepthVaryings o;
                UNITY_TRANSFER_INSTANCE_ID(v, o);
                o.posOS = v.positionOS.xyz;
                NHAnimate(v.positionOS.xyz, normalOS, v.color.a, v.lashSide, v.flex, v.band);
                o.positionCS = TransformObjectToHClip(v.positionOS.xyz);
                o.alpha      = v.color.a;
                return o;
            }
            half4 frag(DepthVaryings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                if (IsMembrane(i.alpha)) clip(-1); // a see-through membrane leaves no depth (no speckled occlusion over and behind it)
                if (BurntAway(i.posOS, i.alpha)) clip(-1);
                return 0;
            }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
