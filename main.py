import os
import glfw
import glm
from OpenGL.GL import *

from vtk_loader import VTKTree
from cylinder_mesh import CylinderMesh
from camera import Camera
from renderer import Renderer
from animation import TreeAnimation

WIDTH, HEIGHT = 1000, 800
BASE_DIR = "Dados"


# =========================
# ESCOLHA DO TAMANHO
# =========================
def choose_size():
    print("Escolha o tamanho da árvore:")
    print("1 - Nterm_128")
    print("2 - Nterm_256")
    print("3 - Nterm_512")
    try:
        opt = int(input("> "))
        return ["Nterm_128", "Nterm_256", "Nterm_512"][opt - 1]
    except:
        return "Nterm_128"


def load_vtk_files(folder):
    if not os.path.exists(folder):
        print(f"Erro: Pasta {folder} não encontrada!")
        return []
    return sorted([
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.endswith(".vtk")
    ])


# =========================
# MAIN
# =========================
def main():
    size = choose_size()
    folder = os.path.join(BASE_DIR, size)
    vtk_files = load_vtk_files(folder)

    if not vtk_files:
        print("Nenhum arquivo VTK encontrado.")
        return

    animation = TreeAnimation(vtk_files)
    tree = VTKTree(animation.get_current_file())

    if not glfw.init():
        return

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    window = glfw.create_window(
        WIDTH, HEIGHT,
        "TP2 - Árvore Arterial",
        None, None
    )

    if not window:
        glfw.terminate()
        return

    glfw.make_context_current(window)

    # =========================
    # Z-BUFFER E TRANSPARÊNCIA
    # =========================
    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LESS)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    # =========================
    # CAMERA E RENDERER
    # =========================
    camera = Camera()
    renderer = Renderer(
        WIDTH, HEIGHT,
        "shaders/phong.vert",
        "shaders/phong.frag",
        "shaders/phong.vert",
        "shaders/flat.frag"
    )

    mesh = CylinderMesh()
    vao, count = renderer.create_vao(mesh)

    # =========================
    # CONTROLES
    # =========================
    current_stage = 1
    current_shader_name = "PHONG"

    auto_growth = False
    auto_shrink = False

    growth_speed = 0.05
    last_update_time = 0.0

    glfw.set_window_title(
        window,
        f"TP2 - Árvore Arterial ({size}) - Shader: {current_shader_name} | Modo: MANUAL"
    )

    # =========================
    # TECLADO
    # =========================
    def key_callback(win, key, sc, action, mods):
        nonlocal current_stage, current_shader_name
        nonlocal auto_growth, auto_shrink

        if action == glfw.PRESS or action == glfw.REPEAT:

            # Crescimento manual
            if key == glfw.KEY_EQUAL:
                current_stage = min(current_stage + 1, len(tree.segments))

            # Diminuição manual
            elif key == glfw.KEY_MINUS:
                current_stage = max(current_stage - 1, 1)

            # Alternar shader
            elif key == glfw.KEY_L:
                renderer.toggle_shader()
                current_shader_name = (
                    "FLAT" if current_shader_name == "PHONG" else "PHONG"
                )

            # Crescimento automático
            elif key == glfw.KEY_P:
                auto_growth = not auto_growth
                if auto_growth:
                    auto_shrink = False

            # Diminuição automática
            elif key == glfw.KEY_D:
                auto_shrink = not auto_shrink
                if auto_shrink:
                    auto_growth = False

            elif key == glfw.KEY_ESCAPE:
                glfw.set_window_should_close(win, True)

            # Atualiza título
            if auto_growth:
                mode = "AUTO CRESCENDO"
            elif auto_shrink:
                mode = "AUTO DIMINUINDO"
            else:
                mode = "MANUAL"

            glfw.set_window_title(
                window,
                f"TP2 - Árvore Arterial ({size}) - Shader: {current_shader_name} | Modo: {mode}"
            )

    glfw.set_key_callback(window, key_callback)

    # =========================
    # MOUSE
    # =========================
    last_x, last_y = 0.0, 0.0
    dragging = False

    def mouse_button_callback(win, button, action, mods):
        nonlocal dragging
        if button == glfw.MOUSE_BUTTON_LEFT:
            dragging = (action == glfw.PRESS)
            if action == glfw.PRESS:
                select_segment(win, last_x, last_y)

    def cursor_pos_callback(win, xpos, ypos):
        nonlocal last_x, last_y
        if dragging:
            dx = (xpos - last_x) * 0.005
            dy = (ypos - last_y) * 0.005
            camera.rotate(dx, dy)
        last_x, last_y = xpos, ypos

    def scroll_callback(win, xoff, yoff):
        camera.zoom(-yoff * 0.2)

    glfw.set_mouse_button_callback(window, mouse_button_callback)
    glfw.set_cursor_pos_callback(window, cursor_pos_callback)
    glfw.set_scroll_callback(window, scroll_callback)

    # =========================
    # SELEÇÃO DE SEGMENTO (RAY PICKING)
    # =========================
    def select_segment(win, mx, my):
        # Normaliza coordenadas da tela [-1, 1]
        x = (2.0 * mx / WIDTH) - 1.0
        y = 1.0 - (2.0 * my / HEIGHT)
        ray_nds = glm.vec4(x, y, -1.0, 1.0)

        # Matrizes
        proj = camera.get_projection_matrix(WIDTH, HEIGHT)
        view = camera.get_view_matrix()
        inv_proj = glm.inverse(proj)
        inv_view = glm.inverse(view)

        # Ray em view space
        ray_clip = glm.vec4(x, y, -1.0, 1.0)
        ray_eye = inv_proj * ray_clip
        ray_eye = glm.vec4(ray_eye.x, ray_eye.y, -1.0, 0.0)
        ray_world = inv_view * ray_eye
        ray_world = glm.normalize(glm.vec3(ray_world.x, ray_world.y, ray_world.z))

        origin = camera.get_eye_position()

        # Busca segmento mais próximo
        min_dist = float("inf")
        selected = -1
        for i in range(current_stage):
            p0, p1, _ = tree.get_segment(i)
            p0 = glm.vec3(*p0)
            p1 = glm.vec3(*p1)

            # Distância aproximada ponto-raio
            # Projeta origem e calcula distância mínima ao segmento
            v = p1 - p0
            w = origin - p0
            c1 = glm.dot(w, v)
            c2 = glm.dot(v, v)
            b = max(0.0, min(1.0, c1 / c2 if c2 != 0 else 0))
            pb = p0 + b * v
            dist = glm.length(origin + ray_world * 10.0 - pb)
            if dist < min_dist and dist < 0.2:  # threshold
                min_dist = dist
                selected = i

        if selected >= 0:
            p0, p1, _ = tree.get_segment(selected)
            length = glm.length(glm.vec3(*p1) - glm.vec3(*p0))
            radius = length * 0.03
            print(f"[SELECIONADO] Segmento {selected}: Comprimento = {length:.3f}, Raio = {radius:.3f}")

    # =========================
    # OPENGL CLEAR
    # =========================
    glClearColor(0.05, 0.05, 0.1, 1.0)

    print("\nControles:")
    print("Mouse esquerdo + arrastar → Orbitar câmera")
    print("Click esquerdo → Selecionar segmento (info no console)")
    print("Scroll → Zoom")
    print("[+] Crescer | [-] Diminuir (manual)")
    print("[P] Crescimento automático")
    print("[D] Diminuição automática")
    print("[L] Alternar iluminação (Phong / Flat)")
    print("[ESC] Sair\n")

    # =========================
    # LOOP PRINCIPAL
    # =========================
    while not glfw.window_should_close(window):

        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

        current_time = glfw.get_time()

        # ===== Crescimento / diminuição automática
        if current_time - last_update_time > growth_speed:

            if auto_growth and current_stage < len(tree.segments):
                current_stage += 1

            elif auto_shrink and current_stage > 1:
                current_stage -= 1

            last_update_time = current_time

        view = camera.get_view_matrix()
        proj = camera.get_projection_matrix(WIDTH, HEIGHT)

        light_pos = glm.vec3(5.0, 5.0, 5.0)
        eye_pos = glm.vec3(glm.inverse(view)[3])

        # ===== Desenha segmentos
        for i in range(current_stage):
            p0, p1, _ = tree.get_segment(i)

            p0 = glm.vec3(*p0)
            p1 = glm.vec3(*p1)

            full_length = glm.length(p1 - p0)
            radius = full_length * 0.03

            model = renderer.segment_model(p0, p1, radius)

            # ===== Cores azuis com variação e transparência
            t = i / max(1, len(tree.segments) - 1)
            color = glm.vec4(0.2 + 0.5 * t, 0.3 + 0.4 * t, 0.8 - 0.5 * t, 0.6)

            renderer.draw(
                vao, count,
                model, view, proj,
                color,
                light_pos, eye_pos
            )

        glfw.swap_buffers(window)
        glfw.poll_events()

    glfw.terminate()


if __name__ == "__main__":
    main()











