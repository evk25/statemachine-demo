from abc import ABC, abstractmethod

from pyray import *


class HUDModule(ABC):
    def __init__(self, height: int) -> None:
        self.visible = True
        self.height = height

    @abstractmethod
    def _draw(self, start_x: int, start_y: int) -> None:
        pass





