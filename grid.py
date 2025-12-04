# grid.py

import math
from config import USA_BOUNDING_BOX, BASE_GRID_SPACING_KM

EARTH_RADIUS_KM = 6371

def km_to_lat(km):
    return km / 110.574

def km_to_lng(km, lat):
    return km / (111.320 * math.cos(math.radians(lat)))

def generate_base_grid():
    points = []

    lat = USA_BOUNDING_BOX["min_lat"]
    while lat <= USA_BOUNDING_BOX["max_lat"]:
        lng = USA_BOUNDING_BOX["min_lng"]
        while lng <= USA_BOUNDING_BOX["max_lng"]:
            points.append((lat, lng))
            lng += km_to_lng(BASE_GRID_SPACING_KM, lat)
        lat += km_to_lat(BASE_GRID_SPACING_KM)

    return points
