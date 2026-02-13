import glm
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader
import math


class Renderer:
    def __init__(self, width, height, vert, frag, alt_vert=None, alt_frag=None):
        self.shader_phong = self._load_shader(vert, frag)
        self.shader_flat  = self._load_shader(alt_vert, alt_frag) if alt_vert and alt_frag else self.shader_phong
        self.current_shader = self.shader_phong

        # ===== Iluminação
        self.light_intensity = 1.0
        self.specular_strength = 0.5
        self.shininess = 32.0

        # ===== CONTROLES VISUAIS
        self.thickness_factor = 2.0   # espessura dos ramos
        self.global_scale = 2.5       # escala geral da árvore

    # =========================
    # SHADER
    # =========================
    def toggle_shader(self):
        self.current_shader = (
            self.shader_flat
            if self.current_shader == self.shader_phong
            else self.shader_phong
        )

    def _load_shader(self, vert_path, frag_path):
        with open(vert_path) as f:
            vert_src = f.read()
        with open(frag_path) as f:
            frag_src = f.read()

        return compileProgram(
            compileShader(vert_src, GL_VERTEX_SHADER),
            compileShader(frag_src, GL_FRAGMENT_SHADER)
        )

    # =========================
    # VAO
    # =========================
    def create_vao(self, mesh):
        VAO = glGenVertexArrays(1)
        VBO = glGenBuffers(1)
        NBO = glGenBuffers(1)
        EBO = glGenBuffers(1)

        glBindVertexArray(VAO)

        glBindBuffer(GL_ARRAY_BUFFER, VBO)
        glBufferData(GL_ARRAY_BUFFER, mesh.vertices.nbytes, mesh.vertices, GL_STATIC_DRAW)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(0)

        glBindBuffer(GL_ARRAY_BUFFER, NBO)
        glBufferData(GL_ARRAY_BUFFER, mesh.normals.nbytes, mesh.normals, GL_STATIC_DRAW)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 0, None)
        glEnableVertexAttribArray(1)

        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, EBO)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER, mesh.indices.nbytes, mesh.indices, GL_STATIC_DRAW)

        glBindVertexArray(0)
        return VAO, len(mesh.indices)

    # =========================
    # CORES SUAVES POR SEGMENTO
    # =========================
    def segment_color(self, i, total_segments):
        t = i / max(total_segments - 1, 1)

        trunk = glm.vec3(0.55, 0.27, 0.07)
        leaves = glm.vec3(0.1, 0.6, 0.2)

        return glm.mix(trunk, leaves, t)

    # =========================
    # MODEL MATRIX (SEM CRESCIMENTO GRADUAL)
    # =========================
    def segment_model(self, p0, p1, radius):

        p0_vec = glm.vec3(*map(float, p0))
        p1_vec = glm.vec3(*map(float, p1))

        direction = p1_vec - p0_vec
        length = glm.length(direction)

        if length < 1e-6:
            return glm.mat4(1.0)

        direction = glm.normalize(direction)

        local_up = glm.vec3(0, 0, 1)
        dot = glm.dot(local_up, direction)

        model = glm.mat4(1.0)

        # Translação para base do segmento
        model = glm.translate(model, p0_vec)

        # Rotação para alinhar cilindro ao segmento
        if abs(dot) > 0.9999:
            if dot < 0:
                model = glm.rotate(model, glm.pi(), glm.vec3(1, 0, 0))
        else:
            axis = glm.cross(local_up, direction)
            angle = glm.acos(dot)
            model = glm.rotate(model, angle, axis)

        # Escala do segmento (COMPLETO, sem growth)
        model = glm.scale(
            model,
            glm.vec3(
                radius * self.thickness_factor,
                radius * self.thickness_factor,
                length
            )
        )

        # Escala global da árvore
        model = glm.scale(model, glm.vec3(self.global_scale))

        return model

        # =========================
    # DRAW
    # =========================
    def draw(self, vao, count, model, view, proj, color, light, eye):
        glUseProgram(self.current_shader)

        # ===== Matrizes
        loc = glGetUniformLocation(self.current_shader, "model")
        if loc != -1:
            glUniformMatrix4fv(loc, 1, GL_FALSE, glm.value_ptr(model))

        loc = glGetUniformLocation(self.current_shader, "view")
        if loc != -1:
            glUniformMatrix4fv(loc, 1, GL_FALSE, glm.value_ptr(view))

        loc = glGetUniformLocation(self.current_shader, "projection")
        if loc != -1:
            glUniformMatrix4fv(loc, 1, GL_FALSE, glm.value_ptr(proj))

        # ===== Cor (compatível com vec3 ou vec4)
        loc = glGetUniformLocation(self.current_shader, "objectColor")
        if loc != -1:
            # tenta enviar como vec3 primeiro
            try:
                glUniform3fv(loc, 1, glm.value_ptr(color))
            except:
                glUniform4fv(loc, 1, glm.value_ptr(glm.vec4(color, 1.0)))

        # ===== Luz
        loc = glGetUniformLocation(self.current_shader, "lightPos")
        if loc != -1:
            glUniform3fv(loc, 1, glm.value_ptr(light))

        loc = glGetUniformLocation(self.current_shader, "viewPos")
        if loc != -1:
            glUniform3fv(loc, 1, glm.value_ptr(eye))

        # ===== Parâmetros de iluminação
        loc = glGetUniformLocation(self.current_shader, "lightIntensity")
        if loc != -1:
            glUniform1f(loc, self.light_intensity)

        loc = glGetUniformLocation(self.current_shader, "specularStrength")
        if loc != -1:
            glUniform1f(loc, self.specular_strength)

        loc = glGetUniformLocation(self.current_shader, "shininess")
        if loc != -1:
            glUniform1f(loc, self.shininess)

        # ===== Draw
        glBindVertexArray(vao)
        glDrawElements(GL_TRIANGLES, count, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)

    







