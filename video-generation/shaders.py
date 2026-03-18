#Authors: Roy Healy
from OpenGL.GL import *

# ---------- SHADERS ----------
VERT_SHADER = """
#version 330 core
layout(location = 0) in vec3 in_pos;
layout(location = 1) in vec3 in_norm;

uniform mat4 u_mvp;
uniform mat3 u_rot;

out vec3 v_normal;
out vec3 v_frag_pos;

void main() {
    vec4 tmp = u_mvp * vec4(in_pos, 1.0);
    v_frag_pos = tmp.xyz / tmp.w;
    v_normal = u_rot * in_norm;
    gl_Position = vec4(v_frag_pos, 1.0);
}
"""

FRAG_SHADER = """
#version 330 core

in vec3 v_normal;
in vec3 v_frag_pos;

out vec3 frag_color;

uniform vec3 u_light_pos;
uniform vec3 u_view_pos;
uniform vec3 u_color;

void main() {
    // Simple Phong lighting
    vec3 norm = normalize(v_normal);
    vec3 light_dir = normalize(u_light_pos - v_frag_pos);
    float diff = max(dot(norm, light_dir), 0.1);

    // ambient + diffuse
    vec3 ambient = 0.2 * u_color;
    vec3 diffuse = diff * u_color;

    frag_color = vec3(ambient + diffuse);
    // vec3(1.f,1.f,0.f);
}
"""

# ---------- HELPER FUNCTIONS ----------
def compile_shader(src, shader_type):
    shader = glCreateShader(shader_type)
    glShaderSource(shader, src)
    glCompileShader(shader)
    if not glGetShaderiv(shader, GL_COMPILE_STATUS):
        raise RuntimeError(glGetShaderInfoLog(shader).decode())
    return shader

def create_program(vs_src=VERT_SHADER, fs_src=FRAG_SHADER):
    vs = compile_shader(vs_src, GL_VERTEX_SHADER)
    fs = compile_shader(fs_src, GL_FRAGMENT_SHADER)
    prog = glCreateProgram()
    glAttachShader(prog, vs)
    glAttachShader(prog, fs)
    glLinkProgram(prog)
    if not glGetProgramiv(prog, GL_LINK_STATUS):
        raise RuntimeError(glGetProgramInfoLog(prog))
    # glDetachShader(prog, vs)
    # glDetachShader(prog, fs)
    # glDeleteShader(vs)
    # glDeleteShader(fs)
    return prog