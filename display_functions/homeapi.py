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


def _get_state(entity_id):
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

        return response.json()["state"]

    except Timeout:
        log.error("%s: Home Assistant did not answer within 10s (timeout)", entity_id)
    except ConnectionError:
        log.error("%s: cannot reach Home Assistant at %s (offline / wrong IP?)", entity_id, url)
    except KeyError:
        log.error("%s: response has no 'state' field", entity_id)
    except Exception:
        log.exception("%s: unexpected error", entity_id)
    return None


def getting_location():
    return _get_state("device_tracker.iphone_van_koen")


def getting_on_off():
    return _get_state("input_boolean.led_scherm")