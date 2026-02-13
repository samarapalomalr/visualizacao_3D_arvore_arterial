import glfw
from OpenGL.GL import *
import numpy as np

# ------------------------
# Janela OpenGL
# ------------------------
WIDTH, HEIGHT = 600, 600

# ------------------------
# Janela de recorte
# ------------------------
x_min, x_max = -0.5, 0.5
y_min, y_max = -0.5, 0.5

# ------------------------
# Polígono de entrada
# ------------------------
polygon = np.array([
    [-0.8, -0.8],
    [ 0.8, -0.8],
    [ 0.0,  0.9]
], dtype=np.float32)

# ------------------------
# Função de Sutherland-Hodgman
# ------------------------
def clip_edge(vertices, edge_fn):
    """Recorta polígono contra uma borda usando função edge_fn(p) -> True/False"""
    if len(vertices) == 0:
        return []

    new_vertices = []
    prev = vertices[-1]
    prev_inside = edge_fn(prev)

    for curr in vertices:
        curr_inside = edge_fn(curr)
        if curr_inside:
            if not prev_inside:
                # adicionar ponto de interseção
                inter = compute_intersection(prev, curr, edge_fn)
                new_vertices.append(inter)
            new_vertices.append(curr)
        elif prev_inside:
            inter = compute_intersection(prev, curr, edge_fn)
            new_vertices.append(inter)
        prev = curr
        prev_inside = curr_inside
    return new_vertices

def compute_intersection(p1, p2, edge_fn):
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1

    if edge_fn == left_edge:
        x = x_min
        t = (x_min - x1) / dx
        y = y1 + t * dy
    elif edge_fn == right_edge:
        x = x_max
        t = (x_max - x1) / dx
        y = y1 + t * dy
    elif edge_fn == bottom_edge:
        y = y_min
        t = (y_min - y1) / dy
        x = x1 + t * dx
    elif edge_fn == top_edge:
        y = y_max
        t = (y_max - y1) / dy
        x = x1 + t * dx
    return np.array([x, y], dtype=np.float32)

# Funções de teste para cada borda
left_edge   = lambda p: p[0] >= x_min
right_edge  = lambda p: p[0] <= x_max
bottom_edge = lambda p: p[1] >= y_min
top_edge    = lambda p: p[1] <= y_max

def sutherland_hodgman(poly):
    clipped = poly.tolist()
    for edge in [left_edge, right_edge, top_edge, bottom_edge]:
        clipped = clip_edge(clipped, edge)
    return np.array(clipped, dtype=np.float32)

# ------------------------
# OpenGL
# ------------------------
def main():
    if not glfw.init():
        return
    window = glfw.create_window(WIDTH, HEIGHT, "Sutherland-Hodgman", None, None)
    if not window:
        glfw.terminate()
        return

    glfw.make_context_current(window)

    while not glfw.window_should_close(window):
        glClear(GL_COLOR_BUFFER_BIT)
        glLoadIdentity()

        # ------------------------
        # Polígono original (wireframe vermelho)
        # ------------------------
        glColor3f(1.0, 0.0, 0.0)
        glLineWidth(2.0)
        glBegin(GL_LINE_LOOP)
        for v in polygon:
            glVertex2f(v[0], v[1])
        glEnd()

        # ------------------------
        # Polígono recortado (preenchido verde)
        # ------------------------
        clipped = sutherland_hodgman(polygon)
        if len(clipped) > 0:
            glColor3f(0.0, 1.0, 0.0)
            glBegin(GL_POLYGON)
            for v in clipped:
                glVertex2f(v[0], v[1])
            glEnd()

        # ------------------------
        # Janela de recorte (opcional, azul)
        # ------------------------
        glColor3f(0.0, 0.0, 1.0)
        glLineWidth(1.0)
        glBegin(GL_LINE_LOOP)
        glVertex2f(x_min, y_min)
        glVertex2f(x_max, y_min)
        glVertex2f(x_max, y_max)
        glVertex2f(x_min, y_max)
        glEnd()

        glfw.swap_buffers(window)
        glfw.poll_events()

    glfw.terminate()

if __name__ == "__main__":
    main()
