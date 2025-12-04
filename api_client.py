# api_client.py

import requests
import time
import threading
from config import GOOGLE_API_KEY, PLACE_TYPES
from logger import LOGGER

RATE_LIMIT = 10            # Requests/sec total across threads
RATE_INTERVAL = 1 / RATE_LIMIT
LAST_REQUEST_TIME = time.time()
LOCK = threading.Lock()
BASE_URL = "https://places.googleapis.com/v1"


def rate_limited_request(method, url, **kwargs):
    global LAST_REQUEST_TIME

    with LOCK:
        now = time.time()
        diff = now - LAST_REQUEST_TIME

        if diff < RATE_INTERVAL:
            sleep_time = RATE_INTERVAL - diff
            time.sleep(sleep_time)

        LAST_REQUEST_TIME = time.time()

    # Retry logic for 429 or server errors
    retries = 5
    backoff = 2

    for attempt in range(retries):
        try:
            if method == "POST":
                r = requests.post(url, **kwargs)
            else:
                r = requests.get(url, **kwargs)

            if r.status_code == 429:
                LOGGER.warning("429 Too Many Requests — backing off...")
                time.sleep(backoff)
                backoff *= 2
                continue

            if r.status_code >= 500:
                LOGGER.error(f"Server error {r.status_code} — retrying...")
                time.sleep(backoff)
                backoff *= 2
                continue

            return r

        except Exception as e:
            LOGGER.error(f"Request exception: {e}")
            time.sleep(backoff)
            backoff *= 2

    LOGGER.error("Max retries exceeded.")
    return None



def nearby_search(lat, lng, radius, keyword=None):
    """
    Search for places near a location using Google Places API.
    
    Args:
        lat: Latitude
        lng: Longitude
        radius: Search radius in meters
        keyword: Optional keyword (not used, kept for backward compatibility)
    
    Returns:
        List of place objects
    """
    url = f"{BASE_URL}/places:searchNearby"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_API_KEY
    }

    payload = {
        "includedTypes": PLACE_TYPES,
        "maxResultCount": 20,
        "locationRestriction": {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": radius
            }
        }
    }

    results = []
    page_token = None

    for _ in range(3):
        if page_token:
            payload["pageToken"] = page_token

        r = rate_limited_request("POST", url, json=payload, headers=headers)
        if not r:
            return results

        data = r.json()
        results.extend(data.get("places", []))
        page_token = data.get("nextPageToken")

        if not page_token:
            break

        time.sleep(2)

    LOGGER.info(f"Nearby results @ {lat},{lng}: {len(results)}")
    return results



def text_search(query, lat, lng, radius):
    url = f"{BASE_URL}/places:searchText"
    headers = {
        "Content-Type": "application/json",
        "X-Goog-Api-Key": GOOGLE_API_KEY
    }

    payload = {
        "textQuery": query,
        "locationBias": {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": radius
            }
        },
        "maxResultCount": 20
    }

    r = rate_limited_request("POST", url, json=payload, headers=headers)
    if not r:
        return []

    data = r.json()
    results = data.get("places", [])
    LOGGER.info(f"Text search [{query}] results: {len(results)}")
    return results



def fetch_place_details(place_id):
    url = f"{BASE_URL}/places/{place_id}"
    params = {"fields": "*", "key": GOOGLE_API_KEY}

    r = rate_limited_request("GET", url, params=params)
    if not r:
        return None

    LOGGER.info(f"Fetched details: {place_id}")
    return r.json()
