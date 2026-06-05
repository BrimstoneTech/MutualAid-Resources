"""
Geospatial utilities using PostGIS and Haversine formula
"""
import math
from typing import Tuple, Optional
from geoalchemy2 import WKTElement
from geoalchemy2.shape import to_shape

# Earth radius in kilometers
EARTH_RADIUS_KM = 6371.0


def calculate_distance_km(
    lat1: float,
    lng1: float,
    lat2: float,
    lng2: float
) -> float:
    """
    Calculate distance between two points in kilometers using Haversine formula.
    """
    # Convert to radians
    lat1_rad = math.radians(lat1)
    lng1_rad = math.radians(lng1)
    lat2_rad = math.radians(lat2)
    lng2_rad = math.radians(lng2)
    
    # Differences
    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad
    
    # Haversine formula
    a = math.sin(dlat / 2) ** 2 + \
        math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlng / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = EARTH_RADIUS_KM * c
    return distance


def create_point(latitude: float, longitude: float) -> WKTElement:
    """
    Create a PostGIS point from latitude and longitude.
    """
    return WKTElement(f"POINT({longitude} {latitude})", srid=4326)


def get_bounding_box(
    center_lat: float,
    center_lng: float,
    radius_km: float
) -> Tuple[float, float, float, float]:
    """
    Calculate bounding box coordinates for a given center and radius.
    Returns (min_lat, max_lat, min_lng, max_lng).
    """
    # Earth's radius in degrees (approximate)
    # 1 km ≈ 0.008983 degrees at equator
    lat_degree = radius_km / 111.32  # Approximate km per degree of latitude
    lng_degree = radius_km / (111.32 * math.cos(math.radians(center_lat)))  # Varies by latitude
    
    min_lat = center_lat - lat_degree
    max_lat = center_lat + lat_degree
    min_lng = center_lng - lng_degree
    max_lng = center_lng + lng_degree
    
    return min_lat, max_lat, min_lng, max_lng


def is_within_radius(
    point_lat: float,
    point_lng: float,
    center_lat: float,
    center_lng: float,
    radius_km: float
) -> bool:
    """
    Check if a point is within a radius of a center point.
    """
    distance = calculate_distance_km(point_lat, point_lng, center_lat, center_lng)
    return distance <= radius_km


def buffer_point(latitude: float, longitude: float, radius_km: float) -> str:
    """
    Create a PostGIS buffer query string for spatial indexing.
    """
    # Convert radius from km to degrees (approximate)
    radius_degrees = radius_km / 111.32
    return f"ST_Buffer(ST_Point({longitude}, {latitude})::geography, {radius_km * 1000})::geometry"
