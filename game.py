from pyray import *

from context import Context

from player.player import Player, playerHUDModule
from world import World
from hud.hud import HUD, debugHUDModule


def main() -> None:
    set_config_flags(ConfigFlags.FLAG_WINDOW_HIGHDPI)
    Context.dpiScale = get_window_scale_dpi()
    init_window(Context.screenWidth, Context.screenHeight, Context.windowName)
    set_target_fps(Context.targetFps)

    world = World.create_demo_level()
    player = Player()
    player.xPos, player.yPos = world.spawn
    player.hitbox.x, player.hitbox.y = world.spawn

    camera = Camera2D(
        Vector2(get_render_width() / 2.0, get_render_height() / 2.0),
        Vector2(player.xPos + 20.0, player.yPos + 20.0),
        0,
        Context.zoom,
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
