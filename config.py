# config.py

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "YOUR_GOOGLE_API_KEY")

# Place types to search for (Google Places API types)
# See: https://developers.google.com/maps/documentation/places/web-service/place-types
# Examples: ["restaurant"], ["gas_station"], ["hotel"], ["car_wash"], etc.
PLACE_TYPES = ["car_wash"]

# Primary keyword for text search
# Used as a fallback/enrichment search
PRIMARY_KEYWORD = "car wash"

# Additional text search enrichment keywords
# These are used to find places that might not be categorized with the exact place type
# Customize based on your target place type
TEXT_SEARCH_KEYWORDS = [
    "car wash",
    "auto detailing",
    "truck wash",
    "self service car wash",
    "hand wash",
    "wash bay",
    "auto wash center",
    "vehicle wash"
]

# Geographic bounding box for the region to crawl
# Default: USA bounding box
# Modify these coordinates to target any geographic region
USA_BOUNDING_BOX = {
    "min_lat": 24.396308,
    "max_lat": 49.384358,
    "min_lng": -124.848974,
    "max_lng": -66.885444
}

# Grid size for Mode 1 (full coverage)
BASE_GRID_SPACING_KM = 10      # High accuracy grid
DENSE_SPLIT_SPACING_KM = 3     # Smaller spacing in dense zones
RADIUS_METERS = 10000          # 10 km primary radius
DENSE_RADIUS_METERS = 2500     # 2.5 km radius for dense zones

# Offset scanning configuration
OFFSET_DEGREES = 0.01          # ~1.1 km horizontal/vertical shift

# Threading
THREAD_COUNT = 20              # Multi-threaded crawling

# Database
# SQLite database file to store place data
DATABASE_FILE = "places_us.db"
