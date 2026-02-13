from vtk_loader import VTKTree  
import time

class TreeAnimation:
    def __init__(self, vtk_files):
        self.vtk_files = vtk_files
        self.current_step = 0

        # Controle de animação automática
        self.playing = False
        self.loop = True
        self.speed = 1.0          # estágios por segundo
        self._accumulator = 0.0   # controle interno de tempo

    # =========================
    # CONTROLE MANUAL
    # =========================
    def next(self):
        if self.current_step < len(self.vtk_files) - 1:
            self.current_step += 1
        elif self.loop:
            self.current_step = 0

    def previous(self):
        if self.current_step > 0:
            self.current_step -= 1

    # =========================
    # PLAY / PAUSE
    # =========================
    def toggle_play(self):
        self.playing = not self.playing

    def increase_speed(self):
        self.speed += 0.5

    def decrease_speed(self):
        self.speed = max(0.5, self.speed - 0.5)

    # =========================
    # UPDATE AUTOMÁTICO
    # =========================
    def update(self, delta_time):
        if not self.playing:
            return False

        self._accumulator += delta_time

        if self._accumulator >= 1.0 / self.speed:
            self._accumulator = 0.0
            old_step = self.current_step
            self.next()
            return old_step != self.current_step

        return False

    # =========================
    # GET ARQUIVO ATUAL
    # =========================
    def get_current_file(self):
        return self.vtk_files[self.current_step]



