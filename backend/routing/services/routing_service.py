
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
    Calculate up to three HGV routes.

    Use alternative routes for journeys within 100 km.
    For longer journeys, request a standard HGV route.
    """

    api_key = os.getenv("ORS_API_KEY")

    if not api_key:
        raise RuntimeError(
            "OpenRouteService API key is not configured."
        )

    coordinates = [
        [origin_longitude, origin_latitude],
        [destination_longitude, destination_latitude],
    ]

    headers = {
        "Authorization": api_key,
        "Content-Type": "application/json",
        "Accept": "application/geo+json",
    }

    base_payload = {
        "coordinates": coordinates,
        "instructions": False,
        "preference": "recommended",
    }

    def send_request(payload):
        response = requests.post(
            f"{ORS_DIRECTIONS_URL}/driving-hgv/geojson",
            json=payload,
            headers=headers,
            timeout=45,
        )

        if not response.ok:
            raise RuntimeError(
                f"OpenRouteService HTTP {response.status_code}: "
                f"{response.text[:2000]}"
            )

        return response.json()

    try:
        # First try to get three alternative routes.
        alternative_payload = {
            **base_payload,
            "alternative_routes": {
                "target_count": 3,
                "share_factor": 0.6,
                "weight_factor": 1.4,
            },
        }

        try:
            data = send_request(alternative_payload)

        except RuntimeError as error:
            # If alternatives are rejected because of the
            # 100 km limit, retry with a standard HGV route.
            if "2004" not in str(error):
                raise

            data = send_request(base_payload)

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"Unable to contact OpenRouteService: {error}"
        ) from error

    features = data.get("features", [])

    if not features:
        raise RuntimeError(
            "OpenRouteService returned no routes."
        )

    routes = []

    for index, feature in enumerate(features, start=1):
        properties = feature.get("properties", {})
        summary = properties.get("summary", {})
        geometry = feature.get("geometry", {})

        distance = summary.get("distance", 0)
        duration = summary.get("duration", 0)

        routes.append({
            "route_id": index,
            "distance_meters": distance,
            "duration_seconds": duration,
            "distance_km": round(distance / 1000, 2),
            "duration_minutes": round(duration / 60, 2),
            "geometry": geometry.get("coordinates", []),
        })

    return routes
