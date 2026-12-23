#!/usr/bin/env python
"""
blobdisplay.run_blob(color=(255, 70, 0))                       # orange like your photo
blobdisplay.run_blob(color="#00aaff", speed=0.5)               # blue, twice as slow
blobdisplay.run_blob(color=(255, 0, 80), core_color="#ffdd00") # own centre colour

plasmadisplay.run_plasma()                                    # rainbow
plasmadisplay.run_plasma(palette="lava", speed=0.4)           # slow and calm
plasmadisplay.run_plasma(palette=[(255,0,100), (0,0,255), (0,255,200)], speed=2)

"""

import colorsys
import time
from datetime import datetime

from display_functions import (
    blobdisplay,
    clockdisplay,
    homeapi,
    plasmadisplay,
    spotify,
    textdisplay,
)
from logger_setup import get_logger

log = get_logger("main")


def day_time():
    x = datetime.now()
    time_minutes = int(x.strftime("%H%M"))
    if time_minutes >= 2200 or time_minutes < 800:
        return 400
    return 200


def build_plasma_palette(rgb):
    """Create a 3-color plasma gradient around a single RGB color from Home Assistant."""
    r, g, b = [c / 255.0 for c in rgb]
    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    # Darker shifted shade, exact chosen color, and brighter shifted highlight
    c1 = colorsys.hsv_to_rgb((h - 0.10) % 1.0, s, max(0.15, v * 0.35))
    c3 = colorsys.hsv_to_rgb((h + 0.10) % 1.0, max(0.0, s * 0.85), min(1.0, max(0.6, v)))

    to_255 = lambda col: tuple(int(round(ch * 255)) for ch in col)
    return [to_255(c1), rgb, to_255(c3)]


def run_selected_display(mode, color):
    """Run clock, blob, or plasma depending on the Home Assistant mode."""
    if mode == "blob":
        blobdisplay.run_blob(color=color)
    elif mode == "plasma":
        palette = build_plasma_palette(color)
        plasmadisplay.run_plasma(palette=palette)
    elif mode == "plasma_lava":
        plasmadisplay.run_plasma(palette="lava", speed=0.4)
    elif mode == "plasma_rainbow":
        plasmadisplay.run_plasma()
    else:
        clockdisplay.run_clock()
        time.sleep(1)


def main():
    log.info("== LED screen starting ===")
    time.sleep(60)
    last_error = None

    while True:
        result = homeapi.getting_location()
        onoff = homeapi.getting_on_off()

        if result is None or onoff is None:
            log.warning(
                "Home Assistant gave no answer (location=%s, on_off=%s), retrying in 5 min",
                result,
                onoff,
            )
            time.sleep(300)
            continue

        if result != "home" or onoff == "off":
            time.sleep(300)
            continue

        # User is home and screen is turned ON
        if onoff == "on":
            mode = homeapi.getting_mode()
            overwrite_spotify = homeapi.getting_overwrite_spotify()
            color = homeapi.getting_color()
            time_sleep = day_time()

            # Option 1: Overwrite Spotify completely -> go straight to selected mode
            if overwrite_spotify:
                if time_sleep == 200:
                    run_selected_display(mode, color)
                else:
                    time.sleep(30)
                continue

            # Option 2: Spotify has priority -> fall back to selected mode when idle
            listening = spotify.spotify()

            # Error text display from Spotify
            if isinstance(listening, str):
                if listening != last_error:
                    log.error("Spotify returned error to main loop: %s", listening)
                    last_error = listening
                if time_sleep == 200:
                    textdisplay.run_text(listening)
                    time.sleep(1)
                else:
                    time.sleep(30)

            # Spotify is idle / nothing playing -> show Clock, Blob, or Plasma
            elif listening == 200:
                if last_error:
                    log.info("Spotify working again")
                    last_error = None
                if time_sleep == 200:
                    run_selected_display(mode, color)
                else:
                    time.sleep(30)


if __name__ == "__main__":
    main()