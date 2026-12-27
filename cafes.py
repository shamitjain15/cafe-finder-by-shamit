"""Fetch cafes from OpenStreetMap and measure how far away they are."""
from math import asin, cos, radians, sin, sqrt

import requests

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]

# Approximate centre of each area (latitude, longitude)
AREAS = {
    "C-Scheme": (26.9110, 75.8010),
    "Malviya Nagar": (26.8550, 75.8150),
    "Vaishali Nagar": (26.9110, 75.7430),
    "Mansarovar": (26.8500, 75.7640),
    "Raja Park": (26.8980, 75.8300),
    "MI Road": (26.9160, 75.8100),
}


def distance_km(lat1, lon1, lat2, lon2):
    """Straight-line distance between two points (haversine formula)."""
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371 * asin(sqrt(a))


def parse_cafes(elements, lat, lon):
    """Turn raw map data into a clean list, nearest first."""
    cafes = []
    for item in elements:
        tags = item.get("tags", {})
        if "name" not in tags:
            continue
        # Points have lat/lon; buildings have a "center" instead
        point = item.get("center", item)
        cafes.append({
            "name": tags["name"],
            "distance_km": round(distance_km(lat, lon, point["lat"], point["lon"]), 2),
            "cuisine": tags.get("cuisine", "Not listed"),
            "hours": tags.get("opening_hours", "Not listed"),
            "lat": point["lat"],
            "lon": point["lon"],
        })
    return sorted(cafes, key=lambda c: c["distance_km"])


def find_cafes(lat, lon, radius_m):
    """Ask each map server in turn until one answers."""
    query = f"""
    [out:json][timeout:25];
    nwr["amenity"="cafe"](around:{radius_m},{lat},{lon});
    out center tags;
    """
    error = None
    for url in OVERPASS_URLS:
        try:
            response = requests.post(
                url,
                data={"data": query},
                headers={"User-Agent": "jaipur-cafe-finder (student project)"},
                timeout=30,
            )
            response.raise_for_status()
            return parse_cafes(response.json()["elements"], lat, lon)
        except requests.RequestException as e:
            print(url, "failed:", e)
            error = e
    raise error
