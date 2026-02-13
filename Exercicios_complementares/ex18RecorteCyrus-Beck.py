import glfw
from OpenGL.GL import *
import numpy as np

WIDTH, HEIGHT = 800, 600

# ------------------------
# Variáveis globais
# ------------------------
polygon = []          # lista de vértices do polígono convexo
normals = []          # normais das arestas
segments = []         # segmentos desenhados
current_line = []     # segmento sendo desenhado
polygon_finalizado = False

# ------------------------
# Funções auxiliares
# ------------------------
def compute_normals(poly):
    """Calcula normais internas para cada aresta do polígono"""
    normals = []
    center = np.mean(poly, axis=0)
    n = len(poly)
    for i in range(n):
        p0 = poly[i]
        p1 = poly[(i+1) % n]
        edge = p1 - p0
        normal = np.array([-edge[1], edge[0]])
        # normal aponta para dentro
        if np.dot(normal, center - p0) < 0:
            normal = -normal
        normals.append(normal / np.linalg.norm(normal))
    return np.array(normals)

def cyrus_beck(S, E, poly, normals):
    """Recorte de segmento usando algoritmo Cyrus-Beck"""
    D = E - S
    t_enter, t_leave = 0.0, 1.0

    for i in range(len(poly)):
        p0 = poly[i]
        N = normals[i]
        w = S - p0
        denom = np.dot(N, D)
        numer = -np.dot(N, w)

        if denom == 0:
            if numer < 0:
                return None
        else:
            t = numer / denom
            if denom > 0:
                t_leave = min(t_leave, t)
            else:
                t_enter = max(t_enter, t)
        if t_enter > t_leave:
            return None

    return S + t_enter*D, S + t_leave*D

# ------------------------
# Callbacks
# ------------------------
def mouse_button_callback(window, button, action, mods):
    global current_line, segments, polygon, polygon_finalizado
    x, y = glfw.get_cursor_pos(window)
    y = HEIGHT - y  # inverter eixo y

    if not polygon_finalizado:
        if button == glfw.MOUSE_BUTTON_LEFT and action == glfw.PRESS:
            polygon.append(np.array([x, y]))
    else:
        if button == glfw.MOUSE_BUTTON_LEFT and action == glfw.PRESS:
            current_line.append(np.array([x, y]))
            if len(current_line) == 2:
                segments.append(tuple(current_line))
                current_line = []

def key_callback(window, key, scancode, action, mods):
    global polygon_finalizado, normals
    if key == glfw.KEY_ENTER and action == glfw.PRESS and len(polygon) >= 3:
        polygon_finalizado = True
        normals = compute_normals(np.array(polygon))
        print("Polígono finalizado com", len(polygon), "vértices.")

# ------------------------
# Função principal
# ------------------------
def main():
    if not glfw.init():
        return
    window = glfw.create_window(WIDTH, HEIGHT, "Recorte Cyrus-Beck Interativo", None, None)
    if not window:
        glfw.terminate()
        return

    glfw.make_context_current(window)
    glfw.set_mouse_button_callback(window, mouse_button_callback)
    glfw.set_key_callback(window, key_callback)

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(0, WIDTH, 0, HEIGHT, -1, 1)
    glMatrixMode(GL_MODELVIEW)

    print("Clique com o mouse para criar vértices do polígono convexo (mínimo 3).")
    print("Pressione ENTER para finalizar o polígono e começar a desenhar segmentos.")

    while not glfw.window_should_close(window):
        glClear(GL_COLOR_BUFFER_BIT)
        glLoadIdentity()

        # ------------------------
        # Desenhar polígono
        # ------------------------
        if polygon:
            glColor3f(0.2, 0.2, 1.0)
            glLineWidth(2.0)
            glBegin(GL_LINE_LOOP if polygon_finalizado else GL_LINE_STRIP)
            for v in polygon:
                glVertex2f(v[0], v[1])
            glEnd()

        # ------------------------
        # Desenhar segmentos
        # ------------------------
        for S, E in segments:
            # Segmento original cinza fino
            glColor3f(0.7, 0.7, 0.7)
            glLineWidth(1.0)
            glBegin(GL_LINES)
            glVertex2f(S[0], S[1])
            glVertex2f(E[0], E[1])
            glEnd()

            # Segmento recortado vermelho grosso
            clipped = cyrus_beck(S, E, np.array(polygon), normals)
            if clipped:
                P0, P1 = clipped
                glColor3f(1.0, 0.0, 0.0)
                glLineWidth(3.0)
                glBegin(GL_LINES)
                glVertex2f(P0[0], P0[1])
                glVertex2f(P1[0], P1[1])
                glEnd()

        # ------------------------
        # Segmento em desenho
        # ------------------------
        if len(current_line) == 1:
            glColor3f(0.5, 0.5, 0.5)
            glLineWidth(1.0)
            glBegin(GL_LINES)
            glVertex2f(current_line[0][0], current_line[0][1])
            x, y = glfw.get_cursor_pos(window)
            y = HEIGHT - y
            glVertex2f(x, y)
            glEnd()

        glfw.swap_buffers(window)
        glfw.poll_events()

    glfw.terminate()

if __name__ == "__main__":
    main()




