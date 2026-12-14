
import math


EARTH_RADIUS_KM = 6371.0088

MILES_TO_KM = 1.609344

ALLOWED_INTERVALS_MILES = (10, 25, 50)


def calculate_distance_km(point_a: list, point_b: list) -> float:
    """
    Calculate the distance between two [longitude, latitude]
    coordinates using the Haversine formula.
    """

    lon1, lat1 = point_a
    lon2, lat2 = point_b

    lat1 = math.radians(lat1)
    lat2 = math.radians(lat2)

    delta_lat = lat2 - lat1
    delta_lon = math.radians(lon2 - lon1)

    haversine = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    central_angle = 2 * math.atan2(
        math.sqrt(haversine),
        math.sqrt(1 - haversine),
    )

    return EARTH_RADIUS_KM * central_angle


def interpolate_coordinate(
    point_a: list,
    point_b: list,
    fraction: float,
) -> list:
    """
    Interpolate a coordinate between two route points.
    """

    return [
        point_a[0] + (point_b[0] - point_a[0]) * fraction,
        point_a[1] + (point_b[1] - point_a[1]) * fraction,
    ]


def generate_route_checkpoints(
    coordinates: list,
    interval_miles: int = 10,
) -> list:
    """
    Generate checkpoints along a route geometry.

    Coordinates must use [longitude, latitude] order.
    The interval can be 10, 25 or 50 miles.
    """

    if interval_miles not in ALLOWED_INTERVALS_MILES:
        raise ValueError(
            "Interval must be 10, 25 or 50 miles."
        )

    if not coordinates or len(coordinates) < 2:
        raise ValueError(
            "Route must contain at least two coordinates."
        )

    interval_km = interval_miles * MILES_TO_KM

    checkpoints = []
    distance_since_checkpoint = 0.0
    total_distance_km = 0.0
    next_checkpoint_km = interval_km

    previous_point = coordinates[0]

    for current_point in coordinates[1:]:
        segment_distance = calculate_distance_km(
            previous_point,
            current_point,
        )

        if segment_distance == 0:
            previous_point = current_point
            continue

        segment_start_km = total_distance_km
        segment_end_km = segment_start_km + segment_distance

        while next_checkpoint_km <= segment_end_km:
            fraction = (
                next_checkpoint_km - segment_start_km
            ) / segment_distance

            coordinate = interpolate_coordinate(
                previous_point,
                current_point,
                fraction,
            )

            checkpoints.append({
                "checkpoint_number": len(checkpoints) + 1,
                "distance_from_start_km": round(
                    next_checkpoint_km, 3
                ),
                "distance_from_start_miles": round(
                    next_checkpoint_km / MILES_TO_KM, 3
                ),
                "longitude": coordinate[0],
                "latitude": coordinate[1],
            })

            next_checkpoint_km += interval_km

        total_distance_km = segment_end_km
        previous_point = current_point

    return checkpoints
