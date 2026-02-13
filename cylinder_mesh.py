import numpy as np
import math

class CylinderMesh:
    def __init__(self, slices=20):
        self.vertices = []
        self.normals = []
        self.indices = []
        self.slices = slices
        self.build()

    def build(self):
        for i in range(self.slices):
            theta = 2.0 * math.pi * i / self.slices
            x = math.cos(theta)
            y = math.sin(theta)

            # base
            self.vertices.extend([x, y, 0.0])
            self.normals.extend([x, y, 0.0])

            # topo
            self.vertices.extend([x, y, 1.0])
            self.normals.extend([x, y, 0.0])

        for i in range(self.slices):
            i0 = 2 * i
            i1 = (2 * ((i + 1) % self.slices))

            self.indices.extend([
                i0, i0 + 1, i1 + 1,
                i0, i1 + 1, i1
            ])

        self.vertices = np.array(self.vertices, dtype=np.float32)
        self.normals = np.array(self.normals, dtype=np.float32)
        self.indices = np.array(self.indices, dtype=np.uint32)
