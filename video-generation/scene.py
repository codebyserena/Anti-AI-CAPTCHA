#!/usr/bin/env python3 Author: Roy Healy

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
from time import time
import glm
from math import cos, sin, pi
from sphere import Sphere
from cube import Cube
import shaders
from camerablocker import Rect, RECT_FRAG, RECT_VERT
import random as r
import numpy as np
import imageio
import sys

window_width = 304
window_height = 208

up = glm.vec3(0,1,0)

class Object:
    def __init__(self, ob, color, pid, pos, size, rot):
        self.ob = ob
        self.color = color
        model = glm.mat4(1.0)
        model = glm.translate(model, pos)
        model = model * rot
        model = glm.scale(model, size)
        self.model = model
        self.pid = pid
        self.rot = glm.mat3(glm.inverseTranspose(model))
        self.u_vp = glGetUniformLocation(pid, "u_mvp")
        self.u_rot = glGetUniformLocation(pid, "u_rot")
        self.u_color = glGetUniformLocation(pid, "u_color")

    def draw(self, vp):
        glUseProgram(self.pid)
        glUniformMatrix4fv(self.u_vp, 1, GL_FALSE, glm.value_ptr(vp * self.model))
        glUniformMatrix3fv(self.u_rot, 1, GL_FALSE, glm.value_ptr(self.rot))
        glUniform3f(self.u_color, *self.color)
        self.ob.draw()

    def __del__(self):
        self.ob.cleanup()

def rand_pos(taken):
    pos = glm.vec3(0,0,0)
    while pos in taken:
        x = r.randrange(-7, 7) * 0.5
        y = r.randrange(-3, 3) / 3.0
        z = r.randrange(-7, 7) * 0.5
        pos = glm.vec3(x, y, z)
    return pos

def rand_rot():
    rot = glm.rotate(glm.mat4(1.0), r.random()*2*pi, up)
    rot = glm.rotate(rot, r.random()*2*pi, glm.vec3(1.0,0.0,0.0))
    rot = glm.rotate(rot, r.random()*2*pi, glm.vec3(0.0,0.0,1.0))
    return rot

questions = [
    "Count all the balls in the video",
    "Count all the cubes in the video",

    "Count the pink balls in the video",
    "Count the red balls in the video",
    "Count the yellow balls in the video",
    "Count the green balls in the video",
    "Count the blue balls in the video",
    "Count the purple balls in the video",

    "Count the pink cubes in the video",
    "Count the red cubes in the video",
    "Count the yellow cubes in the video",
    "Count the green cubes in the video",
    "Count the blue cubes in the video",
    "Count the purple cubes in the video",
]

colors = [
    (0, glm.vec3(1.0, 0.0, 0.8)),   # Neon pink
    (0, glm.vec3(1.0, 0.0, 0.5)),   # Hot pink

    # (1, glm.vec3(1.0, 0.5, 0.5)),   # Light red
    (1, glm.vec3(1.0, 0.0, 0.0)),   # Red
    (1, glm.vec3(0.8, 0.0, 0.0)),   # dark Red

    # (2, glm.vec3(1.0, 0.5, 0.0)),   # Orange
    (2, glm.vec3(1.0, 0.8, 0.0)),   # Gold
    (2, glm.vec3(1.0, 1.0, 0.0)),   # Yellow

    (3, glm.vec3(0.2, 1.0, 0.0)),   # Lime
    # (3, glm.vec3(0.5, 1.0, 0.5)),   # Light green
    (3, glm.vec3(0.0, 1.0, 0.0)),   # Green
    # (3, glm.vec3(0.0, 1.0, 0.2)),   # Spring green

    # (, glm.vec3(0.0, 1.0, 0.5)),   # Mint
    
    # (, glm.vec3(0.0, 1.0, 0.8)),   # Aqua green

    # (, glm.vec3(0.0, 1.0, 1.0)),   # Cyan

    (4, glm.vec3(0.0, 0.5, 1.0)),   # Sky blue
    # (4, glm.vec3(0.5, 0.5, 1.0)),   # Light blue
    (4, glm.vec3(0.0, 0.0, 1.0)),   # Blue

    (5, glm.vec3(0.5, 0.0, 1.0)),   # Purple
    (5, glm.vec3(0.8, 0.0, 1.0)),   # Violet
    # (5, glm.vec3(1.0, 0.0, 1.0)),   # Magenta
]

def rand_color():
    index = r.randrange(0, len(colors)-1)
    return colors[index]

def make_objects(prog, rectprog, total_spheres, total_cubes):
    objects = []
    rect = Rect()
    obstructions = 27
    obstruction_offset = (r.random() * 2 * pi)
    for i in range(obstructions):
        radian =  (2 * pi * i / obstructions) + obstruction_offset
        pos = glm.vec3( sin(radian)*5.5, 0, cos(radian)*5.5)
        rot = glm.rotate(glm.mat4(1.0), radian, up)
        _, col = rand_color()
        objects.append(Object(rect, col, rectprog, pos, glm.vec3(0.4, 3, 0.4), rot))

    data = np.zeros(len(questions), dtype=int)
    data[0] = total_spheres
    data[1] = total_cubes

    taken = [glm.vec3(0,0,0)]
    sphere = Sphere(sectors=16, stacks=8)
    rot = glm.rotate(glm.mat4(1.0), 0, up)
    for i in range(total_spheres):
        idx, col = rand_color()
        data[idx + 2] += 1
        pos = rand_pos(taken)
        taken.append(pos)
        objects.append(Object(sphere, col, prog, pos, glm.vec3(0.5), rot))

    cube = Cube()
    for i in range(total_cubes):
        idx, col = rand_color()
        data[idx + 2 + 6] += 1
        pos = rand_pos(taken)
        taken.append(pos)
        objects.append(Object(cube, col, prog, pos, glm.vec3(0.6), rand_rot()))

    return objects, data

def read_framebuffer():
    # """Read pixels from default framebuffer into (height, width, 3) uint8 array (RGB)."""
    data = glReadPixels(0, 0, window_width, window_height, GL_RGB, GL_UNSIGNED_BYTE)
    arr = np.frombuffer(data, dtype=np.uint8)
    arr = arr.reshape((window_height, window_width, 3))
    # flip vertical (OpenGL origin bottom-left)
    arr = np.flip(arr, axis=0)
    return arr

def create_video(filename, total_spheres, total_cubes):
    glutInit(sys.argv)

    glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB)
    glutInitWindowSize(window_width, window_height)
    window = glutCreateWindow(b"")

    fbo = glGenFramebuffers(1)
    color_buf = glGenRenderbuffers(1)
    depth_buf = glGenRenderbuffers(1)

    # binds created FBO to context both for read and draw
    glBindFramebuffer(GL_FRAMEBUFFER, fbo)

    # bind color render buffer
    glBindRenderbuffer(GL_RENDERBUFFER, color_buf)
    glRenderbufferStorage(GL_RENDERBUFFER, GL_RGBA8, window_width, window_height)
    glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, color_buf)

    # bind depth render buffer - no need for 2D, but necessary for real 3D rendering
    glBindRenderbuffer(GL_RENDERBUFFER, depth_buf)
    glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_COMPONENT, window_width, window_height)
    glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, depth_buf)

    prog = shaders.create_program(shaders.VERT_SHADER, shaders.FRAG_SHADER)
    rectprog = shaders.create_program(RECT_VERT, RECT_FRAG)
    objects, data = make_objects(prog, rectprog, total_spheres, total_cubes)

    # perspective matrix
    proj = glm.perspective(glm.radians(60), window_width / window_height, 0.1, 20.0)

    # uniform locations
    loc_light = glGetUniformLocation(prog, "u_light_pos")
    loc_viewpos = glGetUniformLocation(prog, "u_view_pos")

    glUseProgram(prog)
    # base color
    glUniform3f(loc_light, 3.0, 3.0, 3.0)

    glClearColor(0.2, 0.2, 0.25, 0.0)
    glEnable(GL_CULL_FACE)
    glEnable(GL_DEPTH_TEST)

    # video saving setup
    video = imageio.get_writer(filename, fps=30)
    time_val = 0
    increment = 2 * pi / 210
    start_time = time()
    while time_val < 2 * pi:
        # camera rotates around the origin
        time_val += increment
        cam_x, cam_z = cos(time_val), sin(time_val)
        eye = glm.vec3(cam_x*6, 2, cam_z*6)
        view = glm.lookAt(eye, glm.vec3(cam_x, 0, cam_z), up)
        vp =  proj * view

        glBindFramebuffer(GL_FRAMEBUFFER, fbo)

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glUseProgram(prog)
        glUniform3f(loc_viewpos, *eye)

        for ob in objects:
            ob.draw(vp)
        video.append_data(read_framebuffer())

        # glutSwapBuffers()

    print("time taken:", time() - start_time)
    video.close()
    glBindFramebuffer(GL_FRAMEBUFFER, 0)
    glDeleteRenderbuffers(1, color_buf)
    glDeleteRenderbuffers(1, depth_buf)
    glDeleteFramebuffers(1, fbo)

    glDeleteProgram(prog)
    glDeleteProgram(rectprog)
    glutDestroyWindow(window)

    return data

if __name__ == "__main__":
    create_video("out.mp4", r.randrange(4, 8), r.randrange(4,8))