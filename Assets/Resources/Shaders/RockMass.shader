// The solid bedrock of the under view (HexGrid.Under.CreateBedrockMesh): one mass of rock across
// the tiles, skinned with real rock textures projected from three sides (top, and the two wall
// directions), so tops read as rock surfaces and walls as rock faces with their layers. Four skins
// (granite, limestone, basalt, sandstone) are mixed by region: the mesh's vertex colour carries
// each skin's weight (r, g, b, a). The texture coordinates are the map position (uv0 = x, z;
// uv1.x = height), not the world position, so they stay put when tiles move round the wrap.
Shader "NaturalHistory/RockMass"
{
    Properties
    {
        _SkinA ("Skin A (granite)", 2D) = "gray" {}
        _SkinB ("Skin B (limestone)", 2D) = "gray" {}
        _SkinC ("Skin C (basalt)", 2D) = "gray" {}
        _SkinD ("Skin D (sandstone)", 2D) = "gray" {}
        _Tiling ("Texture repeats per unit", Float) = 0.5
        _Tint ("Tint", Color) = (0.85, 0.85, 0.85, 1)
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            float _Tiling;
            half4 _Tint;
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
            #include "../../Shaders/NHLighting.hlsl"

            TEXTURE2D(_SkinA); SAMPLER(sampler_SkinA);
            TEXTURE2D(_SkinB); TEXTURE2D(_SkinC); TEXTURE2D(_SkinD);

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
                float2 uv0        : TEXCOORD0;
                float2 uv1        : TEXCOORD1;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                float3 mapPos     : TEXCOORD2;
                float3 mapNormal  : TEXCOORD3;
                half4  color      : COLOR;
                float  fogFactor  : TEXCOORD4;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS   = TransformObjectToWorldNormal(v.normalOS);
                o.mapPos     = float3(v.uv0.x, v.uv1.x, v.uv0.y);
                o.mapNormal  = v.normalOS;
                o.color      = v.color;
                o.fogFactor  = ComputeFogFactor(pos.positionCS.z);
                return o;
            }

            #define NH_TRI(tex, p, w) (SAMPLE_TEXTURE2D(tex, sampler_SkinA, p.xz).rgb * w.y + SAMPLE_TEXTURE2D(tex, sampler_SkinA, p.zy).rgb * w.x + SAMPLE_TEXTURE2D(tex, sampler_SkinA, p.xy).rgb * w.z)

            half4 frag(Varyings i) : SV_Target
            {
                float3 w = pow(abs(normalize(i.mapNormal)), 4);
                w /= w.x + w.y + w.z;
                float3 p = i.mapPos * _Tiling;
                float4 k = i.color / max(dot(i.color, 1), 1e-4);
                half3 c = 0;
                if (k.r > 0.01) c += NH_TRI(_SkinA, p, w) * k.r;
                if (k.g > 0.01) c += NH_TRI(_SkinB, p, w) * k.g;
                if (k.b > 0.01) c += NH_TRI(_SkinC, p, w) * k.b;
                if (k.a > 0.01) c += NH_TRI(_SkinD, p, w) * k.a;
                half3 color = c * _Tint.rgb * NHLambertLight(i.positionWS, normalize(i.normalWS), NHOcclusion(i.positionCS));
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
                return ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(posWS, normalWS, lightDir)));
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
            float4 vert(float4 positionOS : POSITION) : SV_POSITION { return TransformObjectToHClip(positionOS.xyz); }
            half4 frag() : SV_Target { return 0; }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
