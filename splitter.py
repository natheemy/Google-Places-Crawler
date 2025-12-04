# splitter.py

from math import cos, radians
from config import DENSE_SPLIT_SPACING_KM, OFFSET_DEGREES

def km_to_lat(km):
    return km / 110.574

def km_to_lng(km, lat):
    return km / (111.320 * cos(radians(lat)))


def generate_dense_grid(lat, lng):
    """
    Creates a 3x3 small grid for dense areas, spaced ~3 km.
    """
    offsets = [-1, 0, 1]
    points = []

    for dx in offsets:
        for dy in offsets:
            lat_new = lat + km_to_lat(dx * DENSE_SPLIT_SPACING_KM)
            lng_new = lng + km_to_lng(dy * DENSE_SPLIT_SPACING_KM, lat)
            points.append((lat_new, lng_new))

    return points


def generate_offset_points(lat, lng):
    """
    Generate 5 offset points:
    center + N/S/E/W
    """
    return [
        (lat, lng),
        (lat + OFFSET_DEGREES, lng),
        (lat - OFFSET_DEGREES, lng),
        (lat, lng + OFFSET_DEGREES),
        (lat, lng - OFFSET_DEGREES)
    ]
