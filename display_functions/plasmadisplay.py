"""Colourful moving plasma (based on WLED effect 125) for the RGB matrix.

Usage (same pattern as clockdisplay):
    import plasmadisplay
    plasmadisplay.run_plasma()                                  # rainbow, normal speed
    plasmadisplay.run_plasma(palette="lava", speed=0.4)         # slow lava
    plasmadisplay.run_plasma(palette=[(255,0,100),(0,0,255),(0,255,200)], speed=2)  # own colours
"""
import time
import numpy as np
from PIL import Image

import settings_display
from logger_setup import get_logger

log = get_logger("plasma")

# Colour stops, blended smoothly and wrapped around. Add your own here.
PALETTES = {
    "rainbow": [(255, 0, 0), (255, 160, 0), (255, 255, 0), (0, 255, 0), (0, 255, 255), (0, 0, 255), (200, 0, 255)],
    "party":   [(255, 0, 120), (160, 0, 255), (0, 80, 255), (255, 0, 40), (255, 120, 0)],
    "lava":    [(0, 0, 0), (120, 0, 0), (255, 40, 0), (255, 160, 0), (255, 255, 120)],
    "ocean":   [(0, 10, 60), (0, 80, 200), (0, 200, 220), (180, 255, 255), (0, 120, 180)],
    "forest":  [(0, 40, 0), (20, 120, 20), (140, 200, 40), (0, 90, 60)],
    "sunset":  [(80, 0, 120), (255, 0, 80), (255, 120, 0), (255, 220, 100)],
    "cyber":   [(255, 0, 200), (0, 0, 0), (0, 255, 255), (30, 0, 90)],
}


def parse_color(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return tuple(int(v) for v in c)


def build_lut(palette, size=256):
    """Turns a palette name or colour list into a 256-entry smooth looping lookup table."""
    stops = PALETTES[palette] if isinstance(palette, str) else [parse_color(c) for c in palette]
    stops = np.array(stops + [stops[0]], dtype=np.float32)    # wrap so it loops without a seam
    pos = np.linspace(0, 1, len(stops))
    x = np.linspace(0, 1, size)
    return np.stack([np.interp(x, pos, stops[:, i]) for i in range(3)], axis=1).astype(np.uint8)


def make_grid(w, h):
    ys, xs = np.mgrid[0:h, 0:w]
    return xs.astype(np.float32) / w * 8, ys.astype(np.float32) / h * 8   # 0..8 range feels right


def render_frame(t, gx, gy, lut):
    """Returns a (h, w, 3) uint8 array. t = (already speed-scaled) time."""
    v = (np.sin(gx + t * 0.9)
         + np.sin(gy * 1.3 + t * 0.7)
         + np.sin((gx + gy) * 0.8 + t * 0.5)
         + np.sin(np.hypot(gx - 4 + np.sin(t * 0.3) * 2, gy - 4 + np.cos(t * 0.4) * 2) * 1.5 - t))
    v = (v + 4) / 8                                           # -4..4  ->  0..1
    idx = ((v + t * 0.03) % 1.0 * 255).astype(np.uint8)       # slow colour drift on top
    return lut[idx]


def run_plasma(palette="rainbow", speed=1.0, duration=60, fps=30):
    """palette  : name in PALETTES, or your own list of colours [(r,g,b), '#rrggbb', ...]
    speed    : 1.0 = normal, 0.3 = very slow and calm, 3.0 = fast
    duration : seconds to run before returning (so main.py can check Spotify again)
    """
    try:
        matrix = settings_display.light_settings()
        canvas = matrix.CreateFrameCanvas()

        lut = build_lut(palette)
        gx, gy = make_grid(canvas.width, canvas.height)

        start = time.time()
        frame_time = 1.0 / fps
        while time.time() - start < duration:
            loop_start = time.time()
            frame = render_frame((loop_start - start) * speed, gx, gy, lut)
            canvas.SetImage(Image.fromarray(frame, "RGB"))
            canvas = matrix.SwapOnVSync(canvas)
            time.sleep(max(0, frame_time - (time.time() - loop_start)))
    except Exception:
        log.exception("plasma display crashed")
        raise