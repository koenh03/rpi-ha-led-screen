from requests import get
from requests.exceptions import ConnectionError, Timeout
from dotenv import load_dotenv
from pathlib import Path
import os

from logger_setup import get_logger

log = get_logger("homeassistant")

# Get .env one dict off
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

HA_long_Bearer_token = os.getenv("HA_LONG_TOKEN")
if not HA_long_Bearer_token:
    log.critical("HA_LONG_TOKEN not found in .env (%s)", env_path)

HA_URL = "http://192.168.30.74:8123/api/states/"

# Fallback / cached color if the HA virtual light is turned 'off'
_last_color = (255, 70, 0)

def _get_entity(entity_id):
    url = HA_URL + entity_id
    headers = {
        "Authorization": "Bearer " + str(HA_long_Bearer_token),
        "content-type": "application/json",
    }
    try:
        response = get(url, headers=headers, timeout=10)

        if response.status_code == 401:
            log.error("%s: token rejected (401), HA_LONG_TOKEN is wrong or revoked", entity_id)
            return None
        if response.status_code == 404:
            log.error("%s: entity not found (404), check the entity name in Home Assistant", entity_id)
            return None
        if response.status_code != 200:
            log.error("%s: unexpected status %s: %s", entity_id, response.status_code, response.text[:200])
            return None

        return response.json()

    except Timeout:
        log.error("%s: Home Assistant did not answer within 10s (timeout)", entity_id)
    except ConnectionError:
        log.error("%s: cannot reach Home Assistant at %s (offline / wrong IP?)", entity_id, url)
    except Exception:
        log.exception("%s: unexpected error", entity_id)
    return None


def _get_state(entity_id):
    data = _get_entity(entity_id)
    if data is None:
        return None
    if "state" not in data:
        log.error("%s: response has no 'state' field", entity_id)
        return None
    return data["state"]


def getting_location():
    return _get_state("device_tracker.iphone_van_koen")


def getting_on_off():
    return _get_state("input_boolean.led_scherm")


def getting_mode():
    state = _get_state("input_select.led_modus")
    if state is None:
        return "clock"
    return state.strip().lower()


def getting_overwrite_spotify():
    return _get_state("input_boolean.led_overwrite_spotify") == "on"


def getting_color():
    global _last_color
    data = _get_entity("light.led_kleur")
    if data:
        rgb = data.get("attributes", {}).get("rgb_color")
        if isinstance(rgb, (list, tuple)) and len(rgb) == 3:
            _last_color = (int(rgb[0]), int(rgb[1]), int(rgb[2]))
    return _last_color