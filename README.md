# rpi-ha-led-screen

## Function

- Spotify <br/>
Display album picture or episode picture on screen when playing.
- Home assistant <br/>
Getting location data from Home Assistant to run code when phone is home. Get status from Home Assistant if screen is on or off. <br>

### Testing!!!!!
Logging testing<br/>
Blobdisplay<br/>
Plasmadisplay


### Status codes

- Spotify <br/>
200 Call good <br/>
400 Not playing
<br/>


- Time <br/>
200 screen on <br/>
400 screen off


## TODO

### HA settings

1. Mode Dropdown & Overwrite Toggle (via UI)
Go to Settings → Devices & Services → Helpers → + Create Helper:

Dropdown (input_select)<br/>
Name: LED Modus (creates input_select.led_modus)<br/>
Options:<br/>
- Clock
- blob
- plasma (uses your chosen Home Assistant color)
- plasma_rainbow (uses default rainbow)
- plasma_lava (uses "lava" preset)<br/>
Toggle (input_boolean)<br/>
Name: LED Overwrite Spotify (creates input_boolean.led_overwrite_spotify)<br/>

2. Color Wheel Picker (via configuration.yaml)<br/>
Home Assistant only shows a native RGB color wheel for light entities. Add this virtual light to your configuration.yaml and reload Template Entities (under Developer Tools → YAML):
```commandline
    template:
      - light:
          - name: "LED Kleur"
            unique_id: led_kleur
            optimistic: true
            turn_on:
              - delay: 0
            turn_off:
              - delay: 0
            set_rgb:
              - delay: 0
```
(Double-check in Developer Tools → States that the entity ID is light.led_kleur, and turn it on once to pick an initial color on the color wheel.)

### Auto running of python

TODO Look on current pi

Crontab

### Settings on Raspberry Pi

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