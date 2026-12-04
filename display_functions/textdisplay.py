from rgbmatrix import graphics
import time
import settings_display

def run_text(temp):
    matrix = settings_display.light_settings()

    canvas = matrix.CreateFrameCanvas()

    font = graphics.Font()
    font.LoadFont("../../../../fonts/7x13.bdf")
    color = graphics.Color(255, 255, 255)
    pos = canvas.width

    text_length = graphics.DrawText(canvas, font, 0, 0, color, temp)

    t_end = time.time() + 30
    while time.time() < t_end:
        canvas.Clear()
        graphics.DrawText(canvas, font, pos, 10, color, temp)
        pos -= 1
        if pos + text_length < 0:
            pos = canvas.width
        canvas = matrix.SwapOnVSync(canvas)
        time.sleep(0.04)