import numpy as np

class VTKTree:
    def __init__(self, filename):
        self.points = None
        self.segments = []
        self.radii = []
        self.center = None
        self.scale = 1.0
        self.load(filename)

    def load(self, filename):
        with open(filename, 'r') as file:
            lines = file.readlines()

        i = 0
        points = []
        segments = []
        radii = []

        while i < len(lines):
            line = lines[i].strip()

            # ---------- POINTS ----------
            if line.startswith("POINTS"):
                n_points = int(line.split()[1])
                i += 1
                for _ in range(n_points):
                    points.append(list(map(float, lines[i].split())))
                    i += 1

            # ---------- LINES ----------
            elif line.startswith("LINES"):
                n_lines = int(line.split()[1])
                i += 1
                for _ in range(n_lines):
                    parts = list(map(int, lines[i].split()))
                    segments.append((parts[1], parts[2]))
                    i += 1

            # ---------- RAIO (ATRIBUTO, NÃO GEOMÉTRICO) ----------
            elif line.startswith("scalars raio"):
                i += 2  # pula LOOKUP_TABLE
                for _ in range(len(segments)):
                    radii.append(float(lines[i]))
                    i += 1
            else:
                i += 1

        points = np.array(points, dtype=np.float32)

        # 🔹 CENTRALIZA E NORMALIZA SOMENTE A POSIÇÃO
        min_p = points.min(axis=0)
        max_p = points.max(axis=0)

        self.center = (min_p + max_p) / 2.0
        size = np.linalg.norm(max_p - min_p)

        if size > 0:
            self.scale = 2.0 / size
        else:
            self.scale = 1.0

        points = (points - self.center) * self.scale

        # ⚠️ NÃO escalar o raio
        self.points = points
        self.segments = segments
        self.radii = np.array(radii, dtype=np.float32)

    def get_segment(self, idx):
        a, b = self.segments[idx]
        return self.points[a], self.points[b], self.radii[idx]


