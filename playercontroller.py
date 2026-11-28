import math

from abc import ABC
from pyray import *

class PlayerState(ABC):
    recWidthModifier: float
    recHeightModifier: float
    spriteCycleCount: int
    velocityModifer: float


class IdleState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 1.0
        self.recHeightModifier = 1.0

        self.spriteCycleCount = 0
        self.velocityModifer = 0.0
    
class WalkingState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 1.0
        self.recHeightModifier = 1.0

        self.spriteCycleCount = 0
        self.velocityModifer = 1.0

class SprintingState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 0.8
        self.recHeightModifier = 1.2

        self.spriteCycleCount = 0
        self.velocityModifer = 1.5

class SneakingState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 1.2
        self.recHeightModifier = 0.8

        self.spriteCycleCount = 0
        self.velocityModifer = 0.25

class Player:
    def __init__(self) -> None:
        self.states = enumerate(
            [IdleState,
            WalkingState,
            SprintingState,
            SneakingState],
            0
        )
        self.currentState = self.states

        self.xPos = 400
        self.xVel = 0.0
        self.yPos = 280
        self.yVel = 0.0

        baseWidth = 40
        baseHeight = 40

        self.sprite = Rectangle(self.xPos, self.yPos, baseWidth, baseHeight)

    def update(self):
        # Get Keyboard Inputs
        if (is_key_down(KeyboardKey.KEY_D)): self.xVel = 100.0
        elif (is_key_down(KeyboardKey.KEY_A)): self.xVel = -100.0
        if (is_key_down(KeyboardKey.KEY_SPACE) and self.yVel == 0.0): self.yVel = -100.0

        # Update Position from new velocity
        self.xPos += self.xVel * get_frame_time()
        self.yPos += self.yVel * get_frame_time()

        # Update graphics position
        self.sprite.x = self.xPos
        self.sprite.y = self.yPos

        # Decay velocities (dirt physics)
        if (280 - self.yPos > 1e-3):
            self.yVel = self.yVel + 9.81 * 25 * get_frame_time()
        else:
            self.yVel = 0.0
            self.yPos = 280

        # Exponential damper a = 20
        self.xVel *= math.exp(-20 * get_frame_time())
        if (abs(self.xVel) < 1e-2):
            self.xVel = 0

    def draw(self):
        draw_rectangle_rec(self.sprite, RED)

