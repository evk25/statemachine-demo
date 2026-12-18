from dataclasses import dataclass
from pyray import *


@dataclass
class BufferedButton:
    buffer_time: float = 0.1
    held: bool = False
    buffer_timer: float = 0.0

    @property
    def pressed(self) -> bool:
        return self.buffer_timer > 0.0

    def update(self, dt: float, is_down: bool, just_pressed: bool) -> None:
        self.held = is_down
        if just_pressed:
            self.buffer_timer = self.buffer_time
        elif self.buffer_timer > 0.0:
            self.buffer_timer = max(0.0, self.buffer_timer - dt)

    def consume_buffer(self) -> None:
        self.buffer_timer = 0.0


class InputState:
    def __init__(self) -> None:
        self.move_x: int = 0
        self.move_y: int = 0
        self.grab_held: bool = False

        self.jump = BufferedButton(buffer_time=0.1)
        self.dash = BufferedButton(buffer_time=0.1)

    def poll(self, dt: float) -> None:
        self.move_x = int(is_key_down(KeyboardKey.KEY_D)) - int(
            is_key_down(KeyboardKey.KEY_A)
        )
        self.move_y = int(is_key_down(KeyboardKey.KEY_S)) - int(
            is_key_down(KeyboardKey.KEY_W)
        )
        self.grab_held = is_key_down(KeyboardKey.KEY_LEFT_SHIFT)

        self.jump.update(
            dt,
            is_down=is_key_down(KeyboardKey.KEY_SPACE),
            just_pressed=is_key_pressed(KeyboardKey.KEY_SPACE),
        )
        self.dash.update(
            dt, is_key_down(KeyboardKey.KEY_K), is_key_pressed(KeyboardKey.KEY_K)
        )
