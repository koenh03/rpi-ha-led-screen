#!/usr/bin/env python
"""
import blobdisplay
blobdisplay.run_blob(color=(255, 70, 0))                       # orange like your photo
blobdisplay.run_blob(color="#00aaff", speed=0.5)               # blue, twice as slow
blobdisplay.run_blob(color=(255, 0, 80), core_color="#ffdd00") # own centre colour

import plasmadisplay
plasmadisplay.run_plasma()                                    # rainbow
plasmadisplay.run_plasma(palette="lava", speed=0.4)           # slow and calm
plasmadisplay.run_plasma(palette=[(255,0,100), (0,0,255), (0,255,200)], speed=2)

"""

from display_functions import clockdisplay, spotify, homeapi, textdisplay, blobdisplay, plasmadisplay
import time
from logger_setup import get_logger
from datetime import datetime

log = get_logger("main")


def day_time():

    x = datetime.now()
    time_minutes = int(x.strftime("%H%M"))
    if time_minutes >= 2200 or time_minutes < 800:
        return 400
    elif time_minutes >= 800:
        return 200


def main():
    log.info("== LED screen strarting ===")
    time.sleep(60)
    last_error = None

    def running():
        nonlocal last_error
        while True:
            result = homeapi.getting_location()
            onoff = homeapi.getting_on_off()

            if result is None or onoff is None:
                log.warning("Home Assistant gave no answer (location=%s, on_off=%s), retrying in 5 min", result, onoff)

            if result != "home":
                time.sleep(300)
            if result == "home":
                if onoff == "on":
                    listening = spotify.spotify()
                    time_sleep = day_time()

                    # Error Text display Spotify on screen
                    if type(listening) == str:
                        if listening != last_error:  # log each new error once, not every second
                            log.error("Spotify returned error to main loop: %s", listening)
                            last_error = listening
                        if time_sleep == 200:
                            # Put error from Spotify on screen
                            textdisplay.run_text(listening)
                            time.sleep(1)
                        else:
                            time.sleep(30)

                    if listening == 200:
                        if last_error:
                            log.info("Spotify working again")
                            last_error = None
                        if time_sleep == 200:
                            clockdisplay.run_clock()
                            time.sleep(1)
                        else:
                            time.sleep(30)

                elif onoff == "off":
                    time.sleep(300)

    running()

main()