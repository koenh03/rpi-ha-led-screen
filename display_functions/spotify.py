import spotipy
from spotipy.oauth2 import SpotifyOAuth
from PIL import Image
import urllib
import time
import settings_display

from dotenv import load_dotenv
from pathlib import Path
import os

# Get .env one dict off
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# Access environment variables
spotify_client_id = os.getenv("SPOTIFY_CLIENT_ID")
spotify_secret = os.getenv("SPOTIFY_SECRET")


def check_variable_changed(new_var, old_var):
    if new_var != old_var:
        return True
    else:
        return False


newalbum = None


def spotify():
    global newalbum
    # Set up your Spotify API credentials
    client_id = spotify_client_id
    client_secret = spotify_secret
    redirect_uri = 'http://localhost:8888/callback'
    scope = 'user-read-playback-state user-read-currently-playing'
    try:
        # Set up Spotify authentication
        sp = spotipy.Spotify(
            auth_manager=SpotifyOAuth(client_id=client_id, client_secret=client_secret, redirect_uri=redirect_uri,
                                      scope=scope, open_browser=True))

        # Make the API call to get information about the current playback
        current_playback = sp.current_playback(additional_types=['episode'])

        if current_playback is not None and 'item' in current_playback:
            item = current_playback['item']

            if item is None:
                return 200

            if item['type'] == 'track':
                album_name = item['album']['name']
                img = item['album']['images'][0]['url']

            elif item['type'] == 'episode':
                album_name = item['show']['name']
                img = item['show']['images'][0]['url']

            else:
                return 200

            if check_variable_changed(album_name, newalbum):
                newalbum = album_name
                safephoto(img)
            else:
                safephoto(img)

        else:
            # Nothing is playing
            return 200

    except:
        print("[Error] Spotify Not working!")
        return "[Error] Spotify Not working!"


def safephoto(img):
    urllib.request.urlretrieve(img, "tmp/photo.jpg")
    display("tmp/photo.jpg")


def display(savedphoto):
    image = Image.open(savedphoto)
    matrix = settings_display.light_settings()

    canvas = matrix.CreateFrameCanvas()
    canvas.Clear()

    image.thumbnail((matrix.width, matrix.height), Image.ANTIALIAS)

    matrix.SetImage(image.convert('RGB'))
    time.sleep(30)
    canvas = matrix.SwapOnVSync(canvas)
    canvas.Clear()
