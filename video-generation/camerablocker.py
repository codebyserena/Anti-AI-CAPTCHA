#!/usr/bin/env python3 Author: Roy Healy

from OpenGL.GL import *
import numpy as np
import ctypes

RECT_VERT = """#version 330 core

layout(location = 0) in vec3 vertexPosition;

uniform mat4 u_mvp;

void main() {
    gl_Position = u_mvp * vec4(vertexPosition, 1.0);
    gl_Position /= gl_Position.w;
}
"""

RECT_FRAG = """#version 330 core

uniform vec3 u_color;
out vec3 color;

void main()
{
    color = u_color;
}
"""

class Rect:
    def __init__(self):
        self._create_mesh()

    def _create_mesh(self):
        vertices = [0.6,1.0,0,
                    -0.6,1.0,0,
                    0.4,-1.0,0,
                    -0.4,-1,0]
        indices = [0, 1, 2, 3, 2, 1]

        self.vertex_count = len(indices)
        vertices = np.array(vertices, dtype=GLfloat)
        indices = np.array(indices, dtype=GLuint)

        # Create VAO/VBO/EBO
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        self.ebo = glGenBuffers(1)

        glBindVertexArray(self.vao)

        # vertex positions
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices, GL_STATIC_DRAW)
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))

        # indices
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices, GL_STATIC_DRAW)

        glBindVertexArray(0)

    def draw(self):
        glBindVertexArray(self.vao)
        glEnableVertexAttribArray(0)
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glDrawElements(GL_TRIANGLES, self.vertex_count, GL_UNSIGNED_INT, None)
        glDisableVertexAttribArray(0)
        glBindVertexArray(0)
    
    def cleanup(self):
        glDeleteBuffers(1, self.ebo)
        glDeleteBuffers(1, self.vbo)
        glDeleteVertexArrays(1, self.vao)

