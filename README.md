# rpi-ha-led-screen

## Function

- Spotify <br/>
Display album picture or episode picture on screen when playing.
- Home assistant <br/>
Getting location data from Home Assistant to run code when phone is home. Get status from Home Assistant if screen is on or off. <br>

## Testing!!!!!
Logging testing<br/>
Blobdisplay<br/>
Plasmadisplay


## Status codes

- Spotify <br/>
200 Call good <br/>
400 Not playing
<br/>


- Time <br/>
200 screen on <br/>
400 screen off

## Auto running of python

TODO Look on current pi

Crontab

## Settings on Raspberry Pi

### Taskset to run python file on all the cores
```commandline
sudo taskset -c 3 ./main.py
```

The taskset command in Linux is a powerful tool for assigning or retrieving the CPU affinity of processes. 
By binding processes to specific CPU cores, it helps optimize performance by reducing unnecessary context switching and cache misses.


### See logging live
```commandline
tail -f logs/ledscreen.log
```

### Settings to prevent flickering

Comand line in linux <br/>
``` sudo nano /boot/cmdline.txt  ```<br/>

In file cmdline <br/>
``` isolcpus=3  ```

## Python library's

[Spotify library python](https://spotipy.readthedocs.io/en/2.23.0/#)

Special thanks to Hzeller python library </br>
[RGB Matrix github](https://github.com/hzeller/rpi-rgb-led-matrix)