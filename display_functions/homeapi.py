from requests import get
from dotenv import load_dotenv
from pathlib import Path
import os

# Get .env one dict off
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

# Access environment variables
HA_long_Bearer_token = os.getenv("HA_LONG_TOKEN")

def getting_location():
    try:
        url = "http://192.168.30.74:8123/api/states/device_tracker.iphone_van_koen"
        headers = {
            "Authorization": "Bearer " + HA_long_Bearer_token,
            "content-type": "application/json",
        }

        response = get(url, headers=headers)
        newdata = response.json()
        state = newdata['state']
        return state

    except:
        print("[Error Home Assitant] Not working!")

def getting_on_off():
    try:
        url = "http://192.168.30.74:8123/api/states/input_boolean.led_scherm"
        headers = {
            "Authorization": "Bearer " + HA_long_Bearer_token,
            "content-type": "application/json",
        }

        response = get(url, headers=headers)
        newdata = response.json()
        state = newdata['state']
        return state

    except:
        print("[Error Home Assitant] Not working!")