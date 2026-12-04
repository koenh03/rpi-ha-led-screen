import spotipy
from spotipy.oauth2 import SpotifyOAuth
from PIL import Image
import urllib
import time
import settings_display
from requests.exceptions import ConnectionError, Timeout
from spotipy.exceptions import SpotifyException, SpotifyOauthError
from logger_setup import get_logger

log = get_logger("spotify")

from dotenv import load_dotenv
from pathlib import Path
import os

# Get .env one dict off
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# Access environment variables
spotify_client_id = os.getenv("SPOTIFY_CLIENT_ID")
spotify_secret = os.getenv("SPOTIFY_SECRET")

if not spotify_client_id or not spotify_secret:
    log.critical("SPOTIFY_CLIENT_ID / SPOTIFY_SECRET missing in .env (%s)", env_path)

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

    except SpotifyOauthError as e:
        log.error("Spotify login/token problem (refresh token invalid or auth needed): %s", e)
        return "[Error] Spotify token"
    except SpotifyException as e:
        if e.http_status == 401:
            log.error("Spotify 401: access token expired/invalid. Delete .cache and log in again. (%s)", e.msg)
        elif e.http_status == 403:
            log.error("Spotify 403: missing scope or user not allowed in the app dashboard (%s)", e.msg)
        elif e.http_status == 429:
            retry = (e.headers or {}).get("Retry-After", "?")
            log.error("Spotify 429: rate limited, retry after %s seconds", retry)
        elif e.http_status and e.http_status >= 500:
            log.error("Spotify server error %s: %s", e.http_status, e.msg)
        else:
            log.error("Spotify API error %s: %s", e.http_status, e.msg)
        return "[Error] Spotify API"
    except (ConnectionError, Timeout) as e:
        log.error("Cannot reach Spotify (no internet?): %s", e)
        return "[Error] Spotify network"
    except Exception:
        log.exception("Unexpected Spotify error")
        return "[Error] Spotify Not working!"


def safephoto(img):
    try:
        urllib.request.urlretrieve(img, "../tmp/photo.jpg")
    except Exception:
        log.exception("Could not download album art from %s", img)
        raise
    display("../tmp/photo.jpg")


def display(savedphoto):
    image = Image.open(savedphoto)
    matrix = settings_display.light_settings()

    canvas = matrix.CreateFrameCanvas()
    canvas.Clear()

    image.thumbnail((matrix.width, matrix.height), Image.LANCZOS)

    matrix.SetImage(image.convert('RGB'))
    time.sleep(30)
    canvas = matrix.SwapOnVSync(canvas)
    canvas.Clear()
