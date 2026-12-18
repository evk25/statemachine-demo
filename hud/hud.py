from pyray import *
from player import Player

from hud.HUDModule import HUDModule

class HUD:
    def __init__(self) -> None:
        self._module_registry: list[HUDModule] = []

    def add(self, m: HUDModule):
        self._module_registry.append(m)

    def hide(self):
        pass

    def show(self):
        pass

    def draw(self):
        '''
        Iterates through the HUD module registry and draws each module
        
        Automatically tiles modules
        '''
        x_padding = 10
        y_start = 5
        y_padding = 5
        for m in self._module_registry:
            if m.visible is True:
                m._draw(start_x=x_padding, start_y=y_start)
                y_start += m.height + y_padding

class debugHUDModule(HUDModule):
    def __init__(self) -> None:
        super().__init__(height=30)

    def _draw(self, start_x: int, start_y: int) -> None:
        # Background      
        draw_rectangle(start_x, start_y, 250, self.height, fade(BLACK, 0.5))

        draw_text("A / D to move player", start_x, start_y, 10, WHITE)

        draw_text(str("Delta Time: " + str(get_frame_time())), start_x, start_y+ 10, 10, WHITE)

        draw_text(str("FPS: " + str(get_fps())), start_x, start_y + 20, 10, WHITE)