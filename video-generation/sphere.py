#!/usr/bin/env python3 Author: Roy Healy

from OpenGL.GL import *
import numpy as np
from math import sin, cos
import ctypes
import glm
import shaders

class Sphere:
    def __init__(self, sectors=36, stacks=18):
        self.sectors = sectors # points on each layer
        self.stacks = stacks # horizontal layers of the sphere
        self._create_mesh()

    def _create_mesh(self):
        T =  np.pi / (self.stacks - 1)
        P = (2 * np.pi) / (self.sectors - 1)
        vertices = []
        normals = []
        indices = []

        for t in range(self.stacks):
            theta = t * T - np.pi/2
            for p in range(self.sectors):
                phi = p * P

                x = cos(theta) * sin(phi)
                z = cos(theta) * cos(phi)
                y = sin(theta)
                vertices.extend([x, y, z])
                normals.extend([x, y, z])

        # pick vertices for drawing triangles
        for r in range(self.stacks-1):
            for s in range(self.sectors-1):
                i1 = r * self.sectors + s
                i2 = r * self.sectors + (s + 1)
                i3 = (r + 1) * self.sectors + (s + 1)
                i4 = (r + 1) * self.sectors + s
                if r == self.stacks - 2:
                    indices.extend([i1, i2, i3])
                elif r == 0:
                    indices.extend([i1, i3, i4])
                else:
                    indices.extend([i1, i2, i3, i1, i3, i4])
            
        # print(indices)

        self.vertex_count = len(indices)
        vertices = np.array(vertices, dtype=GLfloat)
        normals = np.array(normals, dtype=GLfloat)
        indices = np.array(indices, dtype=GLuint)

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

