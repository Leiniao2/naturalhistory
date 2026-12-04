// Flat-shaded props on top of hex tiles (mountain peaks, trees).
// Albedo comes from mesh vertex colors, so every prop shares this one material.
// _Flap bends everything beyond |x| > _FlapRoot (object space) up or down about the body's long
// axis, so a single static mesh can beat its wings or fins; _Stride swings everything below the hips
// back and forth as legs; _Undulate / _Coil bend a straight body into a travelling wave or a
// resting coil (snakes, eels), or beat a fish's tail (whales' flukes: up and down, _UndulatePlane); _Lash whips flagella and cilia (protists). ColonyGroup
// drives them per renderer. _Sway rocks tall props gently back and forth, more toward the top
// (water plants on the seabed: HexGrid.Under uses a material with it set). _Fur draws a coat of
// hair on mammals (MapFeatureFur.cginc; World/AnimalFur sets it per renderer). Leaf clumps (vertex
// colour alpha 0) get a procedural leaf texture (MapFeatureLeaves.cginc). _Jaw swings a marked
// lower jaw open about its hinge (ApplyJaw; ColonyGroup.Jaw drives it).
Shader "NaturalHistory/MapFeature"
{
    Properties
    {
        _Color ("Tint", Color) = (1, 1, 1, 1)
        _Flap ("Wing angle (radians)", Float) = 0
        _FlapRoot ("Wing root (half body width)", Float) = 0
        _FlapSpan ("Wing tip (half span)", Float) = 1
        [HideInInspector] _FlapZone ("Wing zone: z from, z to, fade, on", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Stride ("Leg swing (radians)", Float) = 0
        [HideInInspector] _StridePhase ("Leg cycle phase", Float) = 0
        [HideInInspector] _StrideLegs ("Hip height, leg length, leg z min, leg z max", Vector) = (0, 1, -1, 1)
        [HideInInspector] _StrideMode ("Leg pairs, all legs together, gallop, duty", Vector) = (2, 0, 0, 0)
        [HideInInspector] _Undulate ("Body wave amplitude (fraction of length)", Float) = 0
        [HideInInspector] _UndulatePhase ("Body wave phase", Float) = 0
        [HideInInspector] _UndulateBody ("Tail z, snout z, waves along the body, growth toward the tail", Vector) = (-1, 1, 1, 0.5)
        [HideInInspector] _UndulatePlane ("Body wave plane (0 = side to side, 1 = up and down)", Float) = 0
        [HideInInspector] _Coil ("Coiled (0..1), inner radius, ring spacing, head rise", Vector) = (0, 0.06, 0.055, 0.07)
        _Sway ("Sway: amplitude, full-sway height, speed, wavelength", Vector) = (0, 1, 1, 1)
        [HideInInspector] _Fur ("Fur: amount, strands per unit, feathers, feather rows per unit", Vector) = (0, 0, 0, 0)
        [HideInInspector] _Lash ("Flagella: beats per second (0 = still)", Float) = 0
        [HideInInspector] _Jaw ("Jaw open (radians)", Float) = 0
        [HideInInspector] _JawBounds ("Mesh bounds: min y, size y, min z, size z", Vector) = (0, 1, 0, 1)
        [HideInInspector] _StencilRef ("Stencil: 1 for animals, so borders skip them", Int) = 0
        [HideInInspector] [Normal] _DetailNormal ("Detail normal map (species <Model>_N, UV channel 1)", 2D) = "bump" {}
        [HideInInspector] _DetailStrength ("Detail normal strength (0 = off)", Float) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }
        Stencil { Ref [_StencilRef] Comp Always Pass Replace } // see the built-in SubShader

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            half4 _Color;
            float _Flap;
            float _FlapRoot;
            float _FlapSpan;
            float4 _FlapZone;
            float _Stride;
            float _StridePhase;
            float4 _StrideLegs;
            float4 _StrideMode;
            float _Undulate;
            float _UndulatePhase;
            float4 _UndulateBody;
            float _UndulatePlane;
            float4 _Coil;
            float4 _Sway;
            float4 _Fur;
            float _Lash;
            float _Jaw;
            float4 _JawBounds;
            float _DetailStrength;
        CBUFFER_END
        TEXTURE2D(_DetailNormal);
        SAMPLER(sampler_DetailNormal);

        #include "MapFeatureFlap.cginc"
        #include "MapFeatureFur.cginc"
        #include "MapFeatureLeaves.cginc"
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
                float2 band       : TEXCOORD2; // banded rock (BandColor)
                float4 flex       : TEXCOORD3; // bending in the wind (ApplyWind); zw: flagella (ApplyLash)
                float3 lashSide   : TEXCOORD0; // flagella (ApplyLash)
                float2 detailUV   : TEXCOORD1; // species detail normal map (nh_quality.py bake)
                float4 tangentOS  : TANGENT;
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
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                o.furPos    = v.positionOS.xyz;
                o.furNormal = v.normalOS;
                ApplyJaw(v.positionOS.xyz, v.normalOS, v.color.a, v.lashSide.xy);
                ApplyFlap(v.positionOS.xyz, v.normalOS);
                ApplyUndulate(v.positionOS.xyz, v.normalOS);
                ApplyStride(v.positionOS.xyz);
                ApplyLash(v.positionOS.xyz, v.lashSide, v.flex);
                ApplyGroundFit(v.positionOS.xyz);
                ApplySway(v.positionOS.xyz, v.flex.x);
                ApplyWind(v.positionOS.xyz, v.flex.x);
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS   = TransformObjectToWorldNormal(v.normalOS);
                o.color      = v.color;
                o.fogFactor  = ComputeFogFactor(pos.positionCS.z);
                o.band       = v.band;
                // The bending above turns the normal but not the tangent; frag re-squares them
                o.tangentWS  = float4(TransformObjectToWorldDir(v.tangentOS.xyz), v.tangentOS.w * GetOddNegativeScale());
                o.detailUV   = v.detailUV;
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                float3 n      = normalize(i.normalWS);
                if (_DetailStrength > 0)
                {
                    // baked scales, wrinkles, growth lines (tools/blender/nh_quality.py)
                    float3 t  = normalize(i.tangentWS.xyz - n * dot(i.tangentWS.xyz, n));
                    float3 b  = cross(n, t) * i.tangentWS.w;
                    half3 dn  = UnpackNormalScale(SAMPLE_TEXTURE2D(_DetailNormal, sampler_DetailNormal, i.detailUV), _DetailStrength);
                    n = normalize(dn.x * t + dn.y * b + dn.z * n);
                }
                half3  albedo = i.color.rgb * _Color.rgb;
                if (i.band.y > 0.5) albedo *= BandColor(i.band);
                albedo *= FurShade(i.furPos, i.furNormal);
                albedo *= LeafShade(i.furPos, i.furNormal, i.color.a < 0.02 ? 1.0 : 0.0); // tree crowns (MapFeatureLeaves)

                Light mainLight = GetMainLight(TransformWorldToShadowCoord(i.positionWS));
                half3 viewDir   = GetWorldSpaceNormalizeViewDir(i.positionWS);
                half3 direct    = FurLight(albedo, n, mainLight.direction, viewDir, _Fur.x) * mainLight.color * mainLight.shadowAttenuation;

                return half4(MixFog(direct + albedo * SampleSH(n), i.fogFactor), 1);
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

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; float4 flex : TEXCOORD3; float3 lashSide : TEXCOORD0; half4 color : COLOR; };

            float4 vert(Attributes v) : SV_POSITION
            {
                ApplyJaw(v.positionOS.xyz, v.normalOS, v.color.a, v.lashSide.xy);
                ApplyFlap(v.positionOS.xyz, v.normalOS);
                ApplyUndulate(v.positionOS.xyz, v.normalOS);
                ApplyStride(v.positionOS.xyz);
                ApplyLash(v.positionOS.xyz, v.lashSide, v.flex);
                ApplyGroundFit(v.positionOS.xyz);
                ApplySway(v.positionOS.xyz, v.flex.x);
                ApplyWind(v.positionOS.xyz, v.flex.x);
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

            struct Attributes { float4 positionOS : POSITION; float4 flex : TEXCOORD3; float3 lashSide : TEXCOORD0; half4 color : COLOR; };

            float4 vert(Attributes v) : SV_POSITION
            {
                float3 normalOS = float3(0, 1, 0);
                ApplyJaw(v.positionOS.xyz, normalOS, v.color.a, v.lashSide.xy);
                ApplyFlap(v.positionOS.xyz, normalOS);
                ApplyUndulate(v.positionOS.xyz, normalOS);
                ApplyStride(v.positionOS.xyz);
                ApplyLash(v.positionOS.xyz, v.lashSide, v.flex);
                ApplyGroundFit(v.positionOS.xyz);
                ApplySway(v.positionOS.xyz, v.flex.x);
                ApplyWind(v.positionOS.xyz, v.flex.x);
                return TransformObjectToHClip(v.positionOS.xyz);
            }
            half4 frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }

    // Built-in render pipeline (what the project currently uses), same as HexTerrain.
    SubShader
    {
        Tags { "RenderType" = "Opaque" "Queue" = "Geometry" }
        // animals write 1 (SpeciesColonies), everything else 0: territory borders skip the 1s
        Stencil { Ref [_StencilRef] Comp Always Pass Replace }

        CGPROGRAM
        #pragma surface surf Fur fullforwardshadows addshadow vertex:vert
        #pragma target 3.5 // the detail normal map's tangent space needs more interpolators than 3.0 has
        // GPU instancing: the animals of one species (same mesh, same material) draw in one call even
        // though each has its own pose. Everything ColonyGroup and SpeciesColonies set per renderer
        // through a MaterialPropertyBlock is a per-instance property below; the #defines after the
        // buffer let the shared .cginc code keep using the plain names. The texture (_DetailNormal)
        // can't be per instance, but every member of a species uses the same one.
        #pragma multi_compile_instancing

        UNITY_INSTANCING_BUFFER_START(NHProps)
            UNITY_DEFINE_INSTANCED_PROP(fixed4, _Color)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Flap)
            UNITY_DEFINE_INSTANCED_PROP(float,  _FlapRoot)
            UNITY_DEFINE_INSTANCED_PROP(float,  _FlapSpan)
            UNITY_DEFINE_INSTANCED_PROP(float4, _FlapZone)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Stride)
            UNITY_DEFINE_INSTANCED_PROP(float,  _StridePhase)
            UNITY_DEFINE_INSTANCED_PROP(float4, _StrideLegs)
            UNITY_DEFINE_INSTANCED_PROP(float4, _StrideMode)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Undulate)
            UNITY_DEFINE_INSTANCED_PROP(float,  _UndulatePhase)
            UNITY_DEFINE_INSTANCED_PROP(float4, _UndulateBody)
            UNITY_DEFINE_INSTANCED_PROP(float,  _UndulatePlane)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Coil)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Sway)
            UNITY_DEFINE_INSTANCED_PROP(float4, _Fur)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Lash)
            UNITY_DEFINE_INSTANCED_PROP(float,  _Jaw)
            UNITY_DEFINE_INSTANCED_PROP(float4, _JawBounds)
            UNITY_DEFINE_INSTANCED_PROP(float,  _DetailStrength)
            UNITY_DEFINE_INSTANCED_PROP(float4, _GroundFitA) // seabed props (HexGrid.Seabed)
            UNITY_DEFINE_INSTANCED_PROP(float4, _GroundFitB)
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
        #define _Undulate       UNITY_ACCESS_INSTANCED_PROP(NHProps, _Undulate)
        #define _UndulatePhase  UNITY_ACCESS_INSTANCED_PROP(NHProps, _UndulatePhase)
        #define _UndulateBody   UNITY_ACCESS_INSTANCED_PROP(NHProps, _UndulateBody)
        #define _UndulatePlane  UNITY_ACCESS_INSTANCED_PROP(NHProps, _UndulatePlane)
        #define _Coil           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Coil)
        #define _Sway           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Sway)
        #define _Fur            UNITY_ACCESS_INSTANCED_PROP(NHProps, _Fur)
        #define _Lash           UNITY_ACCESS_INSTANCED_PROP(NHProps, _Lash)
        #define _Jaw            UNITY_ACCESS_INSTANCED_PROP(NHProps, _Jaw)
        #define _JawBounds      UNITY_ACCESS_INSTANCED_PROP(NHProps, _JawBounds)
        #define _DetailStrength UNITY_ACCESS_INSTANCED_PROP(NHProps, _DetailStrength)
        #define _GroundFitA     UNITY_ACCESS_INSTANCED_PROP(NHProps, _GroundFitA)
        #define _GroundFitB     UNITY_ACCESS_INSTANCED_PROP(NHProps, _GroundFitB)
        #define NH_GROUNDFIT_DECLARED // MapFeatureFlap.cginc: don't declare _GroundFitA/B again
        sampler2D _DetailNormal;
        #include "MapFeatureFlap.cginc"
        #include "MapFeatureFur.cginc"
        #include "MapFeatureLeaves.cginc"

        struct Input
        {
            float4 color : COLOR;
            float2 uv2_DetailNormal; // second UV channel: species detail normal map (nh_quality.py bake)
            // object-space position and normal before any bending (MapFeatureFur), with the banded
            // rock coordinates (BandColor) in w, packed to stay within shader model 3's interpolators
            float4 nhFurPosBand;
            float4 nhFurNormalBand;
        };

        // Lambert, or with _Fur the wrapped light and sheen of a coat (Gloss carries the amount)
        half4 LightingFur(SurfaceOutput s, half3 lightDir, half3 viewDir, half atten)
        {
            return half4(FurLight(s.Albedo, s.Normal, lightDir, viewDir, s.Gloss) * _LightColor0.rgb * atten, s.Alpha);
        }

        void vert(inout appdata_full v, out Input o)
        {
            UNITY_INITIALIZE_OUTPUT(Input, o);
            o.nhFurPosBand    = float4(v.vertex.xyz, v.texcoord2.x);
            o.nhFurNormalBand = float4(v.normal, v.texcoord2.y);
            ApplyJaw(v.vertex.xyz, v.normal, v.color.a, v.texcoord.xy);
            ApplyFlap(v.vertex.xyz, v.normal);
            ApplyUndulate(v.vertex.xyz, v.normal);
            ApplyStride(v.vertex.xyz);
            ApplyLash(v.vertex.xyz, v.texcoord.xyz, v.texcoord3);
            ApplyGroundFit(v.vertex.xyz);
            float flex = v.texcoord2.y > 0.5 ? 0 : v.texcoord3.x; // banded rock never bends
            ApplySway(v.vertex.xyz, flex);
            ApplyWind(v.vertex.xyz, flex);
        }

        void surf(Input IN, inout SurfaceOutput o)
        {
            o.Albedo = IN.color.rgb * _Color.rgb;
            float2 band = float2(IN.nhFurPosBand.w, IN.nhFurNormalBand.w);
            if (band.y > 0.5) o.Albedo *= BandColor(band);
            o.Albedo *= FurShade(IN.nhFurPosBand.xyz, IN.nhFurNormalBand.xyz);
            o.Albedo *= LeafShade(IN.nhFurPosBand.xyz, IN.nhFurNormalBand.xyz, IN.color.a < 0.02 ? 1.0 : 0.0); // tree crowns (MapFeatureLeaves)
            o.Gloss  = _Fur.x;
            o.Alpha  = 1;
            // baked scales, wrinkles, growth lines (World/SpeciesDetail); strength 0 = flat
            half3 detail = UnpackNormal(tex2D(_DetailNormal, IN.uv2_DetailNormal));
            detail.xy *= _DetailStrength;
            o.Normal = normalize(detail);
        }
        ENDCG
    }

    FallBack "Diffuse"
}
