
import time
import requests


OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

MAX_RETRIES = 3
RETRY_DELAYS = [2, 4, 8]


def get_weather_forecast(latitude, longitude):

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "hourly": (
            "temperature_2m,"
            "precipitation,"
            "rain,"
            "snowfall,"
            "wind_speed_10m,"
            "wind_gusts_10m,"
            "visibility,"
            "weather_code"
        ),
        "forecast_days": 3,
        "timezone": "auto",
    }

    last_error = None

    for attempt in range(MAX_RETRIES):

        try:
            response = requests.get(
                OPEN_METEO_URL,
                params=params,
                timeout=30
            )

            response.raise_for_status()

            data = response.json()

            if "hourly" not in data:
                raise ValueError(
                    "Weather API response does not contain hourly data."
                )

            return {
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "timezone": data.get("timezone"),
                "hourly": data["hourly"],
            }

        except requests.exceptions.HTTPError as error:

            last_error = error

            status_code = (
                error.response.status_code
                if error.response is not None
                else None
            )

            # Retry temporary server errors and rate limits
            if status_code not in [429, 500, 502, 503, 504]:
                raise RuntimeError(
                    f"Weather API returned HTTP {status_code}: {error}"
                ) from error

        except requests.exceptions.RequestException as error:

            last_error = error

        except ValueError as error:

            raise RuntimeError(
                f"Invalid weather API response: {error}"
            ) from error

        # Wait before retrying
        if attempt < MAX_RETRIES - 1:
            delay = RETRY_DELAYS[attempt]

            print(
                f"Weather API temporarily unavailable. "
                f"Retrying in {delay} seconds "
                f"(attempt {attempt + 2}/{MAX_RETRIES})..."
            )

            time.sleep(delay)

    raise RuntimeError(
        f"Unable to fetch weather forecast after "
        f"{MAX_RETRIES} attempts: {last_error}"
    )
