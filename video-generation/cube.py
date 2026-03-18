#!/usr/bin/env python 3 Author: Roy Healy
import numpy as np
from OpenGL.GL import *

vertices = np.array([
    # +X (right)
    0.5, -0.5, -0.5,#0
    0.5,  0.5, -0.5,#1
    0.5,  0.5,  0.5,
    0.5, -0.5,  0.5,

    # -X (let)
   -0.5, -0.5,  0.5,
   -0.5,  0.5,  0.5,
   -0.5,  0.5, -0.5,
   -0.5, -0.5, -0.5,

    # +Y (top)
   -0.5, 0.5, -0.5,#8
    0.5, 0.5, -0.5,#9
    0.5, 0.5,  0.5,#10
   -0.5, 0.5,  0.5,#11

    # -Y (bottom)
   -0.5, -0.5,  0.5,
    0.5, -0.5,  0.5,
    0.5, -0.5, -0.5,
   -0.5, -0.5, -0.5,

    # +Z (ront)
   -0.5, -0.5, 0.5,
    0.5, -0.5, 0.5,
    0.5,  0.5, 0.5,
   -0.5,  0.5, 0.5,

    # -Z (back)
    0.5, -0.5, -0.5,
   -0.5, -0.5, -0.5,
   -0.5,  0.5, -0.5,
    0.5,  0.5, -0.5
 ], dtype=GLfloat)


normals = np.array([
    # +X
    1,0,0,  1,0,0,  1,0,0,  1,0,0,

    # -X
   -1,0,0, -1,0,0, -1,0,0, -1,0,0,

    # +Y
    0,1,0,  0,1,0,  0,1,0,  0,1,0,

    # -Y
    0,-1,0, 0,-1,0, 0,-1,0, 0,-1,0,

    # +Z
    0,0,1,  0,0,1,  0,0,1,  0,0,1,

    # -Z
    0,0,-1, 0,0,-1, 0,0,-1, 0,0,-1
], dtype=GLfloat)

indices = np.array([
    0,1,2,  0,2,3,       # +X
    4,5,6,  4,6,7,       # -X
    10,9,8, 11,10,8,     # +Y
    14,13,12, 15,14,12,  # -Y
    16,17,18, 16,18,19,  # +Z
    20,21,22, 20,22,23   # -Z
], dtype=GLuint)


class Cube:
    def __init__(self):
        self._create_mesh()

    def _create_mesh(self):

        self.vertex_count = len(indices)
        # vertices = np.array(vertices, dtype=GLfloat)
        # normals = np.array(normals, dtype=GLfloat)
        # indices = np.array(indices, dtype=GLuint)

        # Create VAO/VBO/EBO
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        self.nbo = glGenBuffers(1)
        self.ebo = glGenBuffers(1)

        glBindVertexArray(self.vao)

        # vertex positions
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices, GL_STATIC_DRAW)
        glEnableVertexAttribArray(0)

        # normals
        glBindBuffer(GL_ARRAY_BUFFER, self.nbo)
        glBufferData(GL_ARRAY_BUFFER, normals, GL_STATIC_DRAW)
        glEnableVertexAttribArray(1)

        # indices
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices, GL_STATIC_DRAW)

        glBindVertexArray(0)

    def draw(self):
        # glUseProgram(self.pid)
        glBindVertexArray(self.vao)
        glEnableVertexAttribArray(0)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))

        glEnableVertexAttribArray(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.nbo)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))

        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        # glUniformMatrix4fv(self.vpLoc, 1, GL_FALSE, glm.value_ptr(vp))
        glDrawElements(GL_TRIANGLES, self.vertex_count, GL_UNSIGNED_INT, None)

        glDisableVertexAttribArray(0)
        glDisableVertexAttribArray(1)
        glBindVertexArray(0)
    
    def cleanup(self):
        glDeleteBuffers(1, self.ebo)
        glDeleteBuffers(1, self.vbo)
        glDeleteBuffers(1, self.nbo)
        glDeleteVertexArrays(1, self.vao)

