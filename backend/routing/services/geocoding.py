
import requests


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"


def geocode_location(location: str) -> dict:
    """
    Convert a location name or address into latitude and longitude
    using the OpenStreetMap Nominatim API.
    """

    if not location or not location.strip():
        raise ValueError("Location cannot be empty.")

    params = {
        "q": location.strip(),
        "format": "jsonv2",
        "limit": 1,
        "addressdetails": 1,
    }

    headers = {
        "User-Agent": "SpotterAI-TruckRouting/1.0 (development project)"
    }

    try:
        response = requests.get(
            NOMINATIM_URL,
            params=params,
            headers=headers,
            timeout=15,
        )

        response.raise_for_status()
        results = response.json()

    except requests.RequestException as error:
        raise RuntimeError(
            f"Unable to contact the geocoding service: {error}"
        ) from error

    if not results:
        raise ValueError(f"Location not found: {location}")

    result = results[0]

    return {
        "display_name": result.get("display_name"),
        "latitude": float(result["lat"]),
        "longitude": float(result["lon"]),
        "address": result.get("address", {}),
    }
