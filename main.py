#!/usr/bin/env python
from display_functions import clockdisplay, spotify, homeapi, textdisplay
import time
from datetime import datetime


def day_time():

    x = datetime.now()
    time_minutes = int(x.strftime("%H%M"))
    if time_minutes >= 2200 or time_minutes < 800:
        return 400
    elif time_minutes >= 800:
        return 200


def main():
    time.sleep(60)

    def running():
        while True:
            result = homeapi.getting_location()
            onoff = homeapi.getting_on_off()


            if result != "home":
                time.sleep(300)
            if result == "home":
                if onoff == "on":
                    listening = spotify.spotify()
                    time_sleep = day_time()

                    # Error Text display Spotify on screen
                    if type(listening) == str:
                        if time_sleep == 200:
                            # Put error from Spotify on screen
                            textdisplay.run_text(listening)
                            time.sleep(1)
                        else:
                            time.sleep(30)

                    if listening == 200:
                        if time_sleep == 200:
                            clockdisplay.run_clock()
                            time.sleep(1)
                        else:
                            time.sleep(30)

                elif onoff == "off":
                    time.sleep(300)

    running()

main()
