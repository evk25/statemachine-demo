from pyray import *

class Context:
    screenWidth = 1280
    screenHeight = 720
    zoom = 2.0
    windowName = "Statemachine Demo Window"
    dpiScale = get_window_scale_dpi()
    fontSize: int = 24
    targetFps = 60