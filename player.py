from __future__ import annotations

import math

from abc import ABC, abstractmethod

from pyray import *

from context import Context
from world import World
from inputstate import InputState
from hud.HUDModule import HUDModule

JUMP_HEIGHT = 95.0
TIME_TO_APEX = 0.30
GRAVITY = (2.0 * JUMP_HEIGHT) / (TIME_TO_APEX**2)
JUMP_VEL = -(2.0 * JUMP_HEIGHT) / TIME_TO_APEX
MAX_FALL = 550.0
APEX_THRESHOLD = 80.0
COYOTE_TIME = 0.10


def is_moving() -> bool:
    return is_key_down(KeyboardKey.KEY_A) or is_key_down(KeyboardKey.KEY_D)


def is_sneaking() -> bool:
    return is_moving() and is_key_down(KeyboardKey.KEY_LEFT_SHIFT)


def is_sprinting() -> bool:
    return is_moving() and is_key_down(KeyboardKey.KEY_LEFT_CONTROL)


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
        if is_moving():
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
        if not is_moving():
            return IdleState()
        if is_sneaking():
            return SneakingState()
        if is_sprinting():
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
        if not is_moving():
            return IdleState()
        if is_sprinting():
            return self
        if is_sneaking():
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
        if not is_moving():
            return IdleState()
        if is_sneaking():
            return self
        if is_sprinting():
            return SprintingState()
        return WalkingState()


class Player:
    def __init__(self) -> None:
        self.state = IdleState()

        self.xPos: float = 400
        self.rem_x: float = 0.0

        self.yPos: float = 200
        self.rem_y: float = 0.0

        self.xVel: float = 0.0
        self.yVel: float = 0.0

        self.facing: int = 1  # right

        self.baseWidth = 40
        self.baseHeight = 40

        self.hitbox = Rectangle(self.xPos, self.yPos, self.baseWidth, self.baseHeight)

        self.inst = InputState()

        self.coyote_timer: float = 0.0

        

    def _on_collide_h(self, step: int) -> None:
        self.xVel = 0.0
        self.rem_x = 0.0

    def _on_collide_v(self, step: int) -> None:
        self.yVel = 0.0
        self.rem_y = 0.0

    def update(self, dt: float, world: World):
        # Get Keyboard Inputs
        self.inst.poll(dt)

        on_ground = world.on_ground(self.hitbox, self.yVel)

        self.xVel = 250 * self.inst.move_x  # * self.state.velocityModifer

        if on_ground:
            self.coyote_timer = COYOTE_TIME
        else:
            self.coyote_timer = max(0.0, self.coyote_timer - dt)

        if self.inst.jump.pressed and self.coyote_timer > 0.0:
            self.yVel = JUMP_VEL
            self.coyote_timer = 0.0
            self.inst.jump.consume_buffer()

        if not on_ground:
            grav_mult = 1.0
            if abs(self.yVel) < APEX_THRESHOLD and self.inst.jump.held:
                grav_mult = 0.5
            elif self.yVel < 0 and not self.inst.jump.held:
                grav_mult = 2.5
            elif self.yVel > 0:
                grav_mult = 1.4

            self.yVel = min(MAX_FALL, self.yVel + GRAVITY * grav_mult * dt)

        self.rem_x += self.xVel * dt
        move_x = int(round(self.rem_x))
        if move_x != 0:
            self.rem_x -= move_x
            self.move_rect_h(world, self.hitbox, move_x, on_collide=self._on_collide_h)

        self.rem_y += self.yVel * dt
        move_y = int(round(self.rem_y))
        if move_y != 0:
            self.rem_y -= move_y
            self.move_rect_v(world, self.hitbox, move_y, on_collide=self._on_collide_v)

        self.xPos = self.hitbox.x
        self.yPos = self.hitbox.y

        # Exponential damper a = 20
        self.xVel *= math.exp(-20 * dt)
        if abs(self.xVel) < 1e-2:
            self.xVel = 0.0

    def move_rect_h(
        self, world: World, rect: Rectangle, pixels: int, on_collide=None
    ) -> bool:
        """Step 'rect.x' 1px at a time. Returns True if it hit a solid"""
        step = 1 if pixels > 0 else -1
        for _ in range(abs(pixels)):
            test = Rectangle(rect.x + step, rect.y, rect.width, rect.height)
            if world.collide_solid(test) is not None:
                if on_collide:
                    on_collide(step)
                return True
            rect.x += step
        return False

    def move_rect_v(
        self, world: World, rect: Rectangle, pixels: int, on_collide=None
    ) -> bool:
        """Step 'rect.y' 1px at a time. Returns True if it hit a solid"""
        step = 1 if pixels > 0 else -1
        for _ in range(abs(pixels)):
            test = Rectangle(rect.x, rect.y + step, rect.width, rect.height)
            if step > 0 and world.collide_jump_thru_below(rect) is not None:
                if on_collide:
                    on_collide(step)
                return True
            if world.collide_solid(test) is not None:
                if on_collide:
                    on_collide(step)
                return True
            rect.y += step
        return False

    def draw(self):
        newWidth = self.baseWidth * self.state.recWidthModifier
        newHeight = self.baseHeight * self.state.recHeightModifier
        sprite = Rectangle(self.xPos, self.yPos, newWidth, newHeight)

        # Draw from the center of the rectangle, correcting for new height
        origin = Vector2((newWidth - self.baseWidth) / 2, newHeight - self.baseHeight)
        draw_rectangle_pro(sprite, origin, 0, RED)
        # draw_rectangle_rec(sprite, RED)


class playerHUDModule(HUDModule):
    def __init__(self, player: Player) -> None:
        super().__init__(height=120)
        self.player = player

    def _draw(self, start_x: int, start_y: int) -> None:
        # Background      
        draw_rectangle(start_x - 1, start_y, 250, self.height, fade(BLACK, 0.5))
        # draw_rectangle(10, 10, 250, 133, RAYWHITE)

        draw_text(str("X Pos: " + str(self.player.xPos)), start_x, start_y, Context.fontSize, WHITE)
        draw_text(str("Y Pos: " + str(self.player.yPos)), start_x, start_y + 24, Context.fontSize, WHITE)

        draw_text(str("X Vel: " + str(self.player.xVel)), start_x, start_y + 48, Context.fontSize, WHITE)
        draw_text(str("Y Vel: " + str(self.player.yVel)), start_x, start_y + 72, Context.fontSize, WHITE)
        draw_text(str("Player State: " + self.player.state.title), start_x, start_y + 96, Context.fontSize, WHITE)