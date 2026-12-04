from rgbmatrix import graphics
from datetime import datetime
import settings_display
import time

def run_clock():
    matrix = settings_display.light_settings()

    canvas = matrix.CreateFrameCanvas()

    font = graphics.Font()
    font.LoadFont("../../../../fonts/7x13.bdf")
    color = graphics.Color(255, 255, 255)

    t_end = time.time() + 60
    while time.time() < t_end:
        canvas.Clear()
        now = datetime.now()
        time_str = now.strftime("%H:%M")
        # Measure text length without drawing
        text_length = graphics.DrawText(canvas, font, 0, 1000, color, time_str)  # y=1000 is off-screen
        x = (canvas.width - text_length) // 2
        y = (canvas.height // 2) + (font.height // 2)
        graphics.DrawText(canvas, font, x, y, color, time_str)
        canvas = matrix.SwapOnVSync(canvas)
        time.sleep(1)
