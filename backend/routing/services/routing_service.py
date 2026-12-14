
import os

import requests


ORS_DIRECTIONS_URL = (
    "https://api.heigit.org/openrouteservice/v2/directions"
)


def get_alternative_routes(
    origin_latitude: float,
    origin_longitude: float,
    destination_latitude: float,
    destination_longitude: float,
) -> list:
    """
    Calculate up to three alternative heavy-vehicle routes
    using OpenRouteService.
    """

    api_key = os.getenv("ORS_API_KEY")

    if not api_key:
        raise RuntimeError("OpenRouteService API key is not configured.")

    coordinates = [
        [origin_longitude, origin_latitude],
        [destination_longitude, destination_latitude],
    ]

    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json",
        "Accept": "application/geo+json",
    }

    payload = {
        "coordinates": coordinates,
        "instructions": False,
        "preference": "recommended",
        "alternative_routes": {
            "target_count": 3,
            "share_factor": 0.6,
            "weight_factor": 1.4,
        },
    }

    try:
        response = requests.post(
            f"{ORS_DIRECTIONS_URL}/driving-hgv/geojson",
            json=payload,
            headers=headers,
            timeout=45,
        )

        response.raise_for_status()
        data = response.json()

    except requests.exceptions.HTTPError as error:
        status_code = (
            error.response.status_code
            if error.response is not None
            else "unknown"
        )

        raise RuntimeError(
            f"OpenRouteService returned HTTP {status_code}. "
            "Check your API key, permissions, and request limits."
        ) from error

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to contact OpenRouteService: {error}"
        ) from error

    features = data.get("features", [])

    if not features:
        raise RuntimeError("OpenRouteService returned no routes.")

    routes = []

    for index, feature in enumerate(features, start=1):
        properties = feature.get("properties", {})
        summary = properties.get("summary", {})
        geometry = feature.get("geometry", {})

        routes.append({
            "route_id": index,
            "distance_meters": summary.get("distance"),
            "duration_seconds": summary.get("duration"),
            "distance_km": round(
                summary.get("distance", 0) / 1000, 2
            ),
            "duration_minutes": round(
                summary.get("duration", 0) / 60, 2
            ),
            "geometry": geometry.get("coordinates", []),
        })

    return routes
