"""Slowly pulsing glow blob (based on WLED effect 166) for the RGB matrix.

Usage (same pattern as clockdisplay):
    import blobdisplay
    blobdisplay.run_blob(color=(255, 70, 0))          # orange, 60 seconds
    blobdisplay.run_blob(color="#00aaff", speed=0.5)  # blue, half speed

If the blob's brightness or the plasma's speed doesn't feel right on the real panel, change speed first.
If the blob doesn't cover the screen enough, raise the 1.2 in radius = 1.2 + 0.4 * pulse.
"""
import time
import numpy as np
from PIL import Image

import settings_display
from logger_setup import get_logger

log = get_logger("blob")


def parse_color(c):
    """Accepts (r, g, b) or '#rrggbb'."""
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c)


def lighten(rgb, amount=0.3):
    """Mix a colour towards white, used for the hot core."""
    return tuple(int(v + (255 - v) * amount) for v in rgb)


def make_grid(w, h):
    ys, xs = np.mgrid[0:h, 0:w]
    x = (xs - (w - 1) / 2) / (w / 2)
    y = (ys - (h - 1) / 2) / (h / 2)
    return np.hypot(x, y), np.arctan2(y, x)


def render_frame(t, dist, ang, color, core, speed=1.0, period=8.0):
    """Returns a (h, w, 3) uint8 array. t = seconds since start."""
    s = t * speed
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * s / period)      # 0..1, one breath per `period` s

    # Blob radius breathes between ~1.2 and ~1.6 -> covers almost the whole panel
    radius = 1.2 + 0.4 * pulse
    # Slow wobble of the edge so it feels organic, not like a perfect circle
    wobble = (1 + 0.06 * np.sin(3 * ang + s * 0.9)
                + 0.04 * np.sin(5 * ang - s * 1.3)
                + 0.03 * np.sin(2 * ang + s * 0.5))

    d = np.clip(dist / (radius * wobble), 0, 1)
    glow = 1 - d ** 1.6
    glow = glow * glow * (3 - 2 * glow)                      # smoothstep: soft edge

    # Hot core: colour blends towards `core` where the glow is strongest
    core_mix = np.clip((glow - 0.7) / 0.3, 0, 1)[..., None]
    base = np.array(color, dtype=np.float32)
    hot = np.array(core, dtype=np.float32)
    rgb = base * (1 - core_mix) + hot * core_mix

    brightness = (0.60 + 0.40 * pulse)                       # whole panel also dims/brightens
    rgb = rgb * glow[..., None] * brightness
    return np.clip(rgb, 0, 255).astype(np.uint8)


def run_blob(color=(255, 70, 0), core_color=None, speed=1.0, duration=60, fps=30):
    """color      : (r,g,b) or '#rrggbb', the main colour
    core_color : colour of the bright centre (default: a lighter version of `color`)
    speed      : 1.0 = one slow breath every 8 s, 0.5 = twice as slow, 2.0 = twice as fast
    duration   : seconds to run before returning (so main.py can check Spotify again)
    """
    try:
        matrix = settings_display.light_settings()
        canvas = matrix.CreateFrameCanvas()

        color = parse_color(color)
        core = parse_color(core_color) if core_color is not None else lighten(color)
        dist, ang = make_grid(canvas.width, canvas.height)

        start = time.time()
        frame_time = 1.0 / fps
        while time.time() - start < duration:
            loop_start = time.time()
            frame = render_frame(loop_start - start, dist, ang, color, core, speed)
            canvas.SetImage(Image.fromarray(frame, "RGB"))
            canvas = matrix.SwapOnVSync(canvas)
            time.sleep(max(0, frame_time - (time.time() - loop_start)))
    except Exception:
        log.exception("blob display crashed")
        raise