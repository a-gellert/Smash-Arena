#version 140

in mediump vec2 var_texcoord0;
in highp vec2 var_position_local;

out vec4 out_fragColor;

uniform mediump sampler2D texture_sampler;
uniform fs_uniforms
{
    mediump vec4 tint;
    // x = текущий HP в диапазоне 0..1
    mediump vec4 hp;
};

void main()
{
    // Квадратный спрайт превращаем в дугу HP строго над ободом фишки с обводкой #121826.
    vec2 p = var_position_local.xy * 2.0 - 1.0;
    float r = length(p);

    const float mid_r = 0.85;
    const float fill_half_w = 0.055;
    const float border_w = 0.032;
    const float half_arc = 1.24; // ~71 deg на сторону

    // Угол 0 = строго вверх; ограничиваем дугу полуокружностью сверху.
    float angle = atan(p.x, p.y);
    float clamped_ang = clamp(angle, -half_arc, half_arc);
    vec2 closest = vec2(sin(clamped_ang), cos(clamped_ang)) * mid_r;
    float dist = length(p - closest);

    float aa = 0.014;
    float outer_mask = 1.0 - smoothstep(fill_half_w + border_w - aa, fill_half_w + border_w + aa, dist);
    if (outer_mask <= 0.001) discard;

    float inner_mask = 1.0 - smoothstep(fill_half_w - aa, fill_half_w + aa, dist);

    float t = (angle + half_arc) / (2.0 * half_arc);
    float progress = clamp(hp.x, 0.0, 1.0);
    float fill = 1.0 - smoothstep(progress - 0.015, progress + 0.015, t);

    vec3 outline_col = vec3(0.071, 0.094, 0.149); // #121826
    vec3 track_col = vec3(0.14, 0.17, 0.25);
    vec3 bar_col = mix(track_col, tint.rgb, fill);
    vec3 final_rgb = mix(outline_col, bar_col, inner_mask);

    float alpha = tint.a * outer_mask * texture(texture_sampler, var_texcoord0).a;
    out_fragColor = vec4(final_rgb * alpha, alpha);
}
