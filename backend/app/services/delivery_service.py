import math


CITY_COORDINATES = {
    "Bengaluru": (12.9716, 77.5946),
    "Mumbai": (19.0760, 72.8777),
    "Delhi": (28.6139, 77.2090),
    "Hyderabad": (17.3850, 78.4867),
    "Chennai": (13.0827, 80.2707),
    "Pune": (18.5204, 73.8567)
}


AVERAGE_SPEED_KMPH = 25


def haversine_distance(lat1, lng1, lat2, lng2):

    earth_radius = 6371

    lat1 = math.radians(lat1)
    lng1 = math.radians(lng1)
    lat2 = math.radians(lat2)
    lng2 = math.radians(lng2)

    delta_lat = lat2 - lat1
    delta_lng = lng2 - lng1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lng / 2) ** 2
    )

    a = min(1.0, max(0.0, a))

    c = 2 * math.atan2(
        math.sqrt(a),
        math.sqrt(1 - a)
    )

    return earth_radius * c


def get_user_coordinates(user: dict):

    lat = user.get("lat")
    lng = user.get("lng")

    if lat is not None and lng is not None:
        return lat, lng

    return CITY_COORDINATES[user["city"]]


def calculate_delivery_eta(
    restaurant: dict,
    dish: dict,
    user: dict
):

    user_lat, user_lng = get_user_coordinates(user)

    distance = haversine_distance(
        restaurant["lat"],
        restaurant["lng"],
        user_lat,
        user_lng
    )

    travel_minutes = math.ceil(
        distance / AVERAGE_SPEED_KMPH * 60
    )

    prep_minutes = dish["prep_minutes"]

    return {
        "distance_km": round(distance, 2),
        "prep_minutes": prep_minutes,
        "travel_minutes": travel_minutes,
        "eta_minutes": prep_minutes + travel_minutes,
        "location_approximate": (
            user.get("lat") is None
            or user.get("lng") is None
        )
    }
