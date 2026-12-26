#version 140

// The floor with its light and shadows, painted beforehand; the edges of the picture melt into the colour of the place.
in highp vec2 var_uv;
out vec4 out_fragColor;
uniform mediump sampler2D tex0;
uniform fs_uniforms
{
    mediump vec4 back;
};

void main()
{
    vec3 c = texture(tex0, var_uv).rgb;
    vec2 q = abs(var_uv * 2.0 - 1.0);
    float e = max(smoothstep(0.84, 0.995, q.x), smoothstep(0.86, 0.995, q.y));
    out_fragColor = vec4(mix(c, back.rgb, e), 1.0);
}
