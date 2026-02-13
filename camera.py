import glm
import math


class Camera:
    def __init__(self):
        self.radius = 5.0
        self.theta = math.pi / 4
        self.phi = math.pi / 3

        self.target = glm.vec3(0.0, 0.0, 0.0)

        # Rotação automática
        self.auto_rotate = False
        self.auto_speed = 0.5  # radianos por segundo

    # =========================
    # POSIÇÃO DA CÂMERA
    # =========================
    def get_eye_position(self):
        x = self.radius * math.sin(self.phi) * math.cos(self.theta)
        y = self.radius * math.cos(self.phi)
        z = self.radius * math.sin(self.phi) * math.sin(self.theta)

        return glm.vec3(x, y, z) + self.target

    # =========================
    # MATRIZES
    # =========================
    def get_view_matrix(self):
        eye = self.get_eye_position()
        return glm.lookAt(eye, self.target, glm.vec3(0, 1, 0))

    def get_projection_matrix(self, width, height):
        return glm.perspective(
            glm.radians(45.0),
            width / height,
            0.01,
            100.0
        )

    # =========================
    # ROTACIONAR (ORBITAL REAL)
    # =========================
    def rotate(self, dx, dy):
        sensitivity = 1.0

        self.theta += dx * sensitivity
        self.phi -= dy * sensitivity

        # Limite vertical para evitar flip
        epsilon = 0.01
        self.phi = max(epsilon, min(math.pi - epsilon, self.phi))

    # =========================
    # ZOOM
    # =========================
    def zoom(self, delta):
        self.radius = max(1.5, self.radius + delta)

    # =========================
    # ROTAÇÃO AUTOMÁTICA
    # =========================
    def toggle_auto_rotate(self):
        self.auto_rotate = not self.auto_rotate

    def update(self, delta_time):
        if self.auto_rotate:
            self.theta += self.auto_speed * delta_time




