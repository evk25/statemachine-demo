from __future__ import annotations

import math

from abc import ABC, abstractmethod
from pyray import *

def is_moving() -> bool:
    return (is_key_down(KeyboardKey.KEY_A) or is_key_down(KeyboardKey.KEY_D))

def is_sneaking() -> bool:
    return (is_moving() and is_key_down(KeyboardKey.KEY_LEFT_SHIFT))

def is_sprinting() -> bool:
    return (is_moving() and is_key_down(KeyboardKey.KEY_LEFT_CONTROL))


class PlayerState(ABC):
    recWidthModifier: float
    recHeightModifier: float
    spriteCycleCount: int
    velocityModifer: float
    title: str

    @abstractmethod
    def getNextState(self) -> PlayerState:
        pass

class IdleState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 1.0
        self.recHeightModifier = 1.0

        self.spriteCycleCount = 0
        self.velocityModifer = 0.0

        self.title = "Idle"

    def getNextState(self) -> PlayerState:
        if (is_moving()):
            return WalkingState()
        else:
            return self
    
class WalkingState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 1.0
        self.recHeightModifier = 1.0

        self.spriteCycleCount = 0
        self.velocityModifer = 1.0

        self.title = "Walking"

    def getNextState(self) -> PlayerState:
        if (not is_moving()):
            return IdleState()
        if (is_sneaking()):
            return SneakingState()
        if (is_sprinting()):
            return SprintingState()
        return self

class SprintingState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 0.8
        self.recHeightModifier = 1.2

        self.spriteCycleCount = 0
        self.velocityModifer = 1.5

        self.title = "Sprinting"

    def getNextState(self) -> PlayerState:
        if (not is_moving()):
            return IdleState()
        if (is_sprinting()):
            return self
        if (is_sneaking()):
            return SneakingState()
        return WalkingState()

class SneakingState(PlayerState):
    def __init__(self) -> None:
        super().__init__()
        self.recWidthModifier = 1.2
        self.recHeightModifier = 0.8

        self.spriteCycleCount = 0
        self.velocityModifer = 0.25

        self.title = "Sneaking"

    def getNextState(self) -> PlayerState:
        if (not is_moving()):
            return IdleState()
        if (is_sneaking()):
            return self
        if (is_sprinting()):
            return SprintingState()
        return WalkingState()

class Player:
    def __init__(self) -> None:
        self.state = IdleState()

        self.xPos = 400
        self.xVel = 0.0
        self.yPos = 280
        self.yVel = 0.0

        self.baseWidth = 40
        self.baseHeight = 40

        self.sprite = Rectangle(self.xPos, self.yPos, self.baseWidth, self.baseHeight)


    def update(self):
        # Get Keyboard Inputs
        self.state = self.state.getNextState()
        if (is_key_down(KeyboardKey.KEY_D)): self.xVel = 100.0 * self.state.velocityModifer
        elif (is_key_down(KeyboardKey.KEY_A)): self.xVel = -100.0 * self.state.velocityModifer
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
        newWidth = self.baseWidth * self.state.recWidthModifier
        newHeight = self.baseHeight * self.state.recHeightModifier
        sprite = Rectangle(self.xPos, 
                           self.yPos, 
                           newWidth, 
                           newHeight)

        # Draw from the center of the rectangle, correcting for new height
        origin = Vector2((newWidth - self.baseWidth) / 2, newHeight - self.baseHeight)
        draw_rectangle_pro(sprite, origin, 0, RED)
        # draw_rectangle_rec(sprite, RED)

