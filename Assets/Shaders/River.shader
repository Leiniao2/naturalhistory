// Rivers (HexGrid.Rivers): vertex colour is the water or bank colour, alpha 1 on the water and 0 on
// the banks. uv.x runs across the river (0..1), uv.y along it in world units, increasing downstream
// and continuous from tile to tile, so ripples and glints drift down the whole river.
// Receives shadows but casts none (as the Built-in version did).
Shader "NaturalHistory/River"
{
    Properties
    {
        _Color     ("Tint", Color) = (1, 1, 1, 1)
        _FlowSpeed ("Flow speed (units per second)", Float) = 0.12
        _Ripple    ("Ripple strength", Range(0, 1)) = 0.22
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _Color;
            float _FlowSpeed;
            half  _Ripple;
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

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                half4  color      : COLOR;
                float2 uv         : TEXCOORD0;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                float3 normalWS   : TEXCOORD1;
                half4  color      : COLOR;
                float2 flow       : TEXCOORD2;
                float  fogFactor  : TEXCOORD3;
            };

            Varyings vert(Attributes v)
            {
                Varyings o;
                VertexPositionInputs pos = GetVertexPositionInputs(v.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS   = TransformObjectToWorldNormal(v.normalOS);
                o.color      = v.color;
                o.flow       = v.uv;
                o.fogFactor  = ComputeFogFactor(pos.positionCS.z);
                return o;
            }

            half4 frag(Varyings i) : SV_Target
            {
                half  water = i.color.a;
                float u = i.flow.x, v = i.flow.y;
                float t = _Time.y * _FlowSpeed;
                // long streaks carried downstream, wobbling across the channel, and a finer chop
                float s1 = sin((v - t) * 26.0 + sin(u * 6.0 + v * 7.0) * 1.6);
                float s2 = sin((v - t * 1.35) * 47.0 + u * 13.0 + sin(v * 11.0) * 2.0);
                half  ripple = saturate(s1 * 0.5 + 0.5) * saturate(s2 * 0.5 + 0.5);
                half  mid    = 1.0 - abs(u * 2.0 - 1.0); // 1 in the middle of the channel, 0 at the banks
                half3 col    = i.color.rgb * _Color.rgb;
                col *= 1.0 + water * (ripple - 0.25) * _Ripple * (0.4 + 0.6 * mid);
                half3 glint  = water * pow(ripple, 6.0) * 0.12 * mid * half3(0.85, 0.95, 1.0);

                half3 color = col * NHLambertLight(i.positionWS, normalize(i.normalWS), NHOcclusion(i.positionCS)) + glint;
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
