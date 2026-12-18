from pyray import *

from player import Player, playerHUDModule
from world import World
from hud.hud import HUD, debugHUDModule


class context:
    screenWidth = 800
    screenHeight = 450
    zoom = 1.0
    windowName = "Statemachine Demo Window"


def main() -> None:
    set_config_flags(ConfigFlags.FLAG_WINDOW_HIGHDPI | ConfigFlags.FLAG_WINDOW_RESIZABLE)
    init_window(context.screenWidth, context.screenHeight, context.windowName)
    set_target_fps(60)

    world = World.create_demo_level()
    player = Player()
    player.xPos, player.yPos = world.spawn
    player.hitbox.x, player.hitbox.y = world.spawn

    camera = Camera2D(
        Vector2(get_render_width() / 2.0, get_render_height() / 2.0),
        Vector2(player.xPos + 20.0, player.yPos + 20.0),
        0,
        context.zoom,
    )

    hud = HUD()
    hud.add(debugHUDModule())
    hud.add(playerHUDModule(player))

    while not window_should_close():
        # Game loop:

        player.update(get_frame_time(), world)

        camera.target = Vector2(player.xPos + 20, player.yPos + 20)

        begin_drawing()

        clear_background(RAYWHITE)

        begin_mode_2d(camera)

        world.draw()
        player.draw()

        end_mode_2d()

        hud.draw()

        end_drawing()

    close_window()


if __name__ == "__main__":
    main()
