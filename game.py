from pyray import *

from playercontroller import Player

class context:
    screenWidth = 800
    screenHeight = 450
    zoom = 1.0
    windowName = "Statemachine Demo Window"

def main() -> None:
    init_window(context.screenWidth, context.screenHeight, context.windowName)
    set_target_fps(60)

    # Player
    player = Player()
    buildings = []
    buildColors = []

    spacing = 0

    for i in range(0, 100, 1):
        width = get_random_value(50, 200)
        height = get_random_value(100, 800)

        building = Rectangle(int(-6000.0 + spacing),
                             int(context.screenHeight -130.0 - height),
                             int(width),
                             int(height))
        spacing += width

        buildings.append(building)

        r = get_random_value(200, 240)
        g = get_random_value(200, 240)
        b = get_random_value(200, 250)
        a = 255

        buildColors.append(Color(r, g, b, a))

    camera = Camera2D(Vector2(get_render_width()/2.0, get_render_height()/2.0),
                      Vector2(player.xPos + 20.0, player.yPos + 20.0),
                      0,
                      context.zoom) 


    while not window_should_close():
        # Game loop:
        player.update()

        camera.target = Vector2(player.xPos + 20, player.yPos + 20)

        begin_drawing()

        clear_background(RAYWHITE)

        begin_mode_2d(camera)

        draw_rectangle(-6000,
                       320,
                       130000,
                       320,
                       DARKGRAY)

        for i in range(0, 100, 1):
            bd = buildings[i]
            color: Color = buildColors[i]

            draw_rectangle_rec(bd, color)

        player.draw()

        end_mode_2d()

        draw_rectangle(10, 10, 250, 133, fade(SKYBLUE, 0.5))
        draw_rectangle(10, 10, 250, 113, BLUE)

        draw_text("A / D to move player", 40, 40, 10, WHITE)
        draw_text(str("Delta Time: " + str(get_frame_time())), 40, 50, 10, RAYWHITE)

        draw_text(str("X Pos: " + str(player.xPos)), 40, 60, 10, RAYWHITE)
        draw_text(str("Y Pos: " + str(player.yPos)), 40, 70, 10, RAYWHITE)
    
        draw_text(str("X Vel: " + str(player.xVel)), 40, 90, 10, RAYWHITE)
        draw_text(str("Y Vel: " + str(player.yVel)), 40, 100, 10, RAYWHITE)
        draw_text(str("Player State: " + player.state.title), 40, 110, 10, RAYWHITE)

        end_drawing()

    close_window()


if __name__ == "__main__":
    main()