import glfw
from OpenGL.GL import *
from OpenGL.GLU import *
from math import sin, cos, radians

# ------------------------
# Estado de Culling
# ------------------------
culling_enabled = True
ccw_front = True  # True = GL_CCW, False = GL_CW

# ------------------------
# Callback de teclado
# ------------------------
def key_callback(window, key, scancode, action, mods):
    global culling_enabled, ccw_front
    if action != glfw.PRESS:
        return

    if key == glfw.KEY_C:
        culling_enabled = not culling_enabled
        if culling_enabled:
            glEnable(GL_CULL_FACE)
        else:
            glDisable(GL_CULL_FACE)

    if key == glfw.KEY_O:
        ccw_front = not ccw_front
        if ccw_front:
            glFrontFace(GL_CCW)
        else:
            glFrontFace(GL_CW)

# ------------------------
# Cubo 3D
# ------------------------
def draw_cube():
    glBegin(GL_QUADS)
    # Frente (z positivo)
    glColor3f(1,0,0)
    glVertex3f(-0.5,-0.5, 0.5)
    glVertex3f( 0.5,-0.5, 0.5)
    glVertex3f( 0.5, 0.5, 0.5)
    glVertex3f(-0.5, 0.5, 0.5)

    # Traseira (z negativo)
    glColor3f(0,1,0)
    glVertex3f(-0.5,-0.5,-0.5)
    glVertex3f(-0.5, 0.5,-0.5)
    glVertex3f( 0.5, 0.5,-0.5)
    glVertex3f( 0.5,-0.5,-0.5)

    # Esquerda
    glColor3f(0,0,1)
    glVertex3f(-0.5,-0.5,-0.5)
    glVertex3f(-0.5,-0.5, 0.5)
    glVertex3f(-0.5, 0.5, 0.5)
    glVertex3f(-0.5, 0.5,-0.5)

    # Direita
    glColor3f(1,1,0)
    glVertex3f(0.5,-0.5,-0.5)
    glVertex3f(0.5, 0.5,-0.5)
    glVertex3f(0.5, 0.5, 0.5)
    glVertex3f(0.5,-0.5, 0.5)

    # Topo
    glColor3f(1,0,1)
    glVertex3f(-0.5,0.5,-0.5)
    glVertex3f(-0.5,0.5, 0.5)
    glVertex3f( 0.5,0.5, 0.5)
    glVertex3f( 0.5,0.5,-0.5)

    # Base
    glColor3f(0,1,1)
    glVertex3f(-0.5,-0.5,-0.5)
    glVertex3f( 0.5,-0.5,-0.5)
    glVertex3f( 0.5,-0.5, 0.5)
    glVertex3f(-0.5,-0.5, 0.5)
    glEnd()

# ------------------------
# Main
# ------------------------
def main():
    global culling_enabled, ccw_front
    if not glfw.init():
        return

    window = glfw.create_window(800, 600, "Back-Face Culling Python", None, None)
    if not window:
        glfw.terminate()
        return

    glfw.make_context_current(window)
    glfw.set_key_callback(window, key_callback)

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_CULL_FACE)
    glFrontFace(GL_CCW)

    # Configura viewport e projeção
    width, height = glfw.get_framebuffer_size(window)
    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(45, width / height, 0.1, 100.0)
    glMatrixMode(GL_MODELVIEW)

    angle = 0.0

    while not glfw.window_should_close(window):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        glTranslatef(0.0, 0.0, -3.0)
        glRotatef(angle, 1, 1, 0)

        draw_cube()

        glfw.swap_buffers(window)
        glfw.poll_events()

        angle += 0.5

    glfw.terminate()

if __name__ == "__main__":
    main()



