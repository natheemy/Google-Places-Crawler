# database.py

import sqlite3
from config import DATABASE_FILE
from logger import LOGGER


def init_db():
    conn = sqlite3.connect(DATABASE_FILE)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS places (
        place_id TEXT PRIMARY KEY,
        name TEXT,
        address TEXT,
        lat REAL,
        lng REAL,
        rating REAL,
        rating_count INTEGER,
        types TEXT,
        phone TEXT,
        website TEXT,
        business_status TEXT,
        json_raw TEXT,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS progress (
        key TEXT PRIMARY KEY,
        value INTEGER
    )
    """)

    conn.commit()
    conn.close()


def save_progress(index):
    conn = sqlite3.connect(DATABASE_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO progress(key, value)
        VALUES ('grid_index', ?)
        ON CONFLICT(key) DO UPDATE SET value=excluded.value
    """, (index,))
    conn.commit()
    conn.close()


def load_progress():
    conn = sqlite3.connect(DATABASE_FILE)
    cur = conn.cursor()
    cur.execute("SELECT value FROM progress WHERE key='grid_index'")
    row = cur.fetchone()
    conn.close()
    return row[0] if row else 0



def upsert_place(details_json):
    if details_json is None:
        return

    place_id = details_json.get("id")
    if not place_id:
        return

    name = details_json.get("displayName", {}).get("text")
    address = details_json.get("formattedAddress")
    lat = details_json.get("location", {}).get("latitude")
    lng = details_json.get("location", {}).get("longitude")
    rating = details_json.get("rating")
    rating_count = details_json.get("userRatingCount")
    types = ",".join(details_json.get("types", []))
    phone = details_json.get("internationalPhoneNumber")
    website = details_json.get("websiteUri")
    business_status = details_json.get("businessStatus")

    json_raw = str(details_json)

    conn = sqlite3.connect(DATABASE_FILE)
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO places(
            place_id, name, address, lat, lng,
            rating, rating_count, types, phone,
            website, business_status, json_raw
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(place_id) DO UPDATE SET
            name=excluded.name,
            address=excluded.address,
            lat=excluded.lat,
            lng=excluded.lng,
            rating=excluded.rating,
            rating_count=excluded.rating_count,
            types=excluded.types,
            phone=excluded.phone,
            website=excluded.website,
            business_status=excluded.business_status,
            json_raw=excluded.json_raw,
            last_updated=CURRENT_TIMESTAMP
    """, (
        place_id, name, address, lat, lng,
        rating, rating_count, types, phone,
        website, business_status, json_raw
    ))

    conn.commit()
    conn.close()
    LOGGER.info(f"Saved place {place_id}")
