#version 330 core

uniform sampler2D u_texture;
uniform bool u_flip_x;

in vec2 v_texcoord;
out vec4 f_color;

void main() {
    vec2 uv = u_flip_x ? vec2(1.0 - v_texcoord.x, v_texcoord.y) : v_texcoord;
    f_color = texture(u_texture, uv);
}
